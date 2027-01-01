"""Step 2. Make the figure perfectly symmetric: keep the left half of every structure and mirror it."""

import json

import numpy as np

z = np.load("raw0.npz")
V, T, C = z["V"], z["T"], z["C"]
id = {
    s["cell"]: s["id"] for s in json.load(open("human-muscle-rig.json"))["structures"]
}
inv = {v: k for k, v in id.items()}
side = np.array([id[c][-2:] for c in C])
cx = V[T].mean(1)[:, 0]
mid = ~np.isin(side, ["_l", "_r"])
k = (side == "_l") | (mid & (cx >= 0))
T1, C1 = T[k], C[k]
C2 = np.array(
    [inv.get(id[c][:-2] + "_r", c) if id[c].endswith("_l") else c for c in C1]
)
M = V.copy()
sm = np.zeros(len(V), bool)
sm[T[k & mid].ravel()] = True
V = V.copy()
V[sm, 0] = np.where(V[sm, 0] < 0.0035, 0, V[sm, 0])
M = V * [-1, 1, 1]
np.savez(
    "raw.npz",
    V=np.vstack([V, M]).astype(np.float32),
    T=np.vstack([T1, T1[:, ::-1] + len(V)]),
    C=np.r_[C1, C2],
)
