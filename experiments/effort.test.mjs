import test from "node:test";
import assert from "node:assert/strict";
import { evaluate } from "./effort.mjs";

function fixture() {
  return Array.from({ length: 11 }, (_, i) => ({
    index: i + 1,
    rated: ![2, 7, 9].includes(i),
    order: i * 1440,
    clock: true,
    load: i === 7 || i === 8 ? 30 : 20,
    y: 10 + i,
  }));
}

test("history restoration retains target identity even when eligibility changes", () => {
  const visits = fixture();
  const restricted = evaluate(visits, true, false);
  const restored = evaluate(visits, false, true);
  for (const rows of [restricted, restored]) {
    assert.deepEqual(
      rows.map((e) => e.target),
      [9, 11],
    );
  }
  assert.equal(restricted[0].supported, false);
  assert.equal(restored[0].supported, true);
  assert.equal(restricted[0].hours, 48);
  assert.equal(restored[0].hours, 24);
  assert.equal(restored[0].bias.v2, -1);
});

test("neither today's rating nor a future result changes an earlier point prediction", () => {
  const visits = fixture();
  const before = evaluate(visits, false, false)[0];
  visits[6].rated = false;
  visits[7].y = 42;
  assert.deepEqual(evaluate(visits, false, false)[0], before);
});
