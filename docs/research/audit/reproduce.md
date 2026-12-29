# Reproduction log

22–23 December 2026 · [Results](README.md) · [Evidence](evidence.md)

Reran on arm64 macOS, Darwin 25.6, CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0, openpyxl 3.1.5. Separate OpenSim 4.6 environment with NumPy 2.5.5. Blender 5.3.1, Node 24.24.0, Pillow 13.0.0, FFmpeg/ffprobe 9.1 and Playwright 1.66.1 with Chromium. These versions document the experiments only. Keep raw observations, archive fragments, credentials and individual diagnostics outside Git. Do not enable Python optimisation.

## Core studies

Run at repository root. Review [PLOS credits](../phase-05/README.md), [additional sources](sources.tsv) and [upstream URLs](../upstream.tsv) first. Use a private working directory and an environment permitted to retrieve those public files. The verification scripts read cached files offline when present. The source audit downloads pinned text for inspection. It never installs those repositories.

```sh
set -eu
umask 077
out=$(mktemp -d)
python3.12 -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install numpy==2.3.5 scipy==1.17.0 openpyxl==3.1.5
export OPENBLAS_NUM_THREADS=1
p=docs/research/phase-05
a=docs/research/audit
"$py" -m unittest discover -s "$p"
"$py" -m unittest discover -s "$a"
"$py" "$p/data.py" "$out"
"$py" "$a/verify.py" "$out" --fetch
"$py" "$p/benchmark.py" "$out" > "$out/results.csv"
diff -u "$p/results.csv" "$out/results.csv"
"$py" "$p/challenges.py" "$out"
"$py" "$p/challenges.py" "$out" compare
"$py" "$p/probes.py" "$out/src/myo_sim/myo_sim/physics/fatigue.py"
"$py" "$a/sessions.py" "$out/rir.xlsx" > "$out/sessions.csv"
"$py" "$a/intervals.py" "$out" > "$out/intervals.csv"
diff -u "$a/sessions.csv" "$out/sessions.csv"
diff -u "$a/intervals.csv" "$out/intervals.csv"
curl -fLsS https://developers.hevy.com/openapi.json -o "$out/openapi.json"
"$py" docs/spec/hevy_probe.py "$out/openapi.json"
```

The original Hight URL sometimes returned 403/502. Querying the same PLOS endpoint with id before type returned the pinned bytes. The revised data script passed a fresh four-file download. For additional sources this audit used direct HTTPS downloads followed by offline verification. If the server rejects a client, use the identical manifest URL and filename, then rerun verification. Never relax a hash check to accept HTML or a newer edition. The checked numerical excerpt in probes.py is the only upstream source executed by these core commands.

| Experiment and expected comparison | Observed | Tolerance or unresolved issue |
|---|---|---|
| File integrity and extraction | 4 PLOS, 6 additional Zenodo files, 35 upstream files matched. 53 recovery participants and 218 exercised-limb follow-ups, 156 rolling issues. | SHA-256 and counts exact. Protocol windows are nominal. |
| [Phase 2](../phase-02-datasets-and-recovery-parameters.md) single-decay fits, amplitude, τ in hours, RMSE in points | 60/20 (15.33, 28.59, 3.47), 60/40 (32.59, 3.02, 5.09), 80/20 (21.28, 3.71, 2.07), 80/40 (17.94, 28.79, 4.83) | Match at two decimals. Descriptive fits to four means per arm. |
| Leave one squat protocol out | Mean 3.221 vs one decay 5.227 and two decays 3.427 MAE points | Three decimals. Shared participants prevent independent transport inference. |
| Hight, Macgregor, Wellauer and control trajectories | [Means and sample SDs](../phase-05-modelling.md) agree to two decimals. Worsened transitions 1/27, 0/27, 8/42, 2/60 and 19/42 respectively for H1, H2, M, W and control. Paired H2−H1 at 24 h +7.42 ± 8.58 points. | Counts exact. Worsening can include noise. |
| Rolling, held person, repeat bout, both study transfer directions, shrinkage, soreness, scoring | All 210 rows byte-identical to [results.csv](../phase-05/results.csv), SHA-256 5d9f95fb32544eb8f66dcc9d54f2efd4691beb87f26ba7abfaf6fe1c41a2a027 | Compare at displayed precision across BLAS versions. Fixed out-of-fold bootstrap understates fitting uncertainty. H1 and H2 never count twice as independent people. |
| 48 → 72 h checks | Macgregor / Wellauer offset MAE 9.879 / 5.484, conditional 10.634 / 6.368, raw-scale 9.980 / 7.628. Control leg only 19.657 in Macgregor. Synthetic ratio correlation −0.001 → +0.361. | Three decimals. Negative control uses arbitrary units and synthetic noise. |
| New comparisons | 28 session rows and 16 interval rows reproduced on rerun. Cue contrast check 18/20 at ±0.005 rep. | [Two mismatches, missing set, interval assumptions and selection effects](README.md). Stored CSVs at three decimals. No fitted deployment model. |
| Synthetic methods | Five original tests including a strengthened rolling test and four new session tests pass. | Perturb future personal strength and soreness through the actual rolling pipeline. Confirm earlier predictions unchanged and subsequent forecasts respond. Session tests cover future outcomes, ties, frozen history, missing loads and calibration exclusion. Copy the last-set vector to avoid later mutation of an issued result. |
| Replay and branching | Direct summation and suffix correction pass relative tolerance 10⁻¹². Two local runs took 4.28–6.73 ms for 10k events, 0.090–0.135 ms per 100 branches, 0.026–0.028 ms for conditioning. | Illustrative batch medians. No speed, latency or hardware guarantee. |
| Upstream acute controller and dose grid | Grid pulse area factors 1.3125 and 0.875. Maximum active discrepancy at 20 ms 0.18313705. After 60 s, fatigued fractions 0.05663233, 0.28316164, 0.43049633. After one hour of rest displayed zeros. | Match printed precision. Commanded excitation is unavailable in routine logs. No conversion from this simulation to recovery hours. |

### Phase 4 source checks

The [source report](../phase-04-open-source.md) gives exact paths and line locations. Audited six projects plus MyoSuite's separate myo_sim dependency. MiroFish's runner, preparation lock, polling and direct writes illustrate lifecycle hazards. OASIS step schedules concurrent tasks. Neither supplies the required physiological event clock. MyoSuite delegates to myo_sim. OpenSim's MomentArmSolver and FatigableMuscle derivative routines and OpenCap's triangulation, scaling and inverse kinematics require different inputs from sets. rtSD's MED states, solvers and reference schedule illustrate why sampled pulses need integrated areas. File hashes establish reviewed revisions only. No claim to have built every upstream tool, run its full test suite or cleared dependencies for redistribution. Preserve AGPL, Apache, MIT and distinct asset terms per the source report. No final licence selected.

## Phase 3 geometry and media

Use the [geometry instructions](../phase-03/README.md) for pinned Arm26, Free Exercise DB, BodyParts3D elements and Blender. Use the directory containing the verified elems file as the output directory in the target-only command. For media, follow the [catalogue commands](../phase-03/visuals/README.md#repeat-the-catalogue-check) in a separate scratch directory. Retain the full data/motion-templates directory. From repository root, with the paths set, the additional checks are

```sh
"$py" "$a/motion_sample.py" "$out" --fetch
"$py" "$a/targets.py" "$out"
blender -b -t 4 --factory-startup --python-exit-code 1 -P docs/research/phase-03/atlas.py -- "$out" --targets-only
node "$a/angles.mjs" "$scratch/tenset"
```

Set scratch to the absolute directory containing the extracted tenset folder. targets.py fetches a new selected.zip and refuses to overwrite it. For repeat renders use the existing verified ZIP. Both partial-download checks require HTTP byte-range support. Here ranges were fetched with curl and the readers also tested against cached fragments.

- **Probe matched with one precision exception.** Expected hypothetical ranks 1, 2, 3 and Arm26 rank 2. Reproduced these and 887 exercises with nine role overlaps. At 30/60/90/120°, BIClong moment arms 26.475/40.543/48.753/45.642 mm and TRIlat −24.076/−21.220/−19.950/−19.703 mm match to 0.001 mm. Across centred steps 10⁻³ to 10⁻⁶ rad the 120° TRIlat discrepancy stayed near 1.4×10⁻⁵ m, failing 10⁻⁶ m. Missing VTP graphics warnings persist. Do not use this simplified arm for a press forecast.
- **Linkage passed.** Blender GLB export and reimport, one clip. Maximum joint gap 7.03×10⁻⁸ m, minimum bell spacing 0.126835 m, vertical travel 0.293623 m. Checks require joint gap and endpoint height difference below 10⁻⁵ m, positive spacing and travel above 0.25 m. Inspected frames 1, 19 and 37. This tests geometry and interchange only.
- **Atlas partial.** Whole archive and segmented retries timed out or stalled. Verified the pinned elements table and ZIP directory, then CRC, concept headers, side signs and individual [SHA-256s](meshes.json) for all 14 target OBJs. Blender rendered 35,456 faces per view. In Blender 5 setting diffuse colour alone produced grey surfaces. Setting the node base colour too restored role colours in the atlas and linkage. Checked front and back previews. The target-only mode writes targets.png. The ordinary path still requires the full archive pin. The 624 context elements and their occlusion remain unreproduced. Credit BodyParts3D, © The Database Center for Life Science, [CC BY 4.0](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html). No new mesh copies distributed.
- **Tenset technical checks passed.** At 1b6b6b046a91b71f819d3a78652b57800d68b792, 300 records, 298 motions and loops, 297 distinct video hashes, 32,909 decoded H.264 frames, 480×480 at 30 fps, 18,060,607 bytes. IDs 411/425 share a clip. ID 518 differs by less than a frame. Band Seated Hip Abduction and Frog Pump have no loop. Press MP4 matches the recorded SHA. Source frames 0/36/60 produced 13.118°, 92.525°, 143.458° on each side (±0.05° against rounded report). Using source frame zero as reference, 111 modified samples plus the closure sample gave finite bone transforms, identical endpoints and elbow range 17.553–109.456°. Inspected the existing poster. The scene builder lacks the complete original camera and rendering recipe. Exact poster reproduction, coaching review, grip collision and runtime quality remain open. See [credits and distinct terms](../phase-03/visuals/CREDITS.txt).

### New timing audit

[Guo et al., Methods and Data Records](https://doi.org/10.1038/s41597-026-07862-4), [Zenodo v2](https://zenodo.org/records/18399031), CC BY 4.0. Seven movements from 21 male university students. The API lists four ZIPs, resolving the inventory question. The catalogue description mentions C3D/video. Directory listings for archives 02 and 03 show TRC and CSV respectively. [Script](motion_sample.py) pins the last 1,200,000 bytes per archive and compressed ranges for one squat trial, verifies member CRCs and reports aggregate counts. Full archive hashes and all-trial synchronisation were not checked.

99 marker files plus 147 front and 147 side files total 393 files. **99** movement and participant keys have all three views, including 19 squats. Treating 393 files as independent trials would overcount. For the first numbered squat, TRC header and time column give 14,446 frames at 120 Hz through 120.375 s. The header also lists original rate 200. Front spans 121.1 s at 30 fps, side 241.03 s under the same assumption. Fourteen side frame indices lack the selected trace.

To challenge the time base, compare dominant frequencies of marker LASI Y and person 0 keypoint 11 image y. Linearly interpolate missing frame indices, demean, Hann window and search 0.08–1 Hz. Marker 16.95 cycles/min, front 17.34 at 30 fps, side 8.71 at 30 or 17.42 at 60. This is consistent with a factor-of-two clock discrepancy in this example. Peak agreement does not establish true frame rate, synchronization, subject identity through occlusion or 3D accuracy. Do not silently rescale. Resolve timestamps and alignment against original recordings before using derivatives.

## Phase 6 checks

- Pinned [public schema](https://developers.hevy.com/openapi.json) SHA-256 a1e560a1e2626b74eb0cd633289e79056596f874df957b5b7826148d96c886e3 matched. Five [offline tests](../../spec/hevy_probe.py) passed. Rechecked [developer terms](https://developers.hevy.com/terms) on permitted use. Keep provider information out of cross-user analytics and model improvement. No key, OAuth grant, user record or external submission used.
- Equal-version updates now compare start time, set type, superset, duration, distance and custom metric. Duplicate positions are rejected. Missing effort stays missing. A reviewed manual and imported synthetic history give the same descriptive median. Edits, deletion, connection isolation and 30 simulated refresh/disconnect orderings are checked. No evidence of production parity, actual revocation or permission to deploy.
- Install Playwright and its Chromium browser in the isolated environment, then run `python docs/spec/check_visual.py` with local loopback permitted. The static study passed at 390, 1280 and 320 px. Four cohorts' displayed MAEs matched CSV within 0.0051, coverage rounded correctly, involvement navigation and image loading passed with no horizontal overflow. No mobile performance or accessibility certification.
