import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dequantize } from "@gltf-transform/functions";
import { MeshoptDecoder } from "meshoptimizer";
await MeshoptDecoder.ready;
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.decoder": MeshoptDecoder });
// Unpacks full.meshopt.glb and lite.meshopt.glb in the current folder for Blender.
for (const n of ["full", "lite"]) {
  const d = await io.read(n + ".meshopt.glb");
  await d.transform(dequantize());
  for (const a of d.getRoot().listAnimations()) a.dispose();
  for (const e of d.getRoot().listExtensionsUsed())
    if (/meshopt|quantiz/.test(e.extensionName)) e.dispose();
  await io.write(n + ".glb", d);
  console.log(n);
}
