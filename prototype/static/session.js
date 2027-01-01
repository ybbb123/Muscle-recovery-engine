// Forecasts for the sets after the first. Evidence: docs/session/README.md.
// A visit is the ordered working sets of one exercise in one workout. A set
// without a usable result is null, so later sets keep their position.
import { kg } from "./journal.js";
import { median, predict } from "./personal.js";
import { snapshot, supported } from "./twin.js";

export const setModel = "usual-drop-v1";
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

function usable(item, s, rir) {
  if (
    s.kind !== "normal" ||
    s.reason !== "target" ||
    s.rir !== rir ||
    !(s.load > 0) ||
    !(s.reps > 0)
  )
    return null;
  return { load: kg({ load: s.load, unit: item.unit }), y: s.reps };
}
const working = (item) => item.sets.filter((s) => s.kind !== "warmup");

// Forecast set j of a workout still being logged. Only earlier saved workouts
// with the same movement, setup, side, weight basis and target effort count.
export function follow(state, draft, item, j, now = Date.now()) {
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
  const visits = [];
  for (const row of rows.filter((r) => r.at < draft.at && r.id !== draft.id)) {
    const matches = row.items.filter((i) => i.sets && i.move === item.move);
    // Two blocks of one exercise have no clear set order.
    if (matches.length !== 1) continue;
    const [i] = matches;
    if (["setup", "side", "basis"].some((key) => i[key] !== item[key])) continue;
    if (!["kg", "lb"].includes(i.unit)) continue;
    const sets = working(i).map((s) => usable(i, s, rir));
    if (sets[0]) visits.push(sets);
  }
  visits.reverse();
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
