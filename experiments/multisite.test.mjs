import test from "node:test";
import assert from "node:assert/strict";
import { score } from "./multisite.mjs";

test("Load history, timing eligibility and causal predictions", () => {
  const visits = Array.from({ length: 10 }, (_, i) => ({
    load: i < 2 || i === 7 ? 30 : 45,
    y: 8 + i,
    day: i * 8,
    session: i + 1,
    gap: i === 0 ? null : 8,
  }));
  const run = (visits) =>
    score({ visits, person: "a", machine: "cp", stable: true });
  const rows = run(visits);
  assert.equal(rows.length, 4);
  assert.equal(rows[0].gap, null);
  assert.equal(rows[1].models.full, 9);
  assert.equal(rows[1].models.v2, 13);
  assert.equal(rows[1].gap.base, rows[1].gap.augmented);
  assert(!rows[1].groups.includes("late"));
  assert(rows[2].groups.includes("late"));
  const changed = run([...visits.slice(0, 7), { ...visits[7], y: 40 }]);
  assert.deepEqual(changed[1].models, rows[1].models);
  assert.equal(changed[1].gap.augmented, rows[1].gap.augmented);
});
