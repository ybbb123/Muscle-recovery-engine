"""Optional headless layout and data checks for the static study."""
import csv
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import threading

from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1]


def check(browser, base, width, height):
    page = browser.new_page(viewport={"width": width, "height": height})
    errors = []
    page.on("pageerror", lambda err: errors.append(err))
    page.goto(base + "/spec/study.html")
    with (DOCS / "research/phase-05/results.csv").open() as file:
        results = list(csv.DictReader(file))
    for i, study in enumerate(["W", "M", "H1", "H2"]):
        page.locator("#studies button").nth(i).click(timeout=2000)
        rows = {r["method"]: r for r in results if r["test"] == study}
        shown = [float(s) for s in page.locator(".row b").all_text_contents()]
        expected = [float(rows[m]["mae"]) for m in ("frozen","last","offset","update")]
        assert all(abs(a-b) < .0051 for a,b in zip(shown,expected,strict=True))
        assert page.locator("#coverage").inner_text() == f"{float(rows['update']['c90']):.1f}% covered"
        assert page.evaluate("document.body.scrollWidth") <= width
    page.get_by_text("Involvement",exact=True).click()
    page.get_by_text("Triceps",exact=True).click()
    assert page.locator("#muscle").inner_text() == "Triceps brachii"
    assert page.locator("img").evaluate("x=>x.naturalWidth") > 0
    assert page.evaluate("document.body.scrollWidth") <= width and not errors
    page.close()
    print(width,"passed")


if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory=str(DOCS))
    with ThreadingHTTPServer(("127.0.0.1",0),handler) as server, sync_playwright() as p:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            browser = p.chromium.launch(executable_path=shutil.which("chromium"))
            for w,h in [(390,844),(1280,910),(320,740)]:
                check(browser,f"http://127.0.0.1:{server.server_port}",w,h)
            browser.close()
        finally:
            server.shutdown()
