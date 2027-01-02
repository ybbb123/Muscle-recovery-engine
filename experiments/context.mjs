// Use only earlier session reports. No guessed calendar intervals.
import { readFileSync, writeFileSync } from "node:fs";
import { fit } from "../prototype/static/ridge-v1.js";
import { predict, mean } from "../prototype/static/personal.js";
import { paired } from "./trainability.mjs";
import { group } from "./pooled.mjs";
import { csv } from "./rest.mjs";

export function replay({ person, visits }, field) {
  const past = [],
    out = [];
  let accumulated = null;
  for (const v of visits) {
    const count = v.prior["sets.performed"];
    // Carry half the preceding state per visit as an exploratory feature.
    // Restart after a missing report or a gap in the recorded outcomes.
    if (past.length && v.session !== past.at(-1).session + 1)
      accumulated = null;
    accumulated = Number.isFinite(count)
      ? count + 0.5 * (accumulated ?? 0)
      : null;
    const value = field === "carry" ? accumulated : v.prior[field];
    const valid = past.filter((r) => Number.isFinite(r.value));
    if (valid.length >= 6 && Number.isFinite(value)) {
      const run = (extra) => {
        const x = (r) => [
          Math.log(r.load),
          r.session,
          ...(extra ? [r.value] : []),
        ];
        return fit(valid.map((r) => ({ x: x(r), y: r.y })))(x({ ...v, value }));
      };
      const error = (y) => Math.abs(v.y - y);
      out.push({
        study: "curls",
        person,
        session: v.session,
        base: { mae: error(run(false)) },
        metrics: { mae: error(run(true)) },
        v2: error(predict(past, v.load)),
      });
    }
    past.push({ ...v, value });
  }
  return out;
}
if (process.argv[1] === import.meta.filename) {
  const series = JSON.parse(readFileSync(0, "utf8"));
  const rows = [
    "sets.performed",
    "carry",
    "stress",
    "sleep.quality",
    "sleep.quantity",
    "nutrition",
  ].map((field) => {
    const scored = series.flatMap((s) => replay(s, field));
    const people = [...group(scored, (r) => r.person).values()];
    const avg = (fn) => mean(people.map((p) => mean(p.map(fn))));
    return {
      field,
      people: people.length,
      forecasts: scored.length,
      v2: avg((r) => r.v2),
      trend: avg((r) => r.base.mae),
      augmented: avg((r) => r.metrics.mae),
      ...paired(scored, "mae"),
    };
  });
  writeFileSync(process.argv[2], csv(rows));
}
