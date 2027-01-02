"""Press every control on every screen and check that it visibly responds.

Run against the local server. Each press is released away from the control, so
nothing is activated and one visit covers a whole screen.
"""

from playwright.sync_api import expect, sync_playwright

URL = "http://127.0.0.1:8765/"
# Appearance of a control, its icon and its marker.
LOOK = """async n=>{
  // Let the new state start, then let every transition it began finish.
  for(let i=0;i<2;i++)await new Promise(requestAnimationFrame);
  const running=[n,...n.querySelectorAll('.icon')].flatMap(x=>x.getAnimations());
  await Promise.all(running.map(a=>a.finished.catch(()=>{})));
  const s=getComputedStyle(n), i=n.querySelector('.icon');
  return [s.backgroundColor,s.color,s.borderColor,s.boxShadow,s.transform,
    s.fill,s.fillOpacity,s.stroke,s.outlineStyle,s.textDecorationLine,
    i?getComputedStyle(i).transform:''].join('|')
}"""
CONTROLS = ",".join(
    tag + ":visible" for tag in ("button", "a", "summary", "select", "input")
)
pressed, silent = {}, []


def press_all(page, screen, scope):
    # Transitions run 20 times faster, so the check stays quick.
    speed = page.context.new_cdp_session(page)
    speed.send("Animation.enable")
    speed.send("Animation.setPlaybackRate", {"playbackRate": 20})
    page.wait_for_timeout(50)
    controls = page.locator(scope).locator(CONTROLS)
    for i in range(controls.count()):
        control = controls.nth(i)
        control.scroll_into_view_if_needed()
        page.mouse.move(0, 0)
        rest = control.evaluate(LOOK)
        control.hover()
        hover = control.evaluate(LOOK)
        # Pressing a field opens its own picker or keyboard.
        field = control.evaluate("n=>n.matches('select,input')")
        if not field:
            page.mouse.down()
        down = control.evaluate(LOOK)
        page.mouse.move(0, 0)
        if not field:
            page.mouse.up()
        name = control.evaluate(
            "n=>n.getAttribute('aria-label')||n.innerText.split('\\n')[0]"
        )
        if hover == rest:
            silent.append(f"hover: {screen} / {name}")
        if down == hover and not field:
            silent.append(f"press: {screen} / {name}")
        pressed[screen] = pressed.get(screen, 0) + 1
    # Controls that share a row share a bottom edge or a centre, whatever their labels.
    crooked = page.locator(scope).evaluate("""root=>[...root.querySelectorAll('.row,.filters')]
      .flatMap(row=>{
        const bottoms=[...row.querySelectorAll('input,select,button')]
          .filter(n=>n.checkVisibility()).map(n=>n.getBoundingClientRect())
        const lines=bottoms.filter(a=>bottoms.some(b=>
          a!==b && Math.abs(a.bottom-b.bottom)>1 &&
          Math.abs(a.top+a.bottom-b.top-b.bottom)>2 && a.top<b.bottom-4 && b.top<a.bottom-4))
        return lines.length?[row.textContent.slice(0,60)]:[]
      })""")
    assert not crooked, f"Misaligned on {screen}: {crooked}"
    speed.send("Animation.setPlaybackRate", {"playbackRate": 1})
    speed.detach()


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 860})
        page.set_default_timeout(4000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("dialog", lambda d: errors.append("Browser pop-up: " + d.message))
        page.goto(URL)
        sheet = page.locator("#sheet")
        close = page.locator("#close")

        def click(name):
            page.get_by_role("button", name=name, exact=True).first.click()

        def go(name):
            page.get_by_role("link", name=name, exact=True).first.click()

        def dialog(screen):
            expect(sheet).to_be_visible()
            press_all(page, screen, "#sheet")

        press_all(page, "Overview", "body")
        # Each heading of the recovery list ends where its numbers end.
        edges = page.locator("#recovery").evaluate("""n=>{
          const end=x=>{const r=document.createRange();r.selectNodeContents(x);
            return Math.round(r.getBoundingClientRect().right)};
          return ['.recoveryHead span:first-child','.sets','.recoveryHead span:last-child','.when']
            .map(s=>end(n.querySelector(s)))}""")
        assert abs(edges[0] - edges[1]) < 2 and abs(edges[2] - edges[3]) < 2, edges
        days = page.locator("#days")
        days.hover()
        assert "chevron" in days.evaluate("n=>getComputedStyle(n).backgroundImage")
        # Escape in an open dropdown closes the list and leaves the dialog.
        click("Simulate workout")
        page.get_by_label("Exercise", exact=True).click()
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)
        expect(sheet).to_be_visible()
        close.click()
        for name in (
            "Simulate workout",
            "View all recovery",
            "View all muscles",
            "Details",
            "Demo journal",
        ):
            click(name)
            dialog(name)
            close.click()
        click("Settings")
        dialog("Settings")
        # Destructive actions ask inside the app, and Cancel changes nothing.
        click("Reset sample")
        expect(page.locator("#ask")).to_be_visible()
        press_all(page, "Confirmation", "#ask")
        click("Cancel")
        expect(page.locator("#ask")).to_be_hidden()
        assert page.evaluate("localStorage.length") == 0
        click("Simulate delayed import")
        expect(page.locator("#saved")).to_contain_text("Simulated import added")
        press_all(page, "Overlap", "#conflict")
        click("Same · keep manual")
        expect(page.locator("#saved")).to_contain_text("Kept the manual workout")

        go("Training log")
        press_all(page, "Training log", "#journal .record:first-child")
        click("Delete")
        press_all(page, "Delete workout", "#ask")
        page.keyboard.press("Escape")
        expect(page.locator("#ask")).to_be_hidden()
        count = page.locator("#log .record").count()
        click("Delete")
        click("Delete workout")
        expect(page.locator("#saved")).to_contain_text("Workout deleted")
        assert page.locator("#log .record").count() <= count

        # The editor keeps its place, and focus follows the change.
        click("Log workout")
        for _ in range(2):
            click("Add exercise")
            page.locator("#choices button").first.click()
        click("Add set details")
        for n in range(2, 5):
            click("Add set")
            expect(page.locator(".set")).to_have_count(n)
        assert page.evaluate("document.querySelector('#sheet').scrollTop") > 0
        assert page.evaluate("document.activeElement.matches('.set')")
        dialog("Workout editor")
        page.get_by_label("Workout start").fill("")
        click("Save workout")
        expect(page.locator("#error")).to_be_in_viewport()
        expect(page.locator("#error")).to_have_text("Enter the workout start time.")
        page.get_by_label("Workout start").fill("2026-01-02T10:00")
        expect(page.locator("#error")).to_be_empty()
        # Closing with unsaved work asks first, every time. Keeping it loses nothing.
        for _ in range(3):
            page.keyboard.press("Escape")
            expect(page.locator("#ask")).to_contain_text("Discard your changes?")
            page.keyboard.press("Escape")
            expect(page.locator("#ask")).to_be_hidden()
        close.click()
        click("Keep editing")
        expect(page.locator(".set")).to_have_count(4)
        click("Add exercise")
        close.click()
        click("Discard changes")
        expect(sheet).to_be_hidden()
        click("Log workout")
        expect(page.locator(".set")).to_have_count(0)
        close.click()
        expect(sheet).to_be_hidden()
        for name in ("Edit", "Repeat"):
            click(name)
            close.click()
            expect(sheet).to_be_hidden()

        go("Exercises")
        press_all(page, "Exercises", "#exercises")
        page.evaluate("document.querySelector('.tile').dataset.kept = 'yes'")
        click("Show more")
        expect(page.locator(".tile")).to_have_count(24)
        expect(page.locator(".tile").first).to_have_attribute("data-kept", "yes")
        page.locator(".tile").first.click()
        # The clay figure turns with the arrow keys, and one button turns it back.
        expect(page.locator(".stage.live")).to_be_visible(timeout=30000)
        page.locator(".stage").press("ArrowRight")
        dialog("Exercise player")
        click("Reset the view")
        expect(page.locator(".turnBack")).to_be_hidden()
        close.click()
        go("Model")
        press_all(page, "Model", "#model")
        go("Sources")
        # One short topic holds every kind of control a source card can have.
        page.locator("#sourceTopic").select_option("food")
        press_all(page, "Sources", "#sourceList .sourceGrid")
        page.locator("#sourceTopic").select_option("")
        press_all(page, "Source graph", ".graphTools")

        # The map glides to its new view, then rests exactly on it.
        go("Overview")
        click("Front")
        expect(page.locator("#atlas")).to_have_attribute("viewBox", "0 0 887 1774")
        page.evaluate("scrollTo(0, 300)")
        go("Overview")
        page.wait_for_function("scrollY === 0")
        part = page.locator('#atlas [data-region="pectoralis_major"]').first
        rest = part.evaluate(LOOK)
        part.hover()
        page.wait_for_timeout(250)
        assert part.evaluate(LOOK) != rest
        # Left and right answer as one muscle, and the label names no side.
        chest = page.locator('#atlas [data-region="pectoralis_major"]')
        lit = page.locator("#atlas .hover")
        expect(chest).to_have_count(2)
        for i in range(2):
            chest.nth(i).hover()
            expect(lit).to_have_count(2)
            for half in range(2):
                expect(chest.nth(half)).to_have_css("fill-opacity", "1")
                expect(chest.nth(half)).to_have_css("stroke", "rgb(70, 33, 26)")
            expect(page.locator("#tip")).to_contain_text("Chest · ")
            expect(page.locator("#tip")).not_to_contain_text("left")
            expect(page.locator("#tip")).not_to_contain_text("right")
            page.mouse.down()
            expect(page.locator("#atlas .pressed")).to_have_count(2)
            page.mouse.move(0, 0)
            page.mouse.up()
            expect(page.locator("#atlas .hover, #atlas .pressed")).to_have_count(0)
        page.goto(URL + "index.html")
        press_all(page, "Earlier study", "body")
        page.close()

        # Touch screens: no lingering hover. Reduced motion: no movement at all.
        phone = browser.new_context(
            viewport={"width": 390, "height": 844},
            has_touch=True,
            is_mobile=True,
            reduced_motion="reduce",
        ).new_page()
        phone.on("pageerror", lambda e: errors.append(str(e)))
        phone.goto(URL)
        button = phone.locator("#simulate")
        rest = button.evaluate(LOOK)
        button.tap()
        assert phone.evaluate("document.getAnimations().length") == 0
        phone.locator("#close").tap()
        expect(phone.locator("#sheet")).to_be_hidden()
        assert button.evaluate(LOOK).split("|")[0] == rest.split("|")[0]
        phone.get_by_role("button", name="Back", exact=True).tap()
        expect(phone.locator("#atlas")).to_have_attribute("viewBox", "887 0 887 1774")
        assert phone.evaluate("document.getAnimations().length") == 0
        assert not errors, errors
        browser.close()

    print(pressed)
    assert not silent, "No feedback on " + "; ".join(silent)
    print(sum(pressed.values()), "controls respond to hover and press")


if __name__ == "__main__":
    main()
