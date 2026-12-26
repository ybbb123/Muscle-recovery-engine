import { test } from "node:test";
import assert from "node:assert/strict";
import { coverage, recency } from "./static/coverage.js";

const now = Date.UTC(2026, 2, 8);
const ago = (hours) => new Date(now - hours * 3600000).toISOString();

test("time bins use elapsed hours, never a recovery threshold", () => {
  for (const [age, label] of [
    [-1, "none"],
    [0, "day"],
    [23.99, "day"],
    [24, "two"],
    [47.99, "two"],
    [48, "week"],
    [167.99, "week"],
    [168, "older"],
  ])
    assert.equal(recency(ago(age), now), label);
  assert.equal(recency("invalid", now), "none");
});

test("distinct roles across workouts, latest by time even after edits", () => {
  const moves = {
    press: [
      "Press",
      "",
      "",
      [
        { id: "chest", display: "primary" },
        { id: "arms", display: "secondary" },
      ],
    ],
    push: ["Push", "", "", [{ id: "arms", display: "primary" }]],
  };
  const rows = [
    { move: "push", at: ago(1) },
    { move: "press", at: ago(96) },
    { move: "press", at: ago(24) },
  ];
  const { roles, times, groups } = coverage(rows, moves, now);
  assert.deepEqual(roles, { chest: "primary", arms: "mixed" });
  assert.deepEqual(times, { chest: "two", arms: "day" });
  assert.equal(groups.chest.length, 2);
  assert.equal(groups.arms.length, 3);
  assert.equal(groups.chest[0].at, ago(24));
  assert.equal(rows[1].at, ago(96));
  assert.deepEqual(coverage([], moves, now), {
    roles: {},
    times: {},
    groups: {},
  });
});
