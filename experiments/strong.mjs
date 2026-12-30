// Single-exercise first sets. No current effort or achieved reps enter a forecast.
import { readFileSync } from "node:fs";
import { evaluate } from "./effort.mjs";
import { probe } from "./frequency.mjs";
import { median } from "../prototype/static/personal.js";

function errors(visits) {
  const rows = evaluate(visits, false, false);
  let ema;
  visits.forEach((v, i) => {
    if (i >= 6) {
      const r = rows[i - 6];
      r.order = v.order;
      r.bias.ema = ema - v.y;
      r.bias.lastThree = median(visits.slice(i - 3, i).map((t) => t.y)) - v.y;
    }
    ema = i === 0 ? v.y : 0.3 * v.y + 0.7 * ema;
  });
  return rows;
}

export function score(visits) {
  const all = errors(visits);
  const ratedVisits = visits.filter((v) => v.rated);
  const rated = errors(ratedVisits);
  const byTarget = new Map(all.map((r) => [r.target, r.bias]));
  const matched = rated.map((r) => ({ ...r, bias: byTarget.get(r.target) }));
  const pairs = [],
    timing = [];
  for (const [i, v] of ratedVisits.entries()) {
    const prev = ratedVisits[i - 1];
    // Block indices include missing, unrated and ambiguous exposures.
    if (!prev || prev.index + 1 !== v.index) continue;
    const current = {
      load: v.load,
      session: v.index,
      y: v.y,
      logGap: Math.log((v.order - prev.order) / 60),
      previousRPE: prev.rpe,
    };
    const gap = probe(pairs, current, ["logGap"]);
    if (gap) {
      const effort = probe(pairs, current, ["previousRPE"]);
      const both = probe(pairs, current, ["logGap", "previousRPE"]);
      timing.push({
        ...rated[i - 6],
        rotatedMAE: gap.rotatedMAE,
        bias: {
          ...rated[i - 6].bias,
          base: gap.base - v.y,
          gap: gap.augmented - v.y,
          previousRPE: effort.augmented - v.y,
          both: both.augmented - v.y,
        },
      });
    }
    pairs.push(current);
  }
  return { rated, all, matched, timing };
}

if (import.meta.main)
  process.stdout.write(
    JSON.stringify(JSON.parse(readFileSync(0, "utf8")).map(score)),
  );
