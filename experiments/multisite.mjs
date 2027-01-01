// One participant and one exact machine variant per series.
import { readFileSync } from "node:fs";
import { replay } from "./controlled.mjs";
import { probe } from "./frequency.mjs";
import { fit } from "../prototype/static/ridge-v1.js";
import { median } from "../prototype/static/personal.js";

export function score(series) {
  const rows = replay(series);
  let ema;
  const past = [];
  for (const v of series.visits) {
    const current = { ...v, logGap: v.gap > 0 ? Math.log(v.gap) : null };
    if (past.length >= 6) {
      const r = rows[past.length - 6];
      const single = (f) =>
        fit(past.map((s) => ({ x: [f(s)], y: s.y })))([f(v)]);
      r.groups = r.groups.filter((g) => g !== "lastFive");
      r.groups.push(series.machine);
      if (v.day >= 57) r.groups.push("late");
      if (series.stable) r.groups.push("stable");
      Object.assign(r.models, {
        lastThree: median(past.slice(-3).map((s) => s.y)),
        ema,
        seven: 7,
        eight: 8,
        trend: r.trend,
        loadOnly: single((s) => Math.log(s.load)),
        visitOnly: single((s) => s.session),
      });
      r.gap = probe(past, current, ["logGap"]);
    }
    past.push(current);
    ema = ema === undefined ? v.y : 0.3 * v.y + 0.7 * ema;
  }
  return rows;
}

if (import.meta.main) {
  process.stdout.write(
    JSON.stringify(JSON.parse(readFileSync(0, "utf8")).flatMap(score)),
  );
}
