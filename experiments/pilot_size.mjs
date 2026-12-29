// Paired-error noise for study planning. Aggregates only leave this process.
import { readFileSync } from "node:fs";
import { local, mean, predict } from "../prototype/static/personal.js";
import { supported } from "../prototype/static/twin.js";

export function pairs(series, from, to, inRange) {
  return series
    .map((visits) =>
      visits.flatMap((v, i) => {
        if (i < from || i >= to) return [];
        const past = visits.slice(0, i);
        if (inRange && !supported(past, v.load)) return [];
        const v2 = predict(past, v.load),
          alt = local(past, v.load, 3);
        return [
          { d: Math.abs(alt - v.y) - Math.abs(v2 - v.y), split: v2 !== alt },
        ];
      }),
    )
    .filter((rows) => rows.length);
}

export function describe(groups) {
  const all = groups.flat(),
    centre = mean(all.map((r) => r.d)),
    variance = mean(all.map((r) => (r.d - centre) ** 2)),
    clustered =
      groups.reduce(
        (t, g) => t + g.reduce((s, r) => s + r.d - centre, 0) ** 2,
        0,
      ) / all.length;
  return {
    forecasts: all.length,
    exercises: groups.length,
    delta: centre,
    sd: Math.sqrt(variance),
    disagree: mean(all.map((r) => Number(r.split))),
    design_effect: clustered / variance,
  };
}

if (import.meta.main) {
  const logs = JSON.parse(readFileSync(0, "utf8"));
  const out = [];
  for (const [source, series] of Object.entries(logs))
    for (const [window, from, to, inRange] of [
      ["every forecast", 6, Infinity, false],
      ["in range", 6, Infinity, true],
      ["in range, visits 7-24", 6, 24, true],
    ])
      out.push({
        source,
        window,
        ...describe(pairs(series, from, to, inRange)),
      });
  process.stdout.write(JSON.stringify(out));
}
