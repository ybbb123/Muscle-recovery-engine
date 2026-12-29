// Synthetic operation check. Nothing is read from the browser journal.
import { demo } from "../prototype/static/fixture.js";
import { learn, targets, hour } from "../prototype/static/twin.js";
const now = Date.UTC(2026, 11, 28, 12);
const journal = demo(now);
const target = targets(journal, now).find((t) => t.move === 101);
const fit = learn(journal, target, null, now);
console.log(
  JSON.stringify(
    {
      domain: "synthetic",
      target,
      model: fit.model,
      history: fit.n,
      median: fit.baseline,
      next: fit.forecast(now + hour),
      error: fit.mae,
      calibration: fit.calibration,
    },
    null,
    2,
  ),
);
