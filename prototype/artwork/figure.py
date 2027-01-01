"""Step 4. Weld, reshape to an athletic lean build, bulge the muscles a little, define the abs, add the inner body."""

import json
import sys

import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree

z = np.load("raw.npz")
V, T, C = z["V"].astype(float), z["T"], z["C"]
c = np.load("core.npz")
meta = json.load(open("human-muscle-rig.json"))
nm = {
    s["cell"]: s["id"].removesuffix("_r").removesuffix("_l") for s in meta["structures"]
}
BONE = [
    b
    for b in set(nm.values())
    if "pectoralis" not in b
    and b != "intercostals"
    and any(
        k in b
        for k in (
            "sternum",
            "manubrium",
            "xiphoid",
            "costal",
            "rib",
            "vertebra",
            "thoracic",
            "sacrum",
            "coccyx",
        )
    )
] + [
    "transversus_abdominis",
    "internal_oblique",
    "linea_alba",
    "pyramidalis",
    "pectoralis_minor",
    "intercostals",
    "pectoralis_major_abdominal",
    "iliacus",
    "psoas_major",
    "femur",
    "fibula",
    "extensor_hallucis_brevis",
    "flexor_retinaculum",
]
vc = np.zeros(len(V), int)
vc[T.ravel()] = np.repeat(C, 3)
_, u, inv = np.unique(
    np.c_[np.round(V * 2e4), vc], axis=0, return_index=True, return_inverse=True
)
V = V[u]
vc = vc[u]
T = inv.ravel()[T]
ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
T = T[ok]
keep = ~np.isin([nm[i] for i in vc[T[:, 0]]], BONE)
T = T[keep]


def split(V, T, vc, pick):
    # midpoint subdivision of the picked triangles' structures (whole pieces, so no cracks)
    F = T[pick]
    e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
    u, i = np.unique(e, axis=0, return_inverse=True)
    i = i.ravel() + len(V)
    m = len(F)
    a, b, c_ = i[:m], i[m : 2 * m], i[2 * m :]
    N4 = np.vstack(
        [
            np.c_[F[:, 0], a, c_],
            np.c_[a, F[:, 1], b],
            np.c_[c_, b, F[:, 2]],
            np.c_[a, b, c_],
        ]
    )
    return (
        np.vstack([V, (V[u[:, 0]] + V[u[:, 1]]) / 2]),
        np.vstack([T[~pick], N4]),
        np.r_[vc, vc[u[:, 0]]],
    )


hc = [k for k, v in nm.items() if v == "head"]
V, T, vc = split(V, T, vc, np.ones(len(T), bool))
for _ in range(2):
    V, T, vc = split(V, T, vc, np.isin(vc[T[:, 0]], hc))
names = np.array([nm[i] for i in vc])


def normals(V, T):
    n = np.zeros_like(V)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    [np.add.at(n, T[:, i], f) for i in range(3)]
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


N = normals(V, T)
puff = np.zeros(len(V))
for k, a in {
    "pectoralis": 0.005,
    "deltoid": 0.005,
    "biceps": 0.003,
    "triceps": 0.003,
    "latissimus": 0.004,
    "gluteus_maximus": 0.003,
    "vastus": 0.002,
    "rectus_femoris": 0.002,
    "gastrocnemius": 0.003,
}.items():
    puff[np.char.find(names, k) >= 0] = a
# fade the puff at the rim so edges stay tucked in
E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
A = sp.coo_matrix(
    (np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])),
    (len(V),) * 2,
).tocsr()
A.data[:] = 1
D = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A


def smooth(v, k, l=0.6, m=-0.62):
    for _ in range(k):
        v = v + l * (D @ v - v)
        v = v + m * (D @ v - v)
    return v


soft = int(dict(a.split("=") for a in sys.argv[1:]).get("soft", 6))
B = np.sort(E, axis=1)
ub, cnt = np.unique(B, axis=0, return_counts=True)
rim = ub[cnt == 1]
rv = np.unique(rim)
R = sp.coo_matrix(
    (np.ones(2 * len(rim)), (np.r_[rim[:, 0], rim[:, 1]], np.r_[rim[:, 1], rim[:, 0]])),
    (len(V),) * 2,
).tocsr()
R = sp.diags(1 / np.maximum(np.asarray(R.sum(1)).ravel(), 1)) @ R
from scipy.sparse.csgraph import connected_components

_, lab = connected_components(A)
siz = np.bincount(lab)
W = V.copy()
for _ in range(120):
    W[rv] += 0.5 * ((R @ W)[rv] - W[rv])
dl = np.zeros_like(V)
dl[rv] = W[rv] - V[rv]
fix = dl.copy()
for _ in range(24):
    dl = D @ dl
    dl[rv] = fix[rv]
V = V + dl
V0 = smooth(V, soft)
V1 = smooth(V0, 24)
big = (
    (puff > 0)
    | (np.char.find(names, "oblique") >= 0)
    | (np.char.find(names, "trapezius") >= 0)
    | (np.char.find(names, "rectus_abd") >= 0)
)
V = np.where(big[:, None], V1, V0)
# strong local smoothing where the source has ragged borders: breastbone edge, belly borders, ribs under the arm
has = lambda *k: np.any([np.char.find(names, i) >= 0 for i in k], axis=0)
X_, Z_ = abs(V[:, 0]), V[:, 2]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
w = np.zeros(len(V))
w[has("pectoralis_major")] = 0.35
q_ = has("pectoralis_major")
w[q_] = np.maximum(0.2, 0.8 * (1 - ss(0.03, 0.06, X_[q_])))
q_ = has("external_oblique")
w[q_] = np.maximum(0.12, 0.4 * (1 - ss(0.10, 0.13, X_[q_])))
q_ = has("rectus_abd")
w[q_] = 0.12 + 0.7 * (1 - ss(0.028, 0.045, X_[q_])) * ss(1.13, 1.15, Z_[q_])
w[q_] = np.maximum(w[q_], 0.75 * ss(1.135, 1.155, Z_[q_]))
w[has("serratus")] = 0.4
w[has("trapezius", "thoracolumbar")] = np.maximum(
    0.2, 0.45 * (1 - ss(0.015, 0.04, X_[has("trapezius", "thoracolumbar")]))
)
w[has("hand", "head", "foot")] = 0.5
w = w[:, None]
for _ in range(60):
    V = V + 0.5 * w * (D @ V - V)
N = normals(V, T)
q_ = has("thoracolumbar", "erector")
V[q_, 1] -= 0.007 * ss(0.99, 1.08, Z_[q_])
V += N * puff[:, None]
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def warp(v):
    v = v.copy()
    x, z = v[:, 0], v[:, 2]
    ax = abs(x)
    arm = (ax > 0.18) & (z < 1.18)
    k = 0.075 * st(1.02, 1.2, z) * (1 - st(1.36, 1.44, z)) - 0.06 * st(0.55, 0.8, z) * (
        1 - st(0.98, 1.1, z)
    )
    f = (z < 0.17) & (ax < 0.3)
    th = -np.radians(13) * (1 - st(0.0, 0.15, z[f]))
    X = ax[f] - 0.105
    Y = v[f, 1] + 0.045
    v[f, 1] = -0.045 + X * np.sin(th) + Y * np.cos(th)
    ax = ax.copy()
    ax[f] = 0.105 + X * np.cos(th) - Y * np.sin(th)
    dx = np.where(arm, 0.075 * 0.17, k * np.minimum(ax, 0.17))
    v[:, 0] = np.sign(x) * (ax + dx)
    s = 1 - 0.07 * st(1.40, 1.47, z)
    v[:, 2] = np.where(z > 1.4, 1.4 + (z - 1.4) * s, z)
    v[:, 0] *= s
    v[:, 1] *= 1 + 0.05 * st(1.05, 1.2, z) * (1 - st(1.36, 1.44, z))
    return v


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
q_ = has("latissimus") & (abs(V[:, 0]) < 0.075)
V[q_, 1] -= 0.010 * ss(1.10, 1.14, V[q_, 2]) * (1 - ss(0.05, 0.075, abs(V[q_, 0])))
q_ = has("trapezius", "splenius", "semispinalis")
V[q_, 1] -= 0.014 * ss(1.455, 1.50, V[q_, 2])
q_ = has("rectus_abd")
V[q_, 1] += 0.014 * ss(1.14, 1.172, V[q_, 2])
# abs: raised pads between tendinous lines, both sides
rec = np.char.find(names, "rectus_abdominis") >= 0
zz = V[rec, 2]
print("rectus", zz.min(), zz.max(), abs(V[rec, 0]).max())
lines = np.array([0.80, 0.985, 1.065, 1.13, 1.195])
g = np.interp(zz, lines, np.arange(5.0))
fr = g - np.floor(np.clip(g, 0, 3.999))
pad = (4 * fr * (1 - fr)) ** 0.5
amp = np.interp(zz, [0.82, 0.95, 1.0, 1.16, 1.2], [0, 0.004, 0.0145, 0.0145, 0.010])
xr = np.clip(
    abs(V[rec, 0]) / np.interp(zz, [0.8, 0.95, 1.2], [0.02, 0.06, 0.072]), 0, 1
)
pad = pad * (4 * xr * (1 - xr)) ** 0.35
V[rec] += (
    N[rec]
    * ((pad - 0.45) * amp * np.clip(np.interp(N[rec, 1], [-0.7, -0.2], [1, 0]), 0, 1))[
        :, None
    ]
)

# a faint face: brow, eye hollows, nose, lips, cheekbones and chin, plus simple ears
hd = names == "head"
h = V[hd].copy()
x, y, zh = h.T
top = 1.6426
g = lambda cx, cz, sx, sz: (
    np.exp(-(((np.abs(x) - cx) / sx) ** 2) / 2 - ((zh - cz) / sz) ** 2 / 2)
    * (y < -0.09)
)
d = (
    -0.0085 * g(0.027, 1.528, 0.0125, 0.0085)
    + 0.0045 * g(0.026, 1.547, 0.017, 0.006)
    + 0.004 * g(0.044, 1.503, 0.012, 0.011)
    + 0.003 * g(0.027, 1.527, 0.008, 0.005)
)
t = np.clip((1.537 - zh) / (1.537 - 1.489), 0, 1)
d += (
    np.where(
        zh > 1.484, (0.004 + 0.016 * t), 0.020 * np.exp(-(((zh - 1.484) / 0.0045) ** 2))
    )
    * np.exp(-((x / (0.0052 + 0.004 * t)) ** 2) / 1.6)
    * (y < -0.09)
    * (zh < 1.548)
    * np.clip((1.553 - zh) / 0.012, 0, 1)
)
d += (
    0.006 * g(0.009, 1.487, 0.0045, 0.0045)
    + 0.0045 * g(0, 1.4665, 0.015, 0.0032)
    + 0.005 * g(0, 1.4575, 0.012, 0.0036)
    - 0.0035 * g(0, 1.462, 0.017, 0.0014)
    - 0.003 * g(0, 1.449, 0.012, 0.003)
    + 0.006 * g(0, 1.434, 0.014, 0.008)
    - 0.003 * g(0.035, 1.468, 0.010, 0.014)
)
dd = np.zeros(len(V))
dd[hd] = d
for _ in range(4):
    dd = D @ dd
V[hd, 1] -= dd[hd] * 0
V = warp(V)
cb = c["v"].astype(float)
ct = c["t"]
ce = np.vstack([ct[:, [0, 1]], ct[:, [1, 2]], ct[:, [2, 0]]])
CA = sp.coo_matrix((np.ones(len(ce)), (ce[:, 0], ce[:, 1])), (len(cb),) * 2).tocsr()
CD = sp.diags(1 / np.maximum(np.asarray(CA.sum(1)).ravel(), 1)) @ CA
for _ in range(60):
    cb = cb + 0.6 * (CD @ cb - cb)
    cb = cb - 0.61 * (CD @ cb - cb)
cn = normals(cb, ct)
tz = st(0.75, 0.85, cb[:, 2]) * (1 - st(1.36, 1.42, cb[:, 2])) * (abs(cb[:, 0]) < 0.19)
cb = cb - cn * (
    (
        0.002 * (1 - np.clip(-cn[:, 1], 0, 1) * st(1.1, 1.15, cb[:, 2]))
        + 0.0035 * np.clip(-cn[:, 1], 0, 1) * (1 - st(1.08, 1.14, cb[:, 2]))
    )
    * tz
)[:, None] * np.sign((cn * (cb - [0, -0.09, 0]) * [1, 1, 0]).sum(1).mean())
cb[:, 1] -= (
    0.007
    * st(0.95, 1.02, cb[:, 2])
    * (1 - st(1.30, 1.36, cb[:, 2]))
    * (1 - st(0.05, 0.08, abs(cb[:, 0])))
    * (cn[:, 1] > 0.2)
)
gx, gz = np.meshgrid(np.linspace(-0.06, 0.06, 41), np.linspace(1.06, 1.30, 61))
gy = (
    -0.2065
    + (-0.1815 + 0.2035) * (gz - 1.11) / 0.16
    + 0.022 * (gx / 0.06) ** 2
    + 0.02 * np.clip((1.075 - gz) / 0.015, 0, 1) ** 2
    + 0.02 * np.clip((gz - 1.265) / 0.035, 0, 1) ** 2
)
gi = np.arange(41 * 61).reshape(61, 41)
ga = gi[:-1, :-1].ravel()
cm = cb[ct].mean(1)
ct = ct[
    ~(
        (abs(cm[:, 0]) < 0.05)
        & (cm[:, 1] < -0.14)
        & (cm[:, 2] > 1.075)
        & (cm[:, 2] < 1.285)
    )
]
gt = np.vstack([np.c_[ga, ga + 1, ga + 42], np.c_[ga, ga + 42, ga + 41]]) + len(cb)
cb = np.vstack([cb, np.c_[gx.ravel(), gy.ravel(), gz.ravel()]])
ct = np.vstack([ct, gt])
cv = warp(cb)
vcore = vc[cKDTree(V).query(cv)[1]]
from graft import build

opt = dict(a.split("=") for a in sys.argv[1:])
pieces, keep, tuck = build(
    V, names, T, opt.get("head", "blank"), float(opt.get("pron", 35))
)
V = tuck(V)
ncore = np.array([nm[i] for i in vcore])
T = T[keep(V[T].mean(1), names[T[:, 0]])]
ct = ct[
    (cv[ct].mean(1)[:, 2] < (1.43 if opt.get("head", "blank") == "face" else 1.9))
    & keep(
        cv[ct].mean(1),
        np.where(np.isin(ncore, ["hand", "foot", "head"]), "core", "core")[ct[:, 0]],
    )
]
if opt.setdefault("det", "simple") != "every":
    from detail import simplify

    cid = {}
    for st_ in meta["structures"]:
        cid.setdefault(st_["id"], st_["cell"])
    V, T, vc = simplify(
        V,
        T,
        vc,
        names,
        opt["det"],
        lambda g, s_: cid.get(g + ("_l" if s_ > 0 else "_r"), cid.get(g, 0)),
    )
cell = {"hand": 485, "foot": 487, "head": 480, "hair": 511}
Vs = [V, cv]
Ts = [T, ct + len(V)]
I = [vc, vcore]
n = len(V) + len(cv)
for a, b, c_ in pieces:
    Vs.append(a)
    Ts.append(b + n)
    I.append(np.full(len(a), cell[c_]))
    n += len(a)
V = np.vstack(Vs)
T2 = np.vstack(Ts)
ids = np.concatenate(I)
np.savez(opt.get("out", "fig.npz"), v=V, q=np.c_[T2, T2[:, 2]], ids=ids)
print(len(V), len(T2), V.min(0), V.max(0))
