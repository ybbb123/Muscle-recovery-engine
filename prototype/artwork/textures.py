"""python textures.py <work directory>. Relief and shade maps for render.py."""

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

W = sys.argv[1]
P = str(Path(__file__).parents[1] / "static/atlas-%s.webp")
rd = lambda n: np.asarray(Image.open(P % n).convert("RGB"))[..., 0].astype(np.float32)
G = lambda x, k: cv2.GaussianBlur(x.astype(np.float32), (0, 0), k)
s = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
ids = rd("regions").astype(int)
r = rd("relief") / 255
f = (rd("fibre") - 128) / 127
# thin seams wherever two muscle heads meet, so every head reads as its own form
e = np.zeros_like(r)
for ax in (0, 1):
    q = np.roll(ids, 1, ax)
    e[(q != ids) & (q > 0) & (ids > 0)] = 1
seam = np.clip(G(e, 2.2) * 4.2, 0, 1)
wide = np.clip(G(e, 7) * 9, 0, 1)
h = G(r, 1.8) * (1 - 0.42 * wide) - 0.10 * seam
m = s(0.02, 0.16, r)
d = cv2.distanceTransform((m < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
crease = np.exp(-((d / 5.0) ** 2)) * (1 - s(0.10, 0.34, r))
a = 0.50 * (1 - m) + (0.51 + 0.21 * s(0.1, 0.6, r)) * m
a *= 1 - 0.52 * np.clip(crease, 0, 1)
a *= 1 - 0.5 * seam
a *= 1 + 0.22 * f * m
cv2.imwrite(f"{W}/relief.tif", (h + 0.12).astype(np.float32))
cv2.imwrite(f"{W}/albedo.tif", G(a, 0.7))
