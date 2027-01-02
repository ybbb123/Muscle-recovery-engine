"""Read only fixed public tables. Write the temporary per-person replay input locally."""
import hashlib
import json
import sys
from pathlib import Path

from openpyxl import load_workbook

FILES = {
    "f4-0.xlsx": "194eb9a5cbaa66fabba7af68daf3544be31cdc6be9e6bdffb11df65f4c038f18",
    "f3-1.xlsx": "d58b3e596fb7a5d9d8aa91e511112e7fa4a6e6b98cbe7a3fad2c7d20d518a541",
    "PMC4794235-pone.0151163.s001.xlsx": "9875ede625af2fa4e92673d229547d978d801737cbf1ddf7205a9c47b982455e",
    "sc2up.osf.xlsx": "70722815f41279b005a8e7d43327f6260746e267c7054e96aada5b578a15b76b",
    "8csdu.osf.xlsx": "7240b089444e885c9a585011aac503d91f8b0bcca9f719d1a601f66082101292",
    "f5-6.xlsx": "03f2439884fb9cd5f74a785e3cc6ca271c9c7086b7c3d886d0f713f913d59bff",
}


def extract(folder):
    def rows(name, index=0):
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
            raise ValueError(f"Different deposit version for {name}")
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            return list(book.worksheets[index].values)
        finally:
            book.close()

    strength, sets, means = [], [], []
    calf = rows("f4-0.xlsx")
    assert calf[0][36:40] == ("MVIC_PRE", "MVIC_POST", "MVIC_POST_24h", "MVIC_POST_48h")
    for i, r in enumerate(calf[1:]):
        for j, h in enumerate([0, 24, 48]):
            strength.append(["calf", i, h, r[36], r[37 + j]])
    for i, r in enumerate(rows("f3-1.xlsx")[2:]):
        for side in (5, 6):
            strength.append(["acute calf", i, 0, r[side], r[side + 2]])
    knee = rows("PMC4794235-pone.0151163.s001.xlsx")
    for i, r in enumerate(knee[1:]):
        if r[1] == ".":
            continue
        for col in (1, 3):
            strength.append(["knee", i, 0, r[col], r[col + 1]])
    for r in rows("sc2up.osf.xlsx", 1)[1:]:
        for name, start in [("squat", 3), ("bench second", 6)]:
            sets.append([name, r[0], 180, r[start:start + 3]])
    for j, name in enumerate(["pullup", "pushup", "leg extension"]):
        sheet = rows("8csdu.osf.xlsx", j)
        cols = [sheet[0].index(f"NC_SET{k}") for k in range(1, 7 if j == 2 else 5)]
        for r in sheet[1:]:
            sets.append([name, r[0], 180, [r[c] for c in cols]])
    for r in rows("f5-6.xlsx", 5)[1:]:
        if r[3] == "MVIC" and r[6] in (24, 48, 72) and r[9] == "Yes":
            means.append([r[0], r[2], r[6], 100 * r[13] / r[11]])
    assert all(a > 0 and b > 0 for _, _, _, a, b in strength)
    assert all(all(isinstance(y, (int, float)) and y > 0 for y in v) for *_, v in sets)
    return dict(strength=strength, sets=sets, means=means)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    (folder / "replay.json").write_text(json.dumps(extract(folder), allow_nan=False))
