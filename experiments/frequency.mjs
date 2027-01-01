// Each call sees one exercise for one participant. Days are ordinal, never hours.
import { readFileSync } from "node:fs";
import { replay } from "./controlled.mjs";
import { fit } from "../prototype/static/ridge-v1.js";
import { median } from "../prototype/static/personal.js";

const features = {
  logGap: ["logGap"],
  prs: ["prs"],
  previousRPE: ["previousRPE"],
  combined: ["logGap", "prs", "previousRPE"],
};

export function probe(past, current, fields) {
  const complete = (s) => fields.every((k) => Number.isFinite(s[k]));
  if (!complete(current)) return null;
  const train = past.filter(complete);
  if (train.length < 6) return null;
  const base = (s) => [Math.log(s.load), s.session];
  const extra = (s) => fields.map((k) => s[k]);
  function predict(shift) {
    const samples = train.map((s, i) => ({
      x:
        shift === null
          ? base(s)
          : base(s).concat(extra(train[(i + shift) % train.length])),
      y: s.y,
    }));
    return fit(samples)(
      shift === null ? base(current) : base(current).concat(extra(current)),
    );
  }
  const out = { base: predict(null), augmented: predict(0) };
  if (fields.length === 1 && fields[0] === "logGap") {
    // Preserve the values and ordering up to a cyclic shift. Average losses,
    // never predictions, so the control does not become an ensemble.
    let loss = 0;
    for (let i = 1; i < train.length; i++)
      loss += Math.abs(predict(i) - current.y);
    out.rotatedMAE = loss / (train.length - 1);
  }
  return out;
}

export function score(series) {
  const { condition, visits, lift } = series;
  const trad = condition === "TRAD";
  const last = trad ? 25 : condition === "6D" ? 48 : 24;
  const rows = replay(series);
  const history = [];
  let ema;
  for (const v of visits) {
    const current = trad
      ? { ...v, previousRIR: history.at(-1)?.rir }
      : { ...v, logGap: v.gap > 0 ? Math.log(v.gap) : null };
    if (history.length >= 6) {
      const row = rows[history.length - 6];
      // Rebuild study-specific strata. The earlier study had a different end.
      row.groups = row.groups.filter((name) => name !== "lastFive");
      row.groups.push(lift, condition);
      if (v.session > last - 5) row.groups.push("lastFive");
      if (v.gap === 1) row.groups.push("oneDay");
      Object.assign(row.models, {
        lastThree: median(history.slice(-3).map((s) => s.y)),
        ema,
        trend: row.trend,
      });
      if (trad) row.models.ten = 10;
      // Keep post-hoc controls outside the planned simple-model ranking.
      const single = (feature) =>
        fit(history.map((s) => ({ x: [feature(s)], y: s.y })))([feature(v)]);
      row.exploratory = {
        loadOnly: single((s) => Math.log(s.load)),
        sessionOnly: single((s) => s.session),
      };
      const inputs = trad ? { previousRIR: ["previousRIR"] } : features;
      for (const [name, fields] of Object.entries(inputs)) {
        row.probes[name] = probe(history, current, fields);
      }
    }
    history.push(current);
    ema = ema === undefined ? v.y : 0.3 * v.y + 0.7 * ema;
  }
  return rows;
}

if (import.meta.main) {
  const series = JSON.parse(readFileSync(0, "utf8"));
  process.stdout.write(JSON.stringify(series.flatMap(score)));
}
