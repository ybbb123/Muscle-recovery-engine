import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { pooled } from "../prototype/static/fatigue.js";
import { ahead, between, files, gap, learner, newLifter, rates, read, relearn, repeats, table } from "./pooled.mjs";
import { csv } from "./rest.mjs";

const docs = new URL("../docs/pooled/", import.meta.url);
const load = (name) => readFileSync(new URL(name, docs), "utf8");
const rows = read(load("sets.csv"));

test("saved study scores and rates match the code", () => {
  assert.equal(csv(newLifter(rows)), load("new-lifter.csv"));
  const p = rates(rows, learner(rows));
  for (const region of ["upper", "lower"])
    for (const k of ["fast", "slow", "share"])
      assert.ok(Math.abs(p[region][k] - pooled[region][k]) < 1e-9);
});

test("a left-out lab cannot influence its own forecast", () => {
  const changed = rows.map((r) =>
    r.lab === "lopes" ? { ...r, reps: r.reps.map((y, i) => (i ? 10 : y)) } : r,
  );
  const [a, b] = [rows, changed].map((x) => x.filter((r) => r.lab !== "lopes"));
  assert.deepEqual(rates(a, learner(a)), rates(b, learner(b)));
});

test("study rows are complete", () => {
  for (const r of rows) {
    assert.ok(r.rest > 0 && r.reps.length >= 3 && r.reps.every((y) => y > 0), r.study);
    assert.ok(r.reps[0] <= 40 && ["upper", "lower"].includes(r.region));
  }
  assert.equal(new Set(rows.map((r) => r.study)).size, 18);
});

test("known fatigue is recovered and relearning agrees without noise", () => {
  const truth = pooled.upper;
  const made = [60, 120, 180, 300].map((rest, i) => {
    const blank = Array.from({ length: 5 }, () => ({ load: 1, reps: 14, rest }));
    return { study: `s${i}`, region: "upper", rest, reps: [14, ...ahead(blank, truth)] };
  });
  const p = learner(made)(made);
  assert.ok(p.score < 1e-9);
  const sets = made[1].reps.map((reps) => ({ load: 1, reps, rest: 120 }));
  relearn(sets, truth).forEach((y, i) => assert.ok(Math.abs(y - sets[i + 1].reps) < 1e-9));
});

test("scores count people and files equally", () => {
  const line = (study, person, a, b) => ({ study, person, actual: 0, a, b });
  const f = files([line("x", 1, 1, 0), line("x", 1, 1, 0), line("x", 2, 3, 0), line("y", 1, 6, 0)], ["a", "b"]);
  assert.deepEqual(f.map((x) => x.a), [2, 6]);
  assert.equal(gap(f, "a", "b").gap, 4);
});

test("repeat spread uses only repeats at the same load", () => {
  const row = (person, load, reps) => ({ study: "retest", exercise: "bench", person, set: 1, load, reps });
  const [r] = repeats([row(1, 80, 10), row(1, 80, 12), row(2, 80, 9), row(2, 85, 5)]);
  assert.equal(r.people, 1);
  assert.ok(Math.abs(r.sd - Math.SQRT2) < 1e-12);
});

test("recovery is forecast only from other studies", () => {
  const row = (study, h24) => ({ study, kind: "usual", person: 1, before: "100", after: "80", h24, h48: "", h72: "" });
  const out = between([row("a", "90"), row("b", "70")]);
  assert.deepEqual(out.map((r) => Math.round(r.average)), [-30, -10]);
});

test("no rows about people are published", () => {
  for (const name of ["people", "recovery", "repeats"])
    assert.ok(!Object.keys(table(load(`${name}.csv`))[0]).includes("person"));
});
