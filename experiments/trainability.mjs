// Aggregate-only report. See docs/trainability/protocol.md for the locked test.
import { readFileSync, writeFileSync } from "node:fs";
import { decision, forecast, ready } from "../prototype/static/recovery.js";
import { mean } from "../prototype/static/personal.js";
import { group, random, table } from "./pooled.mjs";
import { results, percentiles } from "./recovery.mjs";
import { csv } from "./rest.mjs";

const partitions = (rows, key) => [...group(rows, (r) => r[key]).values()];
const average = (rows, key) => mean(rows.map((r) => r[key]));

// Each study gets one vote, each person within it gets the same share.
// Smoothing weights time points within a person, never study size.
export function empirical(rows, h, method) {
  const studies = partitions(
    rows.filter(
      (r) =>
        r.hours >= 24 && r.hours <= 72 && (method !== "hour" || r.hours === h),
    ),
    "study",
  );
  const points = [];
  for (const study of studies) {
    const people = partitions(study, "person");
    for (const person of people) {
      const weights = person.map((r) =>
        method === "smooth" ? Math.exp(-Math.abs(r.hours - h) / 24) : 1,
      );
      const total = weights.reduce((a, b) => a + b, 0);
      person.forEach((r, i) =>
        points.push({
          v: r.actual,
          w: weights[i] / total / people.length / studies.length,
        }),
      );
    }
  }
  if (!points.length) throw Error("No matching training data");
  const q = percentiles(points);
  return {
    estimate: q[10],
    range: [q[2], q[18]],
    chance: Math.min(
      1,
      points.reduce((s, p) => s + (p.v >= ready ? p.w : 0), 0),
    ),
  };
}
export function score(f, y) {
  if (!Number.isFinite(y)) throw Error("Invalid strength");
  const hit = y >= ready,
    { trainable, confidence } = decision(f.chance);
  const [low, high] = f.range ?? [];
  return {
    strength: y,
    estimate: f.estimate,
    mae: Math.abs(y - f.estimate),
    ready: +hit,
    chance: f.chance,
    brier: (f.chance - Number(hit)) ** 2,
    falseYes: +(trainable === true && !hit),
    falseNo: +(trainable === false && hit),
    ties: +(trainable === null),
    confidence,
    correct: +(trainable === hit),
    coverage: +(low <= y && y <= high),
    width: high - low,
  };
}
function summary(rows) {
  const keys = Object.keys(rows[0].metrics);
  const reduce = (items) =>
    Object.fromEntries(keys.map((k) => [k, average(items, k)]));
  const people = partitions(rows, "person").map((p) =>
    reduce(p.map((r) => r.metrics)),
  );
  return { people: people.length, visits: rows.length, ...reduce(people) };
}
export function paired(rows, key) {
  const studies = partitions(rows, "study").map((s) =>
    partitions(s, "person").map((p) =>
      mean(p.map((r) => r.metrics[key] - r.base[key])),
    ),
  );
  const next = random(20270102),
    sample = (a) => a[Math.floor(next() * a.length)];
  const draws = Array.from({ length: 4000 }, () =>
    mean(
      studies.map(() => {
        const people = sample(studies);
        return mean(people.map(() => sample(people)));
      }),
    ),
  ).sort((a, b) => a - b);
  return {
    difference: mean(studies.map((s) => mean(s))),
    low: draws[100],
    high: draws[3899],
  };
}
export function evaluate(train, test, external) {
  const output = [];
  const cache = new Map();
  for (const r of test) {
    const h = r.hours;
    if (!cache.has(h))
      cache.set(h, {
        ...(external
          ? { app: forecast("unknown", h), usual: forecast("usual", h) }
          : {}),
        full: { estimate: 100, chance: 1 },
        fixed: empirical(train, h, "fixed"),
        hour: empirical(train, h, "hour"),
        smooth: empirical(train, h, "smooth"),
      });
    const models = cache.get(h),
      base = score(models.app ?? models.fixed, r.actual);
    for (const [model, f] of Object.entries(models))
      output.push({ ...r, model, base, metrics: score(f, r.actual) });
  }
  return output;
}
if (process.argv[1] === import.meta.filename) {
  const [local, docs] = process.argv.slice(2);
  const load = (path) => table(readFileSync(local + "/" + path, "utf8"));
  const save = (file, rows) =>
    writeFileSync(docs + "/" + file + ".csv", csv(rows));
  const old = results(load("pooled/days.csv")).filter((r) =>
    [24, 48, 72].includes(r.hours),
  );
  const fresh = load("screen/visits.csv").map((r) => ({
    ...r,
    study: "leg",
    hours: 24,
    actual: (100 * r.now) / r.before,
  }));
  const holdout = evaluate(old, fresh, true);
  const later = load("check/people.csv")
    .filter((r) => ["complex", "squat", "ages", "cooling"].includes(r.study))
    .map((r) => ({ ...r, hours: +r.hours, actual: (100 * r.now) / r.before }));
  const dev = [...old, ...later];
  const folds = partitions(dev, "study").flatMap((test) =>
    evaluate(
      dev.filter((r) => r.study !== test[0].study),
      test,
      false,
    ),
  );
  const comparisons = [];
  for (const [name, rows] of [
    ["leg", holdout],
    ["development", folds],
  ]) {
    const summaries = [];
    for (const [model, g] of group(rows, (r) => r.model)) {
      for (const [scope, s] of name === "leg"
        ? [["both", g], ...group(g, (r) => r.arm)]
        : group(g, (r) => r.study)) {
        const a = summary(s);
        if (model === "full") a.coverage = a.width = "";
        summaries.push({ scope, model, ...a });
      }
      for (const metric of ["mae", "brier"])
        comparisons.push({
          test: name,
          model,
          against: name === "leg" ? "app" : "fixed",
          metric,
          ...paired(g, metric),
        });
    }
    save(name, summaries);
  }
  save("paired", comparisons);
  // Replay the displayed probability on already scored files. Never count this
  // as independent evidence for the fixed 90% override selected from them.
  const audit = later.map((r) => ({
    ...r,
    metrics: score(forecast(r.kind, r.hours), r.actual),
  }));
  const calibration = [];
  for (const [bin, rows] of group(
    audit,
    (r) => Math.floor(r.metrics.confidence * 10) * 10,
  )) {
    const files = partitions(rows, "study").map(summary);
    calibration.push({
      bin,
      studies: files.length,
      peopleWithinBin: files.reduce((s, f) => s + f.people, 0),
      confidence: average(files, "confidence"),
      correct: average(files, "correct"),
      falseYes: average(files, "falseYes"),
      falseNo: average(files, "falseNo"),
    });
  }
  save(
    "calibration",
    calibration.sort((a, b) => a.bin - b.bin),
  );
  // Personal update: forecast the second visit from the first in the
  // velocity-loss file. Exclude the entire study from the shared estimate.
  const visits = load("check/people.csv").filter((r) => r.study === "velocity");
  const other = old.filter((r) => r.study !== "loss");
  const references = {
    pooled: empirical(other, 24, "hour"),
    familiar: empirical(
      other.filter((r) => r.kind === "usual"),
      24,
      "hour",
    ),
    full: { estimate: 100 },
  };
  const pairedVisits = partitions(visits, "person").filter(
    (p) => p.length === 2,
  );
  const personal = [];
  for (const [reference, ref] of Object.entries(references))
    for (const weight of [0, 0.5, 1]) {
      const g = pairedVisits.map((p) => {
        const result = (tag) => {
          const r = p.find((r) => r.test === tag);
          return (100 * r.now) / r.before;
        };
        const past = result("first"),
          y = result("second");
        const estimate = (1 - weight) * ref.estimate + weight * past;
        return {
          study: "velocity",
          person: p[0].person,
          metrics: { mae: Math.abs(estimate - y) },
          base: { mae: Math.abs(ref.estimate - y) },
        };
      });
      personal.push({ reference, weight, ...summary(g), ...paired(g, "mae") });
    }
  save("personal", personal);
}
