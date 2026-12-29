import json
import subprocess
import unittest
from pathlib import Path

try:
    from experiments import session
except ImportError:
    session = None

ROOT = Path(__file__).resolve().parents[1]
PRESS, FLY = frozenset({"chest", "triceps"}), frozenset({"chest"})


def lifter(seed, days=60, fade=1.5, slow=0.0):
    """Synthetic log. Reps fall by `fade` per set and by `slow` after short gaps."""
    import numpy as np

    rng = np.random.default_rng(seed)
    now, out = 0.0, []
    base = rng.integers(9, 14)
    for _ in range(days):
        gap = float(rng.choice([24, 48, 96, 168]))
        now += gap
        tired = slow * (gap <= 48)
        blocks = []
        for name, area, load in [("Press", PRESS, 60.0), ("Fly", FLY, 20.0)]:
            count = int(rng.integers(2, 5))
            reps = [
                max(1, round(base - fade * k - tired + rng.normal(0, 0.4)))
                for k in range(count)
            ]
            blocks.append((name, area, [(load, r) for r in reps]))
        out.append((now, blocks))
    return out


@unittest.skipIf(session is None, "needs docs/longitudinal/requirements.txt")
class SessionTests(unittest.TestCase):
    def test_baseline_matches_the_app(self):
        cases = [
            ([[60, 8], [62.5, 7], [60, 9]], 60),
            ([[60, 8], [62.5, 7], [65, 5], [55, 12], [70, 3], [60, 9], [65, 6]], 62.5),
            ([[60, 8], [70, 4]], 65),
        ]
        code = (
            "import {predict} from './prototype/static/personal.js';"
            f"const c={json.dumps(cases)};"
            "console.log(JSON.stringify(c.map(([h,w])=>"
            "predict(h.map(([load,y])=>({load,y})),w))))"
        )
        js = subprocess.run(
            ["node", "--input-type=module", "-e", code],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(
            json.loads(js.stdout),
            [session.predict([tuple(s) for s in h], w) for h, w in cases],
        )

    def test_later_sets_match_the_app(self):
        log = lifter(3, 40)
        press = [[{"load": w, "y": y} for w, y in b[0][2]] for _, b in log]
        rows = [r for r in session.replay(log) if r["overlap_sets"] == 0 and r["k"]]
        cases = [(press[: r["day"]], press[r["day"]][: r["k"]], 60) for r in rows]
        code = (
            "import {nextSet} from './prototype/static/session.js';"
            f"const c={json.dumps(cases)};"
            "console.log(JSON.stringify(c.map(a=>nextSet(...a).estimate)))"
        )
        js = subprocess.run(
            ["node", "--input-type=module", "-"],
            input=code,
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertGreater(len(rows), 50)
        self.assertEqual(json.loads(js.stdout), [r["b_drop"] for r in rows])

    def test_rows_never_see_their_own_or_later_results(self):
        log = lifter(1)
        rows = session.replay(log)
        now, blocks = log[30]
        name, area, sets = blocks[0]
        changed = [sets[0], *[(w, y + 20) for w, y in sets[1:]]]
        edited = [*log[:30], (now, [(name, area, changed), *blocks[1:]])]
        edited += [
            (t, [(n, a, [(w, 1) for w, _ in s]) for n, a, s in b]) for t, b in log[31:]
        ]
        after = session.replay(edited)
        same = [r for r in rows if r["day"] < 30]
        self.assertEqual(repr(same), repr([r for r in after if r["day"] < 30]))
        strip = lambda r: {k: v for k, v in r.items() if k != "y"}
        first = [strip(r) for r in rows if r["day"] == 30][:2]
        edit = [strip(r) for r in after if r["day"] == 30][:2]
        self.assertEqual(repr(first), repr(edit))

    def test_counts_work_from_other_exercises_for_the_same_region(self):
        row = next(
            r for r in session.replay(lifter(2)) if r["overlap_sets"] and r["k"] == 0
        )
        self.assertEqual(row["other_sets"], row["overlap_sets"])
        self.assertGreater(row["direct_72"], row["direct_24"])

    def test_finds_a_planted_recovery_effect_and_not_an_absent_one(self):
        def gain(slow):
            data = {
                f"s{i}": session.replay(lifter(i, 150, slow=slow)) for i in range(4)
            }
            out = session.errors(data)
            found = {
                (c["model"], c["reference"]): c["difference"]
                for c in session.compare(out, list(data))
                if c["task"] == "first" and c["sets"] == "all"
            }
            return found["level+recovery", "level"]

        self.assertLess(gain(3.0), -0.3)
        self.assertGreater(gain(0.0), -0.05)


if __name__ == "__main__":
    unittest.main()
