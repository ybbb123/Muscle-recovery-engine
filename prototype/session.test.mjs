import test from "node:test";
import assert from "node:assert/strict";
import { empty, save } from "./static/journal.js";
import { follow, nextSet } from "./static/session.js";
import { hour } from "./static/twin.js";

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
