"""Headless checks against a running localhost study. Uses isolated storage."""

from pathlib import Path

from playwright.sync_api import expect, sync_playwright

OUT = Path("artifacts/local/pilot")
OUT.mkdir(exist_ok=True, parents=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1160, "height": 920})
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: print(m.text) if m.type == "error" else None)
    page.goto("http://127.0.0.1:8765/")
    click = lambda name: page.get_by_role("button", name=name, exact=True).first.click()

    expect(page.locator("#atlas path")).to_have_count(52)
    page.screenshot(path=OUT / "desktop.png")
    page.set_viewport_size({"width": 390, "height": 844})
    page.screenshot(path=OUT / "phone.png")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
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
    click("Front")
    click("Zoom in")
    click("Reset zoom")
    click("Back")
    click("Both")
    click("Plan a comparison")
    click("Incline Dumbbell Press")
    expect(page.locator("#content")).to_contain_text("8 reps median")
    click("Lock reference")
    click("Log planned workout")
    page.get_by_label("Reps", exact=True).fill("10")
    page.get_by_label("Stopped at").select_option("target")
    click("Save workout")
    expect(page.locator("#history")).to_contain_text("10 observed")
    click("Settings")
    click("Simulate delayed import")
    click("Same · keep manual")
    page.reload()
    expect(page.locator("#summary")).to_contain_text("26 work sets", ignore_case=True)
    click("Compare a workout ↗")
    click("Barbell Bench Press")
    expect(page.locator("#content")).to_contain_text("10 → 13")
    click("Close")
    click("Explore exercises")
    for name in ("Lat Pulldown", "Incline Dumbbell Press", "Barbell Romanian Deadlift"):
        click(name)
        v = page.locator("video")
        assert v.evaluate("async v=>{await v.play();return v.videoWidth}") == 480
        page.wait_for_timeout(400)
        v.screenshot(path=OUT / (name + ".png"))
        click("Back to exercises")
    click("Close")
    click("My journal")
    click("＋ Workout")
    click("＋ Muscle")
    click("Add muscle")
    click("＋ Exercise")
    click("Barbell Bench Press")
    click("Add set details")
    page.get_by_label("Reps", exact=True).fill("8")
    page.get_by_label("Target RIR").fill("2")
    click("＋ Set")
    click("Move up")
    page.get_by_label("Reps", exact=True).last.fill("7")
    click("Save workout")
    click("Rep cap")
    page.reload()
    expect(page.locator("#summary")).to_contain_text("3 work sets")
    click("Edit")
    page.get_by_label("Working sets").fill("4")
    click("Save workout")
    expect(page.locator("#summary")).to_contain_text("6 work sets")
    click("Settings")
    with page.expect_download() as download:
        click("Export journal")
    backup = download.value.path()
    page.on("dialog", lambda d: d.accept())
    click("Erase my journal")
    expect(page.locator("#summary")).to_contain_text("0 work sets")
    click("Settings")
    page.locator("input[type=file]").set_input_files(backup)
    expect(page.locator("#summary")).to_contain_text("6 work sets")
    click("Repeat")
    assert page.get_by_label("Reps", exact=True).first.input_value() == ""
    click("Close")
    assert not errors, errors
    print("journal passed")
    browser.close()
