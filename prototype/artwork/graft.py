"""Natural hands, feet and head from the CC BY 4.0 Tenset body, fitted onto the muscle figure. HEAD= blank | face | hair"""

import json

import numpy as np
import scipy.sparse as sp
import bpy  # noqa: F401, I001  (makes mathutils importable)
from mathutils import Matrix, Quaternion, Vector

L = "tenset/"
meta = json.load(open(L + "rig.json"))
nodes = meta["nodes"]
par = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}


def world(i):
    n = nodes[i]
    q = n.get("r", [0, 0, 0, 1])
    m = Matrix.LocRotScale(
        Vector(n.get("t", [0, 0, 0])),
        Quaternion((q[3], *q[:3])),
        Vector(n.get("s", [1, 1, 1])),
    )
    return world(par[i]) @ m if i in par else m


B = lambda v: np.asarray(v, float)[..., [0, 2, 1]] * [1, -1, 1]
J = {k: B(world(j).translation) for k, j in zip(meta["keys"], meta["joints"])}


def load(p):
    c = B(np.fromfile(L + p + ".coords", np.float32).reshape(-1, 3))
    f = np.fromfile(L + p + ".faces", np.uint32).reshape(-1, 3).astype(int)
    w = np.fromfile(L + p + ".weights", np.float32).reshape(-1, 4)
    j = np.fromfile(L + p + ".joints", np.uint8).reshape(-1, 4)
    _, i, inv = np.unique(
        np.round(c * 1e5), axis=0, return_index=True, return_inverse=True
    )
    return c[i], inv.ravel()[f], w[i] / w[i].sum(1, keepdims=True), j[i]


bc, bf, bw, bj = load("body")
jn = np.array(
    [dict(zip(meta["joints"], meta["keys"])).get(x, "") for x in range(len(nodes))]
)
keys = np.array(meta["keys"])


def W(*pre):
    ok = np.array([k.startswith(pre) for k in keys])
    return (bw * ok[bj]).sum(1)


def adj(T, n):
    e = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    A = sp.coo_matrix(
        (np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])),
        (n, n),
    ).tocsr()
    A.data[:] = 1
    return sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A


def sub(V, T):
    e = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    u, i = np.unique(e, axis=0, return_inverse=True)
    i = i.ravel() + len(V)
    m = len(T)
    a, b, c = i[:m], i[m : 2 * m], i[2 * m :]
    V2 = np.vstack([V, (V[u[:, 0]] + V[u[:, 1]]) / 2])
    T2 = np.vstack(
        [
            np.c_[T[:, 0], a, c],
            np.c_[a, T[:, 1], b],
            np.c_[c, b, T[:, 2]],
            np.c_[a, b, c],
        ]
    )
    D = adj(T2, len(V2))
    for _ in range(2):
        V2 = V2 + 0.5 * (D @ V2 - V2)
        V2 = V2 - 0.52 * (D @ V2 - V2)
    return V2, T2


def take(mask):
    f = bf[mask[bf].all(1)]
    u = np.unique(f)
    r = np.full(len(bc), -1)
    r[u] = np.arange(len(u))
    return bc[u].copy(), r[f], u


unit1 = lambda a: a / np.linalg.norm(a, axis=1, keepdims=True)
unit = lambda a: a / np.linalg.norm(a)
st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def build(V, names, TRI, head="face", pron=35):
    """returns pieces [(verts,tris,name)], and a keep test for the muscles they replace"""
    out = []
    S = 0.93
    # ---- hand
    h = V[(names == "hand") & (V[:, 0] > 0)]
    arm = V[(names == "extensor_digitorum") & (V[:, 0] > 0)].mean(0)
    ax = unit(h.mean(0) - arm)
    t = (h - arm) @ ax
    wr = h[t < np.percentile(t, 6)].mean(0)
    tip = h[t > t.max() - 0.004].mean(0)
    ax = unit(tip - wr)
    fo = unit(
        wr - V[(names == "brachioradialis") & (V[:, 0] > 0) & (V[:, 2] > 1.02)].mean(0)
    )
    ax = unit(0.6 * ax + 0.4 * fo)
    side = np.array([1.0, 0, 0])
    side = unit(side - ax * (side @ ax))
    nrm = np.cross(ax, side)
    a = np.radians(pron)
    s2 = side * np.cos(a) - np.sign(nrm[1]) * nrm * -1 * np.sin(a) * -1
    s2 = unit(s2)
    if s2[1] > 0:
        s2 = unit(side * np.cos(a) * 1 - np.array([0, 1.0, 0]) * np.sin(a))
        s2 = unit(s2 - ax * (s2 @ ax))
    L_ = "_L"
    w0 = J["wrist_L"]
    ta = unit(J["finger3-3_L"] - w0)
    ts = J["finger2-1_L"] - J["finger5-1_L"]
    ts = unit(ts - ta * (ts @ ta))
    X = np.stack([ta, ts, np.cross(ta, ts)])
    Y = np.stack([ax, s2, np.cross(ax, s2)])
    R = X.T @ Y
    p = bc - w0
    along = p @ ta
    m = (
        (W("wrist", "finger", "metacarpal", "lowerarm") > 0.5)
        & (bc[:, 0] > 0)
        & (along > -0.075)
    )
    v, f, _ = take(m)
    al = (v - w0) @ ta
    rad = (v - w0) - np.outer(al, ta)
    k = (
        1 - 0.45 * st(0.0, -0.07, al)
        if False
        else 1.08 - 0.40 * st(0, 1, np.clip((-al - 0.012) / 0.06, 0, 1))
    )
    v = (w0 + np.outer(al, ta) + rad * k[:, None] - w0) * S * 0.97 @ R + wr + ax * 0.004
    v, f = sub(v, f)
    out += [(v, f, "hand")]
    hand = (wr, ax)
    # ---- foot
    an = V[
        (np.isin(names, ["tibia", "calcaneal_tendon", "tibialis_anterior"]))
        & (V[:, 0] > 0)
        & (V[:, 2] > 0.05)
        & (V[:, 2] < 0.08)
    ]
    ac = (an.min(0) + an.max(0)) / 2
    f0 = J["foot_L"]
    m = (
        (W("foot", "toe", "lowerleg02") > 0.5)
        & (bc[:, 0] > 0)
        & (bc[:, 2] < f0[2] + 0.13)
    )
    v, f, _ = take(m)
    zmin = v[:, 2].min()
    r = v - f0
    a = np.radians(0)
    ring = v[(v[:, 2] > f0[2] + 0.03) & (v[:, 2] < f0[2] + 0.06)]
    rc = (ring.min(0) + ring.max(0)) / 2
    k = 1 - 0.36 * st(f0[2] + 0.02, f0[2] + 0.125, v[:, 2])
    v[:, :2] = rc[:2] + (v[:, :2] - rc[:2]) * k[:, None]
    v = (v - [rc[0], rc[1], zmin]) * S + [ac[0], ac[1], -0.0705]
    v, f = sub(v, f)
    out += [(v, f, "foot")]
    ankle = -0.0705 + (f0[2] - zmin) * S
    for q in range(2):
        a_, b_, c_ = out[q]
        out.append((a_ * [-1, 1, 1], b_[:, ::-1], c_))
    # ---- head
    if head != "blank":
        hd = V[names == "head"]
        m = W("head", "neck") > 0.5
        v, f, _ = take(m)
        j = J["head"]
        top = v[:, 2].max()
        chin = v[
            (v[:, 1] < v[:, 1].min() + 0.045)
            & (abs(v[:, 0]) < 0.02)
            & (v[:, 2] < j[2] + 0.1)
        ][:, 2].min()
        D = adj(f, len(v))
        s = (hd[:, 2].max() - hd[:, 2].min()) / (top - chin) * 1.02
        yc = (
            v[v[:, 2] > chin + 0.06][:, 1].max() + v[v[:, 2] > chin + 0.06][:, 1].min()
        ) / 2
        hy = (hd[:, 1].max() + hd[:, 1].min()) / 2
        print("head scale", s, "chin", chin, "top", top, "hd", hd.min(0), hd.max(0))
        bk = st(yc - 0.02, yc + 0.04, v[:, 1])
        lo = 1 - st(chin - 0.045 + 0.045 * bk, chin + 0.005 + 0.06 * bk, v[:, 2])
        v = np.c_[
            v[:, 0] * (1 - 0.36 * lo),
            yc - 0.005 + (v[:, 1] - yc + 0.005) * (1 - 0.36 * lo),
            v[:, 2],
        ]
        fx = lambda q: (q - [0, yc, top]) * s + [0, hy, hd[:, 2].max()]
        if head == "face":
            w = (
                0.5
                * np.exp(-((v[:, 0] / 0.035) ** 2) - ((v[:, 2] - 1.643) / 0.012) ** 2)
                * (v[:, 1] < yc)
            )[:, None]
            for _ in range(5):
                v = v + 0.5 * w * (D @ v - v)
            v, f = sub(fx(v), f)
            out.append((v, f, "head"))
            ec, ef, _, _ = load("eyes")
            out.append((fx(ec), ef, "head"))
        else:
            pass
    if head == "hair":
        o = names == "head"
        r = np.full(len(V), -1)
        r[o] = np.arange(o.sum())
        f = TRI[o[TRI].all(1)]
        hv, hf = sub(V[o], r[f])
        c = np.array([0, hv[:, 1].mean(), 1.53])
        q = hv - c
        a = np.abs(np.arctan2(q[:, 0], -q[:, 1]))
        z = hv[:, 2]
        line = np.interp(
            a,
            [0, 0.45, 0.85, 1.15, 1.35, 1.6, 2.1, 3.15],
            [1.583, 1.581, 1.568, 1.535, 1.497, 1.512, 1.474, 1.458],
        )
        m = st(-0.002, 0.016, z - line)
        top_ = st(1.54, 1.61, z)
        part = (
            np.sin(q[:, 0] * 260 + 3 * np.sin(q[:, 1] * 38) + 2 * np.sin(z * 70))
            * 0.0009
            + np.sin(q[:, 0] * 470 + 4 * np.sin(q[:, 1] * 51)) * 0.0005
        )
        side_ = np.sin(a * 58 + 3 * np.sin(z * 55)) * 0.0005
        off = (
            -0.004
            + m * (0.0085 + 0.008 * top_ * (1 + 0.35 * np.clip(-q[:, 1] / 0.09, -1, 1)))
            + m * (part * top_ + side_ * (1 - top_))
        )
        hv = hv + unit1(q) * off[:, None]
        out.append((hv, hf, "hair"))

    def keep(P, nm):
        ax_ = np.where(P[:, 0:1] > 0, 1, -1) * [1, 0, 0] + [0, 1, 1]
        Q = P * ax_
        along = (Q - wr) @ ax
        r = np.linalg.norm((Q - wr) - np.outer(along, ax), axis=1)
        k = (
            ~(
                (along > np.where(nm == "core", 0.035, 0.006))
                & (r < 0.14)
                & (Q[:, 0] > 0.2)
            )
            & (P[:, 2] > ankle + 0.012)
            & ~np.isin(nm, ["hand", "foot"])
        )
        if head == "face":
            k &= ~(nm == "head")
        return k

    def tuck(P):
        g = np.where(P[:, 0:1] > 0, 1, -1) * [1, 0, 0] + [0, 1, 1]
        Q = P * g
        al = (Q - wr) @ ax
        c = wr + np.outer(al, ax)
        r = np.linalg.norm(Q - c, axis=1)
        w = st(-0.06, 0.004, al) * ((Q[:, 0] > 0.2) & (r < 0.12) & (al < 0.06))
        return (c + (Q - c) * (1 - 0.38 * w)[:, None]) * g if 1 else P

    return out, keep, tuck
