# Muscle map artwork

These scripts make `static/anterior.webp`, `static/posterior.webp` and the contours in `static/atlas.js`. The body and its maps come from Tenset, MakeHuman and BodyParts3D. See the [credits](../static/credits.txt).

You need a [Tenset checkout at 1b6b6b0](https://github.com/vladokuskov/tenset/tree/1b6b6b046a91b71f819d3a78652b57800d68b792), meshoptimizer 0.23.0, and Python 3.13 with bpy 5.3.1, numpy, scipy, opencv-python-headless and pillow. The app itself needs none of these. Run from this directory with a scratch folder as `WORK`:

```sh
node export.mjs /path/to/tenset /path/to/node_modules/meshoptimizer WORK
python textures.py WORK
python render.py WORK          # lit figure, art-front.png and art-back.png
python render.py WORK ids=1    # region numbers, ids-front.png and ids-back.png
python trace.py WORK           # writes the WebP files and updates atlas.js
```

Render one view at a time with `faces=front` or `faces=back` if memory is short. Each contour is traced on one side of the body and mirrored by `atlas.js`.
