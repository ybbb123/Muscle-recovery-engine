"""Offline invariants for the design. No network, secrets or account access."""
from datetime import datetime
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
        "Set": "index type weight_kg reps rpe duration_seconds distance_meters",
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
                 s["weight_kg"], s["reps"], s.get("rpe"), w["end_time"], "session_proxy")
                for e in w["exercises"] for s in e["sets"]]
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


class Contracts(unittest.TestCase):
    def test_replay(self):
        cache = {}
        w = dict(id="w", updated_at="2026-11-01T08:00:00Z", end_time="2026-11-01T07:00:00Z",
                 exercises=[dict(index=0, exercise_template_id="custom", sets=[
                     dict(index=0, weight_kg=12, reps=8, rpe=None)])])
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
    if len(sys.argv)>1:
        check_schema(Path(sys.argv.pop(1)))
        print("Pinned OpenAPI checks passed")
    unittest.main()
