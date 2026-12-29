# Project vision

Imported from [Notion](https://app.notion.com/p/437470d2ef4981818de0c38dc006ad55) on 2026-12-15. Original project notes; proposed choices remain provisional. Revised on 2026-12-29 to put sports science models ahead of software references.

[Scientific research](research/phase-01-scientific-foundation.md)

[Project checklist](project-checklist.md)

## Project overview

An **open-source, research-driven, self-learning muscle recovery simulation engine** to be built on sports science models and tested against real workouts, creating a personalised physiological digital twin that predicts muscle fatigue, recovery and training readiness.

## What makes it different

- **Scientifically grounded:** Exercise physiology, biomechanics and peer-reviewed research rather than arbitrary recovery timers.
- **Pretrained:** Fit and calibrate models using real experimental datasets before personal use.
- **Self-learning:** Continuously learn each individual's recovery patterns by comparing previous predictions with actual training performance and feedback, improving personal calibration over time.
- **Predictive simulation:** Forecast the effects of hypothetical workouts, rest periods, training intensity and sleep conditions.
- **Muscle-specific intelligence:** Account for individual muscles, indirect exercise involvement and accumulated systemic fatigue.
- **Scientifically validated:** Benchmark against real-world data and simpler baselines, with transparent methodology and quantified uncertainty.
- **Open-source infrastructure:** A standalone engine that developers, researchers and fitness applications can integrate.

## User experience

A premium, interactive anatomical muscle map that translates complex scientific calculations into intuitive recovery heatmaps, animated forecasts, individual muscle insights and hypothetical workout simulations. Keep the science accessible without overwhelming users or implying unsupported precision.

## Open-source foundations

| Project | Licence | Potential reuse |
| --- | --- | --- |
| [MyoSuite](https://github.com/MyoHub/myosuite) | Apache 2.0 | Physiological muscle models and fatigue mechanics |
| [OpenSim](https://github.com/opensim-org/opensim-core) | Apache 2.0 | Musculoskeletal modelling and biomechanics |
| [rtSD](https://github.com/JacobBowie/rtsd) | MIT | Fitness-fatigue equations and adaptation simulation |
| [MiroFish](https://github.com/666ghj/MiroFish) | AGPL-3.0 | Background reference for running and saving simulations. No physiology |

The engine's direction comes from sports science models that hold up against real workouts. These repositories are supporting references. Reuse suitable permissively licensed components rather than reinventing them. Apache 2.0 is the proposed licence for our own engine, not a final decision. Verify repository, dependency, asset and dataset licences before reuse.

## Development approach

1. Research existing physiological models, repositories and experimental datasets.
2. Develop the standalone prediction and simulation engine.
3. Fit models, quantify uncertainty and validate against held-out real-world data.
4. Develop continuous personal calibration and integrate the Hevy API once the engine is mature; optionally incorporate other health data and feedback.
5. Build the polished anatomical dashboard and interactive future-workout simulation experience.

**Key challenge:** Hevy workout logs and synthetic data alone cannot establish physiological recovery accuracy. Reliable outcome measurements, experimental data and prospective validation are essential.

**Ultimate vision:** Not another fitness tracker, but a continuously evolving physiological digital twin that learns how your body responds to training and predicts how it may respond next. Scientific accuracy and measurable predictive performance are the defining goals.
