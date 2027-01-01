"""Flat style: light muscle shapes on a dark slate figure, so gaps, outline, head and hands all carry the contrast."""

from PIL import Image
from regions import *

W, H = 1330, 2660
MIN = 2300
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
B = lambda m, k: cv2.GaussianBlur(m.astype(np.float32), (0, 0), k)
E = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
fit = lambda m: cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
hexc = lambda h: np.array([int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
SLATE, LIGHT, LOW, HEAD, TENDON = map(
    hexc, ("4b5563", "f1f3f6", "dde2e8", "a3adba", "a3adba")
)
MERGE = [
    ["trapezius_upper", "trapezius_middle", "trapezius_lower"],
    ["pectoralis_major_sternocostal"],
    ["flexor_carpi_radialis", "palmaris_longus"],
    [
        "flexor_digitorum_superficialis",
        "flexor_carpi_ulnaris",
        "flexor_digitorum_profundus",
    ],
    [
        "extensor_carpi_radialis_longus",
        "extensor_carpi_radialis_brevis",
        "brachioradialis",
    ],
    ["extensor_carpi_ulnaris", "anconeus"],
    ["infraspinatus", "teres_minor"],
    ["adductor_longus", "pectineus", "adductor_brevis"],
    ["gracilis", "adductor_magnus"],
    ["fibularis_longus", "fibularis_brevis", "extensor_digitorum_longus"],
    ["thoracolumbar_fascia", "erector_spinae"],
    ["gastrocnemius_medial"],
    ["triceps_medial", "brachialis"],
]
tend = {
    "iliotibial_tract",
    "calcaneal_tendon",
    "patella",
    "patellar_ligament",
    "tibia",
    "foot",
    "hand",
}
skip = {
    "femur",
    "fibula",
    "hip_bone",
    "clavicle",
    "head",
    "radius",
    "ulna",
    "humerus",
    "scapula",
    "iliacus",
    "psoas_major",
    "flexor_retinaculum",
    "infrahyoid_muscles",
    "pectoralis_major_abdominal",
    "intercostals",
    "pectoralis_minor",
    "coracobrachialis",
    "extensor_hallucis_longus",
    "flexor_digitorum_longus",
    "flexor_hallucis_longus",
    "popliteus",
}
for f in ("front", "back"):
    ids = load(f)
    hair = ids == 511
    clay = cv2.resize(
        cv2.imread(f"clay-{f}.png", -1).astype(np.float32) / 65535,
        (W, H),
        interpolation=cv2.INTER_CUBIC,
    )
    sil = (ids >= 0).astype(np.uint8)
    mid = ids.shape[1] // 2
    half = np.zeros_like(sil)
    half[:, mid:] = 1
    sil = cv2.morphologyEx(sil, cv2.MORPH_CLOSE, E(7))
    sil = cv2.dilate(sil, E(11))
    sA = S(0.4, 0.6, B(fit(sil), 2.6))
    sA = np.maximum(sA, sA[:, ::-1])
    zz = 0.785 + (0.5 - np.arange(ids.shape[0]) / ids.shape[0])[:, None] * 1.78
    xx = np.abs(np.arange(ids.shape[1]) - mid)[None] / ids.shape[0] * 1.78
    if f == "front":
        ids[np.isin(ids, cells(["iliotibial_tract"]))] = cells(["femur"])[0]
    present = {nm[c] for c in np.unique(ids) if c >= 0 and c != 511}
    groups = [g for g in MERGE if set(g) & present]
    done = {n for g in groups for n in g}
    groups += [[n] for n in sorted(present - done - skip)]
    if f == "front":
        groups = [g for g in groups if g != ["triceps_medial", "brachialis"]] + [
            ["brachialis"],
            ["triceps_medial"],
        ]
    rgb = np.empty((H, W, 3), np.float32)
    rgb[:] = SLATE
    hd = S(0.4, 0.6, B(fit(ids == cells(["head"])[0]), 2))
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    rgb = rgb * (1 - hd[..., None]) + HEAD * hd[..., None]
    for g in groups:
        t = set(g) <= tend
        for s in (0, 1):
            m = (np.isin(ids, cells(g)) & (half == s)).astype(np.uint8)
            if m.sum() < MIN:
                continue
            m = cv2.morphologyEx(
                cv2.morphologyEx(m, cv2.MORPH_CLOSE, E(31 if t else 9)),
                cv2.MORPH_OPEN,
                E(
                    5
                    if t
                    else 11
                    if set(g)
                    & {"serratus_anterior", "sternocleidomastoid", "teres_major"}
                    else 21
                ),
            )
            if g == [
                "rectus_abdominis"
            ]:  # tendinous lines: three pads and a long lower one, gently arched
                X = np.arange(m.shape[1])
                for z in (0.982, 1.063, 1.128):
                    yc = (0.5 - (z - 0.785) / 1.78) * m.shape[0] - 22 * (
                        np.abs(X - mid) / 150.0
                    ) ** 1.6
                    Y = np.arange(m.shape[0])[:, None]
                    m[np.abs(Y - yc) < 6.5] = 0
            n, l, st_, _ = cv2.connectedComponentsWithStats(m)
            for k in range(1, n):
                x0, y0, w_, h_, ar = st_[k]
                if ar < MIN:
                    continue
                p = 40
                x0 = max(x0 - p, 0) // 8 * 3 * 8 // 3
                x0 = x0 // 8 * 8
                y0 = max(y0 - p, 0) // 8 * 8
                x1 = min(x0 + (w_ + 2 * p + 16) // 8 * 8, m.shape[1] // 8 * 8)
                y1 = min(y0 + (h_ + 2 * p + 16) // 8 * 8, m.shape[0] // 8 * 8)
                c = (l[y0:y1, x0:x1] == k).astype(np.uint8)
                c = cv2.copyMakeBorder(c, 1, 1, 1, 1, cv2.BORDER_CONSTANT)
                th = cv2.distanceTransform(c, cv2.DIST_L2, 5)[1:-1, 1:-1]
                tk = th.max()
                c = (th > (4.5 if not t else 3.5)).astype(np.float32)
                c = B(
                    c,
                    4.0
                    if set(g) & {"hand", "foot"}
                    else float(np.clip(tk * 0.20, 4, 17)),
                )
                A = np.zeros(ids.shape, np.float32)
                A[y0:y1, x0:x1] = c
                a = S(0.40, 0.60, cv2.resize(A, (W, H), interpolation=cv2.INTER_AREA))
                ys = np.nonzero(a.max(1) > 0.5)[0]
                if len(ys) < 14:
                    continue
                q = np.clip(
                    (np.arange(H)[:, None] - ys.min()) / max(np.ptp(ys), 1), 0, 1
                )[..., None]
                col = TENDON if t else LIGHT * (1 - q) + LOW * q
                rgb = rgb * (1 - a[..., None]) + col * a[..., None]
    # fingers, toes and face: a few soft creases borrowed from the clay render
    sk = S(
        0.4, 0.6, B(fit(np.isin(ids, [c for c in cells(["hand", "foot", "head"])])), 2)
    )
    al = np.maximum(clay[..., 3], 0.02)
    lu = clay[..., 1]
    lo_ = np.maximum(B(al, 9), 0.02)
    hp = lu / al - B(lu, 9) / lo_
    ins = S(0.5, 1, B((clay[..., 3] > 0.9), 4))
    cr = S(0.012, 0.085, -B(hp, 1.1)) * ins * sk
    rgb = rgb * (1 - 0.62 * cr[..., None]) + SLATE * 0.62 * cr[..., None]
    hr = S(0.4, 0.6, B(fit(hair), 2))
    rgb = rgb * (1 - hr[..., None]) + SLATE * hr[..., None]
    Image.fromarray(
        (np.dstack([rgb, sA]).clip(0, 1) * 255).round().astype(np.uint8)
    ).save(f"art-flat-{f}.webp", quality=92, method=4)
