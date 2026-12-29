import { test } from "node:test";
import assert from "node:assert/strict";
import { audit } from "./load_support.mjs";

test("Separate first changes outside support, in-range previews and exact-load checks", () => {
  const loads = [30, 30, 40, 40, 50, 50, 55, 45, 40, 40];
  const series = loads.map((load, i) => ({ load, y: i + 2, rated: i !== 6 }));
  const result = (rated) =>
    Object.fromEntries(audit([series], rated).map((r) => [r.group, r]));
  const all = result(false);
  assert.equal(all.all.n, 4);
  assert.equal(all.outside.n, 1);
  assert.equal(all.supported.n, 3);
  assert.equal(all.supported_change.n, 2);
  assert.equal(all.three_exact.n, 1);
  assert.equal(all.three_exact.exactMedian, 6);
  assert.equal(result(true).outside.n, 0);
  assert.equal(result(true).supported.n, 3);
});
