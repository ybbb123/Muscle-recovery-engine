import importlib.util
import unittest

if importlib.util.find_spec("openpyxl"):
    from openpyxl import Workbook

    from experiments.controlled import compare, curls


@unittest.skipUnless(
    importlib.util.find_spec("openpyxl"), "optional replication dependencies"
)
class Controlled(unittest.TestCase):
    def test_whole_person_weights(self):
        def row(person, err):
            return {"person": person, "models": {"v2": 10, "full": 10 + err}, "y": 11}

        result = compare([row(1, 1)] * 28 + [row(2, -1)], "v2", "full")
        self.assertEqual(result["lifters"], 2)
        self.assertEqual(result["n"], 29)
        self.assertEqual(result["delta"], 0)
        self.assertEqual(result["wins"], 1)
        self.assertEqual(result["p"], "1")

    def workbook(self):
        w = Workbook()
        a = w.create_sheet("session data")
        a.append(
            [
                "id",
                "session",
                "limb",
                "condition",
                "perceived.recovery",
                "soreness",
                "mtt",
                "stress",
                "sleep.quality",
                "sleep.quantity",
                "nutrition",
                "sets.performed",
                "session.rpe",
            ]
        )
        b = w.create_sheet("pump")
        b.append(["id", "session", "limb", "condition", "set", "load", "reps", "pump"])
        for day in [3, 1, 2]:
            key = [1, day, "L", "FIX"]
            a.append(key + [9, 2, 1, 1, 1, 1, 1, 8, day])
            b.append(key + [2, 10, 90, 0])
            b.append(key + [1, 10, None if day == 2 else 8, 0])
        return w

    def test_lag_is_by_scheduled_session_and_never_uses_current_effort(self):
        w = self.workbook()
        rows = {r[3]["session"]: r[3] for r in curls(w)}
        self.assertIsNone(rows[1]["previousRPE"])
        self.assertIsNone(rows[2]["y"])
        self.assertEqual(rows[3]["previousRPE"], 2)
        self.assertEqual(rows[3]["y"], 8)
        w["session data"]["M2"] = 9
        self.assertEqual(rows[3], next(iter(curls(w)))[3])

    def test_ambiguous_set_rejected(self):
        w = self.workbook()
        w["pump"].append([1, 2, "L", "FIX", 1, 15, 9, 0])
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            list(curls(w))
