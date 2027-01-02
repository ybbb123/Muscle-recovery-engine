import json
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from experiments.trust import first_sets, left, moved, worth
from prototype import hevy
from prototype.server import Handler

KEY = "test-key-0000"
WORKOUT = {
    "id": "w1",
    "title": "Leg day",
    "description": "Felt strong",
    "profile_picture": "Private",
    "start_time": "2026-12-01T10:00:00Z",
    "end_time": "2026-12-01T11:00:00Z",
    "updated_at": "2026-12-01T11:00:00Z",
    "exercises": [
        {
            "index": 0,
            "title": "Squat (Barbell)",
            "notes": "Slow",
            "exercise_template_id": "SQ",
            "superset_id": None,
            "sets": [{"index": 0, "type": "normal", "weight_kg": 100, "rpe": 8}],
        }
    ],
}


def serve(test, handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    test.addCleanup(server.server_close)
    test.addCleanup(server.shutdown)
    return server.server_port


class HevyTest(unittest.TestCase):
    def setUp(self):
        from http.server import BaseHTTPRequestHandler

        self.code, self.asked = None, []
        test = self

        class Fake(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                test.asked.append(self.path)
                code = test.code or (200 if self.headers["api-key"] == KEY else 401)
                self.send_response(code)
                if code == 302:
                    self.send_header("Location", "/elsewhere")
                self.end_headers()
                if code == 200:
                    body = {
                        "page_count": 1,
                        "workout_count": 1,
                        "workouts": [WORKOUT],
                        "events": [
                            {"type": "updated", "workout": WORKOUT},
                            {"type": "deleted", "id": "x", "deleted_at": "t"},
                        ],
                        "data": {"weight_unit": "lbs", "name": "Private"},
                    }
                    self.wfile.write(json.dumps(body).encode())

        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "forma/hevy.json"
        fake = f"http://127.0.0.1:{serve(self, Fake)}"
        for name, value in (("API", fake), ("FILE", self.file)):
            patch = mock.patch.object(hevy, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.port = serve(self, Handler)

    def post(self, path, data, origin=True):
        host = f"127.0.0.1:{self.port}"
        link = HTTPConnection(host, timeout=10)
        headers = {"Content-Type": "application/json"}
        if origin:
            headers["Origin"] = "http://" + host if origin is True else origin
        link.request("POST", path, json.dumps(data), headers)
        r = link.getresponse()
        body = r.read()
        link.close()
        return r.status, json.loads(body) if r.status == 200 else None

    def test_connect_read_and_disconnect(self):
        _, body = self.post("/hevy/connect", {"key": "wrong-key-1"})
        self.assertEqual(body["code"], "key")
        self.assertFalse(self.file.exists())
        _, body = self.post("/hevy/connect", {"key": f" {KEY}\n"})
        self.assertEqual(body, {"connected": True, "workouts": 1, "unit": "lb"})
        self.assertEqual(self.file.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.post("/hevy/status", {})[1], {"connected": True})
        _, count = self.post("/hevy/page", {"kind": "count", "page": 1})
        self.assertEqual(count, {"total": 1})
        ask = {"kind": "events", "page": 1, "since": "2026-12-01T00:00:00.000Z"}
        for request in ({"kind": "workouts", "page": 1}, ask):
            _, body = self.post("/hevy/page", request)
            text = json.dumps(body)
            for shown in ("Squat (Barbell)", "Leg day", "Felt strong", "Slow"):
                self.assertIn(shown, text)
            self.assertNotIn("rivate", text)
            self.assertNotIn(KEY, text)
            self.assertIsInstance(body["now"], int)
        self.post("/hevy/disconnect", {})
        self.assertFalse(self.file.exists())
        _, body = self.post("/hevy/page", ask)
        self.assertEqual(body["code"], "key")

    def test_only_the_page_can_ask_and_only_for_known_things(self):
        hevy.keep(KEY)
        ask = {"kind": "workouts", "page": 1}
        self.assertEqual(self.post("/hevy/page", ask, origin=False)[0], 403)
        self.assertEqual(self.post("/hevy/page", ask, origin="http://x.test")[0], 403)
        for bad in (
            {"kind": "routines", "page": 1},
            {"kind": "workouts", "page": "1/../../x"},
            {"kind": "events", "page": 1, "since": "x&pageSize=99"},
        ):
            self.assertEqual(self.post("/hevy/page", bad)[0], 400)
        self.assertEqual(self.post("/hevy/other", {})[0], 400)
        self.assertEqual(self.asked, [])

    def test_trouble_is_named_and_redirects_are_not_followed(self):
        hevy.keep(KEY)
        for code, name in ((429, "wait"), (500, "hevy"), (302, "hevy")):
            self.code = code
            _, body = self.post("/hevy/page", {"kind": "workouts", "page": 1})
            self.assertEqual(body["code"], name)
        self.assertNotIn("/elsewhere", self.asked)
        self.code = 404
        _, body = self.post("/hevy/page", {"kind": "workouts", "page": 1})
        self.assertEqual(body["workouts"], [])


class TrustTest(unittest.TestCase):
    def test_worth_averages_within_people_first(self):
        # The second lifter did twice the reps they rated, in one set.
        rows = [
            (1, 1, "press", 1, 50, 6, 8, 10),
            (1, 1, "press", 2, 50, 4, 6, 8),
            (2, 1, "press", 1, 50, 4, 8, 12),
            (2, 1, "press", 1, 50, 4, 8, 12),
            (2, 1, "press", 2, 50, 4, None, 12),
        ]
        (row,) = worth(rows)
        self.assertEqual((row["people"], row["sets"]), (2, 3))
        self.assertEqual(row["worth"], 1.5)
        self.assertEqual((row["miss_four"], row["miss_two"]), (2, 1))

    def test_ratings_move_reps_within_a_limit(self):
        self.assertEqual([left(r) for r in (8, 10, 5, None)], [2, 0, None, None])
        self.assertEqual(moved(8, 2, 0, 0.5), 9)
        self.assertEqual(moved(8, 4, 0, 1), 10)
        self.assertEqual(moved(8, None, 0, 1), 8)

    def test_forecasts_use_only_earlier_sets(self):
        visits = [[(50, 8, 2)] for _ in range(6)]
        series = {"press": [*visits, [(50, 10, 0)], [(50, 30, None)]]}
        self.assertEqual(first_sets(series, 0), [2])
        self.assertEqual(first_sets(series, 1), [0])


if __name__ == "__main__":
    unittest.main()
