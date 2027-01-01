"""Step 1. Pose the muscle model and keep the muscles plus a smooth head. Writes raw0.npz."""

import json
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

cfg = dict(a.split("=") for a in sys.argv[1:])
meta = json.load(open("human-muscle-rig.json"))
name = {s["cell"]: s["id"] for s in meta["structures"]}
COV = {p["cell"]: p["covering"] for p in meta["patches"]}
name.update(COV)
id2 = {v: k for k, v in ((s["cell"], s["id"]) for s in meta["structures"])}
J = {j["name"]: j for j in meta["joints"]}
base = lambda c: (
    name.get(c, "").rsplit("_", 1)[0]
    if name.get(c, "")[-2:] in ("_r", "_l")
    else name.get(c, "")
)
P = {
    "upper_arm": {"abduction": float(cfg.get("abd", 8)), "rotation": 0},
    "forearm": {"flexion": float(cfg.get("elb", 12))},
    "radius": {},
    "thigh": {"abduction": float(cfg.get("leg", 3))},
}


def rot(jn):  # world rotation wanted for a joint from its named angles
    j = J[jn]
    b = jn[:-2]
    m = Matrix.Identity(3)
    for d, ax in j["dof"].items():
        a = P.get(b, {}).get(d, 0)
        m = m @ Matrix.Rotation(math.radians(a), 3, Vector(ax))
    return m


def mesh(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ob = next(
        o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 1000
    )
    Y = Matrix.Rotation(math.pi / 2, 3, "X")  # glTF (y up) to Blender axes
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        n = pb.name
        q = None
        if n[-2:] in ("_r", "_l") and n[:-2] in P:
            q = rot(n).to_quaternion()
        elif "_ease" in n:
            i = n.index("_ease")
            of = n[:i] + n[-2:]
            if of[:-2] in P:
                q = (
                    Matrix.Identity(3)
                    .to_quaternion()
                    .slerp(
                        rot(of).to_quaternion(),
                        J[n]["ease"]["share"] if "ease" in J.get(n, {}) else 0.5,
                    )
                )
        if q is None:
            continue
        R = Y @ q.to_matrix() @ Y.inverted()
        rest = pb.bone.matrix_local.to_3x3().normalized()
        pb.rotation_quaternion = (rest.inverted() @ R @ rest).to_quaternion()
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    M = np.array(ev.matrix_world)
    v = v @ M[:3, :3].T + M[:3, 3]
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", t)
    t = t.reshape(-1, 3)
    l = np.empty(len(t) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", l)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    return v, t, (uv.reshape(-1, 2)[l.reshape(-1, 3)[:, 0], 0] * 512).astype(int)


vf, tf, cf = mesh("full.glb")
vl, tl, cl = mesh("lite.glb")
drop = lambda b: (
    b
    in (
        "skull",
        "mandible",
        "upper_teeth",
        "lower_teeth",
        "hand_bones",
        "foot_bones",
        "hyoid_bone",
        "eyeball",
        "iris",
        "pupil",
    )
    or b.endswith(("_hand", "_foot"))
    or b
    in (
        "thenar_muscles",
        "hypothenar_muscles",
        "adductor_pollicis",
        "abductor_hallucis",
        "flexor_digitorum_brevis",
        "little_toe_muscles",
        "flexor_hallucis_brevis",
        "adductor_hallucis",
        "extensor_hallucis_brevis",
        "extensor_digitorum_brevis",
        "quadratus_plantae",
        "plantar_aponeurosis",
        "long_plantar_ligament",
    )
)
kf = np.array([c in name and not drop(base(c)) for c in cf])
kl = np.array([base(c) in ("hand", "foot") for c in cl])
V = np.vstack([vf, vl])
T = np.vstack([tf[kf], tl[kl] + len(vf)])
C = np.concatenate([cf[kf], cl[kl]])
used = np.unique(T)
re = np.full(len(V), -1)
re[used] = np.arange(len(used))
V = V[used]
T = re[T]
print("box", V.min(0), V.max(0), len(T))
C = np.array([id2[name[c]] for c in C.tolist()])
np.savez("raw0.npz", V=V, T=T, C=C)
