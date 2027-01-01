import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import test from "node:test";
import curves from "../prototype/static/recovery-curves.js";
import { table } from "./pooled.mjs";
import { correlation, difference, score } from "./recovery_check.mjs";

const docs = new URL("../docs/", import.meta.url);
const load = (name) => readFileSync(new URL(name, docs), "utf8");

test("new group studies were not used to build the forecast", () => {
  const before = ["pooled/days.csv", "wider/days.csv"].flatMap((f) => table(load(f)).map((r) => r.source));
  for (const r of table(load("recovery-check/groups.csv"))) assert.ok(!before.includes(r.source), r.study);
});

test("new files were not used to build the forecast", () => {
  const seen = ["pooled", "wider"].map((d) => load(`${d}/files.tsv`)).join();
  const hashes = load("recovery-check/files.tsv").trim().split("\n").slice(1).map((l) => l.split("\t"));
  const again = hashes.filter(([, hash]) => seen.includes(hash)).map(([name]) => name);
  // Described in tests 6 and 7 only.
  assert.deepEqual(again, ["velocity.xlsx"]);
  assert.ok(!table(load("recovery-check/files.csv")).some((r) => r.study === "velocity"));
});

test("a result of 90% counts as ready and is scored against the stated chance", () => {
  const [hit, miss] = score([{ kind: "usual", hours: 24, actual: 90 }, { kind: "usual", hours: 24, actual: 89.9 }], curves, null, 0.9);
  assert.deepEqual([hit.was, miss.was, hit.everyone, miss.everyone], [1, 0, 0, 1]);
  assert.ok(Math.abs(hit.error - (hit.chance - 1) ** 2) < 1e-12 && Math.abs(miss.fixed - 0.81) < 1e-12);
});

test("differences average people first, then files", () => {
  const row = (study, person, arm, actual) => ({ study, person, arm, actual });
  const d = difference([row("a", 1, "x", 80), row("a", 1, "x", 100), row("a", 2, "y", 70), row("b", 1, "x", 50), row("b", 2, "y", 60)], (r) => r.arm === "x", 50);
  assert.deepEqual([d.difference, d.low, d.high, d.files], [5, 5, 5, 2]);
  assert.ok(Math.abs(correlation([[0, 3], [1, 2], [2, 1], [3, 0]], 1).r + 1) < 1e-12);
});

test("no rows about people are saved with the results", () => {
  for (const f of readdirSync(new URL("recovery-check/", docs)).filter((f) => f.endsWith(".csv"))) assert.ok(!/(^|,)person(,|\n)/.test(load(`recovery-check/${f}`).split("\n")[0] + "\n"), f);
});
