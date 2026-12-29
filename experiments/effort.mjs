// Reuse the frozen forecast and load eligibility code on each independent history.
import { readFileSync } from "node:fs";
import { replay } from "./median.mjs";
import { supported } from "../prototype/static/twin.js";

export function evaluate(visits, restrict, match) {
  const history = restrict ? visits.filter((v) => v.rated) : visits;
  const errors = replay(history, false);
  let rated = history.slice(0, 6).filter((v) => v.rated).length;
  return errors.flatMap((error, i) => {
    const k = i + 6;
    const visit = history[k];
    const include = !match || (visit.rated && rated >= 6);
    if (visit.rated) rated++;
    if (!include) return [];
    return [
      {
        ...error,
        target: visit.index,
        supported: supported(history.slice(0, k), visit.load),
        hours: (visit.order - history[k - 1].order) / 60,
      },
    ];
  });
}

if (import.meta.main) {
  const { archive, later } = JSON.parse(readFileSync(0, "utf8"));
  process.stdout.write(
    JSON.stringify({
      later: later.map((v) => evaluate(v, false, false)),
      exclude8: later.map((v) => evaluate(v, true, false)),
      restored: later.map((v) => evaluate(v, false, true)),
      archive: archive.map((v) => evaluate(v, false, false)),
    }),
  );
}
