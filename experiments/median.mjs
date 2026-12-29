// Single-exercise, single-person replay. The calling process retains only aggregates.
import { readFileSync } from "node:fs";
import { local, median, predict } from "../prototype/static/personal.js";

export function replay(visits, ratedOnly) {
  const past = [],
    errors = [];
  let previous = null;
  for (const visit of visits) {
    if (previous && visit.order <= previous.order)
      throw Error("Ambiguous time");
    previous = visit;
    if (ratedOnly && !visit.rated) continue;
    const { load } = visit;
    if (past.length >= 6) {
      const last = past.at(-1);
      const same = Math.abs(last.load - load) < 1e-7;
      const forecasts = {
        v2: predict(past, load),
        closest3: local(past, load, 3),
        allMedian: median(past.map((x) => x.y)),
        last: last.y,
        nearest: local(past, load, 1),
      };
      // Missing effort or an excluded block must not create a short repeat.
      const short =
        same &&
        visit.index === last.index + 1 &&
        visit.clock &&
        visit.order - last.order <= 72 * 60;
      errors.push({
        same,
        short,
        bias: Object.fromEntries(
          Object.entries(forecasts).map(([key, p]) => [key, p - visit.y]),
        ),
      });
    }
    past.push(visit);
  }
  return errors;
}

if (import.meta.main) {
  const groups = JSON.parse(readFileSync(0, "utf8"));
  process.stdout.write(
    JSON.stringify(
      groups.map((series) =>
        [true, false].map((rated) =>
          series.map((visits) => replay(visits, rated)),
        ),
      ),
    ),
  );
}
