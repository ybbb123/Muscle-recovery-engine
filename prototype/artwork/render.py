"""Pose the CC BY body and render it front and back with Blender Cycles.

python render.py <work directory> [ids=1] [height=2660] [samples=32] [faces=front,back]
"""

import json
import math
import os
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

W = sys.argv[1]
MAPS = Path(__file__).resolve().parents[1] / "static"
cfg = dict(a.split("=") for a in sys.argv[2:])
# Flat region numbers for trace.py instead of the lit figure.
IDS = cfg.get("ids") == "1"
# trace.py expects region renders at twice the 1774 unit frame.
H = 3548 if IDS else int(cfg.get("height", 2660))
SAMPLES = int(cfg.get("samples", 32))
ARM = 22  # degrees that each arm is lowered from the source pose
T = {
    "coords": np.float32,
    "uv": np.float32,
    "weights": np.float32,
    "faces": np.uint32,
    "joints": np.uint8,
    "welded": np.uint32,
}


def load(p, a, n):
    return np.fromfile(f"{W}/{p}.{a}", T[a]).reshape(-1, n)


meta = json.load(open(f"{W}/rig.json"))
nodes = meta["nodes"]
parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}


def world(i):
    n = nodes[i]
    q = n.get("r", [0, 0, 0, 1])
    m = Matrix.LocRotScale(
        Vector(n.get("t", [0, 0, 0])),
        Quaternion((q[3], *q[:3])),
        Vector(n.get("s", [1, 1, 1])),
    )
    return world(parent[i]) @ m if i in parent else m


heads = {k: world(j) for k, j in zip(meta["keys"], meta["joints"])}
local = {}


def bend(name, axis, deg):
    p = heads[name].translation
    local[name] = (
        Matrix.Translation(p)
        @ Matrix.Rotation(math.radians(deg), 4, axis)
        @ Matrix.Translation(-p)
    )


for s, sg in (("L", 1), ("R", -1)):
    bend("shoulder01_" + s, "Z", -sg * ARM * 0.3)
    bend("upperarm01_" + s, "Z", -sg * ARM * 0.7)
joint_index = {j: k for k, j in zip(meta["keys"], meta["joints"])}


def chain(j):
    m = local.get(joint_index.get(j), Matrix.Identity(4))
    return chain(parent[j]) @ m if j in parent else m


mats = np.array([chain(j) for j in meta["joints"]])


def skin(p):
    c = load(p, "coords", 3)
    w = load(p, "weights", 4)
    w = w / w.sum(1, keepdims=True)
    J = load(p, "joints", 4)
    m = np.einsum("nk,nkij->nij", w, mats[J])
    return np.einsum("nij,nj->ni", m[:, :3, :3], c) + m[:, :3, 3]


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def image(path, data=True, interp="Cubic"):
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = "Non-Color" if data else "sRGB"
    return im


objs = {}


def build(p):
    v = skin(p)
    weld = load(p, "welded", 1)[:, 0]
    f = load(p, "faces", 3)
    used, inv = np.unique(weld, return_inverse=True)
    f2 = inv[f]
    ok = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2])
    f, f2 = f[ok], f2[ok]
    v = v[used][:, [0, 2, 1]] * [1, -1, 1]
    me = bpy.data.meshes.new(p)
    me.from_pydata(v.tolist(), [], f2.tolist())
    if os.path.exists(f"{W}/{p}.uv"):
        uv = load(p, "uv", 2)
        lay = me.uv_layers.new(name="uv")
        q = uv[f.reshape(-1)].copy()
        q[:, 1] = 1 - q[:, 1]
        lay.data.foreach_set("uv", q.astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update()
    o = bpy.data.objects.new(p, me)
    sc.collection.objects.link(o)
    objs[p] = o
    return o


parts = ["body", "eyes"]
for p in parts:
    o = build(p)
    if p == "body":
        s = o.modifiers.new("s", "SUBSURF")
        s.levels = s.render_levels = 2
m, N, L = mat("skin")
b = N["Principled BSDF"]
outn = N["Material Output"]


def tex(path, interp="Cubic"):
    t = N.new("ShaderNodeTexImage")
    t.image = image(path)
    t.interpolation = interp
    return t


rel = tex(f"{W}/relief.tif")
fib = tex(f"{MAPS}/atlas-fibre.webp")
if IDS:
    ids = tex(f"{MAPS}/atlas-regions.webp", "Closest")
    e = N.new("ShaderNodeEmission")
    L.new(ids.outputs[0], e.inputs[0])
    L.new(e.outputs[0], outn.inputs[0])
else:
    alb = tex(f"{W}/albedo.tif")
    L.new(alb.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    b.inputs["Specular IOR Level"].default_value = 0.45
    bump = N.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.002
    bump.inputs["Strength"].default_value = 0.5
    L.new(fib.outputs[0], bump.inputs["Height"])
    L.new(bump.outputs[0], b.inputs["Normal"])
d = N.new("ShaderNodeDisplacement")
d.inputs["Midlevel"].default_value = 0
d.inputs["Scale"].default_value = 0.017
L.new(rel.outputs[0], d.inputs["Height"])
L.new(d.outputs[0], outn.inputs["Displacement"])
m.displacement_method = "BOTH"
objs["body"].data.materials.append(m)


def plain(name, col, rough):
    m, N, L = mat(name)
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    if IDS:
        e = N.new("ShaderNodeEmission")
        e.inputs[0].default_value = (0, 0, 0, 1)
        L.new(e.outputs[0], N["Material Output"].inputs[0])
    objs[name].data.materials.append(m)


plain("eyes", (0.7, 0.7, 0.7), 0.2)
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.93, 0.96, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.16
rig = bpy.data.objects.new("rig", None)
sc.collection.objects.link(rig)


def area(loc, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new("l", "AREA")
    l.size = size
    l.energy = power
    l.color = col
    o = bpy.data.objects.new("l", l)
    sc.collection.objects.link(o)
    o.location = loc
    o.parent = rig
    o.rotation_euler = (
        (Vector((0, 0, 1.0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    )


area((-1.5, -1.9, 3.3), 0.7, 90)
area((2.2, -2.6, 1.7), 1.6, 9)
area((2.2, 1.2, 2.2), 0.8, 60, (0.86, 0.93, 1))
area((-2.4, 1.3, 1.5), 0.8, 40, (0.86, 0.93, 1))
cam = bpy.data.cameras.new("c")
cam.type = "ORTHO"
cam.ortho_scale = 1.87
co = bpy.data.objects.new("c", cam)
sc.collection.objects.link(co)
sc.camera = co
sc.render.engine = "CYCLES"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = not IDS
sc.render.dither_intensity = 0
sc.render.film_transparent = True
sc.render.resolution_y = H
sc.render.resolution_x = H // 2
sc.view_settings.view_transform = "Raw" if IDS else "Standard"
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.color_depth = "8" if IDS else "16"
if IDS:
    sc.cycles.samples = 1
    sc.cycles.pixel_filter_type = "BOX"
    sc.cycles.filter_width = 0.01
zc = 0.915
for face in cfg.get("faces", "front,back").split(","):
    k = 1 if face == "front" else -1
    co.location = (0, -5 * k, zc)
    co.rotation_euler = (math.pi / 2, 0, 0 if k == 1 else math.pi)
    rig.rotation_euler = (0, 0, 0 if k == 1 else math.pi)
    sc.render.filepath = f"{W}/{'ids' if IDS else 'art'}-{face}.png"
    bpy.ops.render.render(write_still=True)
