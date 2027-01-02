import test from "node:test";
import assert from "node:assert/strict";
import { empirical, score, paired } from "./trainability.mjs";

test("Studies get equal votes even with repeated measurements", () => {
  const row = (study, person, actual) => ({ study, person, actual, hours: 24 });
  const data = [row(1, 1, 70), row(1, 1, 70), row(1, 2, 90), row(2, 1, 92)];
  assert.equal(empirical(data, 24, "hour").chance, 0.75);
  assert.throws(() => empirical(data, 48, "hour"));
});
test("Strength exactly on the line counts as ready", () => {
  const f = score({ estimate: 85, chance: 0.25, range: [70, 90] }, 90);
  assert.deepEqual(
    [f.mae, f.falseNo, f.coverage, f.confidence, f.brier],
    [5, 1, 1, 0.75, 0.5625],
  );
  assert.equal(score({ estimate: 90, chance: 0.5 }, 90).ties, 1);
});
test("Paired differences keep repeated visits together", () => {
  const data = [0, 2].map((mae) => ({
    study: "a",
    person: "b",
    base: { mae: 2 },
    metrics: { mae },
  }));
  assert.deepEqual(paired(data, "mae"), { difference: -1, low: -1, high: -1 });
});

import { replay } from "./context.mjs";
test("Volume and report features use only earlier visits and keep missing data missing", () => {
  const visits = Array.from({ length: 11 }, (_, i) => ({
    session: i + 1,
    y: 10 + i,
    load: 50,
    prior: { "sets.performed": i || null },
  }));
  const run = () => replay({ person: 1, visits }, "carry");
  const a = run();
  assert.deepEqual(
    a.map((r) => r.session),
    [8, 9, 10, 11],
  );
  visits.at(-1).y = 1;
  assert.deepEqual(run().slice(0, -1), a.slice(0, -1));
  visits[8].prior["sets.performed"] = null;
  assert.deepEqual(
    run().map((r) => r.session),
    [8, 10, 11],
  );
});
