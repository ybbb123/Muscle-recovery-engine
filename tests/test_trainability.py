import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("openpyxl"), "openpyxl not installed")
class TrainabilityTest(unittest.TestCase):
    def test_pairs_follow_ids_with_missing_and_reordered_visits(self):
        from experiments.trainability import pairs

        rows = [[] for _ in range(33)]
        for start, label in ((6, "LOW LOAD"), (22, "HIGH LOAD")):
            rows[start - 3] = [label]
            rows[start - 2] = [None, None, "Pre", "5 min", "45 min", "24 hour"]
            for i in range(12):
                n = i if start == 6 else 11 - i
                rows[start - 1 + i] = [None, n, 100, 10, 40, start + n]
        rows[5][5] = None
        result = list(pairs(rows))
        self.assertEqual(len(result), 22)
        self.assertEqual(result[:2], [[0, "low", 100, 7], [0, "high", 100, 23]])
        rows[7][1] = rows[6][1]
        with self.assertRaises(ValueError):
            list(pairs(rows))
