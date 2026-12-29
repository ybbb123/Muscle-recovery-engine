import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { learn, hour, signal, targets, fit } from "./static/ridge-v1.js";
import { demo } from "./static/fixture.js";
import { save, lock, settle, review, remove, empty } from "./static/journal.js";

const db = new Map(
  JSON.parse(
    fs.readFileSync(new URL("./static/catalogue.json", import.meta.url)),
  ).map((m) => [m.id, m]),
);
const now = Date.UTC(2026, 11, 20);
const fixture = () => demo(now);
const target = targets(fixture(), now)[0];
const at = now + 36 * hour;
const plan = (load = 80, reps = 8, rir = 2) => [
  { at: now, items: [{ ...target, sets: Array(3).fill({ load, reps, rir }) }] },
];

test("Forecast is deterministic, bounded and changes with elapsed time and proposed work", () => {
  const s = fixture(),
    copy = structuredClone(s);
  const p = learn(s, target, db, now),
    base = p.forecast(at);
  assert.equal(p.checks, 18);
  assert.deepEqual(p.forecast(at), base);
  assert.notEqual(p.forecast(now).estimate, base.estimate);
  const changed = p.forecast(at, plan());
  for (const other of [
    base,
    p.forecast(at, plan(65)),
    p.forecast(at, plan(80, 4)),
    p.forecast(at, plan(80, 8, 0)),
  ])
    assert.notEqual(other.estimate, changed.estimate);
  assert.deepEqual(
    p.forecast(at, [{ at: now, items: [{ move: 401, count: 8 }] }]),
    base,
  );
  assert.throws(() => p.forecast(at, [{ at, items: [] }]));
  assert.deepEqual(s, copy);
  for (let i = 0; i <= 72; i++) {
    const { estimate, band } = p.forecast(now + hour * i);
    assert.ok(0 <= band[0] && band[0] <= estimate && estimate <= band[1]);
  }
});

test("Capped or non-first work is never a test. No borrowing from another side, load, setup or effort", () => {
  const s = fixture(),
    t = target;
  const row = s.sessions[0][0];
  row.items[0].sets[0].reason = "cap";
  s.sessions[1][0].items.unshift({ move: 102, count: 1 });
  assert.equal(learn(s, t, db, now).n, 22);
  for (const o of [
    { load: 79 },
    { rir: 1 },
    { setup: "different" },
    { side: "left" },
    { basis: "per hand" },
  ])
    assert.equal(learn(s, { ...t, ...o }, db, now), null);
  assert.equal(learn(empty(), t, db, now), null);
  s.sessions = s.sessions.slice(3, 8);
  const p = learn(s, t, db, now);
  assert.equal(p.model, "median");
  assert.equal(p.forecast(at).band, null);
  assert.equal(p.forecast(at, plan()).estimate, p.baseline);
});

test("New, linked, imported and unavailable workouts cannot leak into a lock", () => {
  const s = fixture(),
    p = learn(s, target, db, now);
  const row = { ...s.sessions[0][0], id: "new", at };
  save(s, row, at);
  save(s, { ...row, id: "late", at: now - hour }, at);
  assert.deepEqual(learn(s, target, db, now).forecast(at), p.forecast(at));
  s.feed["hevy:1"] = {
    origin: "hevy",
    id: "hevy:1",
    at: s.sessions[0][0].at,
    start: s.sessions[0][0].at,
    items: row.items,
  };
  assert.equal(learn(s, target, db, now), null);
  s.reviews["hevy:1|" + s.sessions[0][0].id] = { choice: "same" };
  assert.equal(learn(s, target, db, now).n, 23);
});

test("Locked scores are paired, survive later additions and are flagged on exposure changes", () => {
  const s = fixture(),
    p = learn(s, target, db, now);
  lock(s, target, at, now);
  const issue = s.issues[0];
  issue.personal = { ...p.forecast(at), sources: p.sources };
  const snapshot = structuredClone(issue.personal);
  const event = {
    id: "test",
    origin: "manual",
    at,
    items: [
      {
        ...target,
        sets: [{ kind: "normal", load: 80, reps: 3, rir: 2, reason: "target" }],
      },
    ],
  };
  save(s, event, at);
  settle(s, s.sessions.at(-1)[0], at);
  assert.equal(review(s, target).paired.model, Math.abs(3 - snapshot.estimate));
  assert.equal(learn(s, target, db, at + 1).n, 25);
  assert.notEqual(
    learn(s, target, db, at + 1).forecast(at + hour).estimate,
    p.forecast(at + hour).estimate,
  );
  assert.deepEqual(issue.personal, snapshot);
  const other = s.sessions.find((h) => h[0].items[0].move === 303)[0];
  save(s, other, at + 1);
  assert.equal(review(s, target).flagged, 1);
  remove(s, other.id);
  assert.equal(s.issues.length, 0);
});

test("No signed signal without consistent ranges, no artificial variance from constant inputs", () => {
  assert.equal(signal([]), "Insufficient data");
  const below = { baseline: 8, band: [4, 7] },
    above = { baseline: 8, band: [9, 12] };
  assert.equal(signal([below]), "Below usual");
  assert.equal(signal([above]), "Above usual");
  assert.equal(signal([below, above]), "Uncertain");
  assert.equal(
    signal([below, { baseline: 7, band: null }]),
    "Insufficient data",
  );
  assert.equal(
    fit([
      { x: [3, 3], y: 4 },
      { x: [3, 3], y: 8 },
    ])([4, 8]),
    6,
  );
});

test("Replay uses receipt-time revisions and earlier residuals only", () => {
  const s = fixture(),
    p = learn(s, target, db, now);
  const edit = structuredClone(s.sessions[0][0]);
  edit.items[0].sets[0].reps = 0;
  save(s, edit, now + 100);
  const earlier = learn(s, target, db, now);
  assert.deepEqual(p.forecast(at), earlier.forecast(at));
  assert.deepEqual(p.calibration, earlier.calibration);
  const later = learn(s, target, db, now + 101);
  assert.notEqual(later.mae.model, p.mae.model);
  assert.equal(later.calibration.width, p.calibration.width);
  assert.equal(later.calibration.count, p.checks - 5);
  assert.equal(
    signal([{ baseline: 10, band: [1, 2], outside: true }]),
    "Uncertain",
  );
});
