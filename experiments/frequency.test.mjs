import test from "node:test";
import assert from "node:assert/strict";
import { probe, score } from "./frequency.mjs";

function series(trad = false) {
  const visits = [9, 7, 8, 9, 9, 16, 11, 14, 9, 10].map((y, i) => ({
    session: i + 1,
    load: 20,
    y,
    ...(trad
      ? { rir: i % 3 }
      : { gap: i ? 1 + (i % 2) : null, prs: 8, previousRPE: i ? 7 : null }),
  }));
  return {
    person: 1,
    study: trad ? "3c7bz" : "ac37g",
    condition: trad ? "TRAD" : "6D",
    lift: trad ? "Curl" : "ROW",
    visits,
  };
}
test("fixed weight collapses the two primary models to last and trailing median", () => {
  const rows = score(series());
  assert.equal(rows.length, 4);
  for (const { models, exploratory } of rows) {
    assert.equal(models.v2, models.last);
    assert.equal(models.full, models.lastThree);
    assert.equal(models.trend, exploratory.sessionOnly);
  }
  assert.equal(rows[0].models.v2, 16);
  assert.equal(rows[0].models.full, 9);
  assert.equal(rows[0].probes.logGap, null);
  assert.ok(Number.isFinite(rows[1].probes.logGap.rotatedMAE));
});
test("the lagged reserve probe ignores today's rating and later visits", () => {
  const data = series(true);
  const before = score(data);
  data.visits[7].rir = null;
  data.visits[9].y = 100;
  const after = score(data);
  assert.equal(before[0].probes.previousRIR, null);
  assert.deepEqual(after.slice(0, 2), before.slice(0, 2));
  assert.equal(after[2].probes.previousRIR, null);
  assert.ok(before[2].probes.previousRIR);
  assert.deepEqual(after[2].models, before[2].models);
});
test("constant gap leaves the same regression under every rotation", () => {
  const past = series().visits.map((v) => ({ ...v, logGap: 0 }));
  const current = { session: 11, y: 8, load: 20, logGap: 0 };
  const result = probe(past, current, ["logGap"]);
  assert.equal(result.base, result.augmented);
  assert.ok(
    Math.abs(result.rotatedMAE - Math.abs(result.base - current.y)) < 1e-10,
  );
  assert.equal(probe(past, { ...current, logGap: null }, ["logGap"]), null);
});
