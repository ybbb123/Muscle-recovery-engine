// Local, matched first-set model. All times are UTC milliseconds. No population
// parameters. Exponential windows are basis functions, not recovery constants.
import { comparable, first, kg, reconcile, work } from "./journal.js";

export const hour = 3600000;
export const model = "matched-ridge-v1";
const sum = (xs) => xs.reduce((a, b) => a + b, 0);
const mean = (xs) => sum(xs) / xs.length;
const dot = (x, y) => sum(x.map((v, j) => v * y[j]));
const median = (xs) => {
  const s = xs.toSorted((a, b) => a - b);
  return (s[Math.floor(s.length / 2)] + s[Math.floor((s.length - 1) / 2)]) / 2;
};

function snapshot(state, now) {
  // A correction saved later must not erase an older version at an earlier cutoff.
  const histories = state.sessions
    .map((h) => h.findLast((r) => r.saved <= now))
    .filter(Boolean);
  return reconcile({ ...state, sessions: histories.map((r) => [r]) });
}

export function targets(state, now) {
  const { visible, linked, pending } = snapshot(state, now);
  if (pending.length) return [];
  const out = [];
  for (const row of visible) {
    if (
      row.origin !== "manual" ||
      linked.has(row.id) ||
      row.saved > now ||
      row.at >= now
    )
      continue;
    const r = first(row);
    if (!r || !comparable(r, r)) continue;
    const prior = out.find((t) => comparable(r, t));
    if (prior) prior.n++;
    else {
      const { move, setup, basis, side, unit, load, rir } = r;
      out.push({ move, setup, basis, side, unit, load, rir, n: 1 });
    }
  }
  return out.sort((a, b) => b.n - a.n);
}

const muscles = (m) => (m?.primary ? [...m.primary, ...m.secondary] : []);
// Separate counts from known volume and effort. Never convert set counts into
// equivalent kg, or assign fractions of a compound lift to individual muscles.
function dose(row, t, db) {
  const values = [0, 0, 0, 0, 0, 0];
  const ids = muscles(db.get(t.move));
  for (const item of row.items) {
    if (
      t.side !== "both" &&
      ["left", "right"].includes(item.side) &&
      item.side !== t.side
    )
      continue;
    if (item.move !== t.move) {
      if (
        muscles(db.get(item.move)).some((id) => ids.includes(id)) ||
        ids.includes(item.region)
      )
        values[5] += work(item);
      continue;
    }
    values[0] += work(item);
    if (!item.sets) {
      values[3] += work(item);
      values[4] += work(item);
      continue;
    }
    for (const set of item.sets) {
      if (set.kind === "warmup") continue;
      if (
        set.load != null &&
        set.reps != null &&
        item.basis === t.basis &&
        item.setup === t.setup &&
        item.side === t.side &&
        ["kg", "lb"].includes(item.unit) &&
        ["total", "per hand", "machine"].includes(t.basis)
      )
        values[1] += kg({ ...item, ...set }) * set.reps;
      else values[3]++;
      if (set.rir != null) values[2] += set.rir;
      else values[4]++;
    }
  }
  return { at: row.at, values };
}

// Each memory is a sum of exponentially discounted observations. Propagate
// forward once per event time so the journal never needs an N by N matrix.
const windows = [24, 72];
const blank = () => Array(windows.length * 6).fill(0);
function advance(x, elapsed) {
  const decay = windows.map((w) => Math.exp(-elapsed / hour / w));
  return x.map((v, j) => v * decay[Math.floor(j / 6)]);
}
function add(x, values) {
  return x.map((v, j) => v + values[j % 6]);
}

function replay(rows, t, db, now) {
  const samples = [];
  let x = blank(),
    clock = rows[0]?.at ?? now;
  for (let i = 0; i < rows.length; ) {
    const at = rows[i].at;
    const before = advance(x, at - clock);
    x = before;
    clock = at;
    do {
      const row = rows[i++];
      const r = first(row);
      if (comparable(r, t)) samples.push({ at, x: before, y: r.reps });
      x = add(x, dose(row, t, db).values);
    } while (i < rows.length && rows[i].at === at);
  }
  return { samples, history: advance(x, now - clock) };
}

function interval(center, radius) {
  return radius == null
    ? null
    : [Math.max(0, Math.floor(center - radius)), Math.ceil(center + radius)];
}
function spread(errors) {
  if (errors.length < 5) return null;
  const radius = errors.toSorted((a, b) => a - b)[
    Math.ceil(0.8 * errors.length) - 1
  ];
  return radius > 1e-8 ? radius : null;
}

// Small positive definite normal system. Standardisation uses only fit rows.
// Penalise slopes, leave the person's mean unpenalised. Clamp to observed support.
export function fit(samples) {
  const y = samples.map((r) => r.y),
    center = mean(y);
  const cols = samples[0].x.map((_, j) => samples.map((r) => r.x[j]));
  const mu = cols.map(mean);
  const sd = cols.map((c, j) =>
    Math.sqrt(mean(c.map((v) => (v - mu[j]) ** 2))),
  );
  const scale = (v, j) => (sd[j] > 1e-8 ? (v - mu[j]) / sd[j] : 0);
  const z = cols.map((c, j) => c.map((v) => scale(v, j)));
  const a = z.map((c, i) => [
    ...z.map((d, j) => dot(c, d) + (i === j ? 6 : 0)),
    dot(
      c,
      y.map((v) => v - center),
    ),
  ]);
  for (let i = 0; i < a.length; i++) {
    const pivot = a[i][i];
    a[i] = a[i].map((v) => v / pivot);
    for (let k = 0; k < a.length; k++)
      if (i !== k) a[k] = a[k].map((v, j) => v - a[k][i] * a[i][j]);
  }
  const beta = a.map((r) => r.at(-1));
  const min = Math.min(...y),
    max = Math.max(...y);
  return (x) => Math.min(max, Math.max(min, center + dot(x.map(scale), beta)));
}

export function learn(state, t, db, now = Date.now()) {
  const { visible, linked, pending } = snapshot(state, now);
  if (!t || pending.length) return null;
  const rows = visible
    .filter(
      (r) =>
        r.origin === "manual" &&
        !linked.has(r.id) &&
        r.at < now &&
        r.saved <= now,
    )
    .reverse();
  const { samples, history } = replay(rows, t, db, now);
  const n = samples.length;
  if (n < 3) return null;
  const y = samples.map((s) => s.y),
    baseline = median(y);
  // Retrospective reconstruction on current revisions, distinct from locked
  // predictions. Keep a bounded window for interactive calibration.
  const checks = [];
  for (let i = Math.max(6, n - 40); i < n; i++) {
    const past = samples.slice(0, i).filter((s) => s.at < samples[i].at);
    if (past.length < 6) continue;
    const actual = samples[i].y;
    const error = (v) => Math.abs(v - actual);
    const predicted = fit(past)(samples[i].x);
    const radius = spread(
      checks.filter((c) => c.at < samples[i].at).map((c) => c.model),
    );
    checks.push({
      at: samples[i].at,
      band: interval(predicted, radius),
      actual,
      model: error(predicted),
      median: error(median(past.map((s) => s.y))),
      last: error(past.at(-1).y),
      frozen: error(median(y.slice(0, 6))),
    });
  }
  const mae = checks.length
    ? Object.fromEntries(
        ["model", "median", "last", "frozen"].map((k) => [
          k,
          mean(checks.map((c) => c[k])),
        ]),
      )
    : null;
  const intervals = checks.filter((c) => c.band);
  const calibration = intervals.length
    ? {
        count: intervals.length,
        hits: intervals.filter(
          (c) => c.actual >= c.band[0] && c.actual <= c.band[1],
        ).length,
        width: mean(intervals.map((c) => c.band[1] - c.band[0])),
      }
    : null;
  const radius = spread(checks.map((c) => c.model));
  const predict = n >= 6 ? fit(samples) : () => baseline;
  const maxima = samples[0].x.map((_, i) =>
    Math.max(...samples.map((s) => s.x[i])),
  );
  function forecast(at, plan = []) {
    if (
      !Number.isFinite(at) ||
      at < now ||
      plan.some((p) => !Number.isFinite(p.at) || p.at < now || p.at >= at)
    )
      throw Error("Schedule proposed work before the test.");
    let x = advance(history, at - now);
    for (const session of plan) {
      const extra = advance(
        add(blank(), dose(session, t, db).values),
        at - session.at,
      );
      x = x.map((v, j) => v + extra[j]);
    }
    const outside = x.some((v, i) => v > maxima[i] + 1e-8);
    const estimate = predict(x);
    const band = interval(estimate, radius);
    return { at, estimate, band, radius, outside };
  }
  return {
    model: n >= 6 ? model : "median",
    n,
    baseline,
    mae,
    calibration,
    checks: checks.length,
    forecast,
    sources: rows.map((r) => [r.id, r.rev]),
  };
}

// Regional readiness proxy. Require agreement across the entire error envelope
// of each primary lift. Shared performance cannot identify the limiting tissue.
export function signal(probes) {
  const ranges = probes.map(({ baseline, band }) =>
    band?.map((v) => v - baseline),
  );
  if (!ranges.length || ranges.some((x) => !x)) return "Insufficient data";
  if (probes.some((p) => p.outside)) return "Uncertain";
  if (ranges.every(([lo]) => lo > 0)) return "Above usual";
  if (ranges.every(([, hi]) => hi < 0)) return "Below usual";
  return "Uncertain";
}
