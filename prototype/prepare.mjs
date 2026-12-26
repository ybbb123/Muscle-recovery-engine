// node prepare.mjs <Tenset directory> <meshoptimizer directory>
import fs from "node:fs";
import path from "node:path";
import { readModel } from "../docs/research/phase-03/visuals/render/rig.mjs";
const [, , source, decoder] = process.argv;
const { MeshoptDecoder } = await import(
  path.resolve(decoder, "index.module.js")
);
await MeshoptDecoder.ready;
const models = path.join(source, "public/models");
const { parts } = readModel(
  fs.readFileSync(path.join(models, "body.glb")),
  MeshoptDecoder,
);
const blocks = [];
for (const [material, name] of ["body", "eyes", "hair", "shorts"].entries()) {
  const { coords, faces, welded, count, uv } = parts[name];
  const normals = new Float32Array(coords.length);
  for (let j = 0; j < faces.length; j += 3) {
    const [a, b, c] = faces.slice(j, j + 3).map((i) => 3 * i);
    for (let k = 0; k < 3; k++) {
      const u = (k + 1) % 3,
        v = (k + 2) % 3;
      const n =
        (coords[b + u] - coords[a + u]) * (coords[c + v] - coords[a + v]) -
        (coords[b + v] - coords[a + v]) * (coords[c + u] - coords[a + u]);
      for (const i of [a, b, c]) normals[3 * welded[i / 3] + k] += n;
    }
  }
  const vertices = new Float32Array(count * 9);
  for (let i = 0; i < count; i++) {
    const j = welded[i] * 3;
    const normal = normals.slice(j, j + 3);
    const length = Math.hypot(...normal) || 1;
    vertices.set(
      [
        ...coords.slice(i * 3, i * 3 + 3),
        ...normal.map((x) => x / length),
        uv?.[2 * i] ?? 0,
        uv?.[2 * i + 1] ?? 0,
        material,
      ],
      9 * i,
    );
  }
  blocks.push(
    new Uint32Array([vertices.length, faces.length]),
    vertices,
    faces,
  );
}
fs.writeFileSync(
  "static/body.bin",
  Buffer.concat(blocks.map((b) => Buffer.from(b.buffer))),
);
for (const file of [
  "atlas-regions.webp",
  "atlas-relief.webp",
  "atlas-fibre.webp",
])
  fs.copyFileSync(path.join(models, file), "static/" + file);
