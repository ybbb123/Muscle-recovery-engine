"""Rebuild the local name index and available example loops from the pinned source.
Only name metadata is reused. Our partial, qualitative movement hypotheses live below.
"""

import hashlib
import json
import sys
import tarfile
from pathlib import Path

OUT = Path(__file__).parent / "static"
PIN = "2f5afbb1221be24172d22431ff5bd8c683a48889f02e07d616d0705cc98441b6"
links = {}


def map_action(ids, action, primary, secondary=""):
    for i in ids:
        assert i not in links
        links[i] = {
            "action": action,
            "primary": primary.split(),
            "secondary": secondary.split(),
        }


# Choose a conservative subset of contributors. No EMG magnitude or dose weights.
map_action(
    [101, 102, 103, 107, 108, 109, *range(113, 127), 128, 134, 135],
    "Horizontal press",
    "pectoralis_major",
    "deltoid.anterior triceps_brachii",
)
map_action(
    [105, 110, 111, 112, 129, 130, 131, 132, 133],
    "Horizontal adduction",
    "pectoralis_major",
    "deltoid.anterior",
)
map_action(
    [106], "Press with protraction", "pectoralis_major serratus", "triceps_brachii"
)
map_action(
    [201, 202, 208, 212, 216, 217, 220, 221, 222, 223, 235],
    "Overhead press",
    "deltoid.anterior",
    "deltoid.lateral triceps_brachii",
)
map_action([203, 204, 214, 224, 225], "Shoulder abduction", "deltoid.lateral")
map_action([209, 233, 234], "Shoulder flexion", "deltoid.anterior")
map_action(
    [205, 210, 213, 228, 230, 231],
    "Horizontal abduction",
    "deltoid.posterior",
    "upper_back",
)
map_action(
    [301, 302, 303, 309, 310, 311, 328, 329, 330, 331, 332, 333, 334],
    "Vertical pull",
    "latissimus_dorsi",
    "biceps_brachii",
)
map_action(
    [
        304,
        305,
        306,
        307,
        312,
        313,
        315,
        316,
        318,
        319,
        320,
        321,
        322,
        323,
        324,
        338,
        339,
    ],
    "Row and retract",
    "upper_back",
    "latissimus_dorsi biceps_brachii deltoid.posterior",
)
map_action([308, 314, 335, 336, 337, 341], "Scapular elevation", "trapezius")
map_action([325, 327], "Shoulder extension", "latissimus_dorsi")
map_action(
    [i for i in range(401, 437) if i not in (404, 412, 426, 427, 428, 433, 435, 436)],
    "Knee and hip extension",
    "quadriceps gluteus_maximus",
)
map_action([404, 412, 428, 435, 436], "Knee extension", "quadriceps")
map_action(
    [501, 509, 510, 517, 519, 522, 524, 525, 542],
    "Hip hinge",
    "hamstrings gluteus_maximus",
    "erectors",
)
map_action(
    [508, 516, 520, 521],
    "Deadlift",
    "quadriceps gluteus_maximus",
    "hamstrings erectors",
)
map_action(
    [502, 511, 513, 529, 530, 531, 532, 533, 534], "Hip extension", "gluteus_maximus"
)
map_action([503, 504, 512, 539, 540, 541], "Knee flexion", "hamstrings")
map_action([506, 514, 535, 536, 537], "Hip abduction", "abductors")
map_action([507, 515], "Hip adduction", "adductors")
map_action(
    [601, 602, 604, 605, 606, 607, 608, 609, 610, 612], "Plantar flexion", "calves"
)
map_action([603, 611], "Dorsiflexion", "tibialis")
map_action(
    [701, 702, 710, 711, 712, 713, 720, 721, 722, 723, 724, 727, 729, 753, 754],
    "Elbow flexion",
    "biceps_brachii",
)
map_action(
    [704, 705, 706, 715, 716, 717, *range(734, 746)],
    "Elbow extension",
    "triceps_brachii",
)
map_action(
    [707, 732], "Narrow press", "triceps_brachii pectoralis_major", "deltoid.anterior"
)
map_action([708, 746, 748, 749], "Wrist flexion", "forearm.flexors")
map_action([709, 747, 750], "Wrist extension", "forearm.extensors")
map_action([801, 805, 819, 834, 840], "Trunk flexion", "rectus_abdominis")
map_action([803, 808, 823, 830], "Resist lateral flexion or rotation", "obliques")
map_action(
    [804, 810, 811, 815, 829], "Resist trunk extension", "rectus_abdominis", "obliques"
)


def build(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong archive")
    records = []
    clips = set()
    with tarfile.open(path) as source:
        for file in source:
            if not file.isfile():
                continue
            if "/data/exercises/" in file.name and file.name.endswith(".json"):
                row = json.load(source.extractfile(file))
                i = row["id"]
                assert row["status"] == "active"
                entry = {
                    k: row[k]
                    for k in (
                        "id",
                        "slug",
                        "name",
                        "aliases",
                        "equipment",
                        "unit",
                        "laterality",
                    )
                }
                entry.update(links.get(i, {}))
                records.append(entry)
            if "/public/media/loops/" in file.name and file.name.endswith(".mp4"):
                code = Path(file.name).name.split("-")[0]
                if code.isdecimal():
                    clips.add(int(code))
                    (OUT / f"demo-{code}.mp4").write_bytes(
                        source.extractfile(file).read()
                    )
    assert len({r["id"] for r in records}) == len(records) == 300
    for i, name in enumerate(["Farmer carry", "Suitcase carry", "Overhead carry"], 1):
        records.append(
            {
                "id": 9000 + i,
                "name": name,
                "slug": name.lower().replace(" ", "-"),
                "aliases": [],
                "equipment": [],
                "unit": "time",
                "laterality": "unknown",
            }
        )
    assert len(clips) == 298 and clips <= {r["id"] for r in records}
    (OUT / "loops.json").write_text(json.dumps(sorted(clips)) + "\n")
    (OUT / "catalogue.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n"
    )
    print(len(records), len(links))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
