# Moving clay figure

These scripts fit the [clay figure](../README.md) to Tenset's skeleton and pack every movement for the app. The app draws them live in `static/clay.js`, so a colour change needs no new files except the still pictures.

| File in `static/` | What it holds |
| --- | --- |
| `clay.bin` | The figure: points, bone weights, corrective shapes and muscle areas |
| `kit.bin` | 392 equipment shapes |
| `move-<id>.bin` | One movement: bone turns, equipment positions and the camera |
| `move-<id>.webp` | The still picture for the library |
| `moves.json` | Exercises that can move, with Tenset's muscle groups where the app has no roles |

You need everything in the [figure's list](../README.md), plus trimesh, embreex and fast-simplification for Python, and esbuild and Playwright for Node. Run from one scratch folder. `EX` is the path to this directory, `TENSET` the Tenset checkout at 1b6b6b0 with its packages installed, and `FIGURE` the folder where `figure.py` wrote `fig.npz`.

```sh
export TENSET=/path/to/tenset FIGURE=/path/to/figure/folder
node $EX/bundle.mjs $TENSET && node dump.js $TENSET dump   # skeleton, movements and equipment
python $EX/joints.py            # the figure's joints
python $EX/lod.py 5e-6          # lighter figure
python $EX/bind.py              # fit it to Tenset's rest pose
python $EX/model.py             # add the inner body, hands and feet
python $EX/labels.py            # muscle areas
python $EX/cull.py              # drop what can never be seen
python $EX/mend.py              # inner thighs, hips and pinholes
python $EX/roles.py             # muscles to colour
python $EX/camera.py            # optional: choose cameras again (cams0.json), then replace cams.json here
python $EX/export.py 240000 web/clay.bin
python $EX/pack.py web          # kit.bin, move-*.bin and moves.json
```

Copy `web/` to `static/`. Then `node $EX/posters.mjs <static> <out> 0 1` draws the still pictures as PNG. Save them as WebP, quality 82.
