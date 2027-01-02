// Conditional first-set reference. Only completed comparable work updates it.
import { DOUBT } from "./effort.js";
import { LOGGED, comparable, firsts, kg, reconcile, worth } from "./journal.js";
import { local, mean, median, predict } from "./personal.js";

export const hour = 3600000;
export const model = "personal-load-v2";

export function snapshot(state, now) {
  const sessions = state.sessions
    .map((h) => h.findLast((r) => r.saved <= now))
    .filter(Boolean)
    .map((r) => [r]);
  const { visible, linked, pending } = reconcile({ ...state, sessions });
  if (pending.length) return null;
  return visible.filter((r) => !linked.has(r.id) && r.at < now);
}

// Lifts to offer. A Hevy lift appears once, at its latest weight, if it was
// trained in the three months before the last workout.
const current = 90 * 24 * hour;
export function targets(state, now) {
  const out = [],
    hevy = new Map();
  const rows = snapshot(state, now) ?? [];
  const last = Math.max(...rows.map((r) => r.at));
  for (const row of rows)
    for (const r of firsts(row)) {
      if (!comparable(r, r)) continue;
      const { move, setup, basis, side, unit, load, rir } = r;
      if (basis === LOGGED) {
        // Rows run from newest to oldest.
        const prior = hevy.get(setup);
        if (prior) prior.n++;
        else if (last - row.at <= current)
          hevy.set(setup, {
            move,
            custom: setup,
            setup,
            basis,
            side,
            unit,
            load,
            rir: null,
            n: 1,
          });
        continue;
      }
      const prior = out.find((t) => comparable(r, t));
      if (prior) prior.n++;
      else out.push({ move, setup, basis, side, unit, load, rir, n: 1 });
    }
  return [...out, ...hevy.values()].sort((a, b) => b.n - a.n);
}

function history(rows, t) {
  const matches = [];
  for (const row of rows) {
    const r = firsts(row).find(
      (x) => x && comparable(x, { ...t, load: x.load, unit: x.unit }),
    );
    if (!r) continue;
    matches.push({
      load: kg(r),
      y: r.reps,
      worth: worth(r, t),
      rated: r.rir != null,
      at: row.at,
      saved: row.saved,
      source: [row.id, row.rev],
    });
  }
  // Simultaneous entries have no defensible "latest" first set.
  return matches
    .filter(
      (r, i) => r.at !== matches[i - 1]?.at && r.at !== matches[i + 1]?.at,
    )
    .reverse();
}
const same = (x, y) => Math.abs(x - y) < 1e-7;
// Shared with the external load-support audit. Warm-start medians are
// separate from the six-observation model and its accuracy report.
export function supported(past, load) {
  if (past.length < 6) return false;
  return (
    (past.some((s) => s.load <= load) && past.some((s) => s.load >= load)) ||
    past.filter((s) => same(s.load, load)).length >= 3
  );
}
function spread(errors) {
  if (errors.length < 5) return null;
  const radius = errors.toSorted((a, b) => a - b)[
    Math.ceil(errors.length * 0.8) - 1
  ];
  return radius > 0 ? radius : null;
}
function interval(center, radius) {
  return radius == null
    ? null
    : [Math.max(0, Math.floor(center - radius)), Math.ceil(center + radius)];
}
export function learn(state, t, _db, now = Date.now()) {
  if (
    !t ||
    !Number.isFinite(t.load) ||
    t.load < 0 ||
    !["kg", "lb"].includes(t.unit)
  )
    return null;
  const rows = snapshot(state, now);
  if (!rows) return null;
  const samples = history(rows, t),
    n = samples.length,
    load = kg(t);
  const exact = samples.filter((s) => same(s.load, load));
  if (exact.length < 3 && !supported(samples, load)) return null;
  const middle = (rows) => {
    const at = rows.filter((s) => same(s.load, load));
    return median((at.length >= 3 ? at : rows).map((s) => s.y));
  };
  const baseline = middle(samples);
  const point = (rows) => (n >= 6 ? predict(rows, load) : middle(rows));
  // Cache only within this reconstruction. Earlier as-of snapshots can have
  // different revisions, including values no longer in today's last 40.
  const prefixes = new Map();
  function before(at) {
    // A synced workout counts from when it was done, not when it arrived.
    if (t.basis === LOGGED) return samples.filter((s) => s.at < at);
    if (!prefixes.has(at)) {
      const prefix = snapshot(state, at - 1);
      prefixes.set(at, prefix ? history(prefix, t) : []);
    }
    return prefixes.get(at);
  }
  // Preserve the v2 spread heuristic, including errors on new loads.
  // Separately score only forecasts the app could actually offer.
  const residuals = new Map();
  function radiusAt(rows) {
    const errors = [];
    for (const s of rows.slice(-40)) {
      const past = before(s.at);
      if (past.length < 6) continue;
      const key = JSON.stringify(s.source);
      if (!residuals.has(key))
        residuals.set(key, Math.abs(predict(past, s.load) - s.y));
      errors.push(residuals.get(key));
    }
    return spread(errors);
  }
  let outsideRange = 0;
  const checks = [];
  for (const s of samples.slice(-40)) {
    const past = before(s.at);
    if (past.length < 6) continue;
    // A time correction can move an already-recorded session past itself.
    if (past.some((r) => r.source[0] === s.source[0])) continue;
    if (!supported(past, s.load)) {
      outsideRange++;
      continue;
    }
    const y = past.map((x) => x.y),
      estimate = predict(past, s.load);
    const error = (v) => Math.abs(v - s.y);
    checks.push({
      band: interval(estimate, radiusAt(past)),
      actual: s.y,
      model: error(estimate),
      closest3: error(local(past, s.load, 3)),
      median: error(median(y)),
      last: error(y.at(-1)),
      frozen: error(median(y.slice(0, 6))),
    });
  }
  const mae = checks.length
    ? Object.fromEntries(
        ["model", "closest3", "median", "last", "frozen"].map((k) => [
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
  // Past sets move to the planned effort here only, so the checks above always
  // score the plain rule.
  const estimate = point(samples.map((s) => ({ ...s, y: s.worth })));
  // A forecast moved by RPE is less certain, so its range widens.
  const shift = estimate - point(samples);
  const spreadNow = radiusAt(samples);
  const radius =
    spreadNow == null ? null : spreadNow + DOUBT * Math.abs(shift);
  const method =
    n < 6
      ? "Median"
      : same(samples.at(-1).load, load)
        ? "Last result"
        : "Closest three";
  function forecast(at, plan = []) {
    if (
      !Number.isFinite(at) ||
      at < now ||
      plan.some((p) => !Number.isFinite(p.at) || p.at < now || p.at >= at)
    )
      throw Error("Schedule proposed work before the test.");
    return {
      at,
      estimate,
      band: interval(estimate, radius),
      radius,
      method,
      recoveryAdjustment: null,
    };
  }
  return {
    model: n >= 6 ? model : "median",
    n,
    exact: exact.length,
    baseline,
    mae,
    calibration,
    checks: checks.length,
    outsideRange,
    shift,
    rated: samples.slice(-6).filter((s) => s.rated).length,
    forecast,
    observations: samples
      .slice(-12)
      .map(({ at, y, load }) => ({ at, y, load })),
    sources: samples.map((s) => s.source),
  };
}

// Map coverage describes available exercise records, never muscle readiness.
export function signal(probes) {
  if (!probes.length) return "No baseline";
  return probes.some((p) => p.n >= 6) ? "Established" : "Early";
}
