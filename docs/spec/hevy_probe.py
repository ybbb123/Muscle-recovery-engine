"""Offline invariants for the design. No network, secrets or account access."""
from datetime import datetime
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import unittest


def check_schema(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != "a1e560a1e2626b74eb0cd633289e79056596f874df957b5b7826148d96c886e3":
        raise ValueError("Re-review provider contract")
    spec = json.loads(data)
    for path in ("/v1/workouts", "/v1/workouts/events"):
        params = {p["name"]:p["schema"] for p in spec["paths"][path]["get"]["parameters"]}
        assert params["pageSize"]["maximum"] == 10
    assert "since" in params
    schema = spec["components"]["schemas"]
    for name, fields in {
        "Workout": "id start_time end_time updated_at exercises",
        "Exercise": "index exercise_template_id superset_id sets",
        "Set": "index type weight_kg reps rpe duration_seconds distance_meters custom_metric",
        "UpdatedWorkout": "workout type",
        "DeletedWorkout": "id deleted_at type",
        "PaginatedWorkoutEvents": "events page_count page",
    }.items():
        assert set(fields.split()) <= schema[name]["properties"].keys()
    props = schema["Set"]["properties"]
    assert props["rpe"]["nullable"] and not {"id","end_time","velocity","rir"} & props.keys()


def reconcile(cache, account, event):
    if event["type"] == "updated":
        w = event["workout"]
        key, stamp = (account,w["id"]), w["updated_at"]
        # Illustrative projection. No names, notes, media or assumed load basis.
        data = [(e["index"], e["exercise_template_id"], s["index"],
                 s.get("weight_kg"), s.get("reps"), s.get("rpe"), w["end_time"], "session_proxy",
                 w["start_time"], e.get("superset_id"), s["type"], s.get("duration_seconds"),
                 s.get("distance_meters"), s.get("custom_metric"))
                for e in w["exercises"] for s in e["sets"]]
        positions = [e["index"] for e in w["exercises"]]
        if len(set(positions)) != len(positions) or len({(s[0],s[2]) for s in data}) != len(data):
            raise ValueError("ambiguous revision positions")
    elif event["type"] == "deleted":
        key, stamp, data = (account,event["id"]),event["deleted_at"],None
    else:
        raise ValueError("unknown event")
    version = datetime.fromisoformat(stamp.replace("Z","+00:00"))
    if not version.tzinfo:
        raise ValueError("missing offset")
    if key in cache:
        prev, value = cache[key]
        if prev > version or (prev == version and value == data):
            return
        if prev == version or (value is None and data is not None):
            raise ValueError("reconcile with authoritative provider before exposing")
    cache[key] = version,data


def fixture():
    return dict(id="w", updated_at="2026-11-01T08:00:00Z", start_time="2026-11-01T06:00:00Z",
                end_time="2026-11-01T07:00:00Z",
                exercises=[dict(index=0, exercise_template_id="custom", sets=[
                    dict(index=0, type="normal", weight_kg=12, reps=8, rpe=None)])])


def comparable(row, review):
    # Projection for one fixture only. Missing or ambiguous context cannot be matched.
    if row[1] not in review or row[10] != "normal" or row[9] is not None:
        return None
    variant, basis = review[row[1]]
    if not basis or row[3] is None or row[4] is None:
        return None
    return (variant, row[3], basis, row[4], row[10], row[5])


class Contracts(unittest.TestCase):
    def test_equal_stamp_conflicts(self):
        w = fixture()
        cache = {}
        reconcile(cache,"a",dict(type="updated",workout=w))
        for key, value in [("type","warmup"), ("duration_seconds",45), ("distance_meters",50),
                           ("custom_metric",12), ("superset_id",3), ("start_time","2026-11-01T06:01:00Z")]:
            changed = deepcopy(w)
            ex = changed["exercises"][0]
            target = changed if key == "start_time" else ex if key == "superset_id" else ex["sets"][0]
            target[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                reconcile(cache,"a",dict(type="updated",workout=changed))
        w["exercises"][0]["sets"] *= 2
        with self.assertRaises(ValueError):
            reconcile(cache,"a",dict(type="updated",workout=w))

    def test_manual_and_reviewed_import(self):
        # A synthetic matching decision supplied by the user, never inferred from a template.
        manual = ("press-v1", 12, "per_hand", 8, "normal", None)
        cache = {}
        reconcile(cache,"a",dict(type="updated",workout=fixture()))
        row, = cache["a","w"][1]
        review = {"custom": ("press-v1","per_hand")}
        self.assertEqual(manual, comparable(row, review))
        self.assertEqual(row[7],"session_proxy")
        self.assertIsNone(row[5])
        self.assertNotEqual(manual, comparable(row, {"custom": ("press-v1","total")}))
        self.assertIsNone(comparable(row, {}))
        self.assertIsNone(comparable(row, {"custom": ("press-v1",None)}))

    def test_manual_only_and_optional_import_baseline(self):
        # A descriptive comparator for logged first-set reps, no effort or capacity inference.
        from statistics import median
        manual = [("press-v1",12,"per_hand",n,"normal",None) for n in [6,9,8]]
        def baseline(history):
            reps = [item[3] for item in history if item and item[:3] == manual[0][:3]]
            return median(reps) if reps else None
        self.assertEqual(baseline(manual),8)
        cache = {}
        for i,n in enumerate([6,9,8,20]):
            w = fixture()
            w["id"] = str(i)
            for key in ("start_time","end_time","updated_at"):
                w[key] = w[key].replace("11-01",f"11-0{i+1}")
            s = w["exercises"][0]["sets"][0]
            s.update(reps=n, type="warmup" if i==3 else "normal")
            for _ in range(2):
                reconcile(cache,"a",dict(type="updated",workout=w))
        def imported(review):
            return [comparable(rows[0], review) for _,rows in cache.values() if rows]
        self.assertIsNone(baseline(imported({})))
        review = {"custom":("press-v1","per_hand")}
        self.assertEqual(imported(review),manual+[None])
        self.assertEqual(baseline(imported(review)),baseline(manual))
        reconcile(cache,"a",dict(type="deleted",id="1",deleted_at="2026-11-05T00:00:00Z"))
        self.assertEqual(baseline(imported(review)),7)
        self.assertEqual(baseline(manual),8)

    def test_replay(self):
        cache = {}
        w = fixture()
        edit = dict(type="updated",workout=w)
        for account in ("a","a","b"):
            reconcile(cache,account,edit)
        self.assertEqual(len(cache),2)
        self.assertIsNone(cache["a","w"][1][0][5])
        w["exercises"][0]["sets"][0]["reps"] = 9
        with self.assertRaises(ValueError):
            reconcile(cache,"a",edit)
        w["updated_at"] = "2026-11-01T10:00:00+01:00"
        reconcile(cache,"a",edit)
        self.assertEqual(cache["a","w"][1][0][4],9)
        reconcile(cache,"a",dict(type="deleted",id="w",deleted_at="2026-11-01T09:01:00Z"))
        reconcile(cache,"a",edit)
        self.assertIsNone(cache["a","w"][1])
        self.assertEqual(cache["b","w"][1][0][4],8)

    def test_refresh_and_disconnect_order(self):
        # Simulated atomic lease and epoch, not a production lock.
        from itertools import permutations
        for order in permutations(("start1","start2","finish1","finish2","disconnect")):
            if any(order.index("start"+i)>order.index("finish"+i) for i in "12"):
                continue
            epoch,owner,stored,attempts = 0,None,"old",0
            for step in order:
                if step.startswith("start") and owner is None and stored == "old":
                    owner = step[-1]
                    attempts += 1
                if step.startswith("finish") and step[-1] == owner and epoch == 0:
                    stored = "new"
                    owner = None
                if step == "disconnect":
                    epoch += 1
                    stored = None
            self.assertLessEqual(attempts,1)
            self.assertIsNone(stored)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable contract checks")
    if len(sys.argv)>1:
        check_schema(Path(sys.argv.pop(1)))
        print("Pinned OpenAPI checks passed")
    unittest.main()
