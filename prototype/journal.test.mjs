import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  empty,
  save,
  remove,
  reconcile,
  sync,
  disconnect,
  reference,
  settle,
  lock,
  project,
  comparable,
} from "./static/journal.js";
import { refresh } from "./static/imports.js";
import { anatomy } from "./static/atlas.js";
const list = JSON.parse(
  readFileSync(new URL("./static/catalogue.json", import.meta.url)),
);
const db = new Map(list.map((m) => [m.id, m]));
const target = {
  move: 102,
  setup: "30°",
  side: "both",
  unit: "kg",
  load: 12,
  basis: "per hand",
  rir: 2,
};
const event = (id, at, reps) => ({
  id,
  origin: "manual",
  at,
  items: [
    {
      ...target,
      sets: [
        { kind: "warmup", reps: 20 },
        { kind: "normal", reps, load: 12, rir: 2, reason: "target" },
      ],
    },
  ],
});
const history = () => {
  const s = empty();
  [6, 9, 8].forEach((n, i) => save(s, event(String(i), i + 1, n), i + 1));
  return s;
};
test("catalogue pins identities and links to atlas", () => {
  assert.equal(db.size, 303);
  assert.equal(new Set(list.map((m) => m.slug)).size, 303);
  assert.equal(list.filter((m) => m.primary).length, 232);
  for (const m of list.filter((m) => m.primary)) {
    const ids = [...m.primary, ...m.secondary];
    assert.equal(new Set(ids).size, ids.length);
    assert.ok(ids.every((id) => anatomy.some((a) => a.id === id)));
  }
});
test("mixed quick, unmapped and multi-set work counts work once", () => {
  const r = event("a", 1, 8);
  r.items.push(
    { move: 715, count: 2 },
    { region: "calves", count: 3 },
    { custom: "test", count: 4 },
  );
  const a = project([r], db, 0, 2);
  assert.equal(a.total, 10);
  assert.equal(a.unknown, 4);
  assert.equal(a.roles.calves, "reported");
  assert.equal(a.roles.triceps_brachii, "mixed");
  assert.equal(project([r], db, 2, 5).total, 0);
});
test("timing, missing reps and bogus counts rejected", () => {
  const s = empty();
  for (const r of [
    event("a", 2, 4),
    event("a", 1, null),
    event("a", 1, -1),
    event("a", 1, 1.5),
  ])
    assert.throws(() => save(s, r, 1));
  const timed = event("b", 1, null);
  timed.items[0].sets[1].seconds = 12;
  save(s, timed, 1);
  assert.equal(reference(s, target, 5).values.length, 0);
});
test("issue snapshots survive backfills, preserve explicit zero and purge on deletion", () => {
  const s = history();
  lock(s, target, 10, 5);
  const snapshot = structuredClone(s.issues[0]);
  save(s, event("2", 3, 25), 6);
  assert.equal(reference(s, target, 5).median, 8);
  assert.equal(reference(s, target, 7).median, 9);
  assert.deepEqual(s.issues[0], snapshot);
  assert.throws(() => lock(s, target, 11, 7));
  settle(s, event("next", 10, 0), 11);
  assert.equal(s.issues[0].outcome, 0);
  remove(s, "2");
  assert.equal(s.issues.length, 0);
});
test("no later, more favourable attempt replaces a capped first set", () => {
  const s = history();
  lock(s, target, 10, 5);
  const row = event("a", 10, 5);
  row.items[0].sets.push({ ...row.items[0].sets[1], reps: 15 });
  row.items[0].sets[1].reason = "cap";
  settle(s, row, 11);
  settle(s, event("b", 12, 11), 15);
  assert.equal(s.issues[0].status, "capped");
  assert.equal(s.issues[0].outcome, null);
});
test("changes of load, position, side, effort and setup break comparisons", () => {
  const s = history();
  for (const field of ["side", "basis", "load", "rir", "setup", "move"])
    assert.equal(reference(s, { ...target, [field]: null }, 8).median, null);
  const row = event("a", 10, 8);
  row.items.unshift({ move: 101, count: 1 });
  lock(s, target, 10, 5);
  settle(s, row, 10);
  assert.equal(s.issues[0].status, "deviation");
  assert.ok(
    comparable(
      {
        ...target,
        kind: "normal",
        reason: "target",
        unit: "lb",
        load: 12 / 0.45359237,
        reps: 8,
      },
      target,
    ),
  );
});
const iso = (t) => new Date(t).toISOString();
const incoming = {
  id: "a",
  start_time: iso(0),
  end_time: iso(50),
  updated_at: iso(100),
  exercises: [
    {
      index: 1,
      exercise_template_id: "press",
      sets: [
        { index: 1, type: "normal", reps: 8 },
        { index: 0, type: "warmup", reps: 20 },
      ],
    },
  ],
};
const mapping = { press: 102 };
test("review, link, replace, delete, stale delivery and purge", () => {
  const s = empty();
  save(s, event("a", 10, 8), 12);
  sync(s, incoming, mapping);
  sync(s, incoming, mapping);
  const { pending, visible } = reconcile(s);
  assert.equal(visible.length, 0);
  assert.equal(pending.length, 1);
  assert.equal(pending[0].x.items[0].sets[0].kind, "warmup");
  s.reviews[pending[0].key] = { id: "a", choice: "same" };
  assert.equal(reconcile(s).visible.length, 1);
  assert.equal(reference(s, target, 300).values.length, 0);
  assert.throws(() => sync(s, { ...incoming, exercises: [] }, mapping));
  sync(s, { ...incoming, updated_at: iso(101) }, mapping);
  assert.equal(reconcile(s).pending.length, 1);
  sync(s, { id: "a", deleted_at: iso(102) }, mapping);
  sync(s, incoming, mapping);
  assert.equal(reconcile(s).pending.length, 0);
  assert.equal(reference(s, target, 300).values.length, 1);
  disconnect(s);
  assert.deepEqual(s.feed, {});
  assert.equal(s.sessions.length, 1);
});
test("paginated sync is atomic, uses deltas, deduplicates and refuses unstable pages", async () => {
  const s = empty();
  const mock = async ({ kind, page }) =>
    kind === "workouts"
      ? { page_count: 2, workouts: [{ ...incoming, id: "w" + page }] }
      : {
          page_count: 1,
          events: [{ type: "deleted", id: "w1", deleted_at: iso(110) }],
        };
  const { state: a } = await refresh(s, mock, mapping, 200000);
  assert.equal(reconcile(a).visible.length, 1);
  assert.deepEqual(s, empty());
  const { state: b } = await refresh(
    a,
    async (req) => {
      assert.equal(req.since, iso(140000));
      assert.equal(req.kind, "events");
      return mock(req);
    },
    mapping,
    200001,
  );
  assert.deepEqual(a.feed, b.feed);
  await assert.rejects(
    refresh(
      s,
      async (req) =>
        req.page === 2 ? { page_count: 3, workouts: [] } : mock(req),
      mapping,
    ),
  );
  await assert.rejects(
    refresh(
      a,
      async () => {
        throw Error("offline");
      },
      mapping,
    ),
  );
  disconnect(a);
  assert.deepEqual(a, empty());
});
test("prospective comparison ignores deviations and flags edited outcomes", async () => {
  const { review } = await import("./static/journal.js");
  const s = history();
  lock(s, target, 10, 5);
  save(s, event("fourth", 10, 10), 12);
  settle(s, s.sessions.at(-1)[0], 12);
  lock(s, target, 20, 15);
  save(s, event("fifth", 20, 11), 22);
  settle(s, s.sessions.at(-1)[0], 22);
  const result = review(s, target);
  assert.equal(result.used, 2);
  assert.deepEqual(result.errors, { rolling: 2.25, last: 1.5, frozen: 2.5 });
  save(s, event("fifth", 20, 9), 24);
  assert.equal(review(s, target).flagged, 1);
  assert.equal(review(s, target).used, 1);
  assert.equal(s.issues.at(-1).outcome, 11);
});
