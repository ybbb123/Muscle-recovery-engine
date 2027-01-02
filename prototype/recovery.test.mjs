import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { table } from "../experiments/pooled.mjs";
import { percentiles, strengthGroups } from "../experiments/recovery.mjs";
import curves from "./static/recovery-curves.js";
import {
  above,
  curve,
  forecast,
  knots,
  level,
  quantile,
  recovery,
  spread,
  steady,
  wait,
} from "./static/recovery.js";
import { hour } from "./static/twin.js";

const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-3, `${a} ${b}`);
const db = new Map([
  [1, { primary: ["chest"], secondary: ["triceps"] }],
  [2, { primary: ["quads"], secondary: [] }],
]);
const now = 100 * 24 * hour;
const row = (hoursAgo, move = 1, more = {}) => ({
  id: "r" + hoursAgo + move,
  at: now - hoursAgo * hour,
  items: [{ move, count: 3, ...more }],
});
const weeks = (n) => n * 7 * 24;

test("The app's curves match the published forecasts", () => {
  const url = new URL("../docs/recovery/forecasts.csv", import.meta.url);
  for (const r of table(readFileSync(url, "utf8"))) {
    const f = forecast(r.kind, +r.hours);
    close(f.estimate, +r.recovered);
    close(f.range[0], +r.low);
    close(f.range[1], +r.high);
    close(f.chance, +r.chance);
  }
});

test("Every stored percentile rises", () => {
  for (const t of Object.values(curves)) {
    assert.equal(t.length, knots.length);
    for (const v of t) v.forEach((x, i) => i && assert.ok(x >= v[i - 1]));
  }
});

test("Percentiles, chances and hours are read in straight lines", () => {
  const t = [
    [80, 90, 100],
    [90, 100, 110],
    [90, 100, 110],
    [90, 100, 110],
    [90, 100, 110],
  ];
  assert.deepEqual(spread(t, 12), [85, 95, 105]);
  assert.deepEqual(spread(t, 1000), [90, 100, 110]);
  assert.equal(quantile([80, 90, 100], 0.25), 85);
  assert.equal(above([80, 90, 100], 85), 0.75);
  assert.equal(above([80, 90, 100], 70), 1);
  assert.equal(above([80, 90, 100], 120), 0);
  assert.deepEqual(
    percentiles(
      [
        { v: 1, w: 1 },
        { v: 3, w: 1 },
      ],
      2,
    ),
    [1, 2, 3],
  );
});

test("Only strength averages are used", () => {
  const docs = (d) =>
    table(
      readFileSync(new URL(`../docs/${d}/days.csv`, import.meta.url), "utf8"),
    );
  const studies = new Set(
    strengthGroups(docs("pooled"), docs("wider")).map((g) => g.study),
  );
  assert.deepEqual([...studies].sort(), [
    "dourado2023",
    "limerick2018",
    "lincoln2019",
  ]);
});

test("Recent training, a long gap and a short journal are told apart", () => {
  const kind = (...rows) => recovery(rows, db, now).chest.kind;
  assert.equal(kind(row(30), row(30 + weeks(1))), "usual");
  assert.equal(kind(row(30), row(30 + weeks(6))), "unfamiliar");
  assert.equal(kind(row(30), row(30 + weeks(6), 2)), "unfamiliar");
  assert.equal(kind(row(30)), "unknown");
  assert.equal(kind(row(30), row(30 + weeks(1), 2)), "unknown");
});

test("Helper muscles count, and work over a week old does not", () => {
  const out = recovery([row(30), row(200, 2)], db, now);
  assert.equal(out.triceps.entry.role, "secondary");
  assert.equal(out.quads, undefined);
  assert.deepEqual(recovery([], db, now), {});
});

test("A side trained alone leaves the other side alone", () => {
  const rows = [row(30, 1, { side: "left" })];
  assert.ok(recovery(rows, db, now, "left").chest);
  assert.equal(recovery(rows, db, now, "right").chest, undefined);
  assert.ok(recovery(rows, db, now).chest);
});

test("The least ready session decides", () => {
  // A hard return 60 h ago outweighs a session of familiar work 30 h ago.
  const out = recovery([row(30), row(60), row(60 + weeks(6))], db, now).chest;
  assert.equal(out.hours, 60);
  assert.equal(out.kind, "unfamiliar");
});

test("The chance is steady from a day after usual training", () => {
  for (const h of [24, 48, 72, 168])
    assert.equal(forecast("usual", h).chance, steady);
  assert.equal(forecast("usual", 0).chance, curve("usual", 0).chance);
  assert.ok(forecast("usual", 12).chance < steady);
  // Strength, its range and the other kinds still follow the studies.
  assert.deepEqual(forecast("usual", 48).range, curve("usual", 48).range);
  for (const kind of ["unfamiliar", "unknown"])
    assert.deepEqual(forecast(kind, 48), curve(kind, 48));
});

test("The latest of two equally ready sessions is shown", () => {
  const rows = [row(30), row(100), row(100 + weeks(1))];
  for (const r of [rows, [...rows].reverse()])
    assert.equal(recovery(r, db, now).chest.hours, 30);
});

test("Nothing is called ready within a day", () => {
  assert.equal(level({ hours: 23.9, chance: 0.99 }), "wait");
  assert.equal(level({ hours: 24, chance: 0.75 }), "ready");
  assert.equal(level({ hours: 24, chance: 0.6 }), "partial");
  assert.equal(wait({ hours: 20, kind: "usual" }), 4);
  assert.ok(wait({ hours: 24, kind: "unfamiliar" }) > 72);
});
