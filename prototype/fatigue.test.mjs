import test from "node:test";
import assert from "node:assert/strict";
import { capacity, fit, fresh, grid, lift, published, replay, rest } from "./static/fatigue.js";
import { mean } from "./static/personal.js";
import { nextSet } from "./static/session.js";

function random(seed) {
  let a = seed;
  const u = () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const normal = () =>
    Math.sqrt(-2 * Math.log(1 - u())) * Math.cos(2 * Math.PI * u());
  return { u, normal };
}
const truth = { ...grid.find((p) => p.share === 0.2 && p.fast > 0.004 && p.fast < 0.006) };
// Four sets to failure at one load. `rests` picks each rest in seconds.
function workouts(seed, n, rests, world = truth, noise = 1) {
  const r = random(seed);
  return Array.from({ length: n }, () => {
    const start = Math.max(4, Math.round(10 + r.normal()));
    const sets = [{ load: 60, reps: start, rir: 0, rest: 0 }];
    for (let k = 1; k < 4; k++) {
      sets.push({ load: 60, reps: null, rir: 0, rest: rests(r) });
      const e = world ? replay(sets, world).at(-1) : Math.max(0, sets[k - 1].reps - 1.5);
      sets[k].reps = Math.max(1, Math.round(e + noise * r.normal()));
    }
    return sets;
  });
}
const varied = (r) => [60, 120, 180, 300][Math.floor(r.u() * 4)];
// Mean errors on later workouts after learning from the earlier ones.
function compare(rests, world) {
  const scores = { model: [], usual: [] };
  for (let seed = 1; seed <= 12; seed++) {
    const all = workouts(seed, 24, rests, world);
    const past = all.slice(0, 12);
    const p = fit(past, { prior: truth });
    const visits = past.map((v) => v.map((s) => ({ load: s.load, y: s.reps })));
    for (const sets of all.slice(12)) {
      const expected = replay(sets, p);
      for (let k = 1; k < sets.length; k++) {
        const today = sets.slice(0, k).map((s) => ({ load: s.load, y: s.reps }));
        scores.model.push(Math.abs(expected[k - 1] - sets[k].reps));
        scores.usual.push(Math.abs(nextSet(visits, today, 60).estimate - sets[k].reps));
      }
    }
  }
  return { model: mean(scores.model), usual: mean(scores.usual) };
}

test("Failure, rest and effort behave as defined", () => {
  let s = lift(fresh(), 75, 10, 100, truth);
  assert.ok(Math.abs(capacity(s, 75, 100)) < 1e-9);
  s = rest(s, 1e6, truth);
  assert.ok(Math.abs(capacity(s, 75, 100) - 10) < 1e-9);
  const sets = [{ load: 60, reps: 10, rir: 0 }, { load: 60, reps: null, rir: 0, rest: 120 }];
  const [hard] = replay(sets, truth);
  const [easy] = replay([{ ...sets[0], reps: 7, rir: 3 }, sets[1]], truth);
  const [spare] = replay([sets[0], { ...sets[1], rir: 2 }], truth);
  const [longer] = replay([sets[0], { ...sets[1], rest: 240 }], truth);
  assert.ok(easy > hard && longer > hard);
  assert.ok(Math.abs(hard - spare - 2) < 1e-9);
});

test("Matches the published equations solved step by step", () => {
  // Knee rates from Looft et al. 2018, 80% load, two sets of 1 s steps.
  const [F, R, r, TL, dt] = [0.015, 0.00149, 15, 0.8, 0.01];
  const hold = (MF) => {
    let t = 0;
    for (; MF < 1 - TL; t += dt) MF += dt * (F * TL - R * MF);
    return [t, MF];
  };
  const [one, end] = hold(0);
  const [two] = hold(end * Math.exp(-r * R * 60));
  const p = { ...published, fast: r * R };
  const reps = capacity(fresh(), TL, 1);
  const [ours] = replay(
    [{ load: TL, reps, rir: 0 }, { load: TL, reps: null, rir: 0, rest: 60 }],
    p,
  );
  assert.ok(Math.abs(ours / reps - two / one) < 0.02);
});

test("Finds known rates from varied rests", () => {
  const p = fit(workouts(5, 200, varied, truth, 0.5));
  assert.ok(Math.abs(Math.log(p.fast / truth.fast)) < 0.35);
  assert.ok(Math.abs(p.share - truth.share) <= 0.1);
});

test("Beats the usual drop when rest varies and matters", () => {
  const s = compare(varied, truth);
  assert.ok(s.model < s.usual - 0.1, JSON.stringify(s));
});

test("Reports the loss when rest has no effect", () => {
  const s = compare(varied, null);
  // A wrong model should lose. This guards the comparison itself.
  assert.ok(s.model > s.usual, JSON.stringify(s));
});
