import { test } from "node:test";
import assert from "node:assert/strict";
import { evaluate } from "./reps.mjs";

function fixture() {
  return {
    clock: "invented",
    target: 2,
    visits: Array.from({ length: 12 }, (_, i) => ({
      hours: i * 84 + (i % 2) * 6,
      ordinal: i,
      sets: [
        { load: 40, reps: 9 + (i % 4), rir: 2 },
        { load: 38, reps: 8 + (i % 3), rir: 1 },
      ],
    })),
  };
}

test("forecast uses no current effort, result, later sets or future visits", () => {
  const d = fixture();
  const expected = evaluate(d)[0].predictions;
  assert.ok(expected.matched);
  d.visits[6].sets = [{ load: 40, reps: 18, rir: null }];
  d.visits.length = 7;
  assert.deepEqual(evaluate(d)[0].predictions, expected);
});

test("workflow requires six same-load historical matches", () => {
  const d = fixture();
  d.visits[0].sets[0].load = 39;
  d.visits[1].sets[0].rir = null;
  const scores = evaluate(d);
  assert.equal(scores[1].predictions.matched, undefined);
  assert.ok(scores[2].predictions.matched);
});

test("regular time control cannot see elapsed hours", () => {
  const d = fixture();
  const a = evaluate(d);
  for (const v of d.visits) v.hours = v.ordinal * 84;
  const b = evaluate(d);
  for (const k of ["broad", "matched"]) {
    assert.equal(a[0].predictions[k].regular, b[0].predictions[k].dynamic);
    assert.notEqual(a[0].predictions[k].dynamic, b[0].predictions[k].dynamic);
  }
});

test("ambiguous timestamps rejected", () => {
  const d = fixture();
  d.visits[5].hours = d.visits[4].hours;
  assert.throws(() => evaluate(d));
});
