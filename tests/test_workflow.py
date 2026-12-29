import io
import unittest
from contextlib import closing
from copy import deepcopy
from pathlib import Path

from recovery import Invalid, Issue, Scope, Store, instant
from recovery.__main__ import execute
from recovery.manual import manual_rows
from recovery.records import canonical
from tests.test_engine import example, forecast


class Workflow(unittest.TestCase):
    def test_csv_parity(self):
        batch = example("request")
        csv = (Path(__file__).parents[1] / "examples/sets.csv").read_text()
        batch["revisions"] = manual_rows(io.StringIO(csv), batch["scope"])
        actual = forecast(batch)[0]
        expected = forecast(example())[0]
        for k in ("history", "baseline", "estimate", "quantiles"):
            self.assertEqual(actual[k], expected[k])
        for invalid in (
            "",
            csv.rstrip() + ",extra\n",
            csv + csv.splitlines()[1] + "\n",
        ):
            with self.assertRaises(Invalid):
                batch["revisions"] = manual_rows(io.StringIO(invalid), batch["scope"])
                forecast(batch)

    def test_observe_and_invalidate(self):
        batch = example()
        scope = Scope.parse(batch["scope"])
        future = deepcopy(batch["revisions"][0])
        future["id"] = future["session"]["id"] = "next"
        future["available_at"] = "2026-01-12T12:00:00Z"
        s = future["session"]
        s["start"] = s["end"] = s["sets"][0]["at"] = future["available_at"]
        with closing(Store()) as db:
            raw = canonical(execute(batch, db)["issues"][0])
            issue = Issue(raw)
            self.assertEqual(db.observe([issue], future)["scores"][0]["error"], 2)
            with self.assertRaises(Invalid):
                db.observe([issue], future)
            self.assertFalse(db.review(issue, instant(future["available_at"]))["stale"])
            edit = deepcopy(batch["revisions"][0])
            edit.update(revision=2, available_at="2026-01-14T00:00:00Z")
            edit["session"]["sets"][0]["value"] = 10
            db.append(scope, [edit])
            self.assertTrue(db.review(issue, instant(edit["available_at"]))["stale"])
            self.assertEqual(issue.raw, raw)
            self.assertEqual(canonical(execute(batch, db)["issues"][0]), raw)

    def test_no_effect_size_for_unvalidated_plan(self):
        batch = example()
        batch["request"]["plans"] = example("simulation")["request"]["plans"]
        base, plan = forecast(batch)
        self.assertIsNone(plan["estimate"])
        self.assertIn("NO_VALIDATED_DOSE_RESPONSE", plan["reasons"])
        self.assertGreater(plan["history"]["change_from_rest"]["direct"], 0)
        self.assertEqual(base["history"]["change_from_rest"]["direct"], 0)

    def test_corrected_time_replays_from_oldest(self):
        batch = example()
        first = batch["revisions"][0]
        scope = Scope.parse(first["scope"])
        later = deepcopy(batch["revisions"][-1])
        later["session"]["id"] = later["id"] = first["id"]
        later["revision"] = 2
        with closing(Store()) as db:
            db.append(scope, [first])
            receipt = db.append(scope, [later])
            self.assertEqual(
                instant(receipt["replay_from"]), instant(first["session"]["start"])
            )
            snap = db.snapshot(scope, instant(batch["as_of"]))
            self.assertEqual(len(snap.sessions), 1)
            self.assertEqual(snap.sessions[0].end, instant(later["session"]["end"]))
