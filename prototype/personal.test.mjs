import test from "node:test";
import assert from "node:assert/strict";
import { empty, save, lock, review, settle } from "./static/journal.js";
import { hour, learn, signal, targets } from "./static/twin.js";
import { predict } from "./static/personal.js";
import { replay } from "../experiments/challenge.mjs";

const target = {
  move: 101,
  load: 60,
  unit: "kg",
  setup: "flat",
  side: "both",
  rir: 2,
  basis: "total",
};
const event = (i, load = 60, reps = 8) => ({
  origin: "manual",
  id: String(i),
  at: i * 24 * hour,
  items: [
    {
      ...target,
      sets: [{ kind: "normal", reason: "target", rir: 2, load, reps }],
    },
  ],
});
function data(count = 12) {
  const s = empty();
  for (let i = 1; i <= count; i++)
    save(s, event(i, 60, i % 2 ? 8 : 10), i * 24 * hour + 100);
  return s;
}
const now = 14 * 24 * hour;
const run = (s, t = target) => learn(s, t, new Map(), now);

test("Load changes take closest three in last six and prefer recent ties", () => {
  const past = [
    { load: 60, y: 500 },
    ...[9, 4, 12, 14, 10, 7].map((y, i) => ({ load: i % 2 ? 65 : 55, y })),
  ];
  assert.equal(predict(past, 65), 7);
  assert.equal(predict(past, 60), 10);
  const s = data(6);
  [50, 55, 65, 75, 70, 55].forEach(
    (v, i) => (s.sessions[i][0].items[0].sets[0].load = v),
  );
  assert.equal(run(s).forecast(now).estimate, 10);
  assert.equal(run(s).forecast(now).method, "Closest three");
  assert.equal(run(s, { ...target, load: 100 }), null);
});

test("Only earlier comparable first work enters the estimator", () => {
  const s = data();
  for (const [i, prop, value] of [
    [0, "side", "right"],
    [1, "setup", "other"],
    [2, "basis", "per hand"],
  ])
    s.sessions[i][0].items[0][prop] = value;
  s.sessions[3][0].items[0].sets[0].rir = 0;
  s.sessions[4][0].items[0].sets[0].reason = "cap";
  s.sessions[5][0].items.unshift({ move: 102, count: 1 });
  assert.equal(run(s).n, 6);
  assert.equal(run(s).forecast(now).estimate, 10);
  assert.equal(
    run(s, { ...target, unit: "lb", load: 60 / 0.45359237 }).forecast(now)
      .estimate,
    10,
  );
  save(s, event(13, 60, 22), now + 100);
  assert.equal(run(s).forecast(now).estimate, 10);
  const first = run(s);
  const changed = structuredClone(s.sessions[11][0]);
  changed.items[0].sets[0].reps = 17;
  save(s, changed, now + 1);
  assert.deepEqual(first.forecast(now), run(s).forecast(now));
  assert.equal(learn(s, target, null, now + 1).forecast(now + 1).estimate, 17);
});

test("No time, overlapping muscles, hypothetical work or extra sets change reps", () => {
  const s = data(),
    p = run(s),
    at = now + 72 * hour,
    proposed = event(15);
  assert.equal(p.forecast(now).estimate, p.forecast(at, [proposed]).estimate);
  assert.equal(p.forecast(at, [proposed]).recoveryAdjustment, null);
  assert.throws(() => p.forecast(at, [{ ...proposed, at }]));
  for (const history of s.sessions)
    history[0].items[0].sets.push({
      kind: "normal",
      load: 150,
      reps: 25,
      rir: 0,
    });
  save(s, { ...event(13), items: [{ move: 715, count: 22 }] }, now);
  assert.deepEqual(run(s).forecast(at), p.forecast(at));
  assert.equal(signal([p]), "Established");
  assert.equal(signal([]), "No baseline");
});

test("A backfilled journal cannot create retrospective confidence", () => {
  const s = data();
  assert.equal(run(s).checks, 6);
  assert.deepEqual(run(s).forecast(now).band, [8, 12]);
  assert.equal(run(s).calibration.count, 1);
  for (const h of s.sessions) h[0].saved = now;
  assert.equal(run(s).checks, 0);
  assert.equal(run(s).forecast(now).band, null);
  assert.equal(run(data(3)).model, "median");
  assert.equal(run(data(2)), null);
});

test("Unrelated edits preserve a lock, while edited inputs are flagged", () => {
  const s = data(),
    p = run(s),
    at = now + hour;
  lock(s, target, at, now);
  s.issues[0].personal = {
    ...p.forecast(at),
    sources: p.sources,
    model: p.model,
  };
  const actual = { ...event(15), at };
  save(s, actual, at);
  settle(s, s.sessions.at(-1)[0], at);
  assert.equal(review(s, target).paired.model, 2);
  save(
    s,
    { ...event(16), items: [{ move: 303, count: 2 }] },
    at + 3 * 24 * hour,
  );
  assert.equal(review(s, target).flagged, 0);
  save(s, event(11), at + 3 * 24 * hour);
  assert.equal(review(s, target).flagged, 1);
});

test("Historical replay and the app agree, current rep and effort are invisible", () => {
  const s = data();
  const visits = s.sessions.map(([r], i) => ({
    hours: r.at / hour,
    sets: r.items[0].sets,
    extra: [i, i * 2, 0, 1],
  }));
  const extended = [
    ...visits,
    ...visits.map((v) => ({ ...structuredClone(v), hours: v.hours + 300 })),
  ];
  const last = replay(extended).at(-1);
  const changed = structuredClone(extended);
  changed.at(-1).sets[0].reps = 42;
  changed.at(-1).sets[0].rir = 0;
  assert.deepEqual(replay(changed).at(-1).predictions, last.predictions);
  const next = replay([
    ...visits,
    { hours: now / hour, extra: [1, 2, 3, 4], sets: [{ reps: 999, load: 60 }] },
  ]).at(-1);
  assert.equal(next.predictions.conditional, run(s).forecast(now).estimate);
  assert.equal(next.radius, run(s).forecast(now).radius);
  assert.equal(targets(s, now)[0].n, 12);
});

test("Retrospective errors exclude loads the live rule would have declined", () => {
  const s = data(6);
  save(s, event(7, 75, 20), 7 * 24 * hour + 1);
  const onlyDeclined = run(s);
  assert.equal(onlyDeclined.checks, 0);
  assert.equal(onlyDeclined.outsideRange, 1);
  assert.equal(onlyDeclined.mae, null);
  save(s, event(8, 75, 18), 8 * 24 * hour + 1);
  const after = run(s);
  assert.equal(after.checks, 1);
  assert.equal(after.outsideRange, 1);
  assert.equal(after.mae.model, 2);
  assert.equal(after.mae.closest3, 8);
  assert.equal(after.forecast(now).estimate, 10);
});

test("Range coverage and point errors reproduce as-of forecasts beyond 40 visits", () => {
  const s = empty(),
    issued = [];
  for (let i = 1; i <= 54; i++) {
    const at = i * 24 * hour,
      load = i === 22 ? 80 : i % 3 === 0 ? 62 : 60;
    const reps = i % 4 === 0 ? 12 : 9;
    const before = learn(s, { ...target, load }, null, at - 1);
    const result =
      before?.model === "personal-load-v2" ? before.forecast(at) : null;
    issued.push({ result, reps });
    save(s, event(i, load, reps), at + 10);
    // Correct an old entry after many other predictions. Earlier bands must
    // still use the revision available at the time.
    if (i === 39) {
      const edited = structuredClone(s.sessions[23][0]);
      edited.items[0].sets[0].reps = 50;
      issued[23].reps = 50;
      save(s, edited, at + 20);
    }
  }
  const report = learn(s, target, null, 55 * 24 * hour);
  const eligible = issued.slice(-40).filter((x) => x.result);
  assert.equal(report.checks, eligible.length);
  assert.equal(
    report.mae.model,
    eligible.reduce((sum, x) => sum + Math.abs(x.reps - x.result.estimate), 0) /
      eligible.length,
  );
  const bands = eligible.filter((x) => x.result.band);
  assert.equal(report.calibration.count, bands.length);
  assert.equal(
    report.calibration.hits,
    bands.filter(
      ({
        result: {
          band: [lo, hi],
        },
        reps,
      }) => lo <= reps && reps <= hi,
    ).length,
  );
  assert.equal(
    report.calibration.width,
    bands.reduce((sum, x) => sum + x.result.band[1] - x.result.band[0], 0) /
      bands.length,
  );
});

test("A retimed session cannot score itself against an earlier revision", () => {
  const s = data(7);
  const moved = structuredClone(s.sessions.at(-1)[0]);
  moved.at += 24 * hour;
  save(s, moved, moved.at + 100);
  assert.equal(run(s).n, 7);
  assert.equal(run(s).checks, 0);
});
