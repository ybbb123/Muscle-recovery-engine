"""Turn the region ID renders into one smooth SVG path per muscle group and view.

python trace.py <work directory>
"""

import re
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

W = sys.argv[1]
STATIC = Path(__file__).resolve().parents[1] / "static"
r = lambda *p: [i for a, b in p for i in range(a, b + 1)]
GROUPS = {
    "pectoralis_major": {"front": r((1, 4))},
    "deltoid.anterior": {"front": r((5, 6))},
    "triceps_brachii": {"back": r((21, 24))},
    "neck": {"front": r((77, 78))},
    "deltoid.lateral": {"front": r((7, 8)), "back": r((7, 8))},
    "deltoid.posterior": {"back": r((9, 10))},
    "biceps_brachii": {"front": r((11, 14))},
    "forearm.flexors": {"front": r((15, 18))},
    "forearm.extensors": {"back": r((19, 20))},
    "serratus": {"front": r((37, 38))},
    "rectus_abdominis": {"front": r((39, 40))},
    "obliques": {"front": r((41, 42)), "back": r((41, 42))},
    "trapezius": {"back": r((25, 30), (83, 84))},
    "upper_back": {"back": r((33, 36))},
    "latissimus_dorsi": {"back": r((31, 32))},
    "erectors": {"back": r((43, 44))},
    "gluteus_maximus": {"back": r((45, 46))},
    "abductors": {"front": r((47, 50)), "back": r((47, 50))},
    "adductors": {"front": r((59, 62))},
    "quadriceps": {"front": r((53, 58))},
    "hamstrings": {"back": r((63, 68))},
    "tibialis": {"front": r((75, 76))},
    "calves": {"back": r((69, 74))},
}


def path(mask, minimum=120):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k)
    out = []
    for c in cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        if cv2.contourArea(c) / 4 < minimum:
            continue
        p = gaussian_filter1d(c[:, 0].astype(float), 5, axis=0, mode="wrap")
        q = cv2.approxPolyDP(p.astype(np.float32)[:, None], 1.3, True)[:, 0] / 2 + 0.25
        if len(q) < 4:
            continue
        # Catmull-Rom through the simplified outline, written as cubic curves.
        d = "M%.1f %.1f" % tuple(q[0])
        n = len(q)
        for i in range(n):
            a, b, c1, e = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
            L = np.linalg.norm(c1 - b)
            t1 = (c1 - a) / max(np.linalg.norm(c1 - a), 1e-6) * L / 3
            t2 = (e - b) / max(np.linalg.norm(e - b), 1e-6) * L / 3
            d += "C" + " ".join("%.1f" % v for v in (*(b + t1), *(c1 - t2), *c1))
        out.append(d + "Z")
    return "".join(out)


ids = {}
for f in ("front", "back"):
    x = cv2.imread(f"{W}/ids-{f}.png", -1)
    ids[f] = np.where(x[..., 3] > 0, x[..., 2], 0)
res = {}
half = ids["front"].shape[1] // 2
for g, faces in GROUPS.items():
    for f, wanted in faces.items():
        m = np.isin(ids[f], wanted).astype(np.uint8)
        iou = (m[:, :half] & m[:, ::-1][:, :half]).sum() / max(
            (m[:, :half] | m[:, ::-1][:, :half]).sum(), 1
        )
        m[:, half:] = 0
        res.setdefault(g, {})[f] = path(m)
        print(g, f, "mirror overlap %.3f" % iou, res[g][f].count("M"), len(res[g][f]))

# Replace each path in atlas.js, keeping its ids, names and order.
source = (STATIC / "atlas.js").read_text()
for g, faces in res.items():
    start = source.index(f'id: "{g}"')
    end = source.index("},", start)
    block = source[start:end]
    for f, d in faces.items():
        block, n = re.subn(rf'({f}:\s*)"[^"]*"', rf'\1"{d}"', block)
        assert n == 1, (g, f)
    source = source[:start] + block + source[end:]
(STATIC / "atlas.js").write_text(source)

# Final grade: slightly deeper shadows and brighter highlights, then web size.
for f, name in (("front", "anterior"), ("back", "posterior")):
    x = cv2.imread(f"{W}/art-{f}.png", -1).astype(np.float32) / 65535
    x[..., :3] = np.clip((x[..., :3] - 0.05) / 0.88, 0, 1) ** 0.85
    x[..., :3] *= x[..., 3:]
    x = cv2.resize(x, (1330, 2660), interpolation=cv2.INTER_AREA)
    x[..., :3] /= np.maximum(x[..., 3:], 1e-4)
    rgba = cv2.cvtColor(
        (x.clip(0, 1) * 255).round().astype(np.uint8), cv2.COLOR_BGRA2RGBA
    )
    Image.fromarray(rgba).save(STATIC / f"{name}.webp", quality=88, method=6)
