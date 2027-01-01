// node export.mjs <Tenset directory> <meshoptimizer directory> <work directory>
// Unpacks the skinned body so Blender can pose it without a meshopt decoder.
import fs from "node:fs";
import path from "node:path";
import { readModel } from "../../docs/research/phase-03/visuals/render/rig.mjs";
const [, , source, decoder, work] = process.argv;
const { MeshoptDecoder } = await import(
  path.resolve(decoder, "index.module.js")
);
await MeshoptDecoder.ready;
const bytes = fs.readFileSync(path.join(source, "public/models/body.glb"));
const { keys, parts } = readModel(bytes, MeshoptDecoder);
const def = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
fs.mkdirSync(work, { recursive: true });
for (const name of ["body", "eyes"])
  for (const field of ["coords", "uv", "faces", "joints", "weights", "welded"]) {
    const a = parts[name][field];
    if (a)
      fs.writeFileSync(
        path.join(work, `${name}.${field}`),
        Buffer.from(a.buffer, a.byteOffset, a.byteLength),
      );
  }
fs.writeFileSync(
  path.join(work, "rig.json"),
  JSON.stringify({
    keys,
    joints: def.skins[0].joints,
    nodes: def.nodes.map((n) => ({
      children: n.children,
      t: n.translation,
      r: n.rotation,
      s: n.scale,
    })),
  }),
);
