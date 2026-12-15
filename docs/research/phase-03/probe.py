"""Offline structural checks. Inputs are local files, never participant data."""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

PRESS = json.loads(Path(__file__).with_name("press.json").read_text())


def checked(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Unreviewed input: {path}")
    return path


def routes(event):
    """One set feature vector, referenced by each candidate once per side."""
    if (event["variant"], event["angle_deg"], event["grip"]) != (PRESS["variant"], 30, "pronated"):
        return None
    sides = {"both": "RL", "right": "R", "left": "L"}[event["side"]]
    return {(link["id"], side): event["set_id"]
            for link in PRESS["links"] for side in sides}


def rank_probe():
    event = dict(variant=PRESS["variant"], set_id="s1", side="both", angle_deg=30, grip="pronated")
    edges = routes(event)
    assert len(edges) == 6 and set(edges.values()) == {"s1"}
    assert all(side == "L" for _, side in routes(dict(event, side="left")))
    assert routes(dict(event, angle_deg=None)) is None
    assert routes(dict(event, variant="unknown")) is None

    # Idealised binary probe incidence, columns pec / anterior delt / triceps.
    # Only the first row comes from the press. Remaining rows are thought experiments.
    ids = [link["id"] for link in PRESS["links"]]
    assert ids == ["pectoralis_major", "deltoid.anterior", "triceps_brachii"]
    press = [int((m, "R") in edges) for m in ids]
    rows = [press, press, [0, 0, 1], [0, 1, 1]]
    ranks = [int(np.linalg.matrix_rank(rows[:n])) for n in (2, 3, 4)]
    assert ranks == [1, 2, 3]
    assert np.array_equal(np.array(rows[:3]) @ [1, -1, 0], [0, 0, 0])
    print("Hypothetical ranks", ranks)


def catalogue(path):
    data = json.loads(checked(path, "11a126919fd0778c7fc9b696ecee9f003876bd854f830d9def5fe02727884755").read_text())
    overlap = [r["id"] for r in data if set(r["primaryMuscles"]) & set(r["secondaryMuscles"])]
    print(len(data), "records,", len(overlap), "overlaps", overlap)


def arm(path, h):
    import opensim as osim

    checked(path, "e2224d0044eb393b05d64926c3fa1682c451a9adc7f510e5517ef9958d3d41b9")
    model = osim.Model(str(path))
    state = model.initSystem()
    coords = model.getCoordinateSet()
    muscles = model.getMuscles()
    assert (coords.getSize(), muscles.getSize()) == (2, 6)
    elbow = coords.get("r_elbow_flex")
    coords.get("r_shoulder_elev").setValue(state, 0.)
    for angle in (30, 60, 90, 120):
        q = math.radians(angle)
        elbow.setValue(state, q)
        model.realizePosition(state)
        matrix = np.array([[muscles.get(i).computeMomentArm(state, coords.get(j))
                            for i in range(6)] for j in range(2)])
        assert np.linalg.matrix_rank(matrix) == 2
        print(angle, "deg", "rank 2")
        for name in ("BIClong", "TRIlat"):
            muscle = muscles.get(name)
            r = muscle.computeMomentArm(state, elbow)
            lengths = []
            for pos in (q-h, q+h, q):
                elbow.setValue(state, pos)
                model.realizePosition(state)
                lengths.append(muscle.getLength(state))
            err = abs(r + (lengths[1]-lengths[0])/(2*h))
            print(name, f"{r*1000:.3f} mm, derivative error {err:.2g} m")
            assert np.isfinite(err) and (r > 0 if name == "BIClong" else r < 0)


if __name__ == "__main__":
    rank_probe()
    if len(sys.argv) > 1:
        folder = Path(sys.argv[1]).resolve()
        catalogue(folder / "fed")
        arm(folder / "arm26.osim", float(sys.argv[2]) if len(sys.argv) > 2 else 1e-5)
