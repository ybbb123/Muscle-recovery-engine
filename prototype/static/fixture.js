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
  return state;
}
