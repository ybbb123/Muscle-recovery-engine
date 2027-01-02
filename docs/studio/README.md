# Forma · local research build

[Launch and setup](../../README.md) · [Desktop](desktop.png) · [Phone](phone.png) · [Simulation](simulation.png) · [Movement player](movement.png) · [Reproducible synthetic example](../../examples/forecast.mjs)

**What is measured?** Recorded repetitions on the first working set. The [new estimator](../personal/README.md) uses the history of the same exercise, equipment basis, setup, side and target effort. The map shows [how recovered each muscle is likely to be](../recovery/README.md), from studies of strength after training. Nothing here measures your tissue.

## Map colours and evidence

Choose **Settings → Map colours** for live examples of Recovery now and Data coverage. Meadow is the default. Nine other variations and the [five warm palettes](palettes.png) are available. Flip the examples to inspect either side. They illustrate all three colours independently of your journal. In Recovery now, green means Yes, amber is the even-odds decision, red means No and an uncoloured region has no estimate. Data coverage uses green for Established, amber for Early and grey for No baseline. Use the info button beside the map selector for counting rules. A missing baseline only describes the available history. The colours leave predictions unchanged.

In **Sources**, filter by Workbook papers, Workbook datasets or Earlier screen. Search by PMID or DOI to locate a record and its graph neighbours. See the [screening audit](../bibliography/README.md) for checks and limitations.

## Try the workflow

1. **Recovery now** lists the least likely muscles to reach 90% of normal strength first. Read the estimated strength, Yes or No and confidence together. Select a side on the map to see its own estimate. Scrub the [strength outlook](outlook.png) to explore later hours without further work. With missing history, try the two alternatives under Prior four weeks. This temporary preview leaves the journal unchanged. See the [evidence and limits](../trainability/README.md).

1. The demo has 83 scripted workouts, including three established lifts and two early baselines. All four overview maps illustrate each legend colour. The untouched demo keeps session ages relative to now. Edited journals advance in real time. Reset the demo to restore the original spacing. The map, rows and details use one forecast per muscle and side. Amber flags confidence below 51%, a display convention. The decision and confidence in the details still come from the unrounded forecast. In **Performance forecast**, choose a lift and inspect recent results with the pointer or arrow keys. The final point is the next estimate. The horizontal axis counts visits.
2. Use **Simulate workout** to preview the proposed volume and muscle involvement. You can set the interval before a later test. No rep difference is attributed to the plan. Nothing is saved.
3. Open **Exercises** and point at a tile to see the movement, or open it. Use play, pause, speed and scrubbing, and drag the clay figure to turn it. In supported entries switch between roles. The moving figure and the adjacent map both use the project's provisional roles. For entries without roles, the moving figure uses the muscle groups in Tenset's exercise record.
4. For personal use, choose **Demo journal → Switch to my journal**. Choose **Log first set**. Use a consistent movement name, equipment, setup description, side, weight basis and effort. RIR means the planned number of repetitions in reserve. Mark “Target effort” only if that instruction ended the set. Count-only reports still inform involvement. Use **Training log** to edit, repeat or delete.
5. For an independent later check, use **Details → Lock a forecast** before warm-up. **Model** shows the lock. Log the planned workout within one hour on either side of its start, or mark it skipped. Only the first eligible new manual entry in the window is evaluated. Changes in setup, effort and capped attempts stay separate. Revisions preserve issued values and exclude affected scores. Deleting a source removes dependent locks. A lock beyond 72 hours saves only the matched median.
6. Use **Settings** to back up, restore or erase the current journal. The app saves unencrypted browser-local data under the loopback origin, with a 3.9 MB journal limit. Backups contain personal data. Store privately. There is no cloud sync, cross-device recovery or production identity system. Browser clocks, backfills and editable backups make this a personal experiment. The Hevy example in the demo journal is simulated. Your own journal uses the [real link](#hevy).

7. While logging, choose **＋ Set** to see the expected reps for the next set. It appears after six comparable workouts and uses your [usual drop](../session/README.md) from the last set. For presses, squats and knee extensions with **Target RIR** 0, it appears from the first session, gives a range, and uses **Rest (min)**. Until you type a rest, it assumes the last one you logged. [How that works](../pooled/README.md#in-the-app).

8. **Sources** lists every study, dataset and project behind the engine, with links, downloads and first-page previews where the licence allows. Other entries show citation covers built from existing metadata, including when a page image fails to load. No extra image files are stored for these covers. A graph shows which papers cite each other ([NIH iCite](https://icite.od.nih.gov/) data, PubMed papers only) and which of our results link to each source. A paper linked from any document here joins by itself, under **Just added**, the next time the local server starts. Give it a topic, a use and a note in [sources.json](../../prototype/sources.json). Datasets and projects are added there by hand. The server contacts PubMed, PubMed Central and iCite only when the list is out of date. [sources.py](../../prototype/sources.py) does the same without the server. Graph colours for light and dark are variables in [sources.css](../../prototype/static/sources.css).

9. The sun or moon button at the top switches between light and dark mode. Until you choose, Forma follows your device. **Settings → Appearance** has all three choices. Every colour that differs between modes is in [theme.css](../../prototype/static/theme.css), so new screens should use its names instead of fixed colours.

## Hevy

Open **Training log → Connect Hevy** in your own journal. Restart the local Python server after updating to pick up the workout count check.

**Manage → Import everything again** compares missing account workouts against a separate count before removing stale records. A duplicate ID or inconsistent count stops replacement. When switching from a file, an empty or wholly unreadable snapshot preserves the file. Check any skipped entries after a partial import. A matching count alone cannot prove an unchanged snapshot. Exercise lookup failures leave workouts available with a warning. The open page pauses sync retries for five minutes after a rate limit response.

- **Account.** Needs Hevy Pro. Paste a key from [Hevy](https://developers.hevy.com/api-key). Forma then syncs when you open it, when you return to it, and every ten minutes. Edits and deletions follow. The key sits in a private file on your computer (`~/.config/forma/hevy.json`), is never shown again, and is used only to read.
- **File.** Works with free Hevy. Export your workouts in the Hevy app and choose the file. Each import replaces the last.
- **Exercises.** Titles are matched to Forma's library, then to Hevy's muscle group. Anything left appears under **Match your exercises**.
- **What is used.** Every set counts towards muscle load and recovery. The first work set of each exercise feeds the rep forecast, and later sets give the expected drop. Lifts are compared only under the same Hevy title. A workout logged in both places is offered for review.
- **RPE.** Choose **Planned effort** to say how hard the next set will be. Only then do your logged ratings move the forecast, and the range widens. [Why not every time](../effort/README.md).
- **Training log.** Each workout appears as in Hevy: title, start, length, notes, supersets, and every set with its weight, reps, time, distance and RPE.
- **Limits.** Photos and your profile are not read. A journal holds about 2,000 workouts. Everything synced is removed when you disconnect, and Hevy itself is never changed.

## What changed and why

The [browser and Node estimator](../../prototype/static/twin.js) uses the [same personal rule](../../prototype/static/personal.js) as the public benchmark. The old regression remains available for reproducing the [independent first-set tests](../replication/README.md). The [Python engine](../phase-07-engine.md) is separate.

### From workout to forecast

- Select manual revisions known at the forecast time. Exclude future and linked records. Lifts from Hevy are forecast separately, from Hevy records only. Pending overlaps block forecasting. A training example must start with a normal first working set stopped at the declared target. Ignore simultaneous ambiguous matches.
- After three exact matches the median is available. With six comparable observations the baseline uses the last result for repeats or the median of the three closest loads among the last six for weight changes. Within a setup the estimator converts pounds to kilograms. Weights beyond the observed range receive no new prediction.
- Recheck up to 40 later results against earlier records. Backfills cannot create forecasts before their receipt. The 80th percentile of five or more prior absolute errors gives a descriptive range. Zero-width bands are withheld. Old locks keep their estimates and version.
- Data coverage maps the availability of forecasts for primary movements. Other lifts, timing and planned work add no adjustment. The [two-log challenge](../personal/README.md) explains the exclusions and the absence of usable effort ratings.

The [Jones et al. abstract](https://pubmed.ncbi.nlm.nih.gov/17194226/) illustrates the measurement problem. Ten trained men repeated a six-exercise protocol with rep tests after 48, 72, 96 and 120 hours. The abstract reports poorer stability for individual muscle groups than pooled performance. No timing or effect size from that study is used as a parameter. For a confirmatory design see the [independent prospective protocol](../pilot/protocol.md). The gym estimator remains experimental even when it beats the median on scripted history.

## Independent study stress test

**Question.** Given the same person's knee strength at 48 hours, can a regression trained on another study predict the 72-hour result? This uses the archived regression primitive, with one prior test as its sole input. It does not test the 12 gym features or estimate a treatment effect.

- **M** covers 14 recreationally active men after exhaustive eccentric knee extensions. [Macgregor & Hunter, 2018](https://doi.org/10.1371/journal.pone.0195051), Methods and Results, [S1](https://doi.org/10.1371/journal.pone.0195051.s001), exercised leg code 2, days 0, 2, 3, final peak torque column in N·m.
- **W** covers 30 women after five sets of 20 drop jumps. Pool cold, hot and control arms as a heterogeneous test. [Wellauer et al., 2025](https://doi.org/10.1371/journal.pone.0322416), Methods and [S3 Dataset](https://doi.org/10.1371/journal.pone.0322416.s007), Minimal data set rows 2–31, AJ, AL and AM for baseline, 48 and 72 hours. Source units are unclear in the workbook. Use within-person ratios only.
- Both use 100 × (test / own baseline − 1). Each participant supplies one held-out target per test direction. No person from the test study is used to train that direction. The same two cohorts have appeared in earlier work. They are independent of each other, previously explored, and do not constitute a new preregistered replication. [Extraction ledger, discrepancies and CC BY 4.0 attribution](../research/phase-05/README.md).

Mean absolute errors in percentage points of baseline change, lower is better. The offset adds the training cohort's mean 48-to-72-hour change to the test person's 48-hour result.

| Train → test | Frozen mean | Last test | Offset | Regression | Regression minus offset, paired 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| M → W | 12.704 | 9.665 | 5.489 | 5.898 | +0.409 [−0.638, 1.463] |
| W → M | 17.431 | 11.611 | 9.174 | 9.364 | +0.191 [−1.439, 1.738] |

The regression beat the frozen study mean in both directions. It showed no reliable advantage over the offset. The nominal 80% range from training-only leave-one-out absolute errors covered 30/30 at a width of 40.927 points in W and 8/14 at 18.545 points in M. Calibration did not transfer reliably. The paired intervals use 10,000 percentile bootstrap draws over test participants with training held fixed. They omit refit uncertainty and between-study sampling. [CSV including bias](../../prototype/static/transfer.csv) · [Analysis code](../../experiments/transfer.py).

## Reproduction

From the project root use Python 3.12, NumPy 2.3.5, openpyxl 3.1.5, Node 24 and Playwright with headless Chromium. The last two checks require the local server. Downloaded participant files belong only under ignored local storage.

```sh
python -m unittest
node --test prototype/*.test.mjs
node examples/forecast.mjs
python docs/research/phase-05/data.py artifacts/local/replication
python experiments/transfer.py artifacts/local/replication > artifacts/local/transfer.csv
cmp prototype/static/transfer.csv artifacts/local/transfer.csv
python prototype/check_journal.py
python prototype/check_feedback.py
python prototype/check_theme.py
python prototype/check_media.py
```

The [existing repeated-session analysis](../pilot/README.md) also reproduced byte for byte from the locally pinned workbook. Its endpoints are cue and failure counts with changing loads. It supplies no gym coefficients. The original Zenodo landing page was unavailable for fresh review during this pass.

## Visual provenance and checks

[Credit notices](../../prototype/static/credits.txt) · [Tenset pinned attribution](https://github.com/vladokuskov/tenset/blob/1b6b6b046a91b71f819d3a78652b57800d68b792/ATTRIBUTION.md) · [Rebuild script](../../prototype/catalogue.py). The archive hash is verified before copying descriptive metadata. The 298 movements are converted from Tenset's CC BY 4.0 motion data and drawn live with WebGL 2 on the project's clay figure. [The steps are here](../../prototype/artwork/exercises/README.md). No Tenset runtime code was added. The muscle areas on the moving figure and the atlas contours are made separately. Browsers without WebGL 2 show a still picture. Anatomy, role accuracy and exercise technique require independent review.

Manrope is self-hosted with [SIL OFL 1.1](../../prototype/static/manrope-OFL.txt), [upstream variable TTF](https://github.com/google/fonts/tree/main/ofl/manrope), SHA-256 3ae11c49db0455a3cc33e37d380f20fdb8c7f8b41dc07625c177e3d87a9d6ae6. This does not select a project licence.

Headless checks exercise 52 selectable shapes across 23 regions, three playback examples, role controls, all 298 first-frame decodes, a planned workout preview, forecast locking and settlement, overlap handling, backup restoration, and an empty journal progressing through 12 synthetic entries. Viewports include 320, 390, 768, 1024 and 1280 pixels. Physical devices, assistive technology and comprehension with independent lifters remain untested.
