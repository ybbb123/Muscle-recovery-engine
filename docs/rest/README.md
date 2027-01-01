# Does rest time improve set forecasts?

**Yes, once the model has learned from the same lifters.** When rest time changed, the rest-aware model missed later sets by 0.93 reps on average, against 2.10 for the usual-drop rule. It was better in all five published studies tested.

**No, not for new lifters straight away.** Rates learned from one bench press study did not carry over reliably to other groups. That planned test failed.

**Update.** Fitted to 18 studies instead of one, the model [now carries over to labs it has not seen](../pooled/README.md).

These are averages of small groups in a lab, not forecasts for single people. The app uses it only blended with a lifter's own history, as described in [the pooled study](../pooled/README.md#in-the-app).

[Plan](protocol.md) · [Study averages](studies.csv) · [Every forecast](forecasts.csv) · [Results by study](summary.csv) · [Fitted rates](rates.csv) · [Model](../../prototype/static/fatigue.js) · [Test code](../../experiments/rest.mjs)

## The model

Each rep uses up some capacity. A set ends in failure when the load and the fatigue together equal full capacity. Fatigue comes in two parts: a fast part that clears in minutes and a slow part that lasts through the workout. Three numbers can be fitted: the two recovery rates and the share of fatigue that is slow. Reps left in reserve raise the estimate of what was possible, so sets do not have to reach failure.

It simplifies the published [three-compartment model with rest](https://pmc.ncbi.nlm.nih.gov/articles/PMC6092960/) (3CC-r). Two changes were made:

- **Recovery during a set is ignored**, which gives a simple formula. A test solves the published equations step by step and agrees within 2% for two sets of an 80% effort.
- **The slow part is new.** In the published model, every set to failure ends at the same point, so equal rests give equal sets from set 2 on. Real reps keep falling. The slow part was added after seeing this in the 2006 study used for fitting.

The link between load and reps uses the common Epley formula, one-rep max = load × (1 + reps / 30). The code was written from the published equations. No outside code was copied.

## Results on published studies

Mean error in reps on sets after the first. Each study counts equally. Lower is better.

| Test | Repeat set 1 | Simple rule | Published rates | Fitted, one part | **Fitted, two parts** |
|---|---:|---:|---:|---:|---:|
| A. New group, from set 1 alone | 4.09 | 2.75 | **1.45** | 2.98 | 2.60 |
| B. Same group, new rest time | 4.09 | 2.10 | 1.45 | 1.51 | **0.93** |

The simple rule is the average share of reps kept in the fitting study for A, and the usual drop for B.

**Test A failed.** The two-part model had to beat both simple rules in at least four of five studies, and did so in one. Its rates came from a single bench press study in which reps fell unusually fast. The published rates did better, beating both simple rules in four of five. That comparison was not the planned test, but it makes them the better starting point for a new lifter.

**Test B passed.** The two-part model beat the usual-drop rule in all five studies. It learned from one rest time and forecast another.

| Study | Exercise | People | Rests | Usual drop | Two parts |
|---|---|---:|---|---:|---:|
| [Willardson and Burkett 2006](https://paulogentil.com/pdf/The%20Effect%20of%20Rest%20Interval%20Length%20on%20the%20Sustainability%20of%20Squat%20and%20Bench%20Press%20Repetitions.pdf) | Squat, bench press | 15 | 0.5, 1, 2 min | 2.37 | 0.90 |
| [Rahimi 2005](https://www.jssm.org/volume04/iss4/cap/jssm-04-361.pdf) | Squat | 20 | 1, 2, 5 min | 1.76 | 0.66 |
| [Senna 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC3761475/) | Leg press, bench press | 14 | 2, 5 min | 1.33 | 1.11 |
| [Miranda 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC3763284/) | Bench press | 12 | 1, 3 min | 1.43 | 1.10 |
| [Jambassi Filho 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3761766/) | Leg press | 17 | 1, 3 min | 3.60 | 0.88 |

The fitting study is a different paper by [Willardson and Burkett](https://paulogentil.com/pdf/The%20Effect%20of%20Rest%20Interval%20Length%20on%20Bench%20Press%20Performance%20With%20Heavy%20vs.%20Light%20Loads.pdf), also from 2006, with 16 men.

**Left out.** Three studies did not fit the plan. [Richmond and Godard 2004](https://paulogentil.com/pdf/The%20Effects%20of%20Varied%20Rest%20Periods%20Between%20Sets%20to%20Failure%20Using%20the%20Bench%20Press%20in%20Recreationally%20Trained%20Men.pdf) and [Millender 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8758160/) show the needed numbers only in a figure. [Maia 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC5812862/) paired each set with another exercise. Later exercises in the Senna and Miranda sessions were left out because they start tired. In the squat and bench study the order alternated, so both were kept.

## Results on made-up workouts

Twelve made-up lifters with one-rep noise, learning from 12 workouts and tested on the next 12. The first two rows were generated by this same model, so they show what is possible if it is right.

| World | Rest-aware model | Usual drop |
|---|---:|---:|
| Rest matters and varies | 0.82 | 2.35 |
| Rest matters, always 2 min | 0.81 | 1.56 |
| Rest has no effect | 1.53 | **0.97** |

The last row is the risk: if rest did not matter for a lifter, this model would do worse than the usual drop.

## Limits

- Group averages hide differences between people. Single lifters will be harder to forecast.
- Three of the five studies compared only two rest times. No study supplied individual results.
- The slow recovery rate landed on the fastest value allowed, so these short sessions do not pin it down.
- The prior widths, the noise level and the Epley constant are assumptions.
- This covers minutes within one workout. It says nothing about recovery between days.

## What comes next

Run the model quietly beside the usual-drop rule on logged workouts with rest times. Show it only if it wins for real lifters. Start new lifters from the published rates and let their own sets adjust them.

## Reproduce

```sh
node experiments/rest.mjs docs/rest/studies.csv docs/rest
node --test prototype/fatigue.test.mjs experiments/rest.test.mjs
```
