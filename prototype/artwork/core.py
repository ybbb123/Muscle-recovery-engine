"""Step 3. Closed inner body just under the muscle surfaces, so gaps between muscles show clay instead of daylight."""

import numpy as np
from scipy import ndimage as nd
from skimage.measure import marching_cubes

h = 0.003
r = 0.0105
z = np.load("raw.npz")
V, T = z["V"], z["T"]
lo = V.min(0) - 0.03
dim = np.ceil((V.max(0) + 0.03 - lo) / h).astype(int)
rng = np.random.default_rng(1)
P = V[T]
ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
k = np.maximum(1, np.ceil(ar / (h * h) * 5)).astype(int)
idx = np.repeat(np.arange(len(T)), k)
a = rng.random((len(idx), 2))
f = a.sum(1) > 1
a[f] = 1 - a[f]
s = P[idx, 0] + a[:, :1] * (P[idx, 1] - P[idx, 0]) + a[:, 1:] * (P[idx, 2] - P[idx, 0])
i = ((s - lo) / h).astype(int)
occ = np.ones(dim, bool)
occ[i[:, 0], i[:, 1], i[:, 2]] = False
d = nd.distance_transform_edt(occ) * h
lab, _ = nd.label(d > r)
out = lab == lab[0, 0, 0]
body = np.stack([nd.binary_fill_holes(~out[:, :, k]) for k in range(out.shape[2])], 2)
out = ~body
din = nd.distance_transform_edt(~out) * h
f = nd.gaussian_filter((din - r - 0.0055).astype(np.float32), 1.2)
v, q, _, _ = marching_cubes(f, 0.0)
v = v * h + lo + h / 2
print(len(v))
np.savez("core.npz", v=v.astype(np.float32), t=q[:, ::-1].astype(np.int32))
