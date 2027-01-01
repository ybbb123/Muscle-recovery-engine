"""Grade the clay render: warmer light, slightly deeper creases, soft dark edge so it lifts off the panel."""

import cv2
import numpy as np
from PIL import Image

for f in ("front", "back"):
    x = cv2.imread(f"clay-{f}.png", -1).astype(np.float32) / 65535
    a = x[..., 3]
    c = x[..., 2::-1]
    B = lambda y, k: cv2.GaussianBlur(y, (0, 0), k)
    l = c.mean(2)
    w = np.maximum(B(a, x.shape[0] / 148), 0.02)
    hi = l - B(l * a, x.shape[0] / 148) / w
    w2 = np.maximum(B(a, 3), 0.02)
    fi = l - B(l * a, 3) / w2
    g = np.clip(l + 0.55 * np.where(hi < 0, hi, hi * 0.35) + 0.5 * fi, 0, 1)
    g = np.clip((g - 0.10) / 0.86, 0, 1) ** 1.02
    d = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    g *= 1 - 0.30 * np.exp(-d / (x.shape[0] / 830))
    dark, light = np.array([0.21, 0.16, 0.14]), np.array([1.0, 0.965, 0.93])
    r = dark + (light - dark) * g[..., None]
    Image.fromarray((np.dstack([r, a]).clip(0, 1) * 255).round().astype(np.uint8)).save(
        f"art-clay-{f}.webp", quality=92, method=4
    )
