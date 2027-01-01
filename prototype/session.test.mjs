import test from "node:test";
import assert from "node:assert/strict";
import { empty, save } from "./static/journal.js";
import { convert, failureSet, follow, kept, nextSet } from "./static/session.js";
import { hour } from "./static/twin.js";
import { pooled } from "./static/fatigue.js";
import { read, shares, table } from "../experiments/pooled.mjs";
import { readFileSync } from "node:fs";

const visit = (...reps) => reps.map((y) => y && { load: 60, y });
const day = 24 * hour;
const work = (reps, load = 60) => ({
  kind: "normal",
  reason: "target",
  rir: 1,
  load,
  reps,
});
const item = (...reps) => ({
  move: 101,
  setup: "flat",
  side: "both",
  basis: "total",
  unit: "kg",
  sets: reps.map((r) => work(r)),
});
function journal(count = 6, reps = [10, 8, 7]) {
  const s = empty();
  for (let i = 1; i <= count; i++)
    save(
      s,
      { origin: "manual", id: "w" + i, at: i * day, items: [item(...reps)] },
      i * day + 1,
    );
  return s;
}
const draft = { id: "today", at: 20 * day };
const next = (s, i, j = i.sets.length - 1) =>
  follow(s, draft, i, j, draft.at + hour);

test("Repeats the last set less the usual drop", () => {
  const past = Array.from({ length: 6 }, () => visit(10, 8, 7));
  assert.equal(nextSet(past, visit(12), 60).estimate, 10);
  assert.equal(nextSet(past, visit(12, 9), 60).estimate, 8);
  assert.equal(nextSet(past, visit(1), 60).estimate, 0);
});

test("Only the last six drops count, and unusable sets hold their place", () => {
  const past = [
    ...Array.from({ length: 9 }, () => visit(10, 1)),
    ...Array.from({ length: 6 }, () => visit(10, 9)),
  ];
  assert.equal(nextSet(past, visit(10), 60).change, -1);
  const gaps = Array.from({ length: 6 }, () => visit(10, null, 5));
  assert.equal(nextSet(gaps, visit(10, 9), 60).estimate, 9);
});

test("A changed load uses earlier sets at the same position", () => {
  const past = Array.from({ length: 6 }, () => visit(10, 7));
  const p = nextSet(past, [{ load: 70, y: 5 }], 60);
  assert.deepEqual([p.estimate, p.method], [7, "Same position"]);
  assert.equal(nextSet(past.slice(1), visit(10), 60), null);
});

test("The journal forecast needs six comparable workouts", () => {
  assert.equal(next(journal(), item(12, null)).estimate, 10);
  assert.equal(next(journal(5), item(12, null)), null);
  assert.equal(next(journal(), { ...item(12, null), setup: "incline" }), null);
  assert.equal(next(journal(), item(12), 0), null);
  const capped = item(12, null);
  capped.sets[0].reason = "cap";
  assert.equal(next(journal(), capped), null);
});

test("Pounds, load limits and later workouts are respected", () => {
  const pounds = item(12, null);
  pounds.unit = "lb";
  pounds.sets.forEach((s) => (s.load = 60 / 0.45359237));
  assert.equal(next(journal(), pounds).estimate, 10);
  const heavy = item(12, null);
  heavy.sets[1].load = 90;
  assert.equal(next(journal(), heavy), null);
  const early = { id: "today", at: 3 * day };
  assert.equal(follow(journal(), early, item(12, null), 1, 30 * day), null);
});

test("Rest is optional and checked", () => {
  const s = journal(0);
  const row = { origin: "manual", id: "a", at: day, items: [item(10, 8)] };
  row.items[0].sets[1].rest = 180;
  save(s, row, 2 * day);
  assert.equal(s.sessions[0][0].items[0].sets[1].rest, 180);
  row.items[0].sets[1].rest = -1;
  assert.throws(() => save(s, row, 2 * day));
});

// Sets to failure, with rest in minutes before each set after the first.
const hard = (reps, minutes, load = 60) => ({
  ...item(...reps),
  sets: reps.map((r, i) => ({
    ...work(r, load),
    rir: 0,
    rest: i && minutes ? minutes * 60 : null,
  })),
});
function gym(...items) {
  const s = empty();
  items.forEach((x, i) =>
    save(s, { origin: "manual", id: "h" + i, at: (i + 1) * day, items: [x] }, (i + 1) * day + 1),
  );
  return s;
}
const press = (s, i, j = i.sets.length - 1, action = "Horizontal press") =>
  follow(s, draft, i, j, draft.at + hour, action);

test("The study numbers in the app match the published files", () => {
  const file = (name) => readFileSync(new URL(`../docs/pooled/${name}.csv`, import.meta.url), "utf8");
  const share = shares(read(file("sets")), "previous");
  kept.forEach((k, i) => assert.ok(Math.abs(k - share(i + 1)) < 1e-4));
  for (const r of table(file("rates")).filter((r) => r.group !== "all")) {
    assert.ok(Math.abs(Math.LN2 / pooled[r.group].fast / 60 - r.fast_half_life_min) < 1e-3);
    assert.equal(pooled[r.group].share, +r.slow_share);
  }
});

test("A first session uses the average drop", () => {
  const p = press(gym(), hard([10, null]));
  assert.equal(p.method, "average");
  assert.ok(Math.abs(p.estimate - 6.959) < 1e-9);
  assert.deepEqual(p.range, [4, 10]);
  assert.equal(press(gym(), hard([10, 8, 7, 6, 5, 4, null])), null);
});

test("Past sessions bring in the usual drop, and rests the fatigue model", () => {
  const past = [hard([10, 8, 7], 3), hard([10, 8, 7], 3)];
  const short = press(gym(...past), hard([10, null], 1)),
    long = press(gym(...past), hard([10, null], 5));
  assert.equal(short.method, "blend");
  assert.ok(short.estimate < long.estimate);
  // With no rest typed in, the last session's is assumed.
  assert.equal(press(gym(...past), hard([10, null])).rest, 180);
  const untimed = press(gym(hard([10, 8]), hard([10, 8])), hard([10, null]));
  assert.deepEqual([untimed.method, untimed.estimate], ["usual", 8]);
  // Rests the studies did not cover are not used.
  assert.equal(press(gym(...past), hard([10, null], 9)).method, "usual");
  // A set number never reached before has no usual drop.
  assert.equal(press(gym(...past), hard([10, 8, 7, null], 3)).method, "average");
});

test("The study rules stay within what was tested", () => {
  const s = gym(hard([10, 8], 3));
  const now = hard([10, null], 3);
  assert.ok(press(s, now));
  assert.equal(press(s, now, 1, "Elbow flexion"), null);
  assert.equal(press(s, { ...now, basis: "added" }), null);
  assert.equal(press(s, { ...now, superset: "A" }), null);
  const easy = hard([10, null], 3);
  easy.sets.forEach((x) => (x.rir = 2));
  assert.equal(press(s, easy), null);
  const jump = hard([10, null], 3);
  jump.sets[1].load = 40;
  assert.equal(press(s, jump), null);
  jump.sets[1].load = 55;
  assert.ok(press(s, jump).estimate > press(s, now).estimate);
});

test("Six untimed workouts keep the rule tested on public logs", () => {
  const s = gym(...Array.from({ length: 6 }, () => hard([10, 8])));
  assert.equal(press(s, hard([12, null])).method, "Usual drop");
});

test("A paired past workout teaches the study rules nothing", () => {
  const s = gym({ ...hard([10, 3], 3), superset: "A" });
  assert.equal(press(s, hard([10, null], 3)).method, "average");
});

test("Converting reps keeps the load unchanged", () => {
  assert.ok(Math.abs(convert({ load: 60, reps: 10 }, 60) - 10) < 1e-9);
  const sets = [{ load: 60, reps: 10, rest: null }];
  assert.equal(failureSet([], sets, { load: 60, rest: 60 }, "upper").method, "average");
});
