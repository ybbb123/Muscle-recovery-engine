"""Use the unchanged Phase 5 driver to test Phase 7 numerical parity on held-out people."""

import csv
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import numpy as np

from recovery.math import conditional
from recovery.profiles import profile_quantiles

PHASE5 = Path(__file__).resolve().parents[1] / "docs/research/phase-05"


def verify(folder):
    # Reuse the published split and scoring routines. Supply the engine conditional.
    with patch.object(sys, "path", [str(PHASE5), *sys.path]):
        import benchmark as driver
    studies = driver.cohorts(folder)
    buf = io.StringIO()
    with patch.object(driver, "conditional", conditional), redirect_stdout(buf):
        for key in ("H1", "H2", "M", "W"):
            driver.rolling(key, *studies[key])
        a, b, m, w = [driver.change(studies[key][1]) for key in ("H1", "H2", "M", "W")]
        driver.repeat(a, b)
        driver.transfer("M_to_W", m[:, :2], w[:, 1:])
        driver.transfer("W_to_M", w[:, 1:], m[:, :2])
    actual = list(csv.reader(buf.getvalue().splitlines()))
    with (PHASE5 / "results.csv").open() as f:
        expected = list(csv.reader(f))[1:]
    if actual != expected or len(actual) != 210:
        raise AssertionError("parity failure at published precision")
    print("Phase 5 parity: 210/210 rows")
    for key in ("H1", "H2", "M", "W"):
        x = studies[key][1]
        ratios = x[:, 1:] / x[:, :1]
        rows = []
        for i, person in enumerate(ratios):
            other = np.delete(ratios, i, axis=0)
            for j in range(1, len(person)):
                q = profile_quantiles(other[:, : j + 1], person[:j], 100.0)
                actual = 100 * person[j]
                offset = 100 * (person[j - 1] + (other[:, j] - other[:, j - 1]).mean())
                rows.append(
                    [
                        abs(q["0.5"] - actual),
                        abs(offset - actual),
                        q["0.05"] <= actual <= q["0.95"],
                        q["0.95"] - q["0.05"],
                    ]
                )
        values = np.mean(rows, axis=0)
        print(key, len(rows), "log MAE, offset MAE, coverage, width", values.round(3))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable research checks")
    verify(Path(sys.argv[1]))
