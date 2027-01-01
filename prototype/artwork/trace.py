"""Step 6. Trace one contour per group and write ../static/atlas.js."""

import re
from pathlib import Path

from regions import *
from scipy.ndimage import gaussian_filter1d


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
        d = "M%.0f %.0f" % tuple(q[0]) if False else "M%.1f %.1f" % tuple(q[0])
        n = len(q)
        for i in range(n):
            a, b, c1, e = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
            L = np.linalg.norm(c1 - b)
            t1 = (c1 - a) / max(np.linalg.norm(c1 - a), 1e-6) * L / 3
            t2 = (e - b) / max(np.linalg.norm(e - b), 1e-6) * L / 3
            d += "C" + " ".join("%.1f" % v for v in (*(b + t1), *(c1 - t2), *c1))
        out.append(d + "Z")
    return "".join(out)


res = {}
for f in ("front", "back"):
    i = load(f)
    h = i.shape[1] // 2
    for g, d in G.items():
        if f not in d:
            continue
        m = np.isin(i, cells(d[f])).astype(np.uint8)
        iou = (m[:, :h] & m[:, ::-1][:, :h]).sum() / max(
            (m[:, :h] | m[:, ::-1][:, :h]).sum(), 1
        )
        m[:, h:] = 0
        n_, l_, t_, _ = cv2.connectedComponentsWithStats(m)
        big = t_[1:, 4].max()
        m = np.isin(l_, [k for k in range(1, n_) if t_[k, 4] > 0.12 * big]).astype(
            np.uint8
        )
        res.setdefault(g, {})[f] = path(m)
        print(g, f, "%.3f" % iou, res[g][f].count("M"), len(res[g][f]))
json.dump(res, open("paths.json", "w"), indent=1)

p = Path(__file__).resolve().parents[1] / "static/atlas.js"
s = open(p).read()
d = res
i = s.index("export const anatomy")
j = s.index("const width = 887")
blk = s[i:j]
heads = re.findall(r'id: "([^"]+)",\s*name: "([^"]+)"', blk)
out = 'export const anatomy = [\n  { id: "other", name: "Other regions" },\n'
for g, n in heads:
    if g == "other":
        continue
    out += '  {\n    id: "%s",\n    name: "%s",\n' % (g, n)
    for f in ("front", "back"):
        if f in d[g]:
            out += '    %s:\n      "%s",\n' % (f, d[g][f])
    out += "  },\n"
out += "];\n\n"
s = s[:i] + out + s[j:]
s = s.replace(
    "// Each contour uses its own illustration's native pixel coordinates.",
    "// Contours are traced from region renders of the same 3D figure as the artwork.\n// See ../artwork. Units are the 887 by 1774 frame shared by both views.",
)
s = s.replace(
    "`translate(${2 * (group.axis ?? 443)} 0) scale(-1 1)`",
    "`translate(${width} 0) scale(-1 1)`",
)
open(p, "w").write(s)
