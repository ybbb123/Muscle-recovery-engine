// Independent exercise histories. No identifiable records written to disk.
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { empty } from "../prototype/static/journal.js";
import { fit, hour, learn } from "../prototype/static/ridge-v1.js";

const median = (xs) => {
  const s = xs.toSorted((a, b) => a - b);
  return (s[Math.floor((s.length - 1) / 2)] + s[Math.floor(s.length / 2)]) / 2;
};

function features(history, at, load) {
  const values = [Math.log(load), history.length];
  const prev = history.at(-1);
  const gap = prev ? (at - prev.at) / hour : 0;
  const dose = [];
  for (const tau of [24, 72]) {
    const v = [0, 0, 0, 0, 0, 0];
    for (const event of history) {
      const weight = Math.exp(-(at - event.at) / hour / tau);
      for (const { load, reps, rir } of event.sets) {
        v[0] += weight;
        if (load == null || reps == null) v[3] += weight;
        else v[1] += weight * load * reps;
        if (rir == null) v[4] += weight;
        else v[2] += weight * rir;
      }
    }
    dose.push(...v);
  }
  return {
    load_trend: values,
    gap: [...values, Math.log1p(gap)],
    dynamic: [...values, ...dose],
    dose,
  };
}

const ridge = (history, x, key) =>
  fit(history.map((e) => ({ x: e.x[key], y: e.y })))(x[key]);

function baselines(past, query, load) {
  const y = past.map((e) => e.y);
  const nearest = past.reduce((a, b) =>
    Math.abs(a.load - load) < Math.abs(b.load - load) ? a : b,
  );
  return {
    last: y.at(-1),
    median: median(y),
    recent: median(y.slice(-3)),
    ewma: y.reduce((a, b) => 0.7 * a + 0.3 * b),
    nearest: nearest.y,
    load_trend: ridge(past, query, "load_trend"),
  };
}

// Adapt one exercise into the app's journal schema. Setup and named units are
// placeholders within a single series. No unit conversion or other exercises.
const setup = {
  move: "isolated",
  setup: "fixed",
  unit: "kg",
  basis: "machine",
  side: "both",
};
function production(past, load, target, at) {
  const state = empty();
  state.sessions = past.map((p, i) => [
    {
      id: String(i),
      origin: "manual",
      saved: p.at,
      at: p.at,
      items: [
        {
          ...setup,
          sets: p.sets.map((s) => ({ ...s, kind: "normal", reason: "target" })),
        },
      ],
    },
  ]);
  const m = learn(state, { ...setup, load, rir: target }, new Map(), at);
  if (!m || m.n < 6) throw Error("production eligibility mismatch");
  return m.forecast(at).estimate;
}

export function evaluate({ visits, target, clock }) {
  const past = [],
    result = [];
  const regular = [];
  for (const v of visits) {
    const { load } = v.sets[0];
    const at = v.hours * hour;
    if (
      !(load > 0) ||
      !Number.isFinite(at) ||
      (past.length && at <= past.at(-1).at)
    )
      throw Error("Invalid observation order or load");
    const x = features(past, at, load);
    const regularAt = v.ordinal * 84 * hour;
    const z = features(regular, regularAt, load);
    if (past.length >= 6) {
      const gap = (at - past.at(-1).at) / hour;
      const matched = past.filter(
        (p) => p.load === load && p.sets[0].rir === target,
      );
      const broad = {
        ...baselines(past, x, load),
        gap: ridge(past, x, "gap"),
        regular: ridge(regular, z, "dynamic"),
        dynamic: ridge(past, x, "dynamic"),
      };
      const predictions = { broad };
      if (matched.length >= 6) {
        const reg = regular.filter(
          (p) => p.load === load && p.sets[0].rir === target,
        );
        const actual = production(past, load, target, at);
        if (Math.abs(actual - ridge(matched, x, "dose")) > 1e-7)
          throw Error("Dose reconstruction disagrees with production learner");
        predictions.matched = {
          ...baselines(matched, x, load),
          gap: ridge(matched, x, "gap"),
          regular: production(regular, load, target, regularAt),
          dynamic: actual,
        };
      }
      result.push({
        clock,
        gap,
        same: past.at(-1).load === load,
        predictions,
        y: v.sets[0].reps,
      });
    }
    const y = v.sets[0].reps;
    if (!Number.isInteger(y) || y < 1) throw Error("Invalid rep count");
    past.push({ at, load, x, sets: v.sets, y });
    regular.push({ at: regularAt, load, x: z, sets: v.sets, y });
  }
  return result;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href)
  process.stdout.write(
    JSON.stringify(JSON.parse(readFileSync(0, "utf8")).map(evaluate)),
  );
