// Artificial first-set records for demonstrating adaptation and uncertainty.
// The association with spacing is deliberately scripted. Never used as priors.
import { empty, save } from "./journal.js";
import { hour } from "./twin.js";

export function demo(now = Date.now()) {
  const state = empty();
  const gaps = [
    96, 30, 50, 85, 44, 76, 118, 28, 54, 68, 100, 40, 60, 88, 26, 48, 120, 72,
    36, 90, 65, 25, 80, 54,
  ];
  for (const [move, load, setup, age, offset] of [
    [101, 80, "Flat · medium grip", 22, 0],
    [303, 55, "Wide grip", 47, 2],
    [401, 100, "High bar", 80, -1],
  ]) {
    let at = now - age * hour;
    for (let i = gaps.length - 1; i >= 0; i--) {
      const gap = gaps[(i + offset + gaps.length) % gaps.length];
      const count = (move === 303 ? 2 : 3) + (i % 3);
      const reps =
        (gap < 36 ? 6 : gap < 55 ? 8 : gap < 80 ? 10 : 11) +
        offset +
        [0, -1, 1, 0, 1, -1, 0][i % 7];
      save(
        state,
        {
          id:
            move === 401 && i === gaps.length - 1
              ? "legs"
              : "sample-" + move + "-" + i,
          origin: "manual",
          at,
          items: [
            {
              move,
              basis: move === 303 ? "machine" : "total",
              unit: "kg",
              side: "both",
              setup,
              sets: Array.from({ length: count }, (_, j) => ({
                kind: "normal",
                load,
                reps: Math.max(1, reps - j),
                rir: j === 0 ? 2 : i % 3,
                reason: "target",
              })),
            },
            ...(i === gaps.length - 1
              ? {
                  101: [
                    { move: 715, count: 4 },
                    { move: 203, count: 3 },
                  ],
                  303: [{ move: 325, count: 2 }],
                  401: [
                    { move: 404, count: 4 },
                    { move: 501, count: 2 },
                  ],
                }[move]
              : move === 101 && i % 4 === 0
                ? [{ move: 715, count: 5 }]
                : []),
          ],
        },
        at + 60000,
      );
      at -= gap * hour;
    }
  }
  // Short histories sit alongside the established lifts. Keep each lift first
  // in its own workout so the demo uses the normal baseline builder.
  function session(id, hours, items) {
    const at = now - hours * hour;
    save(state, { id: "sample-" + id, origin: "manual", at, items }, at + 60000);
  }
  for (const [move, load, setup, age] of [
    [710, 25, "Standing curl", 118],
    [205, 30, "Reverse fly", 126],
  ]) {
    for (let i = 0; i < 4; i++) {
      session(move + "-" + i, age + i * 84, [{
        move, setup, side: "both", unit: "kg", basis: move === 710 ? "total" : "machine",
        sets: [10, 9, 8].map(reps => ({
          kind: "normal", load, reps: reps - i, rir: 2, reason: "target",
        })),
      }]);
    }
  }
  // Unfamiliar accessories around the even-odds point, fresh work, and
  // older entries for the 30-day and all-time views.
  session("balance", 23.1, [
    { move: 708, count: 3 }, { move: 709, count: 3 }, { move: 601, count: 4 },
  ]);
  session("core", 5, [
    { region: "rectus_abdominis", count: 3 }, { region: "trapezius", count: 2 },
    { move: 603, count: 3 },
  ]);
  session("older", 250, [{ region: "abductors", count: 2 }]);
  return state;
}

export function demoRecovery(region) {
  switch (region) {
    case "neck":
    case "adductors":
    case "abductors":
      return "none";
    case "trapezius":
    case "rectus_abdominis":
    case "deltoid.lateral":
    case "tibialis":
      return "wait";
    case "forearm.flexors":
    case "forearm.extensors":
    case "calves":
    case "quadriceps":
      return "partial";
    default:
      return "ready";
  }
}
