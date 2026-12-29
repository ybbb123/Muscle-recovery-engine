import { test } from "node:test";
import assert from "node:assert/strict";
import { replay } from "./controlled.mjs";
const fixture = () => ({
  person: 0,
  study: "autoreg",
  condition: "FIX",
  visits: Array.from({ length: 10 }, (_, i) => ({
    y: 5 + i,
    session: i + 1,
    load: 30 + (i % 2),
    previousRPE: i === 0 ? null : 5,
    recovery: i % 3,
    soreness: i % 2,
  })),
});

test("Current reps and future visits cannot alter any prediction", () => {
  const s = fixture();
  const before = replay(s)[1];
  s.visits[7].y = 77;
  s.visits[8].load = 100;
  s.visits[9].recovery = 0;
  const after = replay(s)[1];
  assert.deepEqual({ ...after, y: before.y }, before);
  assert.equal(before.models.ten, 10);
  assert.equal(before.models.firstSix, 7.5);
});

test("Adding ratings requires paired bases trained on the same prior visits", () => {
  const s = fixture();
  const a = replay(s);
  assert.equal(a.length, 4);
  assert.equal(a[0].probes.previousRPE, null);
  assert.equal(a[0].probes.combined, null);
  assert.ok(a[1].probes.previousRPE);
  assert.equal(a[1].probes.previousRPE.base, a[1].probes.previousRPE.augmented);
  s.visits[1].recovery = null;
  s.visits[7].recovery = null;
  const b = replay(s);
  assert.equal(b[0].probes.recovery, null);
  assert.equal(b[1].probes.recovery, null);
  assert.equal(
    b[2].probes.recovery.base,
    replay({ ...s, visits: s.visits.filter((v) => v.recovery !== null) })[0]
      .trend,
  );
  assert.deepEqual(
    a.map((x) => x.models),
    b.map((x) => x.models),
  );
});

test("Final-set endpoints cannot contribute to a curl probe", () => {
  const s = fixture();
  s.study = "sixweek";
  for (const r of replay(s)) {
    assert.deepEqual(r.probes, {});
    assert.equal(r.models.ten, undefined);
    assert.ok(!r.groups.includes("FIX"));
  }
  s.visits[7].session = 7;
  assert.throws(() => replay(s), /Non-increasing/);
});
