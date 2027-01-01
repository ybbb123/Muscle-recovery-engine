# Phase 8A · Anatomy and first-set study

Run `python -m prototype.server` from the repository root with the [Phase 7 environment](../phase-07-engine.md). Open [the local study](http://127.0.0.1:8765/index.html). No external network, account or build step is needed. The server binds only to this computer. Keep it running during use. This study runs from a source checkout and is separate from the installable engine.

Bundled artwork · [Phone screenshot](atlas-phone.png) · [Desktop screenshot](atlas-desktop.png) · [Multi-group preview](preview.png) · [All contours with test colours](contours.png) · [Credits](../../prototype/static/credits.txt)

![Paired illustrated muscle map with bilateral highlights](atlas.png)

## Design direction · provisional

The project uses its own [front](../../prototype/static/anterior.webp) and [back](../../prototype/static/posterior.webp) illustrations. Each fills an 887 × 1774 frame. The paired chart uses a 1774 × 1774 SVG coordinate system. Each view has its own locally defined contours, with the back view offset by 887 pixels. The source illustrations stay a neutral clay colour. The SVG paths provide all live colour, selection and hit testing.

Both views are Blender renders of one 3D figure, styled as matte clay. Its muscles come from human-muscle-rig, which adapts BodyParts3D, and its hands and feet from the Tenset body. All are CC BY 4.0, as described in the [credits](../../prototype/static/credits.txt). They replace the earlier generated drawings, whose style followed a private reference picture. No generated image, reference screenshot or earlier drawing was an input. The [artwork scripts](../../prototype/artwork/README.md) reproduce the renders and the contours. Surface anatomy is approximate. Independent anatomical review is pending.

## Chart research and design decisions

| Product | Observed approach | Decision for this prototype |
| --- | --- | --- |
| [Boostcamp](https://www.boostcamp.app/features/muscle-tracker) | Combines heatmaps with numeric views and weights contributions from compound exercises. | Pair the drawing with first-set counts. Keep each exercise role explicit and avoid unverified fractional weights. |
| [FormTwin](https://formtwin.com/muscle-map) | Colour bands summarise weekly set totals across direct and supporting muscles. | Use distinct categorical colours because first-set logs cannot measure total weekly volume. |
| [Lift](https://lift.productshake.com/features/muscle-map/) | Separates training volume and time since last training. | Give elapsed time a separate legend and label it Last logged. |
| [Fitbod](https://help.fitbod.me/hc/en-us/articles/360006269014-Muscle-Recovery) | Reports estimated muscle recovery percentages. | Withhold readiness until independent prediction and local evidence tests pass. |

These are interface comparisons based on public product descriptions. No recovery parameters or exercise weights were adopted.

**Exercise role** uses blue for primary, amber for secondary and violet when the same group has both roles across the log. For example, an incline press and a cable pushdown together give triceps both roles. A grey area has no available coverage. An outline marks selection. The text readout gives the same information without relying on colour.

**Last logged** uses progressively lighter blues for under 24 hours, 24 to under 48 hours, 48 to under 168 hours and 168 hours or more. These display ranges describe elapsed time since the most recent recorded working set. They do not tell someone how long to rest.

The counts use all logged first working sets. A single press can appear once each under chest, front delts and triceps. Adding those counts would count the same set multiple times. Zero means no matching first sets. A dash means temporarily unavailable during duplicate review.

## Illustration and interaction

The [SVG contours](../../prototype/static/atlas.js) are traced from region renders of the same figure, so they line up with the artwork. Each of 23 groups has its own ID and can be selected on the figure or from the list. There are 52 paths including left and right halves and multiple views. A group's paths share one display state. The rest of the body remains uncoloured where there is no path. Boundaries are approximate, especially around overlapping muscles. Independent anatomy review is pending.

Only chest, anterior deltoids and triceps have pilot workout mappings. The remaining groups are available for exploration. **Preview colours** lets you combine any groups, change their colours independently and clear them without writing workout data. Preview state is temporary. Returning to the log restores the data-driven map.

## Try the study

1. In the demo select triceps. Switch between Exercise role and Last logged. Use Both, Front or Back, then zoom in on the selected area.
2. Open Preview colours. Choose lats and Primary, then biceps and Secondary. Check that both stay highlighted. Clear one, then return to the log. The illustrated chart works without WebGL. The optional 3D study retains its original three mapped regions and separate selection legend.
3. Try a simulated duplicate. Link once or keep separate. Pending review hides the muscle lists and disables logging. Separate mock rows remain visible in history but never enter the baseline. This exercise tests duplicate resolution with a known pair. It does not detect duplicates automatically or connect to Hevy.
4. In the demo choose First set, incline press, 12 kg per hand, 2 reps in reserve, before warm-up. The three synthetic observations of 6, 9 and 8 yield 8 reps. Reload and resume, record a result and edit it in history. A correction leaves the saved forecast unchanged.
5. Use my log opens a separate empty profile. Enter one first working set per exercise per session. Confirm the stage, equipment, intended effort and load. The preset is saved when continuing. Missing effort or an already started session allows logging only. Keep equipment and setup consistent. A machine stack value is a label, not a measured force.

## Scope and interface

The local adapter uses the Phase 7 schema 1 and mapping study8a. It reconstructs past first sets in an in-memory Store on each request. The server requests an empirical baseline for one minute after issue as a near-term technical target. This offset has no physiological meaning. The estimate is the historical empirical median for matching records, with no calibrated interval. Reported deviations, interruptions and caps do not count as completed target observations. This workflow assumes truthful session-stage selection. It does not detect warm-up automatically.

The plan and forecast snapshot persist before result entry. This is a usability study only. It lacks an immutable research ledger, independent receipt timestamps, session grouping, sensor data and reliable verification that attempts are first sets. Changed load or effort is marked separately. Do not train or evaluate a model with these records. Browser storage is local, editable and unencrypted. Use one tab in a private profile. Clearing site data removes the log. About this study offers a reset per profile. No cloud backup or syncing.

## Exercise evidence and uncertainty

- **Incline press.** Reuse the bilateral 30° pronated [Phase 3 hypothesis](../research/phase-03/press.json) and its [limitations](../research/phase-03-biomechanics-and-anatomy.md). It links chest, anterior deltoid and triceps. Equipment and angle transfer remain uncertain.
- **Seated pec deck.** [Rocha Júnior et al., DOI 10.1590/S1517-86922007000100012](https://doi.org/10.1590/S1517-86922007000100012), [repository PDF](https://repositorio.unb.br/bitstream/10482/27102/2/ARTIGO_ComparisonAmoungEMG.pdf), abstract and Sample, protocol and results on PDF pages 2–3. Thirteen trained men performed 10RM bench and pec deck work with surface EMG. Use chest and anterior deltoid as candidate links for horizontal adduction. Excluding triceps from this simplified display does not imply zero activation.
- **Standing bar pushdown.** [Hussain et al., DOI 10.3389/fphys.2020.00112](https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2020.00112/full), Methods, participant description and Figure 2, submaximal protocol. Twenty-five untrained active male students performed pushdowns at 30, 45 and 60% of one-repetition maximum and varied speed at 45%. Surface EMG across three heads supports a broad elbow-extension link. Only two superficial triceps labels are available in the display atlas.

These are qualitative involvement hypotheses. Neither EMG study measures subsequent recovery in ordinary sessions. No amplitude, weight, time constant or confidence interval is transferred to a recovery model. In the optional 3D study, region IDs 1–4, 5–6 and 21–24 denote chest, anterior deltoid and superficial triceps respectively in the pinned atlas. Other 3D taps share one unsupported state. Bilateral views do not infer side differences.

## Reproduction and open checks

The optional 3D model and three WebP maps derive from [Tenset at 1b6b6b0](https://github.com/vladokuskov/tenset/tree/1b6b6b046a91b71f819d3a78652b57800d68b792), Vladyslav Okuskov and BodyParts3D © The Database Center for Life Science, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). MakeHuman base geometry is CC0. Keep the credits with screenshots and assets. The build extracts neutral geometry, welds normals and retains source UVs. Shading, ink contours and picking run locally. From prototype run `node prepare.mjs /path/to/tenset /path/to/node_modules/meshoptimizer` using meshoptimizer 0.23.0 (MIT, build only). This regenerates only the four 3D assets.

Run `python -m unittest` for engine and adapter checks, then `node --test prototype/coverage.test.mjs` with Node 24 for time boundaries, role aggregation and ordering. With the local study running and Playwright Chromium installed, run `python prototype/browser_check.py` to regenerate screenshots in a fresh demo profile. Screenshots go to this guide directory using the bundled illustrations. Chromium checked every one of the 52 contours at a 390 CSS pixel viewport, multi-group colouring, clearing, restoring the log, both legends, missing data, duplicate resolution, 3D controls and layout width at 320 pixels. Desktop browser checks cannot establish real phone usability or anatomical accuracy.

**Before choosing a style**, rotate presentation order across lifters. Ask each to find triceps, explain the contributing exercises, distinguish missing evidence from readiness, log a set unaided and resolve a duplicate. Record time, mis-taps, errors, explanations and preference separately. Check back and oblique selection, silhouette edges, real phone frame times, screen readers and colour vision. Obtain independent anatomy review. No participant results, final art selection, live integration or permission to make training recommendations are implied.
