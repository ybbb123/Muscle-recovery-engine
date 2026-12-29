// Conditional first-set reference. Only completed comparable work updates it.
import { comparable, first, kg, reconcile } from "./journal.js";
import { mean, median, predict } from "./personal.js";

export const hour = 3600000;
export const model = "personal-load-v2";

function snapshot(state, now) {
  const sessions = state.sessions
    .map((h) => h.findLast((r) => r.saved <= now))
    .filter(Boolean)
    .map((r) => [r]);
  const { visible, linked, pending } = reconcile({ ...state, sessions });
  if (pending.length) return null;
  return visible.filter(
    (r) => r.origin === "manual" && !linked.has(r.id) && r.at < now,
  );
}

export function targets(state, now) {
  const out = [];
  for (const row of snapshot(state, now) ?? []) {
    const r = first(row);
    if (!comparable(r, r)) continue;
    const prior = out.find((t) => comparable(r, t));
    if (prior) prior.n++;
    else {
      const { move, setup, basis, side, unit, load, rir } = r;
      out.push({ move, setup, basis, side, unit, load, rir, n: 1 });
    }
  }
  return out.sort((a, b) => b.n - a.n);
}

function history(rows, t) {
  const matches = [];
  for (const row of rows) {
    const r = first(row);
    if (!r || !comparable(r, { ...t, load: r.load, unit: r.unit })) continue;
    matches.push({
      load: kg(r),
      y: r.reps,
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
  const loads = samples.map((s) => s.load);
  if (
    exact.length < 3 &&
    (n < 6 || load < Math.min(...loads) || load > Math.max(...loads))
  )
    return null;
  const baseline = median(
    (exact.length >= 3 ? exact : samples).map((s) => s.y),
  );
  const checks = [];
  const latest = samples.slice(-40);
  // Reconstruct earlier inputs using the revisions available at the time.
  // Both the current label and all other observations at its time are excluded.
  for (const s of latest) {
    const prefix = snapshot(state, s.at - 1);
    if (!prefix) continue;
    const past = history(prefix, t);
    if (past.length < 6) continue;
    const y = past.map((x) => x.y),
      estimate = predict(past, s.load);
    const radius = spread(
      checks.filter((c) => c.saved < s.at).map((c) => c.model),
    );
    const error = (v) => Math.abs(v - s.y);
    checks.push({
      at: s.at,
      saved: s.saved,
      band: interval(estimate, radius),
      actual: s.y,
      model: error(estimate),
      median: error(median(y)),
      last: error(y.at(-1)),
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
  const estimate = n >= 6 ? predict(samples, load) : baseline;
  const radius = spread(checks.map((c) => c.model));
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
