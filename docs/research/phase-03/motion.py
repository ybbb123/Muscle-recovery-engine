"""Blender kinematic test only. Synthetic link lengths, path and timing in SI."""
import json
import math
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Vector

folder = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
glb = str(folder / "press.glb")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 73
scene.render.fps = 24
X, Z = Vector((1, 0, 0)), Vector((0, 0, 1))
dark, grey, joint = (.025, .032, .044), (.38, .47, .57), (.92, .27, .04)


def solid(name, color, radius=None, depth=None):
    if radius:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = name
    mat = bpy.data.materials.get(str(color)) or bpy.data.materials.new(str(color))
    mat.diffuse_color = (*color, 1)
    if mat.use_nodes:
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    obj.data.materials.append(mat)
    return obj


def point(obj, start, end):
    obj.location = (start+end)/2
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Z.rotation_difference((end-start).normalized())


pad = solid("incline", dark)
pad.dimensions = (.28, .92, .06)
pad.rotation_euler.x = math.pi/6
pad.location = (0, -.13, -.24)
cross = solid("shoulder-axis", grey, .017, .36)
point(cross, -.18*X, .18*X)
for sign, side in ((-1, "R"), (1, "L")):
    upper = solid("upper."+side, grey, .023, .30)
    lower = solid("lower."+side, grey, .018, .34)
    grip = solid("grip."+side, joint, .022, .24)
    plates = [solid("plate"+str(j)+"."+side, dark, .09, .065) for j in (0, 1)]
    shoulder = .18*sign*X
    outward = Vector((sign*.8, -.6, 0))
    for f in range(73):
        t = (1-math.cos(math.tau*f/72))/2
        theta = math.radians(89-84*t)
        tilt = math.radians(9*math.sin(math.pi*t))
        elbow = shoulder + .30*(math.sin(theta)*outward+math.cos(theta)*Z)
        hand = elbow + .34*(-math.sin(tilt)*outward+math.cos(tilt)*Z)
        point(upper, shoulder, elbow)
        point(lower, elbow, hand)
        point(grip, hand-.12*X, hand+.12*X)
        for p, offset in zip(plates, (-.105, .105)):
            point(p, hand+(offset-.0325)*X, hand+(offset+.0325)*X)
        for obj in [upper, lower, grip, *plates]:
            for key in ("location", "rotation_quaternion"):
                obj.keyframe_insert(data_path=key, frame=f+1)

bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_animation_mode="SCENE",
                          export_anim_scene_split_object=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
binary = Path(glb).read_bytes()
size = struct.unpack_from("<I", binary, 12)[0]
assert len(json.loads(binary[20:20+size])["animations"]) == 1
bpy.ops.import_scene.gltf(filepath=glb)


def ends(name, length):
    transform = scene.objects[name].matrix_world
    return [transform @ (sign*length/2*Z) for sign in (-1, 1)]


errors, gaps, positions = [], [], []
for frame in range(1, 74):
    scene.frame_set(frame)
    for side, sign in (("L", 1), ("R", -1)):
        a, b = ends("upper."+side, .30)
        c, d = ends("lower."+side, .34)
        grip = scene.objects["grip."+side].matrix_world.translation
        errors.extend([(a-sign*.18*X).length, (b-c).length, (d-grip).length])
        if side == "L":
            gaps.append(2*(grip.x-.1375))
            positions.append(grip.z)
            if frame in (1, 19, 37):
                # Horizontal distance to the vertical line of force, in m.
                print("frame", frame, "shoulder / elbow levers",
                      (grip-a).xy.length, (grip-c).xy.length)
print("max gap at joints", max(errors), "min bell spacing", min(gaps),
      "vertical travel", max(positions)-min(positions), flush=True)
assert max(errors) < 1e-5 and min(gaps) > 0 and max(positions)-min(positions) > .25
assert abs(positions[0]-positions[-1]) < 1e-5

scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.use_denoising = False
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y = 520, 520
scene.world = bpy.data.worlds.new("studio")
scene.world.color = (.65, .65, .65)
bpy.ops.object.camera_add(location=(1.1, -2.4, 1.45))
scene.camera = bpy.context.object
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 1.65
scene.camera.rotation_euler = (Vector((0, -.12, .1))-scene.camera.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.light_add(type="AREA", location=(0, -.4, 2))
bpy.context.object.data.energy = 130
for frame in (1, 19, 37):
    scene.frame_set(frame)
    scene.render.filepath = str(folder / f"rig{frame}.png")
    bpy.ops.render.render(write_still=True)
