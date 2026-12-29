// Post-hoc check of load eligibility only. Missing setup and intent stay unknown.
import { readFileSync } from "node:fs";
import { local, median, predict } from "../prototype/static/personal.js";
import { supported } from "../prototype/static/twin.js";

export function audit(series, ratedOnly) {
  const groups = new Map(
    ["all", "outside", "supported", "supported_change", "three_exact"].map(
      (name) => [name, { group: name, n: 0, v2: 0, closest3: 0, different: 0 }],
    ),
  );
  for (const visits of series) {
    const past = [];
    for (const v of visits) {
      if (ratedOnly && !v.rated) continue;
      if (past.length >= 6) {
        const same = (s) => Math.abs(s.load - v.load) < 1e-7;
        const eligible = supported(past, v.load);
        const exact = past.filter(same);
        const v2 = predict(past, v.load);
        const alt = local(past, v.load, 3);
        const categories = ["all", eligible ? "supported" : "outside"];
        if (eligible && !same(past.at(-1))) categories.push("supported_change");
        if (exact.length >= 3) categories.push("three_exact");
        for (const key of categories) {
          const g = groups.get(key);
          g.n++;
          g.v2 += Math.abs(v2 - v.y);
          g.closest3 += Math.abs(alt - v.y);
          g.different += Number(v2 !== alt);
          if (key === "three_exact") {
            g.exactMedian =
              (g.exactMedian ?? 0) +
              Math.abs(median(exact.map((s) => s.y)) - v.y);
          }
        }
      }
      past.push(v);
    }
  }
  return Array.from(groups.values(), (g) => {
    if (!g.n) return { group: g.group, n: 0 };
    const row = {
      group: g.group,
      n: g.n,
      different: g.different,
      v2: g.v2 / g.n,
      closest3: g.closest3 / g.n,
      delta: (g.closest3 - g.v2) / g.n,
    };
    if (g.exactMedian !== undefined) row.exactMedian = g.exactMedian / g.n;
    return row;
  });
}

if (import.meta.main) {
  const sources = JSON.parse(readFileSync(0, "utf8"));
  const result = [];
  for (const [source, series] of Object.entries(sources)) {
    for (const sample of ["rated", "all"]) {
      for (const row of audit(series, sample === "rated"))
        result.push({ source, sample, ...row });
    }
  }
  process.stdout.write(JSON.stringify(result));
}
