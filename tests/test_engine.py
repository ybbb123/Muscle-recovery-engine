import json
import tempfile
import unittest
from contextlib import closing
from copy import deepcopy
from pathlib import Path

from recovery import (
    Invalid,
    Issue,
    Revision,
    Scope,
    Store,
    instant,
    paired,
    project,
    run,
    score,
)
from recovery.__main__ import execute
from recovery.records import Protocol, canonical, loads


def example(file="manual"):
    return json.loads(
        (
            Path(__file__).resolve().parents[1] / "examples" / (file + ".json")
        ).read_text()
    )


def forecast(batch):
    with closing(Store()) as db:
        return execute(batch, db)["issues"]


class Engine(unittest.TestCase):
    def setUp(self):
        self.batch = example()
        self.scope = Scope.parse(self.batch["scope"])
        self.req = self.batch["request"]
        self.rows = self.batch["revisions"]
        self.at = instant(self.batch["as_of"])
        self.db = Store()
        self.addCleanup(self.db.close)

    def snapshot(self):
        return project(self.scope, [Revision.parse(x) for x in self.rows], self.at)

    def test_manual(self):
        (issue,) = run(self.snapshot(), self.req)
        x = issue.data
        self.assertEqual(x["estimate"], 8)
        self.assertEqual(x["horizon_hours"], 48)
        self.assertEqual(x["history"]["hours_since_workout"], 72)
        self.assertEqual(x["history"]["counts"]["global_sets"], 3)
        self.assertEqual(x["history"]["missing"]["rpe"], 3)
        self.assertEqual(len(x["history"]["involvement"]), 6)
        self.assertIsNone(x["local_readiness"])
        x["baseline"]["n"] = 999
        self.assertEqual(issue.data["baseline"]["n"], 3)
        self.assertEqual(forecast(self.batch), [issue.data])

    def test_time(self):
        self.assertEqual(
            instant("2026-11-01T01:30:00-04:00"), instant("2026-11-01T05:30:00Z")
        )
        for bad in (
            "2026-01-01",
            "2026-01-01T12:00:00",
            "2026-01-01T00:00:00-00:00",
            "2026-01-01T24:00:00Z",
            "2026-01-01T12:00:00+00:99",
        ):
            with self.assertRaises(Invalid):
                instant(bad)
        self.batch["available_by"] = "2026-01-02T12:00:00Z"
        self.assertEqual(forecast(self.batch)[0]["baseline"]["n"], 1)

    def test_edit_delete_replay(self):
        before = self.snapshot()
        edit = deepcopy(self.rows[1])
        edit.update(revision=2, available_at="2026-01-11T00:00:00Z")
        edit["session"]["sets"][0]["value"] = 3
        delete = dict(
            edit, revision=3, session=None, available_at="2026-01-12T00:00:00Z"
        )
        self.db.append(self.scope, [delete, edit])
        self.assertEqual(self.db.append(self.scope, self.rows)["added"], 3)
        self.assertEqual(self.db.append(self.scope, self.rows)["added"], 0)
        self.assertEqual(before, self.db.snapshot(self.scope, self.at))
        middle = self.db.snapshot(self.scope, instant(edit["available_at"]))
        self.assertEqual(run(middle, self.req)[0].data["estimate"], 6)
        after = self.db.snapshot(self.scope, instant(delete["available_at"]))
        self.assertEqual(len(after.sessions), 2)
        self.assertEqual(
            after,
            project(
                self.scope, map(Revision.parse, self.rows + [edit, delete]), after.as_of
            ),
        )
        self.assertEqual(
            self.db.snapshot(self.scope, after.as_of, self.at).sessions, before.sessions
        )

    def test_atomic_rejection(self):
        conflict = deepcopy(self.rows[0])
        conflict["session"]["sets"][0]["value"] = 0
        with self.assertRaises(Invalid):
            self.db.append(self.scope, self.rows + [conflict])
        self.assertFalse(self.db.snapshot(self.scope, self.at).sessions)
        self.req["times"] = [self.batch["as_of"]]
        with self.assertRaises(Invalid):
            execute(self.batch, self.db)
        self.assertFalse(self.db.snapshot(self.scope, self.at).sessions)

    def test_partition_and_erase(self):
        other = Scope("manual", "other", 0)
        with self.assertRaises(Invalid):
            self.db.append(other, self.rows)
        with self.assertRaises(Invalid):
            project(other, map(Revision.parse, self.rows), self.at)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trial.db"
            with closing(Store(path)) as db:
                db.append(self.scope, self.rows)
            with closing(Store(path)) as db:
                self.assertEqual(db.snapshot(self.scope, self.at), self.snapshot())
                self.assertEqual(db.erase(self.scope)["deleted"], 3)
                self.assertFalse(db.snapshot(other, self.at).sessions)
                with self.assertRaises(Invalid):
                    db.append(self.scope, self.rows)
                self.assertFalse(
                    db.snapshot(Scope("manual", "example", 1), self.at).sessions
                )

    def test_empty_unknown_and_provider(self):
        self.assertIn(
            "NO_COMPARABLE_HISTORY",
            forecast(dict(self.batch, revisions=[]))[0]["reasons"],
        )
        self.req["target"]["variant"] = "unreviewed"
        self.assertIsNone(forecast(self.batch)[0]["estimate"])
        self.batch["scope"]["domain"] = "provider"
        for row in self.rows:
            row["scope"]["domain"] = "provider"
        result = forecast(self.batch)[0]
        self.assertIn("PROVIDER_HISTORY_ONLY", result["reasons"])
        with self.assertRaises(Invalid):
            score(Issue(canonical(result)), self.rows[0])
        self.req["model"] = example("simulation")["request"]["model"]
        with self.assertRaises(Invalid):
            forecast(self.batch)

    def test_invalid_inputs(self):
        for raw in ('{"x":1,"x":2}', "[NaN]", "[Infinity]"):
            with self.assertRaises(Invalid):
                loads(raw)
        for field, value in (
            ("value", -1),
            ("value", True),
            ("value", 2.5),
            ("rpe", 11),
            ("reported_rir", float("nan")),
            ("kind", "guess"),
            ("at", self.batch["as_of"]),
        ):
            row = deepcopy(self.rows[0])
            row["session"]["sets"][0][field] = value
            with self.subTest(field=field), self.assertRaises(Invalid):
                Revision.parse(row)
        s = self.rows[0]["session"]["sets"]
        s.append(s[0])
        with self.assertRaises(Invalid):
            self.snapshot()

    def test_load_semantics(self):
        p = self.req["target"]
        original = Protocol.parse(p)
        self.assertTrue(
            original.compatible(
                Protocol.parse(dict(p, load=12 / 0.45359237, unit="lb"))
            )
        )
        for change in (
            {"side": "L"},
            {"basis": "assisted"},
            {"basis": "total"},
            {"load": 24},
        ):
            self.assertFalse(original.compatible(Protocol.parse(dict(p, **change))))
        for change in (
            {"load": -12},
            {"unit": "plate"},
            {"load": None},
            {"target_rir": None},
        ):
            with self.assertRaises(Invalid):
                Protocol.parse(dict(p, **change))

    def test_first_attempt_no_cherry_picking(self):
        for row in self.rows:
            items = row["session"]["sets"]
            items.insert(0, dict(items[0], id="early", status="censored"))
            items.insert(
                0, dict(items[0], id="warm", kind="warmup", status="completed")
            )
        result = forecast(self.batch)[0]
        self.assertIsNone(result["estimate"])
        self.assertEqual(result["baseline"]["exclusions"][0][1], "CENSORED")
        self.assertEqual(result["history"]["counts"]["direct"], 9)

    def test_proxy_and_zero(self):
        for row in self.rows:
            row["session"]["sets"][0].update(value=0, rpe=0)
        issue = forecast(self.batch)[0]
        self.assertEqual(issue["estimate"], 0)
        self.assertEqual(issue["history"]["missing"]["rpe"], 0)
        self.rows[0]["session"]["timing"] = "session_proxy"
        self.assertIsNone(forecast(self.batch)[0]["estimate"])

    def test_shared_union_and_side(self):
        variant = "different.press"
        routes = self.req["mapping"]["variants"]
        routes[variant] = deepcopy(next(iter(routes.values())))
        for i, row in enumerate(self.rows):
            row["session"]["sets"][0]["protocol"].update(
                variant=variant, side=("R" if i else "L")
            )
        self.req["target"]["side"] = "L"
        h = forecast(self.batch)[0]["history"]
        self.assertEqual(h["counts"], {"direct": 0, "shared": 1, "global_sets": 3})
        self.assertEqual(len(h["shared_actions"]), 3)

    def test_score(self):
        (issue,) = run(self.snapshot(), self.req)
        future = deepcopy(self.rows[0])
        future["id"] = future["session"]["id"] = "assessment"
        s = future["session"]
        s["start"] = s["end"] = s["sets"][0]["at"] = future["available_at"] = self.req[
            "times"
        ][0]
        self.assertEqual(score(issue, future)["error"], 2)
        s["sets"][0]["status"] = "interrupted"
        self.assertEqual(score(issue, future)["reason"], "INTERRUPTED")
        with self.assertRaises(Invalid):
            score(issue, self.rows[0])
        with self.assertRaises(Invalid):
            score(Issue(canonical(dict(issue.data, estimate=12))), future)

    def test_pre_post_tests(self):
        for row in self.rows:
            row["scope"]["domain"] = "research"
            event = row["session"]["sets"][0]
            event.update(kind="test", value=0.6)
            event["protocol"].pop("target_rir")
            event["protocol"].update(
                metric="velocity", endpoint="test", protocol="speed"
            )
        self.scope = Scope.parse(self.rows[0]["scope"])
        p = event["protocol"]
        # A post measurement at the bout end is time zero, distinct from pre.
        panel = {
            "domain": "research",
            "protocol": p,
            "version": "toy",
            "available_at": self.batch["as_of"],
            "participants": ["a", "b", "c"],
            "hours": [0, 96, 168],
            "evidence": "fixture",
            "ratios": [[0.6, 0.7, 0.9], [0.5, 0.6, 0.85], [0.8, 0.85, 1.1]],
        }

        def predict(at):
            return paired(
                self.snapshot(),
                p,
                at,
                panel,
                ["s01", "1"],
                self.rows[1]["available_at"],
                [["s05", "1"], ["s09", "1"]],
            ).data

        q = predict(self.req["times"][0])
        self.assertAlmostEqual(q["comparators"]["offset"], 0.74)
        self.assertGreater(q["estimate"], 0)
        self.assertIsNone(predict("2026-01-12T11:59:59Z")["estimate"])
        panel["participants"][0] = self.scope.partition
        with self.assertRaises(Invalid):
            predict(self.req["times"][0])
