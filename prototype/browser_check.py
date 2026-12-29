"""Run with optional Playwright while the study server is active."""

from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--enable-unsafe-swiftshader"])
    p = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.set_default_timeout(6000)
    p.goto("http://127.0.0.1:8765/index.html")
    atlas = p.locator("#atlas")
    expect(atlas).to_be_visible()
    expect(p.locator("canvas").first).to_be_hidden()
    p.wait_for_load_state("networkidle")
    expect(p.locator("#readout")).to_have_text("Chest · Primary")
    expect(p.locator("#areas span")).to_have_text(["4", "4", "4"])
    OUT = ROOT / "docs/phase-08a"
    OUT.mkdir(parents=True, exist_ok=True)
    assert atlas.locator("image").evaluate_all(
        "list=>list.map(img=>img.getAttribute('href'))"
    ) == ["/anterior.webp", "/posterior.webp"]
    width = height = 1774
    for group, role in [
        ("pectoralis_major", "primary"),
        ("deltoid.anterior", "secondary"),
        ("triceps_brachii", "mixed"),
    ]:
        expect(
            atlas.locator(f'[data-region="{group}"][data-role="{role}"]')
        ).to_have_count(2)
    p.screenshot(path=OUT / "atlas-phone.png", scale="css")
    atlas.screenshot(path=OUT / "atlas.png")
    # Find an actual clickable interior point on every contour, including mirrored halves.
    targets = atlas.evaluate("""svg=>[...svg.querySelectorAll("path")].map(p=>{
        const b=p.getBoundingClientRect();
        for(let i=1;i<=9;i++)for(let j=1;j<=9;j++){
          const x=b.x+b.width*i/10,y=b.y+b.height*j/10;
          if(document.elementFromPoint(x,y)===p)return [x,y,p.dataset.region];
        }
        throw Error("Unreachable: "+p.dataset.region+" "+p.dataset.side)
    })""")
    assert len({t[2] for t in targets}) == 23
    for x, y, region_id in targets:
        p.mouse.click(x, y)
        expect(atlas.locator(".selected").first).to_have_attribute(
            "data-region", region_id
        )
    print(f"{len(targets)} contour hits across 23 groups")
    box = atlas.bounding_box()
    points = [
        (358, 377, "Chest"),
        (652, 377, "Front delt"),
        (1055, 546, "Triceps"),
        (1205, 1055, "Hamstrings"),
        (546, 377, "Chest"),
    ]
    for x, y, region in points:
        p.mouse.click(
            box["x"] + x * box["width"] / width, box["y"] + y * box["height"] / height
        )
        expect(p.locator("#area")).to_have_text(region)
    p.select_option("#metric", "time")
    expect(p.locator("#times")).to_be_visible()
    expect(
        atlas.locator('[data-region="triceps_brachii"][data-role="two"]')
    ).to_have_count(2)
    expect(
        atlas.locator('[data-region="pectoralis_major"][data-role="week"]')
    ).to_have_count(2)
    p.select_option("#metric", "roles")
    p.click("#preview")
    expect(atlas.locator(".logged")).to_have_count(0)
    for group, role in [
        ("Lats", "primary"),
        ("Biceps", "secondary"),
        ("Traps", "mixed"),
        ("Quads", "secondary"),
    ]:
        p.select_option("#group", label=group)
        p.click(f'#palette [data-role="{role}"]')
        expect(atlas.locator(".selected").first).to_have_attribute("data-role", role)
    expect(atlas.locator(".logged")).to_have_count(8)
    atlas.screenshot(path=OUT / "preview.png")
    p.click('#palette [data-role="none"]')
    expect(atlas.locator(".logged")).to_have_count(6)
    p.click("#resetPreview")
    # Exercise every region in isolation, then check all 52 paths together.
    for i in range(1, 24):
        p.select_option("#group", value=str(i))
        p.click('#palette [data-role="primary"]')
        expect(atlas.locator(".selected:not(.logged)")).to_have_count(0)
        p.click('#palette [data-role="none"]')
        expect(atlas.locator(".logged")).to_have_count(0)
    for i in range(1, 24):
        p.select_option("#group", value=str(i))
        role = ["primary", "secondary", "mixed"][i % 3]
        p.click(f'#palette [data-role="{role}"]')
    expect(atlas.locator(".logged")).to_have_count(52)
    atlas.screenshot(path=OUT / "contours.png")
    p.click("#resetPreview")
    expect(atlas.locator(".logged")).to_have_count(0)
    p.click("#preview")
    expect(atlas.locator('[data-role="mixed"]')).to_have_count(2)
    p.click("#posterior")
    p.click("#zoom")
    p.get_by_role("button", name="Triceps").click()
    expect(atlas.locator(".selected").first).to_have_attribute(
        "data-region", "triceps_brachii"
    )
    p.click("#zoom")
    p.click("#anterior")
    expect(atlas.locator("#crop rect")).to_have_attribute("width", "887")
    p.click("#both")
    p.click("#switch")
    expect(atlas.locator(".logged")).to_have_count(0)
    expect(p.locator("#areas span")).to_have_text(["0", "0", "0"])

    p.click("#switch")
    expect(atlas.locator(".logged")).to_have_count(6)
    p.click("#three")
    expect(p.locator("#compare")).to_be_enabled()
    for i in range(3):
        p.locator("#styles button").nth(i).click()
        p.click("#front")
        p.get_by_role("button", name="Triceps").click()
        p.locator("canvas").first.scroll_into_view_if_needed()
        box = p.locator("canvas").first.bounding_box()
        p.mouse.click(box["x"] + box["width"] * 0.46, box["y"] + box["height"] * 0.234)
        expect(p.locator("#area")).to_have_text("Chest")
        p.click("#back")
        p.click("#zoom")
        p.click("#zoom")
    p.click("#front")
    p.locator("#styles button").first.click()

    p.set_viewport_size({"width": 1150, "height": 1080})
    p.click("#compare")
    expect(p.locator("#gallery")).to_be_visible()
    p.click("#close")
    p.click("#both")
    p.get_by_role("button", name="Chest").click()
    p.screenshot(path=OUT / "atlas-desktop.png", scale="css")
    p.click("#import")
    expect(p.locator("#log")).to_be_disabled()
    expect(p.locator("#areas span")).to_have_text(["–", "–", "–"])
    expect(atlas.locator(".logged")).to_have_count(0)
    p.reload()
    p.get_by_text("Link once").click()
    expect(p.locator("#history .row")).to_have_count(5)
    p.click("#log")
    p.fill("[name=kg]", "12")
    p.select_option("[name=rir]", "2")
    p.select_option("[name=stage]", "before")
    p.click("#save")
    expect(p.locator("#note")).to_contain_text("8 reps from 3")
    p.reload()
    p.click("#log")
    expect(p.locator("#note")).to_contain_text("8 reps from 3")
    p.fill("[name=reps]", "7")
    p.select_option("[name=reason]", "cap")
    p.click("#save")
    p.click("summary")
    p.locator("#history button").last.click()
    p.fill("[name=reps]", "10")
    p.click("#save")
    expect(p.locator("#history .row").last).to_contain_text("Locked forecast 8")
    p.click("#switch")
    expect(p.locator("#history .row")).to_have_count(0)
    for move in ["fly.pec.deck", "pushdown.cable"]:
        p.click("#log")
        p.select_option("[name=move]", move)
        p.fill("[name=kg]", "18")
        p.click("#save")
        expect(p.locator("#note")).to_contain_text("Log only")
        p.fill("[name=reps]", "9")
        p.select_option("[name=reason]", "changed")
        p.click("#save")
        expect(atlas.locator(".logged")).to_have_count(
            4 if move == "fly.pec.deck" else 6
        )
    p.reload()
    expect(p.locator("#history .row")).to_have_count(2)
    expect(p.locator("#areas span")).to_have_text(["1", "1", "1"])
    p.click("#switch")
    expect(p.locator("#history .row")).to_have_count(6)
    p.once("dialog", lambda d: d.accept())
    p.locator("summary").last.click()
    p.click("#clear")
    p.click("#import")
    p.get_by_text("Keep separate").click()
    expect(p.locator("#history .row")).to_have_count(6)
    p.set_viewport_size({"width": 320, "height": 700})
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    browser.close()
    print("Browser checks passed")
