import test from "node:test";
import assert from "node:assert/strict";
import { replay } from "./median.mjs";

const history = (n = 7) =>
  Array.from({ length: n }, (_, i) => ({
    load: 40,
    y: 5 + i,
    index: i,
    order: i * 4320,
    rated: true,
    clock: true,
  }));

test("require six earlier visits and enforce increasing time", () => {
  assert.deepEqual(replay(history(6), true), []);
  assert.throws(() => replay(history().reverse(), true), /Ambiguous/);
  const rows = history();
  rows[6].order = rows[5].order;
  assert.throws(() => replay(rows, true), /Ambiguous/);
});

test("tied weights prefer recent sets, full-history and unconditioned medians differ", () => {
  const [e] = replay(history(), true);
  assert.deepEqual(e.bias, {
    v2: -1,
    closest3: -2,
    allMedian: -3.5,
    last: -1,
    nearest: -1,
  });
  assert.ok(e.same && e.short);
});

test("an older closest load affects the challenger without changing v2", () => {
  const rows = history(8);
  rows[0].load = rows[7].load = 50;
  const before = replay(rows, true).at(-1);
  rows[0].y = 25;
  const after = replay(rows, true).at(-1);
  assert.equal(before.bias.v2, after.bias.v2);
  assert.notEqual(before.bias.closest3, after.bias.closest3);
  assert.equal(before.same, false);
});

test("no influence from current reps or future visits", () => {
  const rows = history(10);
  const before = replay(rows, true)[0];
  rows[6].y += 5;
  rows[7].load = 77;
  rows[8].y = 144;
  const after = replay(rows, true)[0];
  for (const [key, v] of Object.entries(before.bias))
    assert.equal(after.bias[key], v - 5);
});

test("unknown effort is never imputed, short repeats require adjacent clocked visits", () => {
  const rows = history(8);
  rows[6].rated = false;
  rows[6].order = rows[5].order + 1;
  rows[7].order = rows[5].order + 2;
  const rated = replay(rows, true);
  assert.equal(rated.length, 1);
  assert.equal(rated[0].bias.v2, -2);
  assert.equal(rated[0].short, false);
  assert.equal(replay(rows, false)[1].short, true);
  rows[7].order = rows[6].order + 4321;
  assert.equal(replay(rows, false)[1].short, false);
  assert.equal(
    replay(
      history().map((r) => ({ ...r, clock: false })),
      true,
    )[0].short,
    false,
  );
});
