"""Synthetic interface checks only. No recovery ground truth."""

import unittest

from prototype.server import MOVES, forecast, protocol


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.press, self.fly, self.push = MOVES
        self.plan = {"move": self.press, "kg": 12, "rir": 2}
        self.rows = [
            {
                **self.plan,
                "origin": "manual",
                "at": f"2020-01-0{i}T10:00:00Z",
                "reps": reps,
                "reason": "target",
            }
            for i, reps in enumerate([6, 9, 8], 1)
        ]

    def predict(self, **changes):
        return forecast({**self.plan, "rows": self.rows, **changes})

    def test_exact_only(self):
        self.assertEqual(self.predict()["estimate"], 8)
        for other in ({"kg": 24}, {"rir": 1}, {"move": self.fly}, {"rows": []}):
            self.assertIsNone(self.predict(**other)["estimate"])

    def test_uncertain_records(self):
        for change in (
            {"reason": "cap"},
            {"reason": "changed"},
            {"reason": "stop"},
            {"rir": None},
        ):
            rows = [{**r, **change} for r in self.rows]
            self.assertEqual(self.predict(rows=rows)["n"], 0)

    def test_machines(self):
        for move in (self.fly, self.push):
            self.assertEqual(protocol({**self.plan, "move": move})["basis"], "machine")
            rows = [{**r, "move": move} for r in self.rows]
            self.assertEqual(self.predict(move=move, rows=rows)["estimate"], 8)

    def test_block_import_and_future(self):
        for change in (
            {"origin": "mock"},
            {"origin": "hevy"},
            {"at": "2999-01-01T00:00:00Z"},
        ):
            with self.assertRaises(ValueError):
                self.predict(rows=[{**self.rows[0], **change}])

    def test_links(self):
        groups = {k: {link["id"] for link in v[3]} for k, v in MOVES.items()}
        self.assertEqual(groups[self.fly] | groups[self.push], groups[self.press])
        self.assertEqual(groups[self.push], {"triceps_brachii"})
