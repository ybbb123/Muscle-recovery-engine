"""Step 5. Render fig.npz front and back: the lit clay figure, or structure numbers with pass=ids."""

import math
import sys

import bpy
import numpy as np
import scipy.sparse as sp
from mathutils import Vector

cfg = dict(a.split("=") for a in sys.argv[1:])
H = int(cfg.get("h", 3548 if cfg.get("pass") == "ids" else 2660))
N = int(cfg.get("s", 16))
IT = int(cfg.get("it", 0))
PASS = cfg.get("pass", "clay")
out = cfg.get("out", PASS)
d = np.load(cfg.get("fig", "fig.npz"))
v = d["v"].astype(np.float64)
q = d["q"]
ids = d["ids"]
n = len(v)
e = np.vstack([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]])
e = e[e[:, 0] != e[:, 1]]
A = sp.coo_matrix(
    (np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)
).tocsr()
A.data[:] = 1
D = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A


def smooth(v, k, lam=0.6, mu=-0.62):
    for _ in range(k):
        v = v + lam * (D @ v - v)
        v = v + mu * (D @ v - v)
    return v


v = smooth(v, IT)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
t3 = q[:, :3].astype(np.int32)
me = bpy.data.meshes.new("b")
me.vertices.add(n)
me.vertices.foreach_set("co", v.astype(np.float32).ravel())
me.loops.add(t3.size)
me.loops.foreach_set("vertex_index", t3.ravel())
me.polygons.add(len(t3))
me.polygons.foreach_set("loop_start", np.arange(0, t3.size, 3, dtype=np.int32))
me.update(calc_edges=True)
me.polygons.foreach_set("use_smooth", np.ones(len(t3), bool))
o = bpy.data.objects.new("b", me)
sc.collection.objects.link(o)
at = me.color_attributes.new("id", "FLOAT_COLOR", "POINT")
c = np.zeros((n, 4), np.float32)
c[:, 0] = (ids & 255) / 255
c[:, 1] = (ids >> 8) / 255
c[:, 3] = 1
at.data.foreach_set("color", c.ravel())
m = bpy.data.materials.new("m")
m.use_nodes = True
T = m.node_tree
b = T.nodes["Principled BSDF"]
me.materials.append(m)
if PASS == "ids":
    a = T.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "id"
    em = T.nodes.new("ShaderNodeEmission")
    T.links.new(a.outputs[0], em.inputs[0])
    T.links.new(em.outputs[0], T.nodes["Material Output"].inputs[0])
else:
    b.inputs["Base Color"].default_value = (0.74, 0.665, 0.60, 1)
    hh = me.color_attributes.new("hue", "FLOAT_COLOR", "POINT")
    hcol = np.tile(np.float32([0.74, 0.665, 0.60, 1]), (n, 1))
    hcol[ids == 511] = [0.20, 0.165, 0.145, 1]
    hh.data.foreach_set("color", hcol.ravel())
    a = T.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "hue"
    T.links.new(a.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Specular IOR Level"].default_value = 0.3
    b.inputs["Subsurface Weight"].default_value = 0.12
    b.inputs["Subsurface Scale"].default_value = 0.01
    b.inputs["Subsurface Radius"].default_value = (1, 0.7, 0.5)
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
g = w.node_tree.nodes["Background"]
g.inputs[0].default_value = (0.94, 0.96, 1, 1)
g.inputs[1].default_value = float(cfg.get("amb", 0.3))
R = bpy.data.objects.new("R", None)
sc.collection.objects.link(R)


def area(loc, size, p, col=(1, 1, 1)):
    l = bpy.data.lights.new("l", "AREA")
    l.size = size
    l.energy = p
    l.color = col
    x = bpy.data.objects.new("l", l)
    sc.collection.objects.link(x)
    x.location = loc
    x.parent = R
    x.rotation_euler = (
        (Vector((0, 0, 0.95)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    )


k_ = float(cfg.get("key", 88))
area((-1.5, -2.2, 2.9), 1.1, k_, (1, 0.98, 0.95))
area((2.4, -2.2, 1.5), 1.8, 7, (0.93, 0.96, 1))
area((1.9, 1.6, 2.0), 1, 38)
area((-2.1, 1.6, 1.7), 1, 30)
cam = bpy.data.cameras.new("c")
cam.type = "ORTHO"
cam.ortho_scale = 1.78
co = bpy.data.objects.new("c", cam)
sc.collection.objects.link(co)
sc.camera = co
if cfg.get("sub"):
    mo = o.modifiers.new("s", "SUBSURF")
    mo.render_levels = mo.levels = int(cfg["sub"])
sc.render.engine = "CYCLES"
sc.cycles.samples = 1 if PASS == "ids" else N
sc.cycles.use_denoising = PASS != "ids"
sc.render.dither_intensity = 0
sc.render.film_transparent = True
sc.render.resolution_x = H // 2
sc.render.resolution_y = H
if PASS == "ids":
    sc.cycles.pixel_filter_type = "BOX"
    sc.cycles.filter_width = 0.01
sc.view_settings.view_transform = "Raw" if PASS == "ids" else "Standard"
I = sc.render.image_settings
I.file_format = "PNG"
I.color_mode = "RGBA"
I.color_depth = "8" if PASS == "ids" else "16"
if cfg.get("crop"):
    sc.render.use_border = sc.render.use_crop_to_border = True
    (
        sc.render.border_min_x,
        sc.render.border_max_x,
        sc.render.border_min_y,
        sc.render.border_max_y,
    ) = map(float, cfg["crop"].split(","))
for f in cfg.get("faces", "front,back").split(","):
    k = 1 if f == "front" else -1
    co.location = (0, -5 * k, 0.785)
    co.rotation_euler = (math.pi / 2, 0, 0 if k == 1 else math.pi)
    R.rotation_euler = (0, 0, 0 if k == 1 else math.pi)
    sc.render.filepath = f"{out}-{f}.png"
    bpy.ops.render.render(write_still=True)
