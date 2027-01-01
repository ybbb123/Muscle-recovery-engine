import test from "node:test";
import assert from "node:assert/strict";
import { score } from "./strong.mjs";

function fixture(n) {
  return Array.from({ length: n }, (_, i) => ({
    index: i + 1,
    order: i * 2000 + i * i * 18,
    clock: true,
    load: 70,
    y: 5 + (i % 5),
    rpe: 7 + (i % 4),
    rated: true,
  }));
}

test("today's achieved RPE and reps cannot change today's forecasts", () => {
  const v = fixture(8);
  const [before] = score(v).timing;
  v[7].rpe = 10 - v[7].rpe + 6;
  assert.deepEqual(score(v).timing, [before]);
  v[7].y += 5;
  const [after] = score(v).timing;
  for (const name of Object.keys(before.bias))
    assert.ok(Math.abs(before.bias[name] - after.bias[name] - 5) < 1e-9);
});

test("preserve rated strata when restoring history and never bridge absent effort", () => {
  const v = fixture(10);
  Object.assign(v[6], { rated: false, rpe: null, load: 80 });
  const r = score(v);
  assert.equal(r.matched[0].target, 8);
  assert.equal(r.matched[0].same, true);
  assert.equal(r.all[1].same, false);
  assert.deepEqual(r.matched[0].bias, r.all[1].bias);
  assert.deepEqual(
    r.timing.map((x) => x.target),
    [10],
  );
  assert.deepEqual(score(v.filter((t) => t.index !== 7)).timing, r.timing);
});

test("exactly 72 hours qualifies, one more second does not", () => {
  const v = fixture(7);
  v[6].order = v[5].order + 4320;
  assert(score(v).rated[0].short);
  v[6].order += 1 / 60;
  assert(!score(v).rated[0].short);
});
