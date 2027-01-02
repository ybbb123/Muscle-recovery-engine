// Forecasts for the sets after the first. Evidence: docs/session/README.md, and
// docs/pooled/README.md for sets to failure.
// A visit is the ordered working sets of one exercise in one workout. A set
// without a usable result is null, so later sets keep their position.
import { LOGGED, kg } from "./journal.js";
import { EPLEY, fit, oneRep, options, pooled, replay } from "./fatigue.js";
import { median, predict } from "./personal.js";
import { snapshot, supported } from "./twin.js";

const same = (a, b) => Math.abs(a - b) < 1e-7;
const place = (k) => Math.min(k, 7);

// At an unchanged load, take the last set's reps plus this lifter's median
// change at this point in the last six chances. Otherwise apply the first-set
// rule to earlier sets at the same position.
export function nextSet(visits, today, load) {
  const past = visits.map((v) => v[0]).filter(Boolean);
  if (past.length < 6 || !Number.isFinite(load) || load <= 0) return null;
  const k = place(today.length);
  const at = [],
    changes = [];
  for (const sets of visits)
    sets.forEach((s, i) => {
      if (!s || place(i) !== k) return;
      at.push(s);
      const prior = sets[i - 1];
      if (prior && same(prior.load, s.load)) changes.push(s.y - prior.y);
    });
  const prior = today.at(-1);
  if (prior && same(prior.load, load)) {
    const change = changes.length ? median(changes.slice(-6)) : 0;
    return {
      estimate: Math.max(0, prior.y + change),
      change,
      seen: changes.length,
      method: "Usual drop",
    };
  }
  const history = at.length >= 3 ? at : past;
  return {
    estimate: predict(history, load),
    change: null,
    seen: history.length,
    method: "Same position",
  };
}

// Sets to failure. Here a set is {load, reps, rest}, with rest in seconds before
// it. Every number below comes from docs/pooled, whose test runs this code.
// Average share of the last set's reps kept at sets 2 to 6.
export const kept = [0.6959, 0.7624, 0.8588, 0.9226, 1.0462];
// 80% of misses in the test were within this many reps.
export const radius = { average: 2.56, usual: 2.67, blend: 2.39 };
// Only the kinds of movement those studies trained.
const studied = {
  "Horizontal press": "upper",
  "Knee and hip extension": "lower",
  "Knee extension": "lower",
};
export const around = (y, size) => [
  Math.max(0, Math.floor(y - size)),
  Math.ceil(y + size),
];
const rested = (s) => s.rest >= 30 && s.rest <= 300;

// Reps at another load, by the Epley formula.
export const convert = (s, load) =>
  Math.max(0, EPLEY * (oneRep(s.load, s.reps) / load - 1));
export function usual(past, today, load) {
  const k = today.length;
  const changes = past
    .filter((w) => w.length > k)
    .map((w) => w[k].reps - convert(w[k - 1], w[k].load))
    .slice(-6);
  const change = changes.length ? median(changes) : 0;
  return {
    estimate: Math.max(0, convert(today.at(-1), load) + change),
    change,
    seen: changes.length,
  };
}
// The fatigue model with rates moved from the studies towards this lifter.
export function personal(past, today, next, rates) {
  const full = (w) => w.map((s) => ({ ...s, rir: 0 }));
  const own = fit(past.map(full), { options, prior: rates });
  return replay(full([...today, next]), own).at(-1);
}

// The average drop until this lifter has done this set number before. Then the
// usual drop, blended with the fatigue model when every rest is known.
export function failureSet(visits, today, next, region) {
  const drop = usual(visits, today, next.load);
  const result = (method, estimate, extra) => ({
    method,
    estimate,
    range: around(estimate, radius[method]),
    change: null,
    seen: drop.seen,
    ...extra,
  });
  if (!drop.seen) {
    const share = kept[today.length - 1];
    return share
      ? result("average", convert(today.at(-1), next.load) * share)
      : null;
  }
  const timed = visits
    .map((w) => {
      const end = w.findIndex((s, i) => i && !rested(s));
      return end < 0 ? w : w.slice(0, end);
    })
    .filter((w) => w.length > 1);
  if (!timed.length || ![...today.slice(1), next].every(rested))
    return result("usual", drop.estimate, { change: drop.change });
  const model = personal(timed, today, next, pooled[region]);
  return result("blend", (drop.estimate + model) / 2, { rest: next.rest });
}

function usable(item, s, rir) {
  if (
    s.kind !== "normal" ||
    s.reason !== "target" ||
    s.rir !== rir ||
    !(s.load > 0) ||
    !(s.reps > 0)
  )
    return null;
  return {
    load: kg({ load: s.load, unit: item.unit }),
    y: s.reps,
    reps: s.reps,
    rest: s.rest ?? null,
  };
}
const working = (item) => item.sets.filter((s) => s.kind !== "warmup");

// Forecast set j of a workout still being logged. Only earlier saved workouts
// with the same movement, setup, side, weight basis and target effort count.
// action is the catalogue's name for the kind of movement.
export function follow(state, draft, item, j, now = Date.now(), action) {
  const planned = item.sets?.[j];
  const done = item.sets
    ? working({ sets: item.sets.slice(0, j) })
    : [];
  if (
    !done.length ||
    planned.kind !== "normal" ||
    !item.move ||
    !item.setup ||
    !["kg", "lb"].includes(item.unit)
  )
    return null;
  const rir = done[0].rir;
  if (rir == null || (planned.rir != null && planned.rir !== rir)) return null;
  const today = done.map((s) => usable(item, s, rir));
  const load = kg({ load: planned.load ?? done.at(-1).load, unit: item.unit });
  const rows = snapshot(state, now);
  if (!today.at(-1) || !rows) return null;
  const visits = [],
    alone = []; // the studies left out paired sets
  for (const row of rows.filter((r) => r.at < draft.at && r.id !== draft.id)) {
    const matches = row.items.filter((i) => i.sets && i.move === item.move);
    // Two blocks of one exercise have no clear set order.
    if (matches.length !== 1) continue;
    const [i] = matches;
    if (["setup", "side", "basis"].some((key) => i[key] !== item[key])) continue;
    if (!["kg", "lb"].includes(i.unit)) continue;
    const sets = working(i).map((s) => usable(i, s, rir));
    if (!sets[0]) continue;
    visits.push(sets);
    if (!i.superset) alone.push(sets);
  }
  visits.reverse();
  alone.reverse();
  const change = load / today.at(-1).load;
  if (
    rir === 0 &&
    studied[action] &&
    !item.superset &&
    ["total", "per hand", "machine"].includes(item.basis) &&
    today.every(Boolean) &&
    // The test covered load changes of up to a fifth.
    change > 0.8 &&
    change < 1.21
  ) {
    const past = alone.map((v) => {
      const end = v.indexOf(null);
      return end < 0 ? v : v.slice(0, end);
    });
    // Until a rest is typed in, plan on the one used last.
    const rest =
      planned.rest ??
      (done.length > 1 ? done.at(-1).rest : null) ??
      past.findLast((v) => v[done.length]?.rest)?.[done.length].rest ??
      null;
    const best = failureSet(past, today, { load, rest }, studied[action]);
    // With six workouts and no rests, the rule tested on more sets applies.
    if (best && (best.method !== "usual" || visits.length < 6)) return best;
  }
  if (
    !same(today.at(-1).load, load) &&
    !supported(
      visits.map((v) => v[0]),
      load,
    )
  )
    return null;
  return nextSet(visits, today, load);
}

// The rest of an exercise at one weight, before it starts, from synced workouts.
// Each set assumes the one before went as forecast.
export function ahead(state, t, first, now = Date.now()) {
  if (t.basis !== LOGGED) return [];
  const visits = (snapshot(state, now) ?? [])
    .flatMap((row) => {
      const matches = row.items.filter((i) => i.setup === t.setup && i.sets);
      return row.origin === "hevy" && matches.length === 1 ? matches : [];
    })
    .map((item) =>
      working(item).map((s) =>
        ["normal", "failure"].includes(s.kind) && s.load > 0 && s.reps > 0
          ? { load: s.load, y: s.reps }
          : null,
      ),
    )
    .filter((v) => v[0])
    .reverse();
  if (visits.length < 6) return [];
  const usual = median(visits.slice(-6).map((v) => v.length));
  const today = [{ load: t.load, y: first }];
  while (today.length < Math.min(usual, 8)) {
    const next = nextSet(visits, today, t.load);
    if (!next) break;
    today.push({ load: t.load, y: next.estimate });
  }
  return today.slice(1).map((s) => s.y);
}
