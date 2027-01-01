"""Merge small neighbouring muscles into clean shapes. level: simple | balanced"""

import numpy as np
from scipy import ndimage as nd
from skimage.measure import marching_cubes

FLEX = [
    "flexor_carpi_radialis",
    "palmaris_longus",
    "flexor_carpi_ulnaris",
    "flexor_digitorum_superficialis",
    "flexor_digitorum_profundus",
    "pronator_teres",
    "flexor_pollicis_longus",
    "pronator_quadratus",
]
EXT = [
    "extensor_digitorum",
    "extensor_carpi_ulnaris",
    "thumb_extensors",
    "anconeus",
    "supinator",
]
RAD = [
    "brachioradialis",
    "extensor_carpi_radialis_longus",
    "extensor_carpi_radialis_brevis",
]
SHIN = [
    "tibialis_anterior",
    "extensor_digitorum_longus",
    "extensor_hallucis_longus",
    "fibularis_longus",
    "fibularis_brevis",
]
DEEP = [
    "soleus",
    "flexor_digitorum_longus",
    "flexor_hallucis_longus",
    "tibialis_posterior",
    "popliteus",
]
BAL = [
    FLEX,
    EXT,
    RAD,
    SHIN,
    DEEP,
    ["adductor_longus", "pectineus", "adductor_brevis"],
    ["adductor_magnus", "gracilis"],
    ["semitendinosus", "semimembranosus"],
    ["teres_major", "teres_minor"],
    ["scalenes", "levator_scapulae", "splenius", "semispinalis_capitis"],
    ["patella", "patellar_ligament"],
    ["trapezius_upper", "trapezius_middle", "trapezius_lower"],
    ["biceps_femoris_long", "biceps_femoris_short"],
    ["triceps_medial", "brachialis"],
    ["pectoralis_major_sternocostal", "pectoralis_major_clavicular"],
]
SIM = [
    FLEX + RAD,
    EXT,
    SHIN,
    DEEP,
    BAL[5] + BAL[6],
    [
        "biceps_femoris_long",
        "biceps_femoris_short",
        "semitendinosus",
        "semimembranosus",
    ],
    ["teres_major", "teres_minor", "infraspinatus"],
    BAL[9] + ["sternocleidomastoid", "infrahyoid_muscles"],
    BAL[10],
    BAL[11],
    ["triceps_long", "triceps_lateral"],
    ["biceps_brachii_long", "biceps_brachii_short", "coracobrachialis"],
    BAL[13],
    BAL[14],
    ["vastus_lateralis", "vastus_medialis", "vastus_intermedius", "rectus_femoris"],
    ["gastrocnemius_lateral", "gastrocnemius_medial"],
    ["gluteus_medius", "gluteus_minimus", "tensor_fasciae_latae"],
]


def fuse(V, T, r, sg, h=0.0018):
    used = np.unique(T)
    lo = V[used].min(0) - r * 2 - 0.01
    dim = np.ceil((V[used].max(0) + r * 2 + 0.01 - lo) / h).astype(int)
    P = V[T]
    rng = np.random.default_rng(2)
    ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
    k = np.maximum(1, np.ceil(ar / (h * h) * 4)).astype(int)
    i = np.repeat(np.arange(len(T)), k)
    a = rng.random((len(i), 2))
    f = a.sum(1) > 1
    a[f] = 1 - a[f]
    s = (
        (P[i, 0] + a[:, :1] * (P[i, 1] - P[i, 0]) + a[:, 1:] * (P[i, 2] - P[i, 0]) - lo)
        / h
    ).astype(int)
    occ = np.ones(dim, bool)
    occ[s[:, 0], s[:, 1], s[:, 2]] = False
    d = nd.distance_transform_edt(occ) * h
    l, _ = nd.label(d > r)
    out = l == l[0, 0, 0]
    din = nd.distance_transform_edt(~out) * h
    v, q, _, _ = marching_cubes(
        nd.gaussian_filter((din - r + h * 0.5).astype(np.float32), sg), 0.0
    )
    return v * h + lo + h / 2, q[:, ::-1]


def simplify(V, T, vc, names, level, cell):
    from concurrent.futures import ThreadPoolExecutor as E

    G = SIM if level == "simple" else BAL
    r, sg = (0.0065, 2.6) if level == "simple" else (0.0045, 1.7)
    left = V[T].mean(1)[:, 0] > 0
    tn = names[T[:, 0]]
    drop = np.zeros(len(T), bool)
    jobs = []
    for g in G:
        m = np.isin(tn, g)
        if (m & left).sum() < 50:
            continue
        drop |= m
        jobs.append((g, T[m & left]))
    with E(3) as ex:
        res = list(ex.map(lambda j: fuse(V, j[1], r, sg), jobs))
    Vs = [V]
    Ts = [T[~drop]]
    I = [vc]
    n = len(V)
    for (g, _), (v, t) in zip(jobs, res):
        for s in (1, -1):
            Vs.append(v * [s, 1, 1])
            Ts.append((t if s > 0 else t[:, ::-1]) + n)
            I.append(np.full(len(v), cell(g[0], s)))
            n += len(v)
    return np.vstack(Vs), np.vstack(Ts), np.concatenate(I)
