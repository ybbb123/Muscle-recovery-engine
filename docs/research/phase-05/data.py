"""Pinned PLOS supplements. See README for credit, units and exclusions."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
from urllib.request import urlopen

import numpy as np
import openpyxl


def files(folder, download=False):
    base = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone."
    with Path(__file__).with_name("sources.tsv").open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            path = folder / row["file"]
            if download and not path.exists():
                url = base + row["supplement"]
                if row["supplement"] == "0189323.s002":
                    # The publisher blocked the type-first query for this workbook.
                    url = url.replace("type=supplementary&", "") + "&type=supplementary"
                with urlopen(url, timeout=90) as response:
                    raw = response.read(500000)
                if sha256(raw).hexdigest() != row["sha256"]:
                    raise ValueError(f"unexpected download for {path.name}")
                path.write_bytes(raw)
            if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"source changed: {path.name}")


def sheet(file, name):
    workbook = openpyxl.load_workbook(file, data_only=True)
    rows = np.array(list(workbook[name].values), object)
    workbook.close()
    return rows


def mac(path):
    with path.open() as f:
        rows = csv.reader(f)
        next(rows)
        records = {(int(i), int(leg), int(day)): float(y) for i, leg, day, y in rows}
        assert len(records) == 140 and rows.line_num == 141
    return np.array([[[records[i, leg, d] for d in (0, 2, 3, 7, 14)]
                      for i in range(1, 15)] for leg in (1, 2)])


def change(x):
    assert np.all(np.isfinite(x)) and np.min(x) > 0
    return 100 * (x[:, 1:] / x[:, :1] - 1)


def cohorts(folder):
    files(folder)
    rows = sheet(folder / "hight.xlsx", "MVC_DOMS_ROM")
    a, b = rows[1:10], rows[14:23]
    assert len(set(a[:, 0])) == 9 and np.array_equal(a[:, 0], b[:, 0])
    assert np.array_equal(a[:, 3], b[:, 3])
    for block, baseline in [(a, 70.2), (b, 72.1)]:
        torque = block[:, 14:19].astype(float)
        assert round(torque[:, 0].mean(), 1) == baseline
        np.testing.assert_allclose(change(torque), block[:, 21:25].astype(float), atol=1e-10)
        np.testing.assert_allclose(change(torque), change(block[:, 7:12].astype(float)), atol=1e-10)
    control, damage = mac(folder / "mac.csv")
    pain = mac(folder / "pain.csv")[1]
    assert round(100 * (damage[:, 1].mean()/damage[:, 0].mean()-1), 1) == -31.4
    raw = sheet(folder / "well.xlsx", "Minimal data set")
    assert list(raw[0, 35:39]) == ["MVIC_BL", "MVIC_T24h", "MVIC_T48h", "MVIC_T72h"]
    w = raw[1:31]
    assert len(set(w[:, 0])) == 30 and all(x is None for x in raw[31:, 0])
    strength = w[:, 35:39].astype(float)
    for code, mean, sd in [(1, -43.4, 12.9), (3, -38.2, 17.7), (4, -37.0, 14.5)]:
        delta = change(strength)[w[:, 1] == code, 0]
        assert len(delta) == 10
        np.testing.assert_allclose([delta.mean(), delta.std(ddof=1)], [mean, sd], atol=.05)
    # Times from bout end, same-bout baseline and outcome, auxiliary ratings.
    return {
        "H1": ([0, 24, 72, 168], a[:, 14:19].astype(float), a[:, 27:31].astype(float)),
        "H2": ([0, 24, 72, 168], b[:, 14:19].astype(float), b[:, 27:31].astype(float)),
        "M": ([48, 72, 168, 336], damage, pain[:, 1:]),
        "W": ([24, 48, 72], strength, w[:, 44:47].astype(float)),
        "control": ([48, 72, 168, 336], control, None),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True, exist_ok=True)
    files(dest, download=True)
    cohorts(dest)
    print("Hashes and extraction checks passed")
