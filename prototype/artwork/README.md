# Muscle map artwork

These scripts make `static/anterior.webp`, `static/posterior.webp` and the contours in `static/atlas.js`. The muscles and head come from human-muscle-rig, which adapts BodyParts3D. The hands and feet come from Tenset. See the [credits](../static/credits.txt).

You need:

- `full.meshopt.glb`, `lite.meshopt.glb` and `human-muscle-rig.json` from [human-muscle-rig 1.2.0](https://github.com/robin38n/human-muscle-rig), saved in an empty scratch folder
- a [Tenset checkout at 1b6b6b0](https://github.com/vladokuskov/tenset/tree/1b6b6b046a91b71f819d3a78652b57800d68b792) and meshoptimizer 0.23.0 for `export.mjs`
- `@gltf-transform/core`, `extensions` and `functions` 4.5.1 with meshoptimizer 1.3.0 for `unpack.mjs`, installed where Node can find them from this directory
- Python 3.13 with bpy 5.3.1, numpy, scipy, scikit-image, opencv-python-headless and pillow

The app itself needs none of these. Run everything from the scratch folder, with `ART` as the path to this directory:

```sh
node $ART/export.mjs /path/to/tenset /path/to/node_modules/meshoptimizer tenset
node $ART/unpack.mjs
python $ART/pose.py
python $ART/mirror.py
python $ART/core.py             # solid body that fills the gaps between muscles
python $ART/figure.py           # proportions, smoothing, abs, hands and feet
python $ART/render.py           # lit figure, clay-front.png and clay-back.png
python $ART/render.py pass=ids  # structure numbers, ids-front.png and ids-back.png
python $ART/style_clay.py       # art-clay-front.webp and art-clay-back.webp
python $ART/trace.py            # updates atlas.js
```

Copy the two clay files to `static/anterior.webp` and `static/posterior.webp`. `style_flat.py` draws a flat version from the same renders. `figure.py` also accepts `det=balanced` or `det=every` for more separate muscles, and `head=face` or `head=hair`. Each contour is traced on one side of the body and mirrored by `atlas.js`.
