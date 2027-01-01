import { left, moved } from "./effort.js";
// Immutable session revisions. All timestamps are milliseconds since epoch.
export const empty = () => ({
  sessions: [],
  issues: [],
  prompts: true,
  feed: {},
  reviews: {},
});
export const fresh = (s) => s.sessions.map((x) => x.at(-1));
export const work = (item) =>
  item.sets ? item.sets.filter((x) => x.kind !== "warmup").length : item.count;
export const number = (x, min = 0, max = 100000, integer = false) => {
  if (
    !Number.isFinite(x) ||
    x < min ||
    x > max ||
    (integer && !Number.isInteger(x))
  )
    throw Error("Check the numbers in this workout.");
  return x;
};
export function save(s, session, now = Date.now()) {
  number(session.at, 0, now);
  if (
    !Array.isArray(session.items) ||
    !session.items.length ||
    typeof session.id !== "string" ||
    !session.id ||
    session.id.startsWith("hevy:") ||
    session.origin !== "manual"
  )
    throw Error("Add an exercise or muscle first.");
  for (const i of session.items) {
    if ([i.region, i.move, i.custom].filter(Boolean).length !== 1)
      throw Error("Choose a movement.");
    if (i.sets) {
      number(i.sets.length, 1, 200, true);
      for (const r of i.sets) {
        if (r.load != null) number(r.load);
        if (r.rir != null) number(r.rir, 0, 10);
        if (r.rest != null) number(r.rest, 0, 7200);
        if ((r.reps == null) === (r.seconds == null))
          throw Error("Supply reps or duration for each set.");
        number(r.reps ?? r.seconds, 0, 100000, true);
      }
    } else number(i.count, 1, 500, true);
  }
  const history = s.sessions.find((x) => x[0].id === session.id) ?? [];
  if (!history.length) s.sessions.push(history);
  history.push(
    structuredClone({ ...session, saved: now, rev: history.length + 1 }),
  );
  // Editing either side invalidates the previous overlap decision.
  for (const [key, v] of Object.entries(s.reviews))
    if (v.id === session.id) delete s.reviews[key];
}
export function remove(s, id) {
  s.sessions = s.sessions.filter((x) => x[0].id !== id);
  s.issues = s.issues.filter(
    (x) =>
      !(x.personal?.sources ?? x.sources).some(([key]) => key === id) &&
      x.actual !== id,
  );
  for (const [key, v] of Object.entries(s.reviews))
    if (v.id === id) delete s.reviews[key];
}
// Hevy workouts are kept apart from the manual journal, including deletions.
// templates is a table from Hevy's exercise id to a move, or a function of the
// exercise that returns { move, muscles }. Empty fields are left out, because a
// long history has to fit in browser storage.
const ahead = 86400000; // Hevy's clock and this one can disagree.
const meaning = ({ items, ...rest }) =>
  JSON.stringify({
    ...rest,
    items: items?.map(({ move: _, muscles: __, ...i }) => i),
  });
export function sync(s, event, templates) {
  const id = "hevy:" + event.id,
    prev = s.feed[id],
    version = Date.parse(event.updated_at ?? event.deleted_at);
  number(version, 0, Date.now() + ahead);
  if (!event.id || String(event.id).includes("|"))
    throw Error("Invalid provider identity");
  if (prev?.version > version) return;
  const next = {
    id,
    version,
    origin: "hevy",
    deleted: Boolean(event.deleted_at),
  };
  if (!next.deleted) {
    next.at = number(Date.parse(event.end_time), 0, Date.now() + ahead);
    next.start = number(Date.parse(event.start_time), 0, next.at);
    const ordered = (rows) => {
      const indices = rows.map((r) => number(r.index, 0, 10000, true));
      if (new Set(indices).size !== rows.length)
        throw Error("Duplicate source index");
      return [...rows].sort((a, b) => a.index - b.index);
    };
    const find =
      typeof templates === "function"
        ? templates
        : (x) => ({
            move: Object.hasOwn(templates, x.exercise_template_id)
              ? templates[x.exercise_template_id]
              : null,
          });
    const put = (to, key, value) => {
      if (value != null) to[key] = value;
    };
    put(next, "title", event.title || null);
    put(next, "notes", event.description || null);
    next.items = ordered(event.exercises).map((x) => {
      const item = { custom: x.title || "Unmapped exercise", ...find(x) };
      put(item, "template", x.exercise_template_id);
      put(item, "notes", x.notes || null);
      put(item, "superset", x.superset_id);
      item.sets = ordered(x.sets).map((t) => {
        const set = { kind: t.type };
        if (t.weight_kg != null) set.load = number(t.weight_kg);
        if (t.reps != null) set.reps = number(t.reps, 0, 100000, true);
        put(set, "seconds", t.duration_seconds);
        put(set, "distance", t.distance_meters);
        put(set, "rpe", t.rpe);
        put(set, "customMetric", t.custom_metric);
        return set;
      });
      return item;
    });
  }
  if (JSON.stringify(next) === JSON.stringify(prev)) return;
  // A better exercise match is not a change to the workout.
  const same = prev && meaning(next) === meaning(prev);
  if (!same && (prev?.version === version || (prev?.deleted && !next.deleted)))
    throw Error("Conflicting source revision. Refresh required.");
  s.feed[id] = next;
  if (same) return;
  for (const k of Object.keys(s.reviews))
    if (k.startsWith(id + "|")) delete s.reviews[k];
}
// Match every stored Hevy exercise again, after the lifter picks one by hand.
export function rematch(s, find) {
  for (const [id, row] of Object.entries(s.feed))
    if (row.items)
      // New objects, because expanded rows are cached by identity.
      s.feed[id] = {
        ...row,
        items: row.items.map(({ move: _, muscles: __, ...item }) => ({
          ...item,
          ...find({ title: item.custom, exercise_template_id: item.template }),
        })),
      };
}
// Hevy names the exercise and its equipment but not the setup, the side or what
// the weight covers. Sets under one title are compared only with each other.
export const LOGGED = "as logged";
const POUND = 0.45359237;
const expanded = { kg: new WeakMap(), lb: new WeakMap() };
function expand(row, unit = "kg") {
  const done = expanded[unit];
  // Hevy stores kilograms. Lifters who train in pounds see round numbers again.
  const shown = (load) =>
    unit === "lb" ? Math.round((load / POUND) * 100) / 100 : load;
  if (!done.has(row))
    done.set(row, {
      ...row,
      rev: row.version,
      items: row.items.map((i) => {
        // Bodyweight sets have no weight: compare them at zero added.
        const bare = i.sets?.every((t) => t.load == null);
        return {
          ...i,
          setup: i.custom,
          basis: LOGGED,
          side: "both",
          unit,
          sets: i.sets?.map((t) => ({
            ...t,
            load: bare ? 0 : t.load == null ? null : shown(t.load),
            reps: t.reps ?? null,
            rir: left(t.rpe, t.kind),
            reason: "logged",
          })),
        };
      }),
    });
  return done.get(row);
}
export const imported = (s) =>
  Object.values(s.feed)
    .filter((x) => !x.deleted)
    .map((x) => expand(x, s.hevy?.unit));
export function reconcile(s) {
  const manual = fresh(s),
    hidden = new Set(),
    pending = [],
    linked = new Set();
  const imports = imported(s);
  for (const x of imports)
    for (const y of manual) {
      // Conservative review window, never an automatic merge.
      if (y.at < x.start - 3600000 || y.at > x.at + 3600000) continue;
      const key = x.id + "|" + y.id,
        choice = s.reviews[key]?.choice;
      if (choice === "distinct") continue;
      linked.add(y.id);
      if (choice === "same") hidden.add(x.id);
      else {
        hidden.add(x.id);
        hidden.add(y.id);
        pending.push({ key, x, y });
      }
    }
  return {
    pending,
    linked,
    visible: [...manual, ...imports]
      .filter((x) => !hidden.has(x.id))
      .sort((a, b) => b.at - a.at),
  };
}
export function project(rows, db, from, to) {
  const groups = {},
    roles = {};
  let total = 0,
    unknown = 0;
  for (const row of rows) {
    if (row.at < from || row.at > to) continue;
    for (const item of row.items) {
      const n = work(item);
      if (!n) continue;
      total += n;
      const known = db.get(item.move);
      const m = known?.primary ? known : item.muscles;
      if (!m?.primary && !item.region) unknown += n;
      for (const role of ["primary", "secondary", "reported"]) {
        for (const id of role === "reported"
          ? item.region
            ? [item.region]
            : []
          : (m?.[role] ?? [])) {
          (groups[id] ??= []).push({ row, item, role, n });
          roles[id] = roles[id] && roles[id] !== role ? "mixed" : role;
        }
      }
    }
  }
  return { groups, roles, unknown, total };
}
export function first(row) {
  for (const item of row.items) {
    if (!item.sets) return null;
    const set = item.sets.find((s) => s.kind !== "warmup");
    if (set) return { ...item, ...set };
  }
  return null;
}
// The sets a forecast can learn from. A manual workout gives its first exercise
// only. A Hevy workout gives the first work set of each exercise, which is how
// the rule was tested on public logs.
export function firsts(row) {
  if (row.origin !== "hevy") return [first(row)];
  const seen = new Set();
  return row.items.flatMap((item) => {
    const set = item.sets?.find((s) => s.kind !== "warmup");
    if (!set || seen.has(item.setup)) return [];
    seen.add(item.setup);
    return [{ ...item, ...set }];
  });
}
export function kg(r) {
  return r.load * (r.unit === "lb" ? POUND : 1);
}
export function comparable(r, t) {
  return Boolean(
    r &&
      // A Hevy title, which is also its setup, names the lift by itself.
      (r.basis === LOGGED || (r.move && r.move === t.move)) &&
      r.reps != null &&
      ["kg", "lb"].includes(r.unit) &&
      ["kg", "lb"].includes(t.unit) &&
      r.setup &&
      r.setup === t.setup &&
      r.side === t.side &&
      ["both", "left", "right"].includes(r.side) &&
      r.basis === t.basis &&
      ["per hand", "total", "assisted", "added", "machine", LOGGED].includes(
        r.basis,
      ) &&
      r.load != null &&
      t.load != null &&
      Math.abs(kg(r) - kg(t)) < 1e-7 &&
      (r.basis === LOGGED
        ? r.reason === "logged" && ["normal", "failure"].includes(r.kind)
        : r.rir != null &&
          r.rir === t.rir &&
          r.kind === "normal" &&
          r.reason === "target"),
  );
}
// Reps at the effort planned in t. Without a plan, reps as logged.
export const worth = (r, t) =>
  r.basis === LOGGED ? moved(r.reps, r.rir, t.rir) : r.reps;
export function reference(s, target, now = Date.now()) {
  const { linked, pending, visible } = reconcile(s);
  const rows =
    target.basis === LOGGED
      ? visible.filter((r) => r.origin === "hevy")
      : s.sessions
          .map((h) => h.findLast((r) => r.saved <= now))
          .filter((r) => r && r.origin === "manual" && !linked.has(r.id));
  const pairs = rows
    .filter((r) => r.at < now)
    .map((row) => ({ row, set: firsts(row).find((r) => comparable(r, target)) }))
    .filter((p) => p.set)
    .sort((a, b) => a.row.at - b.row.at);
  const values = pairs.map((p) => worth(p.set, target));
  const sorted = [...values].sort((a, b) => a - b),
    n = values.length;
  return {
    sources: pairs.map(({ row }) => [row.id, row.rev]),
    values,
    median:
      n >= 3 && !pending.length
        ? (sorted[Math.floor(n / 2)] + sorted[Math.floor((n - 1) / 2)]) / 2
        : null,
    blocked: pending.length > 0,
  };
}
export function lock(s, target, at, now = Date.now()) {
  number(at, now + 1, 8640000000000000);
  const ref = reference(s, target, now);
  if (ref.median == null)
    throw Error(
      "Need three comparable manual workouts and no pending matches.",
    );
  if (s.issues.some((x) => x.status === "open"))
    throw Error("Finish or skip the current comparison first.");
  s.issues.push({
    ...ref,
    target: structuredClone(target),
    at,
    issued: now,
    status: "open",
    model: "personal-median-v1",
    window: 3600000,
  });
}
export function settle(s, row, now = Date.now()) {
  const issue = s.issues.find((x) => x.status === "open");
  const began = row.start ?? row.at;
  if (
    !issue ||
    row.origin !== (issue.target.basis === LOGGED ? "hevy" : "manual") ||
    began <= issue.issued ||
    Math.abs(began - issue.at) > issue.window ||
    now < row.at ||
    reconcile(s).linked.has(row.id)
  )
    return;
  const logged = issue.target.basis === LOGGED;
  const observed = logged
    ? firsts(row).find((r) => r.setup === issue.target.setup)
    : first(row);
  // Another lift on the same day says nothing about this forecast.
  if (logged && !observed) return;
  issue.status = comparable(observed, issue.target)
    ? "matched"
    : observed?.reason === "cap"
      ? "capped"
      : "deviation";
  issue.actual = row.id;
  issue.actualRevision = row.rev;
  issue.outcome = issue.status === "matched" ? observed.reps : null;
  issue.closed = now;
}
// Takes every Hevy workout with it, and the forecasts built on them.
export function disconnect(s) {
  delete s.watermark;
  delete s.hevy;
  s.feed = {};
  s.reviews = {};
  s.issues = s.issues.filter((x) => x.target?.basis !== LOGGED);
}

// Compare only forecasts for the same declared target. Keep the original
// as-issued records after edits, but withhold their scores pending review.
export function review(s, target) {
  const { linked, pending } = reconcile(s);
  const current = new Map([...fresh(s), ...imported(s)].map((r) => [r.id, r]));
  const scores = { rolling: 0, last: 0, frozen: 0 };
  const paired = { n: 0, model: 0, median: 0 };
  let attempts = 0,
    used = 0,
    flagged = 0,
    firstMedian;
  for (const issue of s.issues) {
    if (
      !comparable(
        {
          ...issue.target,
          kind: "normal",
          reason: issue.target.basis === LOGGED ? "logged" : "target",
          reps: 0,
        },
        target,
      ) ||
      issue.target.rir !== target.rir
    )
      continue;
    attempts++;
    if (
      pending.length ||
      (issue.personal?.sources ?? issue.sources).some(
        ([id, v]) => linked.has(id) || current.get(id)?.rev !== v,
      ) ||
      (issue.actual &&
        (linked.has(issue.actual) ||
          current.get(issue.actual)?.rev !== issue.actualRevision))
    ) {
      flagged++;
      continue;
    }
    firstMedian ??= issue.median;
    if (issue.status !== "matched" || !Number.isFinite(issue.outcome)) continue;
    if (issue.personal) {
      paired.n++;
      paired.model += Math.abs(issue.personal.estimate - issue.outcome);
      paired.median += Math.abs(issue.median - issue.outcome);
    }
    used++;
    scores.rolling += Math.abs(issue.median - issue.outcome);
    scores.last += Math.abs(issue.values.at(-1) - issue.outcome);
    scores.frozen += Math.abs(firstMedian - issue.outcome);
  }
  return {
    attempts,
    used,
    flagged,
    ...(paired.n
      ? {
          paired: {
            n: paired.n,
            model: paired.model / paired.n,
            median: paired.median / paired.n,
          },
        }
      : {}),
    errors: used
      ? Object.fromEntries(
          Object.entries(scores).map(([k, v]) => [k, v / used]),
        )
      : null,
  };
}
