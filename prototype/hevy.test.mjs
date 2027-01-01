import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import {
  LOGGED,
  disconnect,
  empty,
  imported,
  lock,
  project,
  reconcile,
  rematch,
  review,
  save,
  sync,
} from "./static/journal.js";
import { changes, load, merge, parse, refresh, when } from "./static/imports.js";
import { left, moved } from "./static/effort.js";
import { builtIn, match, titleKey } from "./static/hevy-exercises.js";
import { ahead } from "./static/session.js";
import { learn, targets } from "./static/twin.js";

const db = new Map(
  JSON.parse(
    fs.readFileSync(new URL("./static/catalogue.json", import.meta.url)),
  ).map((m) => [m.id, m]),
);
const day = 86400000;
const now = Date.now();
const iso = (t) => new Date(t).toISOString();
const find = (x) => match(x.title);
const bench = "Bench Press (Barbell)";
// Three sets of bench a day, oldest first. rpe applies to the first set.
function workout(id, at, reps = [8, 7, 6], { rpe = 8, kg = 80, title = bench } = {}) {
  return {
    id,
    start_time: iso(at),
    end_time: iso(at + 3600000),
    updated_at: iso(at + 3600000),
    exercises: [
      {
        index: 0,
        title,
        exercise_template_id: "T",
        sets: [
          { index: 0, type: "warmup", weight_kg: 40, reps: 10 },
          ...reps.map((n, i) => ({
            index: i + 1,
            type: "normal",
            weight_kg: kg,
            reps: n,
            rpe: i ? null : rpe,
          })),
        ],
      },
    ],
  };
}
function history(n = 8, options) {
  const s = empty();
  for (let i = 0; i < n; i++)
    sync(s, workout("w" + i, now - (n - i) * 2 * day, [8 + (i % 2), 7, 6], options), find);
  return s;
}

test("built-in titles point at real exercises, and choices win", () => {
  assert.ok(builtIn.length > 200);
  for (const [, id] of builtIn) assert.ok(db.has(id), "catalogue " + id);
  assert.equal(new Set(builtIn.map(([t]) => t)).size, builtIn.length);
  assert.equal(match("  bench press  (Barbell)").move, 101);
  const mine = { primary_muscle_group: "chest", secondary_muscle_groups: ["triceps"] };
  assert.deepEqual(match("Garage press", mine), {
    muscles: { primary: ["pectoralis_major"], secondary: ["triceps_brachii"] },
  });
  assert.deepEqual(match("Garage press"), {});
  const key = titleKey("Garage press");
  assert.deepEqual(match("Garage press", mine, { [key]: 102 }), { move: 102 });
  assert.deepEqual(match("Garage press", mine, { [key]: 0 }), {});
});

test("a custom lift counts for its muscles and rematching keeps reviews", () => {
  const s = empty();
  sync(s, workout("a", now - day, [8], { title: "Garage press" }), find);
  const count = () => project(reconcile(s).visible, db, now - 7 * day, now);
  assert.equal(count().unknown, 1);
  s.reviews["hevy:a|m"] = { id: "m", choice: "distinct" };
  rematch(s, () => ({ muscles: { primary: ["pectoralis_major"], secondary: [] } }));
  assert.equal(count().unknown, 0);
  assert.equal(count().groups.pectoralis_major[0].n, 1);
  assert.ok(s.reviews["hevy:a|m"]);
  // The same revision with a better match is not a conflict.
  sync(s, workout("a", now - day, [8], { title: "Garage press" }), () => ({ move: 102 }));
  assert.equal(s.feed["hevy:a"].items[0].move, 102);
});

test("RPE reads as reps left only where the scale means it", () => {
  assert.equal(left(8), 2);
  assert.equal(left(10), 0);
  assert.equal(left(5), null);
  assert.equal(left(null), null);
  assert.equal(left(null, "failure"), 0);
  assert.equal(moved(8, 2, 0), 10);
  assert.equal(moved(8, null, 0), 8);
  assert.equal(moved(8, 2, null), 8);
});

test("RPE moves a forecast only for a different planned effort, and widens it", () => {
  const s = history(20);
  const [t] = targets(s, now);
  assert.equal(t.basis, LOGGED);
  assert.equal(t.rir, null);
  const at = now + day;
  const usual = learn(s, t, db, now);
  const same = learn(s, { ...t, rir: 2 }, db, now);
  const hard = learn(s, { ...t, rir: 0 }, db, now);
  assert.equal(usual.shift, 0);
  assert.equal(usual.forecast(at).estimate, 9);
  assert.equal(same.forecast(at).estimate, 9);
  assert.equal(hard.forecast(at).estimate, 11);
  assert.equal(hard.forecast(at).radius, usual.forecast(at).radius + 1);
  // Past checks score the plain rule whatever is planned.
  assert.deepEqual(hard.mae, usual.mae);
  // Unrated workouts still forecast, and RPE then does nothing.
  const bare = history(20, { rpe: null });
  const p = learn(bare, { ...t, rir: 0 }, db, now);
  assert.equal(p.rated, 0);
  assert.equal(p.forecast(at).estimate, 9);
});

test("later sets follow the usual drop after six workouts", () => {
  const [t] = targets(history(8), now);
  assert.deepEqual(ahead(history(8), t, 10, now), [8.5, 7.5]);
  assert.deepEqual(ahead(history(5), t, 10, now), []);
});

test("pounds come back as round numbers", () => {
  const s = history(3, { kg: 83.91458845 });
  s.hevy = { unit: "lb" };
  const [t] = targets(s, now);
  assert.equal(t.load, 185);
  assert.equal(t.unit, "lb");
  assert.ok(learn(s, t, db, now));
});

const head =
  '"title","start_time","end_time","description","exercise_title","superset_id","exercise_notes","set_index","set_type","weight_lbs","reps","distance_miles","duration_seconds","rpe"';
const line = (start, end, lift, index, reps, rpe = "") =>
  `"Push, pull","${start}","${end}","a ""quoted""\nnote","${lift}",,"",${index},"normal",185,${reps},,,${rpe}`;

test("an export file is read with its quotes, dates, pounds and repeats", () => {
  assert.deepEqual(parse('\ufeffa,b\r\n"x, ""y""\nz",\r\n'), [
    ["a", "b"],
    ['x, "y"\nz', ""],
  ]);
  const t = new Date(2025, 2, 28, 17, 29).getTime();
  for (const text of ["28 Mar 2025, 17:29", "Mar 28, 2025, 5:29 PM", "2025-03-28 17:29:00"])
    assert.equal(when(text).getTime(), t, text);
  assert.equal(when("1 Jan 2025, 12:05 AM").getHours(), 0);
  assert.throws(() => when("28 mars 25"), /English/);
  const day1 = ["28 Mar 2025, 17:29", "28 Mar 2025, 18:29"];
  const text = [
    head,
    line(...day1, bench, 0, 8, 8.5),
    line(...day1, bench, 1, 7),
    line(...day1, bench, 0, 5), // the same lift again later in the workout
    line("30 Mar 2025, 09:00", "30 Mar 2025, 10:00", "Garage press", 0, 9),
  ].join("\n");
  const s = empty();
  const first = load(s, text, find).state;
  assert.deepEqual(s, empty());
  const rows = imported(first).sort((a, b) => a.at - b.at);
  assert.equal(rows.length, 2);
  assert.deepEqual(rows[0].items.map((i) => i.sets.length), [2, 1]);
  assert.equal(rows[0].items[0].move, 101);
  assert.equal(rows[0].items[0].sets[0].rir, 1.5);
  assert.ok(Math.abs(rows[0].items[0].sets[0].load - 83.9146) < 1e-4);
  // A later export replaces the earlier one, and unchanged files add nothing.
  const again = load(first, text, find).state;
  assert.deepEqual(Object.keys(again.feed), Object.keys(first.feed));
  const less = load(first, [head, line(...day1, bench, 0, 8)].join("\n"), find).state;
  assert.equal(Object.keys(less.feed).length, 1);
  for (const bad of ["a,b\n1,2", head, "", head + "\nx"])
    assert.throws(() => load(s, bad, find));
});

const pages =
  (workouts, events = []) =>
  async ({ kind }) => ({ page_count: 1, [kind]: kind === "workouts" ? workouts : events });

test("an account replaces a file, and one unreadable workout is set aside", async () => {
  const text = [head, line("28 Mar 2025, 17:29", "28 Mar 2025, 18:29", bench, 0, 8)].join("\n");
  const before = load(empty(), text, find).state;
  const broken = workout("bad", now - day, [-4]);
  const { state, skipped } = await refresh(before, pages([workout("a", now - day), broken]), find, now);
  assert.deepEqual(Object.keys(state.feed), ["hevy:a"]);
  assert.deepEqual(skipped, ["bad"]);
  assert.deepEqual(changes(before, state), { added: 1, updated: 0, removed: 0 });
});

test("a sync keeps work logged while it ran and scores the locked forecast", async () => {
  const before = history(8);
  before.watermark = now - day;
  const [t] = targets(before, now);
  lock(before, { ...t, rir: 0 }, now + 60000, now);
  assert.equal(before.issues[0].median, 10.5);
  const planned = workout("new", now + 60000, [11, 9]);
  const { state: after } = await refresh(
    before,
    pages([], [
      { type: "updated", workout: planned },
      { type: "deleted", id: "w0", deleted_at: iso(now) },
    ]),
    find,
    now,
  );
  const live = structuredClone(before);
  const manual = {
    id: "m",
    origin: "manual",
    at: now - 1000,
    items: [{ region: "biceps_brachii", count: 3 }],
  };
  save(live, manual, now);
  merge(live, before, after);
  assert.equal(live.sessions.length, 1);
  // It can only be scored once it has happened.
  assert.equal(live.issues[0].status, "open");
  const real = Date.now;
  Date.now = () => now + 2 * day;
  try {
    merge(live, before, after);
  } finally {
    Date.now = real;
  }
  assert.equal(live.issues[0].status, "matched");
  assert.equal(live.issues[0].outcome, 11);
  // A source workout was deleted in Hevy, so the comparison is withheld.
  assert.equal(review(live, { ...t, rir: 0 }).flagged, 1);
  disconnect(live);
  assert.deepEqual(live.feed, {});
  assert.equal(live.issues.length, 0);
  assert.equal(live.sessions.length, 1);
});
