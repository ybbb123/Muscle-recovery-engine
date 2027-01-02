"""Headless check of the Hevy link, against a stand-in for Hevy on this machine.

Starts its own copy of the app, so nothing here can reach a real account. Run from
the repository root with python -m prototype.check_hevy.
"""

import json
import os
import tempfile
import threading
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

KEY = "0f1e2d3c-test-4b5a-8697-000000000000"
OUT = Path("artifacts/local/hevy")
NOW = datetime.now(UTC).replace(microsecond=0)


def iso(t):
    return t.isoformat().replace("+00:00", "Z")


def lift(index, title, template, load, reps, rpe):
    warm = {"index": 0, "type": "warmup", "weight_kg": load / 2, "reps": 10}
    sets = [
        {"index": j + 1, "type": "normal", "weight_kg": load, "reps": n, "rpe": e}
        for j, (n, e) in enumerate(zip(reps, rpe, strict=True))
    ]
    return {
        "index": index,
        "title": title,
        "notes": "Elbows in",
        "exercise_template_id": template,
        "superset_id": 0 if index > 1 else None,
        "sets": [warm, *sets],
    }


def session(i):
    start = NOW - timedelta(days=3 * i, hours=5)
    return {
        "id": f"w{i}",
        "title": f"Push day {i}",
        "description": "Felt strong\nSlept well",
        "start_time": iso(start),
        "end_time": iso(start + timedelta(minutes=75)),
        "profile_picture": "Private",
        "updated_at": iso(start + timedelta(hours=1)),
        "created_at": iso(start),
        "exercises": [
            lift(0, "Squat (Barbell)", "SQ", 100, [5, 5, 5], [8, 8.5, None]),
            lift(1, "Bench Press (Barbell)", "BP", 80, [8 + i % 3 % 2, 7, 6], [8, 9, 10]),
            lift(2, "Garage Press Thing", "MINE", 30, [10], [None]),
            lift(3, "Mystery Move", "ODD", 20, [12], [None]),
            {
                "index": 4,
                "title": "Treadmill",
                "exercise_template_id": "RUN",
                "sets": [
                    {
                        "index": 0,
                        "type": "normal",
                        "distance_meters": 2500,
                        "duration_seconds": 905,
                    }
                ],
            },
        ],
    }


class Hevy(BaseHTTPRequestHandler):
    # The last one has no exercises, which Hevy allows.
    workouts = [session(i) for i in range(22)] + [session(22) | {"exercises": []}]
    events = []
    asked = []

    def log_message(self, *args):
        pass

    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        self.asked.append((url.path, q))
        if self.headers.get("api-key") != KEY:
            return self.send(401, "InvalidApiKey")
        page, size = int(q.get("page", 1)), int(q.get("pageSize", 10))

        def cut(name, rows):
            return self.send(
                200,
                {
                    "page": page,
                    "page_count": -(-len(rows) // size),
                    name: rows[(page - 1) * size : page * size],
                },
            )

        if url.path == "/v1/workouts/count":
            return self.send(200, {"workout_count": len(self.workouts)})
        if url.path == "/v1/user/info":
            return self.send(200, {"data": {"name": "Private", "weight_unit": "kg"}})
        if url.path == "/v1/workouts":
            return cut("workouts", self.workouts)
        if url.path == "/v1/workouts/events":
            return cut("events", self.events)
        if url.path == "/v1/exercise_templates":
            return cut(
                "exercise_templates",
                [
                    {
                        "id": "MINE",
                        "title": "Garage Press Thing",
                        "primary_muscle_group": "chest",
                        "secondary_muscle_groups": ["triceps"],
                    },
                    {"id": "RUN", "title": "x", "primary_muscle_group": "cardio"},
                    {"id": "ODD", "title": "x", "primary_muscle_group": "other"},
                ],
            )
        return self.send(404, "")

    def send(self, code, body):
        raw = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def serve(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"


def export():
    """The same kind of history as a file, in pounds."""
    head = "title,start_time,end_time,description,exercise_title,superset_id,exercise_notes,set_index,set_type,weight_lbs,reps,distance_miles,duration_seconds,rpe"
    lines = [head]
    for i in range(8):
        at = datetime.now() - timedelta(days=3 * i + 1)
        day = f"{at.day} {at:%b %Y}"
        lines += [
            f'"Push, day","{day}, 09:00","{day}, 10:00","","Bench Press (Barbell)",,"a ""quoted""\nnote",{j},"normal",185,{8 - j},,,{8 + j}'
            for j in range(3)
        ]
    return "\n".join(lines)


def main():
    from playwright.sync_api import expect, sync_playwright

    from . import hevy
    from .check_feedback import press_all, silent
    from .contrast import FAINT
    from .server import Handler

    OUT.mkdir(parents=True, exist_ok=True)
    fake, hevy.API = serve(Hevy)
    app, url = serve(Handler)
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        hevy.FILE = Path(folder) / "forma/hevy.json"
        browser = pw.chromium.launch(
            executable_path=os.environ.get("CHROMIUM") or None
        )
        page = browser.new_page(
            viewport={"width": 1280, "height": 900}, device_scale_factor=2
        )
        page.set_default_timeout(5000)
        page.clock.install()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on(
            "console",
            lambda m: errors.append(m.text) if m.type == "error" else None,
        )

        def click(name):
            page.get_by_role("button", name=name, exact=True).locator(
                "visible=true"
            ).first.click()

        def fits():
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert page.evaluate(
                "(d=>!d.open||d.scrollWidth<=d.clientWidth+1)(document.querySelector('#sheet'))"
            )

        def readable(screen):
            for mode in ("dark", "light"):
                page.emulate_media(color_scheme=mode)
                expect(page.locator("html")).to_have_attribute("data-theme", mode)
                # Colours fade between modes, so read them once they have settled.
                page.evaluate(
                    "Promise.allSettled(document.getAnimations().map(a=>a.finished))"
                )
                page.screenshot(path=OUT / f"{screen}-{mode}.png")
                assert not (faint := page.evaluate(FAINT)), (screen, mode, faint)

        def feed():
            return page.evaluate(
                "JSON.parse(localStorage['forma.journal.v1.mine']||'{}')"
            )

        page.goto(url + "/#journal")
        expect(page.locator("#hevy")).to_be_hidden()
        page.evaluate("document.querySelector('#mode').click()")
        strip = page.locator("#hevy")
        expect(strip).to_contain_text("Bring in your workouts")
        click("Connect Hevy")
        for width in (320, 390, 1280):
            page.set_viewport_size({"width": width, "height": 900})
            fits()
            page.screenshot(path=OUT / f"connect-{width}.png")

        press_all(page, "Hevy, not connected", "#sheet")
        readable("connect")

        # A file first, as a free account would.
        page.get_by_label("Hevy export (.csv)").set_input_files(
            {"name": "w.csv", "mimeType": "text/csv", "buffer": b"a,b\n1,2"}
        )
        expect(page.locator("#error")).to_contain_text("not a Hevy workout export")
        page.get_by_label("Hevy export (.csv)").set_input_files(
            {"name": "w.csv", "mimeType": "text/csv", "buffer": export().encode()}
        )
        expect(page.locator("#saved")).to_contain_text("8 workouts imported")
        assert feed()["hevy"]["unit"] == "lb"
        expect(strip).to_contain_text("8 workouts from a Hevy file")

        # A wrong key says why, and is not kept.
        page.get_by_label("API key").fill("wrong-key-123")
        click("Connect")
        expect(page.locator(".keyError")).to_contain_text("did not accept")
        assert not hevy.FILE.exists()
        # Then the account, which replaces the file.
        page.get_by_label("API key").fill(KEY)
        click("Connect")
        expect(page.locator("#saved")).to_contain_text("added")
        expect(page.locator("#content")).to_contain_text("23 workouts · synced")
        assert hevy.FILE.stat().st_mode & 0o777 == 0o600
        saved = feed()
        assert len(saved["feed"]) == 23 and saved["hevy"]["unit"] == "kg"
        everything = json.dumps(saved) + page.content()
        assert KEY not in everything and "rivate" not in everything.replace(
            "private file", ""
        )
        # A custom exercise takes its muscles from Hevy. An unknown one is offered.
        muscles = {
            i["custom"]: i.get("muscles")
            for i in next(iter(saved["feed"].values()))["items"]
        }
        assert muscles["Garage Press Thing"]["primary"] == ["pectoralis_major"]
        expect(page.locator(".matchLine")).to_have_count(1)
        for width in (320, 390, 1280):
            page.set_viewport_size({"width": width, "height": 900})
            fits()
            page.screenshot(path=OUT / f"account-{width}.png")
        press_all(page, "Hevy account", "#sheet")
        readable("account")
        click("Match Mystery Move")
        page.get_by_label("Search 303 exercises or aliases").fill("hack squat")
        click("Hack Squat")
        expect(page.locator(".matchLine")).to_have_count(0)
        click("Close")
        press_all(page, "Hevy strip", "#hevy")
        # The log shows the workout as it is in Hevy.
        record = page.locator("#log .record").first
        expect(record.locator("h3")).to_have_text("Push day 0")
        expect(record).to_contain_text("1 h 15 min · Hevy · 9 sets")
        expect(record).to_contain_text("Felt strong")
        record.locator("summary").click()
        lifts = record.locator(".lift")
        expect(lifts).to_have_count(5)
        expect(lifts.nth(1)).to_contain_text("Bench Press (Barbell)")
        expect(lifts.nth(1)).to_contain_text("Elbows in")
        sets = lifts.nth(1).locator("li")
        expect(sets.nth(0)).to_have_text("Warm-up40 kg × 10 reps")
        expect(sets.nth(1)).to_have_text("Set 180 kg × 8 repsRPE 8")
        expect(lifts.nth(3)).to_contain_text("Superset 1")
        expect(lifts.nth(4)).to_contain_text("2.5 km · 15:05")
        for width in (320, 390, 1280):
            page.set_viewport_size({"width": width, "height": 900})
            fits()
            page.screenshot(path=OUT / f"log-{width}.png")
        readable("log")
        expect(page.locator("#log")).to_contain_text("latest 15 of 23 workouts")
        click("Load earlier workouts")
        expect(page.locator("#log .record")).to_have_count(23)

        # Forecasts start from the synced history.
        page.get_by_role("link", name="Overview", exact=True).first.click()
        card = page.locator("#forecast")
        card.locator(".lift").first.select_option(label="Bench Press (Barbell)")
        expect(card).to_contain_text("80 kg · from Hevy")
        expect(card.locator("strong")).to_have_text("8.0")
        expect(card).to_contain_text("Then about 7, 6")
        card.get_by_label("Planned effort").select_option("0")
        expect(card.locator("strong")).to_have_text("10.0")
        expect(card).to_contain_text("moves this up 2.0 reps")
        page.screenshot(path=OUT / "forecast.png", full_page=True)
        press_all(page, "Hevy forecast", "#forecast")
        readable("forecast")
        page.set_viewport_size({"width": 390, "height": 900})
        fits()
        page.set_viewport_size({"width": 1280, "height": 900})
        expect(page.locator("#recovery")).to_contain_text("Glutes")
        click("Details")
        click("Lock a forecast")
        expect(page.locator("#content")).to_contain_text("22 matches")
        click("Lock reference")
        locked = feed()["issues"][0]

        # While a form is open: an edit, a deletion and the planned workout arrive.
        click("Log workout")
        changed = session(3) | {"updated_at": iso(NOW)}
        changed["exercises"][1]["sets"][1]["reps"] = 12
        done = session(0) | {"id": "new", "updated_at": iso(NOW)}
        start = datetime.fromtimestamp(locked["at"] / 1000, UTC)
        done |= {
            "start_time": iso(start),
            "end_time": iso(start + timedelta(hours=1)),
        }
        done["exercises"][1]["sets"][1]["reps"] = 11
        Hevy.events = [
            {"type": "updated", "workout": done},
            {"type": "updated", "workout": changed},
            {"type": "deleted", "id": "w5", "deleted_at": iso(NOW)},
        ]
        page.clock.run_for(11 * 60 * 1000)
        expect(page.locator("#saved")).to_contain_text(
            "1 workout added, 1 updated, 1 removed from Hevy."
        )
        expect(page.get_by_label("Workout start")).to_be_visible()
        assert Hevy.asked[-1][1]["since"]
        click("Close")

        # A backup leaves Hevy workouts out, so they must return after a restore.
        kept = {i for i, r in feed()["feed"].items() if not r["deleted"]}
        click("Settings")
        with page.expect_download() as download:
            click("Export journal")
        page.get_by_label("Backup file").set_input_files(download.value.path())
        click("Replace journal")
        expect(page.locator("#saved")).to_contain_text("Backup restored.")
        assert feed()["feed"] == {}
        page.get_by_role("link", name="Training log", exact=True).first.click()
        click("Sync now")
        expect(page.locator("#saved")).to_contain_text("23 workouts added")
        assert {i for i, r in feed()["feed"].items() if not r["deleted"]} == kept

        # Revoked, then disconnected.
        page.get_by_role("link", name="Training log", exact=True).first.click()
        Hevy.workouts, real = [], Hevy.workouts
        globals()["KEY"] = "revoked"
        click("Sync now")
        expect(strip).to_contain_text("did not accept the key")
        globals()["KEY"], Hevy.workouts = "x", real
        click("Manage")
        click("Disconnect")
        page.locator("#ask").get_by_role("button", name="Disconnect").click()
        expect(strip).to_contain_text("Bring in your workouts")
        assert feed()["feed"] == {} and not hevy.FILE.exists()
        assert not feed()["issues"]
        assert not errors, errors
        assert not silent, silent
        assert all("workouts" in p or p.startswith("/v1/") for p, _ in Hevy.asked)
        browser.close()
    fake.shutdown()
    app.shutdown()
    print("Hevy link checks passed")


if __name__ == "__main__":
    main()
