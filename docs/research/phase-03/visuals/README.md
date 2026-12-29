# Free exercise media and 3D assets

Research snapshot · 16 December 2026 · [Phase 3](../../phase-03-biomechanics-and-anatomy.md) · [Media credits](CREDITS.txt)

**Start with [Tenset](https://github.com/vladokuskov/tenset/tree/1b6b6b046a91b71f819d3a78652b57800d68b792) for coverage. Re-render selected movements from its figure for closer art direction.** Its incline dumbbell press has a skinned athlete, two weights, an angled bench and a categorical muscle overlay. The source render is pale, the camera is on the opposite side and the weights converge early. The licence permits adaptations with attribution. This was the strongest combination of visual fit, editable geometry, actual exercise coverage and reuse terms I could verify.

[Original 52 KB loop](ten-original.mp4) · [Upstream poster](https://github.com/vladokuskov/tenset/blob/1b6b6b046a91b71f819d3a78652b57800d68b792/public/media/posters/102-6a488f129030.webp) · [Exercise record](https://github.com/vladokuskov/tenset/blob/1b6b6b046a91b71f819d3a78652b57800d68b792/data/exercises/102-incline-dumbbell-press.json) · [Motion data](https://github.com/vladokuskov/tenset/blob/1b6b6b046a91b71f819d3a78652b57800d68b792/src/features/figure/motion/baked/102-incline-dumbbell-press.json)

**Full-size studies** · [Lowered](incline-press.png) · [Midpoint](incline-press-mid.png) · [Raised](incline-press-top.png) · [Small still](review.png)

![Lowered position of the incline dumbbell press with orange upper chest, shoulder and triceps highlights.](review.png)

*New 3D study.* The figure and surface atlas are adapted from Tenset, Vladyslav Okuskov and BodyParts3D, © The Database Center for Life Science, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I changed the posing, timing, muscle relief, shading and camera and built new equipment. The lowered poster uses a closer view. The wider moving view keeps the weights and face visible through the press. See [credits](CREDITS.txt).

## What matched the reference

The visual target is a complete adult figure seen from above and towards the feet, a light uncluttered background, visible muscle separations, a dark grip assembly against a light metal frame, and limited warm accents. A useful demonstration also requires stable contact, a legible turnaround, no cropping throughout the repetition and rights to distribute the actual media. An attractive poster alone cannot establish those properties.

The nearest **visual** match was the Gym visual animation for exercise 0314, file `videos/0314-ns0SIbU.gif` in [Hasan Emir Yıldırım’s dataset](https://github.com/hasaneyldrm/exercises-dataset/tree/7455efae41b330c265e7cd4b78dfa848e7ce5ebd). Its face, equipment, lower pose and viewing direction are particularly close. The GIF has 12 frames in three seconds at 180 × 180. Some intermediate frames show overlapping silhouettes. I cannot establish who supplies Hevy. The [MIT media exception](https://github.com/hasaneyldrm/exercises-dataset/blob/7455efae41b330c265e7cd4b78dfa848e7ce5ebd/LICENSE) and [notice](https://github.com/hasaneyldrm/exercises-dataset/blob/7455efae41b330c265e7cd4b78dfa848e7ce5ebd/NOTICE.md) explicitly withhold a general media grant. The repository has separate written permission. The [vendor terms](https://gymvisual.com/content/3-terms-and-conditions-of-use) returned HTTP 403 on this run. Treat the file as **reference only**. Attribution, upscaling, public access and a copy in another repository do not establish reuse rights. No Gym visual or Hevy media is included.

### Catalogue audit

I matched the [manifest](https://github.com/vladokuskov/tenset/blob/1b6b6b046a91b71f819d3a78652b57800d68b792/public/media/manifest.json) to records, motion files, posters and videos by ID. I decoded every video to the last frame, checked its stream and frame count, opened the corresponding WebP, compared timing and calculated SHA-256. I inspected frames across the press and sampled overhead press, lateral raise, pull-up, cable row, squat, leg extension, lunge, kettlebell swing, calf raise, curl and crunch. Equipment and selective warm overlays read at small sizes. Several views hide some highlighted tissue. Technical checks covered the collection. Visual and coaching checks did not.

| Test | Observation at the pinned revision |
| --- | --- |
| Coverage | 300 exercise records, 298 linked MP4s, 298 motion files. Band Seated Hip Abduction and Frog Pump have no loop. No unlinked MP4s. |
| Decode | 32,909 frames, 18,060,607 video bytes, all H.264 at 480 × 480 and 30 fps. No frame-count failures or completely static clips in the luma check. |
| Duplicate | 297 distinct MP4 hashes. IDs 411 and 425 share a byte-identical clip for the walking and forward dumbbell lunges. Review the distinction before mapping either one. |
| Timing | ID 518 has 44 frames, about 1.467 s, versus 1.48 s in the motion file. This difference is below one frame. Use presentation timestamps for synchronisation. |
| Press | ID 102 has 111 frames in 3.7 s. The [original file](https://github.com/vladokuskov/tenset/blob/1b6b6b046a91b71f819d3a78652b57800d68b792/public/media/loops/102-6a488f129030.mp4) is unchanged here, SHA-256 `528e12fd9ea325b04b5fe094e0ca7260474266fa178c0a081c514fd986bf1654`. |

The record’s `qa.motion` says approved. Its `qa.note` describes bulk approval and flags a deep elbow fold. I computed the 3D angle between the shoulder-to-elbow and elbow-to-wrist vectors, where straight is 0°. At source frames 0, 36 and 60 I obtained about 13.1°, 92.5° and 143.5°. This checked the concern independently. The forearm and wrist depend on the rig’s conventions. The result is a measurement of the animation, with no inference about safe limits or the user’s technique.

### Alternatives checked

Searches covered GitHub projects and forks, upstream licences, exercise APIs, distributor previews and downloadable model listings. I followed the links to assets and their notices, separated code and metadata from media and compared actual views where available. An absent licence means reuse was not established in this review.

| Source and inspection | Reuse assessment and fit |
| --- | --- |
| [wger exercise 537](https://wger.de/api/v2/exerciseinfo/537/) · [video 200](https://wger.de/api/v2/video/200/) · [licence IDs](https://wger.de/api/v2/license/) | The Goulart video is 1,920 × 1,080, 821 frames, about 27.44 s. Real gym footage with cuts, no region overlay. CC BY-SA 4.0 is listed. Check likeness rights separately. Stills 105/106 are Everkinetic line drawings under BY-SA 3.0. Record 457 attributes similar art differently. Image 704 has anatomical colour, a watermark and a blank author field. Leave the conflicted or incomplete records out. |
| [Flow 0314 provenance](https://github.com/ozansozuozgit/flow-exercise-dataset/blob/961bb2739015da373daa43b960c28ee839fe93e6/provenance/0314.json) · [artwork terms](https://github.com/ozansozuozgit/flow-exercise-dataset/blob/961bb2739015da373daa43b960c28ee839fe93e6/ARTWORK-LICENSE) · [notice](https://github.com/ozansozuozgit/flow-exercise-dataset/blob/961bb2739015da373daa43b960c28ee839fe93e6/NOTICE.md) | Inspected all three SVG poses. Dark silhouettes, no individual muscles and a small change in bench placement. CC0 dedication extends to rights held by the publisher. Prompt evidence is incomplete. Useful lightweight diagram fallback. |
| [RepDB](https://github.com/RepDB/exercise-dataset/tree/240f80216db18050f19d9cd8402ca126476d2b96) · [free-tier terms](https://github.com/RepDB/exercise-dataset/blob/240f80216db18050f19d9cd8402ca126476d2b96/LICENSE-DATA.md) | The free flat start and peak for incline DB press are side-on illustrations with overlapping arms and no legible muscle selection. The free licence permits credited in-app use, restricts dataset redistribution and AI use. It does not cover the paid animation catalogue. |
| [MoveKit](https://github.com/movekit-dev/exercise-database/tree/b660cc8b417aad4c6406befc321575ca680223e6) · [evaluated poster](https://previews.movekit.com/exercises/dumbbell-incline-bench-press/poster-thumb.webp) | Grey figure, strong regional colour, branded preview. CC BY 4.0 covers structured metadata. Previews are for evaluation. No production rights established for these media. |
| [Form](https://github.com/blwsk/exercise-animations/tree/be16cb22c4ceb4ad134894250062fd0782410233) · [character provenance](https://github.com/blwsk/exercise-animations/blob/be16cb22c4ceb4ad134894250062fd0782410233/THIRD_PARTY_ASSETS.md) | Viewed the studio preview and 200-frame curl at 512 × 512. Clean pale silhouette, orange arm cue. Eight motions, including an incline curl. The documented CC0 character binary has 53,514 vertices, 107,024 triangles and 45 bones. Its SHA-256 is `abcca3ea712ddadde2a27c1e51a68685d7201d65d4ad49c60c736e7ea1835927`. The mesh grant does not establish terms for all project code, painted masks or rendered clips. |
| [human-muscle-rig v1.0.0](https://github.com/robin38n/human-muscle-rig/releases/tag/v1.0.0) · [notice](https://github.com/robin38n/human-muscle-rig/blob/ad593ed8e2c73cc05609a80247e778a605399e53/NOTICE.md) | Verified release hashes, read the GLB and inspected the preview. 261 selectable structures, 76 joints, eight clips, no incline press. Strong alternate **map** asset. Exposed structures and a featureless head limit the exercise likeness. MIT code, generated assets CC BY 4.0 with Robin Neubauer and BodyParts3D credits. |
| [OpenGym3D manifest](https://github.com/AssiamahS/opengym3d/blob/ea3a60130fdcfb3c4771e44d09f84ebab4ee9bae/assets/ASSET_LIBRARY.json) · [Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app/blob/342da14956893dab0d2a4687588c2ce09f423e01/LICENSE-CC0.MD) | Two inspected motion GLBs contain 87 and 75 clips. Push and Pushup occur, no named bench press. Mesh2Motion marks its models and animations CC0. OpenGym3D separates pack and app rights. Do not assume its MIT software grant clears every file. The [Mixamo FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) did not establish open redistribution of source motions. |
| [Desk Break](https://github.com/shlomorsh/desk-break/tree/8d475aa476b2c0e9ec6d09d8558faf17161e19ef/library) · [MIT](https://github.com/shlomorsh/desk-break/blob/8d475aa476b2c0e9ec6d09d8558faf17161e19ef/LICENSE) | Verified 435 animations in one 9,760,072-byte GLB, one skin and a wooden mannequin preview. The project expressly covers the library. The only press-named motion is a chair shoulder press. Good for mobility, low anatomical fidelity. |
| [Fitness Automation](https://github.com/oktayshakirov/fitness-automation/tree/f380a02e8c93646301743aa13c24f2cd81a24d4c) · [mask terms](https://github.com/oktayshakirov/fitness-automation/blob/f380a02e8c93646301743aa13c24f2cd81a24d4c/assets/maps/LICENSE.md) | The squat sheet shows three views, muted grey bodies and clear orange/red zones. Reviewed its procedural approach and contact checks. Anatomy derivatives are BY-SA 4.0. No broad project licence was located for the rest. |
| [Biothrix](https://github.com/Fortunehack45/Biothrix-animations/tree/3e9175e0a2282b6769aa63b9330bae7b14d806c3) | Opened the 15,726,840-byte incline press GLB, 11 meshes, 77 nodes and one named clip. In my Blender import, the dumbbells were displaced far from the clothed figure. A loader difference is possible. The credits section provided no clear permission to redistribute it. |
| [A Better Me](https://github.com/smirea/a-better-me/blob/9ffd709ce789c35b7329693661a634c12ffee706/docs/media/exercise-3d.png) · [workout tracker](https://github.com/liviux/Bryan-Johnson-workout-tracker/blob/fbb8614c24a2ff17d442440871f8d075088f28a5/docs/screenshots/animation-athlete.png) | The first bench screenshot shows a dark body with cyan highlights and a barbell rack. I found no project-wide licence. The second has MIT project terms and stylised dressed athletes. Neither screenshot demonstrated a matching reusable incline dumbbell loop. |

### Asset marketplaces

I screened 28 downloadable Sketchfab thumbnails using bench, incline, dumbbell, exercise, fitness and muscular anatomy searches. I checked eight model records in detail. The [incline bench by sousinho](https://sketchfab.com/3d-models/bdc274649c234c188d2d4f4c732acb1c) was marked downloadable CC BY 4.0 with 5,628 faces. The animated WYN Bench Press by Dakta.Grower.Nzl shows a flat barbell lift. Other prospects included a base rig by filip.hans.nyberg, standalone anatomy by ruslangadzhiev, a muscular model by land4land1 and plate dumbbells by donnichols. These are listing and visual checks. I did not test the downloaded topology, skinning or embedded texture rights. Modelling simple equipment from dimensions gave direct control over grip spacing, pad angle and clearance without introducing more third-party materials.

### Rights and scientific boundary

Tenset © 2026 Vladyslav Okuskov, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for data and media per [ATTRIBUTION.md](https://github.com/vladokuskov/tenset/blob/1b6b6b046a91b71f819d3a78652b57800d68b792/ATTRIBUTION.md). BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International · [DBCLS terms](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html) · [atlas changes](https://github.com/vladokuskov/tenset/blob/1b6b6b046a91b71f819d3a78652b57800d68b792/public/models/atlas.json). The figure uses [MakeHuman / MPFB2 bundled graphical assets](https://github.com/makehumancommunity/mpfb2/tree/80919fa4682335c41847f761a4d79dcad4124732) under CC0. The add-on’s GPL terms are separate. Retain [credits and modification notes](CREDITS.txt) in the app or accompanying media. This assessment does not select a project licence.

Use the [press mapping](../press.json) for the named movement. The upper pectoral accent is a teaching focus. Anterior deltoids and triceps assist. A grey region can still contribute. Colour is categorical, with no EMG-to-force conversion, percentages, recovery state or claim of a coach-reviewed exercise. Keep the hand-authored motion separate from training or validation data.

### Repeat the catalogue check

Run in a scratch copy of this folder with Python 3.12, Pillow and FFmpeg including ffprobe. The pinned archive supplies all 298 videos locally. The script reads media and data only.

```sh
mkdir -p tenset
curl -fL https://codeload.github.com/vladokuskov/tenset/tar.gz/1b6b6b046a91b71f819d3a78652b57800d68b792 -o tenset.tar.gz
tar -xzf tenset.tar.gz --strip-components=1 -C tenset
python audit.py
```

The output `build/audit.json` contains source paths, per-file hashes, video properties and technical flags. Check every intended motion separately before release.
