# External first-set test plan

Written after inspecting public metadata, headers, missingness, effort distributions, schedule and key structure, before computing forecast errors. Internal plan only. Do not select a winner and reuse these outcomes to tune it. No fit20 weights. Its endpoint is duration. Evaluate the existing first-set JavaScript model and one predefined extension.

## What would count as success

A decisive test requires independent lifters with real inter-visit timing, planned effort and weight known before the set, observed repetitions and repeated comparable visits. Require lower mean absolute error in reps against every simple comparator including a load-and-trend model, a negative upper simultaneous 95% paired member-bootstrap bound, a favourable person-balanced difference and a gain over the same model with actual timing replaced by regular visits. Check short returns (at most 72 hours) separately. These are predictive criteria. A causal rest claim requires stronger evidence. No pooled conclusion from a single lifter, a missing clock, imputed effort, sparse effort or mixed endpoints.

## Available stress tests

1. Public high-intensity Hevy export, version 9. One self-reported lifter. Use workout starts as local times and the declared failure protocol as the planned target. Historical RPE 10 is a proxy for zero RIR. Score all future eligible outcomes regardless of achieved effort. Treat recorded weight as given. Training intent and equipment consistency cannot be independently confirmed. No inference across people.
2. Public unilateral leg-press workbook, submitted version. Both phases, separate histories per person, phase and limb. Sessions 5 onward after introductory training, target two RIR. Actual historical subjective RIR only. Score the first set and retain remaining sets as historical dose. Session labels supply order only. Use a schedule sensitivity test at alternating 72/96 h and reversed 96/72 h with fixed 84 h as a negative control. These are artificial clocks. No interpretation as measured recovery. Condition on achieved load. Cluster both phases and limbs by participant. No global training or adjustment on these lifters.
3. The public shifted-time Hevy export has seven effort ratings in 5,120 sets. Do not infer effort or pool this lifter with the other export. Other logs without effort and studies without visit-specific loads are not eligible.

## Comparisons

Analyse first working sets per exact exercise within each session, without other exercises or muscle mapping. Keep positive loads, positive integer reps and unique ordered visits. Omit incomplete historical sets from totals only when no observations exist. Treat unknown effort as missing. Every scored forecast has at least six earlier first sets on that exercise. Measure additional coverage from requiring six earlier **same load and reported effort** matches. Test the production matched learner on that subset via an input adapter using the declared protocol and proxy setup. An athlete must never enter the population fit because there is none. Score before updating with the next observation.

Compare last, median, last three median, exponential average (0.30), nearest prior load with most recent tie break, and personal ridge with log load and exposure index. For the matched test restrict the reference history to matches. For changing weights run one separate extension with log load and exposure index plus the unmodified 24 and 72 hour history features and personal ridge algorithm. Include a clock-only extension adding log gap to load and index. Use all history for this broader question. No target repetitions, achieved effort, later sets, dates of subsequent visits or same-day subjective data as inputs.

Report identical-row comparisons, signed bias, distribution across participants, paired person bootstrap (10,000 resamples, seed 8321) and simultaneous intervals over comparators within each multi-person analysis. Secondary summaries by volume, weight change and gap. With one person only, report descriptive errors. Keep all participant histories local and publish aggregate errors only.
