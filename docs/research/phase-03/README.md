# Phase 3 experiment log

[Interpretation and evidence](../phase-03-biomechanics-and-anatomy.md). These are disposable research probes, with no engine dependency. Run from this directory in Bash, without Python optimisation (the checks use assertions). Use a fresh local folder outside the repository. Review the linked terms before fetching. No account, API key, personal record or human motion download is needed.

## Sources and credits

- [BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [files](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html). The press crosswalk uses their IS-A table. The atlas render and `regions.jpg` select structures, smooth, mirror the viewing direction by rotating a duplicate, colour, light and crop. Preserve this credit with extracted material. No endorsement implied.
- [Arm26 model](https://github.com/opensim-org/opensim-models/blob/d9b05d470b1a481c222372c85b75772faf8f7792/Models/Arm26/arm26.osim), OpenSim Development Team (Reinbolt, Seth, Habib, Hamner), adapted from Kate Holzbaur, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) per embedded credits. Unmodified external input. Results in the report are computed from it.
- [Free Exercise DB](https://github.com/yuhonas/free-exercise-db/tree/1970b4a8326c2e2f65d289aca7f9b7420fddf48e), JSON only, Unlicense. The linkage and its timing are original synthetic geometry. No Hevy pixels, animation or workout data used as inputs.

## Reproduction

Tested on Linux, Python 3.12.14, NumPy 2.5.5, OpenSim Python 4.6 build 4.6-2026-06-22-85aaf64, Blender 4.3.2 with glTF add-on and CPU Cycles. The first probe alone needs just NumPy. The Blender scripts use Blender's own Python. No GUI required.

```bash
set -eu
out=$(mktemp -d)
echo "$out"
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install numpy==2.5.5 opensim==4.6
"$py" probe.py
raw=https://raw.githubusercontent.com
curl -fLsS "$raw/yuhonas/free-exercise-db/1970b4a8326c2e2f65d289aca7f9b7420fddf48e/dist/exercises.json" -o "$out/fed"
curl -fLsS "$raw/opensim-org/opensim-models/d9b05d470b1a481c222372c85b75772faf8f7792/Models/Arm26/arm26.osim" -o "$out/arm26.osim"
for h in 1e-3 1e-4 1e-5 1e-6; do "$py" probe.py "$out" "$h"; done
base=https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST
curl -fLsS "$base/isa_element_parts.txt" -o "$out/elems"
curl -fLsS "$base/isa_BP3D_4.0_obj_99.zip" -o "$out/isa.zip"
for script in atlas motion; do
  blender -b -t 6 --factory-startup --python-exit-code 1 -P "$script.py" -- "$out"
done
# Optional report plates with ImageMagick
convert "$out/atlas.png" -crop 1200x560+0+232 +repage -background white -alpha remove -resize 960 -quality 92 "$out/regions.jpg"
convert "$out"/rig{1,19,37}.png +append -background white -alpha remove -resize 960 -quality 92 "$out/linkage.jpg"
```

The exact SHA-256 pins are in [probe.py](probe.py) and [atlas.py](atlas.py). LATEST is mutable. On mismatch, stop and review the edition, terms and mappings. OBJ headers identify compatibility 4.0 and FMA 3.0 is_a. The ZIP was 142,717,267 bytes. No ZIP extraction to disk. Expect missing VTP display warnings on the numerical model, no OpenSim visualisation. Blender lacked OpenImageDenoise and Draco here, so use uncompressed export and denoising off. An extension-cache write warning did not prevent output. Compare structure and numerical tolerances across systems, not pixel hashes.

**Inspect** `atlas.png` for anatomical right on viewer left in front view, mirrored screen position on back view, same IDs, occlusion and crop. Inspect `rig1.png`, `rig19.png`, `rig37.png` and scrub `press.glb` for a single synchronized rep. The rig test checks one clip, endpoint travel, joint closure and lateral clearance at sample frames. It assumes the authored radii, lengths, orientations and symmetry. It does not check mesh collision, subframes, a human skeleton or a browser runtime. A passed test has no physiological meaning.
