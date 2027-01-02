"""Headless checks against a running localhost study. Uses isolated storage."""

import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

OUT = Path("artifacts/local/studio")
LISTED = len(json.loads(Path("prototype/sources.json").read_text()))
OUT.mkdir(exist_ok=True, parents=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 860})
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: print(m.text) if m.type == "error" else None)
    page.goto("http://127.0.0.1:8765/")
    click = lambda name: page.get_by_role("button", name=name, exact=True).first.click()

    def go(name):
        page.get_by_role("link", name=name, exact=True).first.click()

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.evaluate("""[...document.querySelectorAll('dialog[open]')].every(
            d=>d.scrollWidth<=d.clientWidth+1)""")

    expect(page.locator("#atlas path")).to_have_count(52)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(250)
    page.screenshot(path=OUT / "desktop.png")
    # Exercise the overview itself, independently of the settings previews.
    for metric in ["Data coverage", "Involvement", "Last trained", "Recovery now"]:
        page.locator("#metric").select_option(label=metric)
        for face in ("front", "back"):
            page.wait_for_function("""face => {
              const paths = [...document.querySelectorAll('#atlas path')].filter(
                p => p.dataset.face === face);
              return [...document.querySelectorAll('#legend span')].every(label =>
                paths.some(p => p.dataset.role === label.dataset.role &&
                  (p.dataset.role === 'none' || getComputedStyle(p).fill ===
                    getComputedStyle(label, '::before').backgroundColor)));
            }""", arg=face)
        if metric in ["Data coverage", "Recovery now"]:
            page.locator(".visual").first.screenshot(path=OUT / (metric + ".png"))

    page.locator("#settings").click()
    palettes = page.locator(".colourSettings > .mapColors button")
    samples = page.locator(".mapSamples svg")
    expect(samples).to_have_count(2)
    def check_samples():
        for i, sample in enumerate(samples.all()):
            fills = sample.locator("path").evaluate_all(
                "ps => [...new Set(ps.map(p=>getComputedStyle(p).fill))]"
            )
            assert set(fills) == {"rgb(186, 190, 195)" if i else "rgb(233, 118, 112)", "rgb(234, 182, 83)", "rgb(89, 187, 139)"}
    check_samples()
    click("Show back")
    check_samples()
    click("Show front")
    page.set_viewport_size({"width":320, "height":780})
    fits()
    page.set_viewport_size({"width":1280, "height":860})
    expect(palettes).to_have_count(10)
    tones = set()
    for choice in palettes.all():
        choice.click()
        expect(choice).to_have_attribute("aria-pressed", "true")
        tones.add(page.locator('#legend [data-role="ready"]').evaluate(
            'e => getComputedStyle(e, "::before").backgroundColor'
        ))
    assert len(tones) == 10
    page.reload()
    expect(page.locator("#atlas path")).to_have_count(52)
    page.locator("#settings").click()
    expect(page.locator(".mapColors [aria-pressed=true]")).to_have_text("Melon")
    click("Meadow")
    click("Close")
    for width in (320, 440, 768, 821, 960, 1024, 1100, 1250, 1400, 390):
        page.set_viewport_size({"width": width, "height": 844})
        fits()
        assert page.locator("#recovery .regionLine").evaluate_all(
            "rows => rows.every(r => r.scrollWidth <= r.clientWidth + 1)"
        ), width
    page.screenshot(path=OUT / "phone.png")
    atlas = page.locator("#atlas")
    targets = atlas.evaluate("""svg=>[...svg.querySelectorAll("path")].map(p=>{
        const b=p.getBoundingClientRect()
        for(let i=1;i<=9;i++)for(let j=1;j<=9;j++){
          const x=b.x+b.width*i/10,y=b.y+b.height*j/10
          if(document.elementFromPoint(x,y)===p)return [x,y,p.dataset.region]
        }
        throw Error("Unreachable "+p.dataset.region)
    })""")
    assert len({t[2] for t in targets}) == 23
    for x, y, region in targets:
        page.mouse.click(x, y)
        expect(atlas.locator(".selected").first).to_have_attribute(
            "data-region", region
        )
        expect(page.locator("#sheet")).to_be_visible()
        click("Close")
    click("Front")
    click("Zoom in")
    click("Reset zoom")
    click("Back")
    click("Both")
    # Recovery opens first, least ready muscle on top, with no artificial first-day wait.
    chest = atlas.locator('[data-region="pectoralis_major"]').first
    expect(chest).to_have_attribute("data-role", "ready")
    expect(page.locator("#legend")).to_contain_text("Recovered")
    expect(page.locator("#recovery .regionLine")).to_have_count(4)
    first = page.locator("#recovery .regionLine").first
    expect(first.locator(".verdict")).to_have_text("No")
    first.click()
    preview = page.locator("#content .trajectory")
    preview.locator("select").select_option("usual")
    expect(preview.locator("output")).to_contain_text("Yes")
    preview.locator("select").select_option("unfamiliar")
    expect(preview.locator("output")).to_contain_text("No")
    click("Close")
    expect(first.locator(".verdict")).to_have_text("No")
    click("View all recovery")
    rows = page.locator("#content .recoveryLine")
    assert rows.evaluate_all("""rows => {
      const levels = new Set();
      for (const row of rows) {
        const role = row.querySelector('.verdict').dataset.role;
        levels.add(role);
        const paths = document.querySelectorAll('#atlas path[data-region="' + row.dataset.region + '"]');
        if (!paths.length || [...paths].some(p => p.dataset.role !== role) ||
            row.querySelector('.track').dataset.role !== role) return false;
      }
      return ['ready','partial','wait'].every(role => levels.has(role));
    }""")
    amber = rows.filter(has=page.locator('.verdict[data-role="partial"]')).first
    estimate = amber.locator(".sets").inner_text()
    verdict = amber.locator(".verdict").inner_text()
    confidence = amber.locator(".when").inner_text()
    amber.click()
    panel = page.locator("#content .recovered")
    expect(panel.locator(".level")).to_have_text("Borderline")
    for value in (estimate, verdict, confidence):
        expect(panel.locator("output")).to_contain_text(value)
    page.screenshot(path=OUT / "borderline.png", animations="disabled")
    click("Close")
    click("View all recovery")
    page.locator("#content .regionLine", has_text="Chest").click()
    expect(page.locator("#title")).to_have_text("Chest")
    card = page.locator("#content .recovered")
    expect(card).to_contain_text("Confidence in Yes")
    expect(card.locator("output")).to_contain_text("96%")
    slider = card.locator('input[type="range"]')
    slider.fill("24")
    expect(card.locator("output")).to_contain_text("90% confidence")
    slider.fill("0")
    fits()
    expect(card).to_contain_text("Barbell Bench Press, 22h ago")
    expect(card).to_contain_text("four weeks before")
    page.wait_for_timeout(500)
    page.screenshot(path=OUT / "recovery.png")
    click("Close")
    page.locator("#metric").select_option(label="Data coverage")
    expect(atlas.locator('[data-region="pectoralis_major"]').first).to_have_attribute("data-role","above")
    click("About data coverage")
    for label in ["Established", "Early", "No baseline"]:
        expect(page.locator(".coverageKey", has_text=label)).to_have_count(1)
    fits()
    page.screenshot(path=OUT / "coverage-info.png", animations="disabled")
    click("Close")
    page.locator("#metric").select_option(label="Involvement")
    expect(page.locator("#coverageInfo")).to_be_hidden()
    page.locator("#days").select_option("30")
    click("View all muscles")
    expect(page.locator("#content .regionLine")).to_have_count(23)
    click("Close")
    page.locator("#days").select_option("7")
    page.locator(".lift").select_option("1")
    expect(page.locator(".setup")).to_contain_text("55 kg")
    page.locator(".lift").select_option("0")
    page.locator(".plot").press("Home")
    expect(page.locator(".prediction")).to_contain_text("reps logged")
    page.locator(".plot").press("End")
    expect(page.locator(".prediction")).to_contain_text("reps next set")
    go("Sources")
    expect(page.locator("#sourceCount")).to_have_text(f"{LISTED} sources")
    for width in (320, 768, 390):
        page.set_viewport_size({"width": width, "height": 844})
        fits()
    expect(page.locator(".sourceThumb")).to_have_count(LISTED)
    images = page.locator(".sourceThumb img")
    expected_pages = sum("preview" in s for s in json.loads(
        Path("prototype/static/sources.json").read_text()))
    expect(images).to_have_count(expected_pages)
    images.evaluate_all("""async images => {
      for (const image of images) {
        image.loading = "eager";
        await image.decode();
      }
    }""")
    expect(page.locator(".sourceThumb .citationCover")).to_have_count(LISTED - expected_pages)
    page.locator(".sourceThumb:has(.citationCover)").first.click()
    expect(page.locator(".sourcePage.citationCover strong")).to_be_visible()
    fits()
    page.screenshot(path=OUT / "citation.png", animations="disabled")
    click("Close")
    page.locator("button.sourceThumb:has(img)").first.click()
    page.wait_for_function("document.querySelector('.sourcePage img').naturalWidth > 0")
    fits()
    click("Close")
    # A source in the list opens in the graph, and its neighbours can be walked.
    info = page.locator(".graphInfo")
    page.locator(".source .plain").first.click()
    expect(info.locator(".graphNear button").first).to_be_visible()
    first = info.locator("h3").inner_text()
    info.locator(".graphNear button").first.click()
    expect(info.locator("h3")).not_to_have_text(first)
    click("Full screen")
    fits()
    page.keyboard.press("Escape")
    expect(page.locator("#sourceGraph")).not_to_have_class("full")
    click("Reset the graph")
    expect(info).to_contain_text("How the sources connect")
    for screen, count in [("Workbook papers", 413), ("Workbook datasets", 41), ("Earlier screen", 98)]:
        page.locator("#sourceScreen").select_option(label=screen)
        expect(page.locator("#sourceCount")).to_have_text(f"{count} sources")
    page.locator("#sourceScreen").select_option("")
    page.locator("#sourceSearch").fill("full text screened")
    expect(page.locator("#sourceCount")).to_have_text("318 sources")
    page.locator("#sourceSearch").fill("pmid:40029149")
    expect(page.locator(".source")).to_contain_text("Full text screened")
    expect(page.locator(".source")).to_contain_text("Used in tests")
    expect(page.locator(".source a", has_text="Full text")).to_have_count(1)
    fits()
    page.locator("#sourceSearch").fill("pmid:33337690")
    expect(page.locator("#sourceCount")).to_have_text("1 source")
    expect(page.locator(".source")).to_contain_text("Retracted")
    go("Overview")
    click("Simulate workout")
    fits()
    page.set_viewport_size({"width":1280,"height":860})
    page.screenshot(path=OUT / "simulation.png")
    before = page.locator(".comparison h3").first.inner_text()
    page.get_by_label("Weight", exact=True).fill("45")
    assert before != page.locator(".comparison h3").first.inner_text()
    click("Add exercise")
    page.get_by_label("Exercise", exact=True).last.select_option("401")
    expect(page.locator(".comparison")).to_contain_text("Quads")
    click("Remove")
    click("Close")
    assert page.evaluate("localStorage.length") == 0
    click("Details")
    click("Lock a forecast")
    expect(page.locator("#content")).to_contain_text("24 matches")
    click("Lock reference")
    expect(page.locator("#history")).to_contain_text("Locked model")
    expect(page.locator("#benchmark")).to_contain_text("30 results")
    page.locator("#cohort").select_option("M")
    expect(page.locator("#benchmark")).to_contain_text("8 of 14")
    click("Log planned workout")
    page.get_by_label("Reps", exact=True).fill("10")
    page.get_by_label("Stopped at").select_option("target")
    click("Save workout")
    expect(page.locator("#history")).to_contain_text("10 observed")
    expect(page.locator("#history")).to_contain_text("model error")
    click("Settings")
    click("Simulate delayed import")
    expect(page.locator("body")).not_to_contain_text("Unmapped exercise")
    assert page.evaluate("""JSON.parse(localStorage['forma.journal.v1.sample'])
        .feed['hevy:demo'].items.map(i => i.move)""") == [401, 404, 501]
    click("Same · keep manual")
    page.reload()
    # The delayed import was a leg session. It cannot invalidate a bench baseline.
    expect(page.locator("#history")).to_contain_text("model error")
    expect(page.locator("#history")).not_to_contain_text("excluded after edits or overlap")
    go("Overview")
    expect(page.locator("#summary")).to_contain_text("work sets", ignore_case=True)
    click("Compare involvement")
    click("Barbell Bench Press")
    expect(page.locator("#content")).to_contain_text("13 → 16")
    click("Close")
    go("Exercises")
    expect(page.locator("#results")).to_contain_text("303")
    page.wait_for_timeout(500)
    page.screenshot(path=OUT / "exercises.png")
    for name in ("Lat Pulldown", "Incline Dumbbell Press", "Barbell Romanian Deadlift"):
        page.locator("#search").fill(name)
        page.locator(".tile").first.click()
        place = page.get_by_label("Movement position")
        expect(page.locator("#title")).to_have_text(name)
        expect(page.locator(".stage.live")).to_be_visible(timeout=20000)
        start = place.input_value()
        click("Play")
        expect(place).not_to_have_value(start, timeout=20000)
        click("Primary")
        expect(page.locator(".movement [data-role=secondary].logged")).to_have_count(0)
        click("Pause")
        click("Secondary")
        expect(page.locator(".movement [data-role=primary].logged")).to_have_count(0)
        click("Both roles")
        page.screenshot(path=OUT / (name + ".png"))
        click("Back to exercises")
    go("Overview")
    page.set_viewport_size({"width":390,"height":844})
    click("Demo journal")
    click("Switch to my journal")
    expect(page.locator("#summary")).to_contain_text("0 work sets")
    click("Log workout")
    click("Add muscle")
    click("Add muscle")
    click("Add exercise")
    click("Barbell Bench Press")
    click("Add set details")
    page.get_by_label("Reps", exact=True).fill("8")
    page.get_by_label("Target RIR").fill("2")
    fits()
    click("Add set")
    click("Move up")
    page.get_by_label("Reps", exact=True).last.fill("7")
    click("Save workout")
    click("Rep cap")
    page.reload()
    expect(page.locator("#summary")).to_contain_text("3 work sets")
    go("Training log")
    click("Edit")
    page.get_by_label("Working sets").fill("4")
    click("Save workout")
    expect(page.locator("#summary")).to_contain_text("6 work sets")
    click("Settings")
    with page.expect_download() as download:
        click("Export journal")
    backup = download.value.path()
    click("Erase my journal")
    click("Cancel")
    expect(page.locator("#summary")).to_contain_text("6 work sets")
    click("Erase my journal")
    click("Erase journal")
    expect(page.locator("#summary")).to_contain_text("0 work sets")
    click("Settings")
    page.locator("input[type=file]").set_input_files(backup)
    click("Replace journal")
    expect(page.locator("#summary")).to_contain_text("6 work sets")
    fits()
    click("Repeat")
    assert page.get_by_label("Reps", exact=True).first.input_value() == ""
    click("Close")
    go("Overview")
    click("Log first set")
    click("Barbell Bench Press")
    page.get_by_label("Weight basis").select_option("total")
    page.get_by_label("Side",exact=True).select_option("both")
    page.get_by_label("Setup ·").fill("Flat · medium grip")
    page.get_by_label("Weight",exact=True).fill("45")
    page.get_by_label("Target RIR").fill("2")
    for i,reps in enumerate([8,7,8,9,8,10,8,9,6,7,8,8]):
        if i in (1,2):
            click("Repeat first set")
        elif i>=3:
            click("Details")
            click("Log this setup")
        page.get_by_label("Workout start").fill(f"2020-01-{i+1:02d}T10:00")
        page.get_by_label("Reps",exact=True).fill(str(reps))
        page.get_by_label("Stopped at").select_option("target")
        click("Save workout")
        expect(page.locator("#saved")).to_contain_text(f"{i+1} comparable")
        if i==2:
            expect(page.locator(".footnote")).to_contain_text("Median")
    expect(page.locator(".footnote")).to_contain_text("12 first sets")
    expect(page.locator(".prediction")).to_contain_text("Range pending")
    page.reload()
    expect(page.locator(".footnote")).to_contain_text("12 first sets")
    # Adding a set shows the expected reps and leaves rest optional.
    go("Training log")
    page.get_by_role("button", name="Edit", exact=True).nth(1).click()
    click("Add set")
    expect(page.get_by_text("Expect about 8 reps.")).to_be_visible()
    expect(page.get_by_label("Rest (min)")).to_have_value("")
    fits()
    page.screenshot(path=OUT / "next-set.png")
    click("Close")
    click("Discard changes")
    # Sets to failure: the average drop first, then the lifter's own sets and rest.
    def set_up(load, reps, n):
        for name, value in (("Weight", load), ("Reps", reps), ("Target RIR", 0)):
            page.get_by_label(name, exact=True).nth(n).fill(str(value))
        page.get_by_label("Stopped at").nth(n).select_option("target")
    go("Training log")
    page.get_by_role("button", name="Repeat", exact=True).nth(1).click()
    page.get_by_label("Setup ·").fill("Flat · to failure")
    page.get_by_label("Workout start").fill("2020-02-01T10:00")
    set_up(60, 10, 0)
    click("Add set")
    expect(page.get_by_text("Expect about 7 reps, likely 4 to 10, going by the average drop in studies.")).to_be_visible()
    fits()
    page.get_by_text("Expect about").scroll_into_view_if_needed()
    page.screenshot(path=OUT / "first-failure.png")
    set_up(60, 8, 1)
    page.get_by_label("Rest (min)").fill("3")
    expect(page.get_by_text("Expect about")).to_be_hidden()
    click("Save workout")
    page.get_by_role("button", name="Repeat", exact=True).nth(1).click()
    page.get_by_label("Workout start").fill("2020-02-04T10:00")
    set_up(60, 10, 0)
    hint = page.get_by_text("Expect about")
    expect(hint).to_contain_text("3 min rest")
    long = hint.inner_text()
    page.get_by_label("Rest (min)").fill("1")
    expect(hint).to_contain_text("from your past sets and 1 min rest")
    assert hint.inner_text().split(",")[0] != long.split(",")[0], long
    fits()
    hint.scroll_into_view_if_needed()
    page.screenshot(path=OUT / "next-failure.png")
    click("Close")
    click("Discard changes")
    # A lift logged on one side only informs that side of the map and its label.
    page.evaluate("""async () => {
      const { empty, save } = await import("/journal.js");
      const s = empty();
      for (const day of [9, 6, 3]) {
        const at = Date.now() - day * 86400000;
        save(s, { id: "left-" + day, origin: "manual", at, items: [{
          move: 101, side: "left", unit: "kg", basis: "total", setup: "One side",
          sets: [{ kind: "normal", load: 20, reps: 8, rir: 2, reason: "target" }],
        }] }, at);
      }
      localStorage["forma.journal.v1.mine"] = JSON.stringify(s);
    }""")
    page.reload()
    go("Overview")
    page.set_viewport_size({"width": 1280, "height": 860})
    page.locator("#metric").select_option(label="Data coverage")
    for side, role, text in (("L", "uncertain", "Early"), ("R", "missing", "No baseline")):
        chest = page.locator(f'#atlas [data-region="pectoralis_major"][data-side="{side}"]')
        expect(chest).to_have_attribute("data-role", role)
        chest.hover()
        expect(page.locator("#tip")).to_have_text("Chest · " + text)
    assert not errors, errors
    print("journal passed")
    browser.close()
