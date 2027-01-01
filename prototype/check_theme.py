"""Check light and dark mode: how the mode is chosen, and that every screen
stays readable in both. Run against the local server."""

from playwright.sync_api import expect, sync_playwright

URL = "http://127.0.0.1:8765/"
# Text whose contrast with the surface behind it is below WCAG AA.
FAINT = """()=>{
  const parse=c=>{const n=c.match(/[\\d.]+/g).map(Number);return n.length<4?[...n,1]:n};
  const over=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1);
  const lum=c=>c.slice(0,3).map(v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4)
    .reduce((n,v,i)=>n+v*[.2126,.7152,.0722][i],0);
  const surface=n=>{
    const layers=[];
    for(;n;n=n.parentElement){
      const c=parse(getComputedStyle(n).backgroundColor);
      layers.push(c);
      if(c[3]===1)break;
    }
    return layers.reverse().reduce((b,c)=>over(c,b));
  };
  const root=document.querySelector('dialog#ask[open]')||document.querySelector('dialog[open]')||document.body;
  const walk=document.createTreeWalker(root,NodeFilter.SHOW_TEXT), found=new Set();
  while(walk.nextNode()){
    const text=walk.currentNode.data.trim(), n=walk.currentNode.parentElement;
    if(!text||!n.checkVisibility()||n.closest('script,style,option,title,:disabled'))continue;
    const s=getComputedStyle(n), back=surface(n);
    const ink=over(parse(n.closest('svg')?s.fill:s.color),back);
    const [hi,lo]=[lum(ink),lum(back)].sort((a,b)=>b-a), ratio=(hi+.05)/(lo+.05);
    const size=parseFloat(s.fontSize), large=size>=24||size>=18.66&&s.fontWeight>=700;
    if(ratio<(large?3:4.5))found.add(text.slice(0,40)+' '+ratio.toFixed(2));
  }
  return [...found];
}"""
MODE = "document.documentElement.dataset.theme"
errors, faint = [], []

with sync_playwright() as pw:
    browser = pw.chromium.launch()

    def start(scheme, **options):
        context = browser.new_context(
            viewport={"width": 1280, "height": 860},
            color_scheme=scheme,
            reduced_motion="reduce",
            **options,
        )
        page = context.new_page()
        page.set_default_timeout(4000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(URL)
        expect(page.locator("#atlas path")).to_have_count(52)
        return page

    def click(page, name):
        page.get_by_role("button", name=name, exact=True).first.click()

    def go(page, name):
        page.get_by_role("link", name=name, exact=True).first.click()

    for scheme in ("light", "dark"):
        page = start(scheme)

        def read(screen):
            faint.extend(f"{scheme} / {screen}: {t}" for t in page.evaluate(FAINT))

        assert page.evaluate(MODE) == scheme
        read("Overview")
        for name in (
            "Simulate workout",
            "View all recovery",
            "View all muscles",
            "Details",
            "Demo journal",
            "Settings",
        ):
            click(page, name)
            read(name)
            page.locator("#close").click()
        click(page, "Settings")
        click(page, "Reset sample")
        read("Confirmation")
        click(page, "Cancel")
        click(page, "Simulate delayed import")
        expect(page.locator("#saved")).to_contain_text("Simulated import added")
        read("Overlap")
        click(page, "Same · keep manual")
        go(page, "Training log")
        read("Training log")
        click(page, "Log workout")
        click(page, "Add exercise")
        read("Exercise choices")
        page.locator("#choices button").first.click()
        click(page, "Add set details")
        page.get_by_label("Workout start").fill("")
        click(page, "Save workout")
        expect(page.locator("#error")).not_to_be_empty()
        read("Workout editor")
        page.locator("#close").click()
        click(page, "Discard changes")
        go(page, "Exercises")
        read("Exercises")
        page.locator(".tile").first.click()
        read("Exercise player")
        page.locator("#close").click()
        for name in ("Model", "Sources"):
            go(page, name)
            read(name)
        page.context.close()

    # Without a choice the page follows the device, even while it is open.
    page = start("light")
    page.emulate_media(color_scheme="dark")
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    expect(page.locator("#theme")).to_have_accessible_name("Switch to light mode")
    assert page.evaluate("localStorage.length") == 0
    # One press switches. The choice outlasts a reload and wins over the device.
    page.locator("#theme").click()
    assert page.evaluate(MODE) == "light"
    page.reload()
    assert page.evaluate(MODE) == "light"
    expect(page.locator('meta[name="theme-color"]')).to_have_attribute(
        "content", "#ffffff"
    )
    # Another open tab follows, and Settings shows and changes the same choice.
    other = page.context.new_page()
    other.goto(URL)
    click(page, "Settings")
    choice = page.get_by_role("group", name="Appearance")
    option = lambda name: choice.get_by_role("button", name=name, exact=True)
    expect(option("Light")).to_have_attribute("aria-pressed", "true")
    option("Dark").click()
    expect(option("Dark")).to_have_attribute("aria-pressed", "true")
    expect(other.locator("html")).to_have_attribute("data-theme", "dark")
    option("Device").click()
    expect(option("Device")).to_have_attribute("aria-pressed", "true")
    assert page.evaluate("localStorage.getItem('formaTheme')") is None
    page.locator("#close").click()
    # The mode is set before the body exists, so the first paint is right.
    page.add_init_script(
        "new MutationObserver((_,o)=>{if(document.body){"
        f"window.early={MODE};o.disconnect()}}}})"
        ".observe(document,{childList:true,subtree:true})"
    )
    page.reload()
    assert page.evaluate("window.early") == "dark"
    page.context.close()

    # The extra button still fits the smallest phone.
    page = start("dark", has_touch=True, is_mobile=True)
    for width in (320, 360, 390, 768):
        page.set_viewport_size({"width": width, "height": 800})
        assert page.evaluate(
            "document.documentElement.scrollWidth <= innerWidth"
        ), width
    page.context.close()

    # With motion on, the fade ends and leaves no trace.
    page = browser.new_page(color_scheme="light")
    page.goto(URL)
    expect(page.locator("#atlas path")).to_have_count(52)
    page.locator("#theme").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    expect(page.locator("html")).not_to_have_class("repaint")
    browser.close()

assert not errors, errors
assert not faint, "Hard to read:\n" + "\n".join(faint)
print("Light and dark mode follow the choice, and text is readable in both")
