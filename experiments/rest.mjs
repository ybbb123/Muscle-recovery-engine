// Published group averages at several rest times. Plan: docs/rest/protocol.md
import { readFileSync, writeFileSync } from "node:fs";
import { fit, grid, published, replay, single } from "../prototype/static/fatigue.js";
import { mean } from "../prototype/static/personal.js";

export function read(text) {
  const [head, ...lines] = text.trim().split(/\r?\n/);
  const keys = head.split(",");
  return lines.map((line) => {
    const r = Object.fromEntries(line.split(",").map((v, i) => [keys[i], v]));
    return { ...r, rest: +r.rest, reps: r.reps.split(" ").map(Number) };
  });
}
const workout = (r) =>
  r.reps.map((reps) => ({ load: 1, reps, rir: 0, rest: r.rest }));
// Forecast every later set from set 1 alone, so no later result is used.
export function ahead(r, p) {
  return replay(
    workout(r).map((s, i) => (i ? { ...s, reps: null } : s)),
    p,
  );
}
const miss = (r, forecast) =>
  mean(forecast.map((f, i) => Math.abs(f - r.reps[i + 1])));
const label = (r) => `${r.study} ${r.exercise} ${r.group}`;

export function evaluate(rows) {
  const train = rows.filter((r) => r.role === "fit");
  const test = rows.filter((r) => r.role === "test");
  const workouts = train.map(workout);
  const models = {
    published,
    one: fit(workouts, { options: single }),
    two: fit(workouts, { options: grid }),
  };
  const share = (k) => {
    const seen = train.filter((r) => r.reps.length > k);
    return mean(seen.map((r) => r.reps[k] / r.reps[0]));
  };
  const last = Math.max(...train.map((r) => r.reps.length)) - 1;
  const out = [];
  for (const r of test) {
    const later = r.reps.slice(1);
    out.push({
      test: "A",
      study: r.study,
      exercise: r.exercise,
      group: r.group,
      rest: r.rest,
      learned: "",
      repeat: miss(r, later.map(() => r.reps[0])),
      simple: miss(r, later.map((_, i) => r.reps[0] * share(Math.min(i + 1, last)))),
      ...Object.fromEntries(
        Object.entries(models).map(([k, p]) => [k, miss(r, ahead(r, p))]),
      ),
    });
    for (const o of test) {
      if (label(o) !== label(r) || o.rest === r.rest) continue;
      const n = Math.min(o.reps.length, r.reps.length);
      let reps = r.reps[0];
      const usual = later.slice(0, n - 1).map((_, i) => {
        reps = Math.max(0, reps + o.reps[i + 1] - o.reps[i]);
        return reps;
      });
      const own = [workout(o)];
      out.push({
        test: "B",
        study: r.study,
        exercise: r.exercise,
        group: r.group,
        rest: r.rest,
        learned: o.rest,
        repeat: miss(r, later.map(() => r.reps[0])),
        simple: miss(r, usual),
        published: miss(r, ahead(r, published)),
        one: miss(r, ahead(r, fit(own, { options: single }))),
        two: miss(r, ahead(r, fit(own, { prior: models.two }))),
      });
    }
  }
  return { models, rows: out };
}
export function summary(rows) {
  const out = [];
  for (const test of ["A", "B"]) {
    const studies = [...new Set(rows.map((r) => r.study))];
    const per = studies.flatMap((study) => {
      const mine = rows.filter((r) => r.test === test && r.study === study);
      if (!mine.length) return [];
      const line = { test, study, forecasts: mine.length };
      for (const k of ["repeat", "simple", "published", "one", "two"])
        line[k] = mean(mine.map((r) => r[k]));
      return [line];
    });
    const all = { test, study: "average", forecasts: per.length };
    for (const k of ["repeat", "simple", "published", "one", "two"])
      all[k] = mean(per.map((r) => r[k]));
    out.push(...per, all);
  }
  return out;
}
export function csv(rows) {
  const keys = Object.keys(rows[0]);
  const cell = (v) =>
    typeof v === "number" && !Number.isInteger(v) ? v.toFixed(4) : v;
  return [keys, ...rows.map((r) => keys.map((k) => cell(r[k])))].join("\n") + "\n";
}

if (process.argv[1] === import.meta.filename) {
  const [data, dir] = process.argv.slice(2);
  const { models, rows } = evaluate(read(readFileSync(data, "utf8")));
  const fitted = Object.entries(models).map(([model, p]) => ({
    model,
    fast_half_life_min: Math.LN2 / p.fast / 60,
    slow_half_life_min: p.slow ? Math.LN2 / p.slow / 60 : "",
    slow_share: p.share,
  }));
  writeFileSync(`${dir}/rates.csv`, csv(fitted));
  writeFileSync(`${dir}/forecasts.csv`, csv(rows));
  writeFileSync(`${dir}/summary.csv`, csv(summary(rows)));
}
