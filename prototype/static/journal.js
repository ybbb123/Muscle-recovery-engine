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
// Source snapshots are kept out of the independent journal, including deleted versions.
export function sync(s, event, templates) {
  const id = "hevy:" + event.id,
    prev = s.feed[id],
    version = Date.parse(event.updated_at ?? event.deleted_at);
  number(version, 0, Date.now());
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
    next.at = number(Date.parse(event.end_time), 0, Date.now());
    next.start = number(Date.parse(event.start_time), 0, next.at);
    const ordered = (rows) => {
      const indices = rows.map((r) => number(r.index, 0, 10000, true));
      if (new Set(indices).size !== rows.length)
        throw Error("Duplicate source index");
      return [...rows].sort((a, b) => a.index - b.index);
    };
    next.items = ordered(event.exercises).map((x) => ({
      move: Object.hasOwn(templates, x.exercise_template_id)
        ? templates[x.exercise_template_id]
        : null,
      template: x.exercise_template_id,
      custom: "Unmapped exercise",
      superset: x.superset_id,
      basis: "unknown",
      unit: "kg",
      sets: ordered(x.sets).map((t) => ({
        kind: t.type,
        load: t.weight_kg == null ? null : number(t.weight_kg),
        reps: t.reps == null ? null : number(t.reps, 0, 100000, true),
        seconds: t.duration_seconds,
        distance: t.distance_meters,
        rpe: t.rpe,
        customMetric: t.custom_metric,
      })),
    }));
  }
  if (JSON.stringify(next) === JSON.stringify(prev)) return;
  if (prev?.version === version || (prev?.deleted && !next.deleted))
    throw Error("Conflicting source revision. Refresh required.");
  s.feed[id] = next;
  for (const k of Object.keys(s.reviews))
    if (k.startsWith(id + "|")) delete s.reviews[k];
}
export function reconcile(s) {
  const manual = fresh(s),
    hidden = new Set(),
    pending = [],
    linked = new Set();
  const imports = Object.values(s.feed).filter((x) => !x.deleted);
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
      const m = db.get(item.move);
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
export function kg(r) {
  return r.load * (r.unit === "lb" ? 0.45359237 : 1);
}
export function comparable(r, t) {
  return Boolean(
    r &&
      r.move &&
      r.move === t.move &&
      r.reps != null &&
      ["kg", "lb"].includes(r.unit) &&
      ["kg", "lb"].includes(t.unit) &&
      r.setup &&
      r.setup === t.setup &&
      r.side === t.side &&
      ["both", "left", "right"].includes(r.side) &&
      r.basis === t.basis &&
      ["per hand", "total", "assisted", "added", "machine"].includes(r.basis) &&
      r.load != null &&
      t.load != null &&
      Math.abs(kg(r) - kg(t)) < 1e-7 &&
      r.rir != null &&
      r.rir === t.rir &&
      r.kind === "normal" &&
      r.reason === "target",
  );
}
export function reference(s, target, now = Date.now()) {
  const { linked, pending } = reconcile(s);
  const pairs = s.sessions
    .map((h) => h.findLast((r) => r.saved <= now))
    .filter(
      (r) =>
        r &&
        r.origin === "manual" &&
        r.at < now &&
        !linked.has(r.id) &&
        comparable(first(r), target),
    )
    .sort((a, b) => a.at - b.at);
  const values = pairs.map((r) => first(r).reps);
  const sorted = [...values].sort((a, b) => a - b),
    n = values.length;
  return {
    sources: pairs.map((r) => [r.id, r.rev]),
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
  if (
    !issue ||
    row.origin !== "manual" ||
    row.at <= issue.issued ||
    Math.abs(row.at - issue.at) > issue.window ||
    now < row.at ||
    reconcile(s).linked.has(row.id)
  )
    return;
  const observed = first(row);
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
export function disconnect(s) {
  delete s.watermark;
  s.feed = {};
  s.reviews = {};
}

// Compare only forecasts for the same declared target. Keep the original
// as-issued records after edits, but withhold their scores pending review.
export function review(s, target) {
  const { linked, pending } = reconcile(s);
  const current = new Map(fresh(s).map((r) => [r.id, r]));
  const scores = { rolling: 0, last: 0, frozen: 0 };
  const paired = { n: 0, model: 0, median: 0 };
  let attempts = 0,
    used = 0,
    flagged = 0,
    firstMedian;
  for (const issue of s.issues) {
    if (
      !comparable(
        { ...issue.target, kind: "normal", reason: "target", reps: 0 },
        target,
      )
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
