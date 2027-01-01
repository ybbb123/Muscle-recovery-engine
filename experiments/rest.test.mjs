import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { ahead, csv, evaluate, read, summary } from "./rest.mjs";

const dir = new URL("../docs/rest/", import.meta.url);
const text = (name) => readFileSync(new URL(name, dir), "utf8");

test("Saved results match the transcribed study averages", () => {
  const { rows } = evaluate(read(text("studies.csv")));
  assert.equal(csv(rows), text("forecasts.csv"));
  assert.equal(csv(summary(rows)), text("summary.csv"));
});

test("Forecasts from set 1 ignore every later result", () => {
  const [r] = read(text("studies.csv"));
  const p = { fast: 0.005, slow: 0.001, share: 0.2 };
  const changed = { ...r, reps: [r.reps[0], 1, 1, 1, 1] };
  assert.deepEqual(ahead(r, p), ahead(changed, p));
});
