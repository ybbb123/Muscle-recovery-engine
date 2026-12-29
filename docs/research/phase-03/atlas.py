"""Blender batch trial. Adapted render of BodyParts3D, © The Database Center
for Life Science licensed under CC Attribution 4.0 International.
https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html
"""
import csv
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import bpy
from mathutils import Vector

folder = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
press = json.loads(Path(__file__).with_name("press.json").read_text())
targets = {concept: (link["display"], side) for link in press["links"]
           for pair in link["regions"].values() for side, concept in pair.items()}
assert len(targets) == 14
table = folder / "elems"
assert hashlib.sha256(table.read_bytes()).hexdigest() == "a3de74423f943b0d724ae8f59b3a817f87c423a544f8db98113b1980817cbeaf"
context = {"FMA5018", "FMA5022", "FMA10474", "FMA85453", "FMA32558", "FMA45729"}
elements = set()
lookup = {}
with table.open() as stream:
    for concept, name, element in csv.reader(stream, delimiter="\t"):
        if concept in context:
            elements.add(element)
        if concept in targets:
            assert element not in lookup and concept not in lookup.values()
            lookup[element] = concept
assert set(lookup.values()) == targets.keys()
subset = "--targets-only" in sys.argv[sys.argv.index("--") + 2:]
if subset:
    pins = json.loads((Path(__file__).resolve().parents[1] / "audit/meshes.json").read_text())
    if set(pins) != set(lookup):
        raise ValueError("Target mapping changed")
    elements = set(lookup)
else:
    elements.update(lookup)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.use_denoising = False
scene.render.resolution_percentage = 100
scene.render.resolution_x, scene.render.resolution_y = 1200, 1500
scene.render.film_transparent = True
scene.render.filepath = str(folder / ("targets.png" if subset else "atlas.png"))
scene.world = bpy.data.worlds.new("studio")
scene.world.color = (.45, .45, .45)

materials = {}
for role, rgb in {"primary": (.95, .055, .012), "secondary": (1, .38, .045),
                  "context": (.49, .52, .56)}.items():
    mat = bpy.data.materials.new(role)
    mat.diffuse_color = (*rgb, 1)
    if mat.use_nodes:
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    materials[role] = mat

archive = folder / ("selected.zip" if subset else "isa.zip")
if not subset and hashlib.sha256(archive.read_bytes()).hexdigest() != "ac7d9ab0b3d75b4c75445f0f39e3782f309bbb321d2191f449773107ae504793":
    raise ValueError("Atlas source changed")
with ZipFile(archive) as meshes:
    for element in sorted(elements):
        obj = meshes.read(f"isa_BP3D_4.0_obj_99/{element}.obj")
        if subset and hashlib.sha256(obj).hexdigest() != pins[element]:
            raise ValueError(f"Changed target mesh {element}")
        verts, faces = [], []
        for line in obj.splitlines():
            if line.startswith(b"v "):
                verts.append(tuple(float(v)/1000 for v in line.split()[1:]))
            elif line.startswith(b"f "):
                faces.append(tuple(int(v.split(b"/")[0])-1 for v in line.split()[1:]))
        role = "context"
        if element in lookup:
            concept = lookup[element]
            role, side = targets[concept]
            assert f"Concept ID : {concept}\n".encode() in obj
            assert all((p[0] < 0) == (side == "R") for p in verts)
            print(concept, element, len(faces), role, flush=True)
        mesh = bpy.data.meshes.new(element)
        mesh.from_pydata(verts, [], faces)
        mesh.polygons.foreach_set("use_smooth", [True]*len(faces))
        mesh.materials.append(materials[role])
        for sign in (-1, 1):
            item = bpy.data.objects.new(element, mesh)
            item.location.x = sign * .34
            item.rotation_euler.z = 0 if sign < 0 else 3.14159265
            scene.collection.objects.link(item)

print("Meshes", len(elements), "faces per view", sum(len(m.polygons) for m in bpy.data.meshes))
target = Vector((0, 0, .76))
bpy.ops.object.camera_add(location=(0, -4, .76))
scene.camera = bpy.context.object
scene.camera.rotation_euler = (target-scene.camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 1.84
for location, power in [((-.9, -1.6, 2.7), 90), ((1, .6, 2.3), 110)]:
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.rotation_euler = (target-light.location).to_track_quat("-Z", "Y").to_euler()
    light.data.energy, light.data.size = power, 1.2
bpy.ops.render.render(write_still=True)
