import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { read, shares, table } from "./pooled.mjs";
import { csv } from "./rest.mjs";
import { adding, early, earlyPeople, newGroups, recovery } from "./wider.mjs";

const load = (name) => readFileSync(new URL(`../docs/${name}`, import.meta.url), "utf8");
const old = read(load("pooled/sets.csv")), fresh = read(load("wider/sets.csv"));

test("saved group scores match the code", () => {
  assert.equal(csv(newGroups(fresh, old)), load("wider/groups.csv"));
  assert.equal(csv(adding(old, fresh)), load("wider/adding.csv"));
  assert.equal(csv(early(table(load("wider/early.csv")), old)), load("wider/early-groups.csv"));
});

test("new rows follow the inclusion rules", () => {
  for (const r of fresh) {
    assert.ok(r.rest > 0 && r.reps.length >= 3 && r.reps[0] <= 40, r.study);
    assert.ok(!old.some((o) => o.study === r.study || o.source === r.source), r.study);
  }
});

test("a set stopped early is never forecast from the same or a later week", () => {
  const day = (week, reps) => reps.map((y, i) => ({ person: "1", female: "0", group: "low", exercise: "squat", week: `${week}`, day: "a", set: `${i + 1}`, left: "2", reps: `${y}` }));
  const rows = [...day(1, [8, 6, 5]), ...day(2, [9, 8]), ...day(3, [7, 1])];
  const kept = shares(old, "previous");
  const second = (r) => earlyPeople(r, kept).filter((x) => x.actual === 8);
  assert.deepEqual(second(rows).map((x) => [x.repeat, +x.usual.toFixed(9), x.visits]), [[9, 7, 1]]);
  assert.deepEqual(second(rows), second([...day(3, [50, 1]), ...rows.slice(0, 5)]));
});

test("recovery forecasts use only the matching kind of training", () => {
  const first = [{ study: "a", kind: "usual", before: 100, h24: 95 }, { study: "b", kind: "damaging", before: 100, h24: 60 }];
  const [r] = recovery([{ study: "n", kind: "usual", people: "x", before: 50, h24: 45 }], first);
  assert.ok(Math.abs(r.change + 10) < 1e-9 && Math.abs(r.average + 5) < 1e-9);
});
