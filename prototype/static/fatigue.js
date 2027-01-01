// A rest-aware fatigue model for sets of one exercise. session.js blends it with
// the lifter's usual drop. Derivation, evidence and limits: docs/rest/README.md.
//
// Simplified from the three-compartment model with rest recovery (3CC-r),
// Xia & Frey-Law 2008 and Looft et al. 2018, written from the published
// equations. Fatigue is the share of capacity lost. A set reaches failure when
// load + fatigue = capacity. Fatigue is split into a part that clears in
// minutes and a part that lasts through the workout.
export const EPLEY = 30; // reps lost per unit of capacity, 1RM = load (1 + reps / 30)

// Per-second recovery rates at rest, and the slow share of new fatigue.
export const published = { fast: 15 * 0.00091, slow: 0, share: 0 };

const range = (low, high, n) =>
  Array.from({ length: n }, (_, i) => low * (high / low) ** (i / (n - 1)));
const halfLife = (minutes) => Math.LN2 / (60 * minutes);

// Fitted to 18 published studies, for lifters with no history: docs/pooled/README.md.
const halves = (fast, slow, share) => ({
  fast: halfLife(fast),
  slow: halfLife(slow),
  share,
});
export const pooled = {
  upper: halves(0.25 * 32 ** 0.1, 10, 0.45),
  lower: halves(0.25 * 32 ** 0.15, 10, 0.25),
};

export const oneRep = (load, reps) => load * (1 + reps / EPLEY);
export const fresh = () => ({ fast: 0, slow: 0 });

export function rest(state, seconds, p) {
  return {
    fast: state.fast * Math.exp(-p.fast * seconds),
    slow: state.slow * Math.exp(-p.slow * seconds),
  };
}
// Reps to failure at a load, given one-rep capacity when fresh.
export function capacity(state, load, best) {
  const intensity = load / best;
  return Math.max(
    0,
    (EPLEY * (1 - intensity - state.fast - state.slow)) / intensity,
  );
}
export function lift(state, load, reps, best, p) {
  const added = (reps * load) / best / EPLEY;
  return {
    fast: state.fast + (1 - p.share) * added,
    slow: state.slow + p.share * added,
  };
}

// sets: {load, reps, rir, rest}. rest is seconds before the set. The first set
// fixes today's capacity, so later sets are forecast from it and the rests.
export function replay(sets, p) {
  const [first] = sets;
  const best = oneRep(first.load, first.reps + first.rir);
  let state = lift(fresh(), first.load, first.reps, best, p);
  const out = [];
  for (const s of sets.slice(1)) {
    state = rest(state, s.rest, p);
    const expected = Math.max(0, capacity(state, s.load, best) - s.rir);
    out.push(expected);
    // Follow the reps actually done. A null result assumes the forecast.
    state = lift(state, s.load, s.reps ?? expected, best, p);
  }
  return out;
}

export const grid = [];
for (const fast of range(halfLife(8), halfLife(0.4), 16))
  for (const slow of [halfLife(10), halfLife(30), halfLife(120)])
    for (const share of [0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5])
      grid.push({ fast, slow, share });
export const single = grid
  .filter((p) => p.share === 0 && p.slow === grid[0].slow)
  .map((p) => ({ ...p, slow: 0 }));
// The finer options used to fit the studies and then each lifter.
export const options = [];
for (const fast of range(0.25, 8, 21))
  for (const slow of [10, 20, 40, 80, 160])
    for (let share = 0; share <= 0.6001; share += 0.05)
      options.push(halves(fast, slow, share));

// Squared error over complete workouts, plus a penalty for leaving `prior`.
// noise is the SD of one set in reps. Prior widths are assumptions.
export function fit(workouts, { options = grid, prior = null, noise = 1 } = {}) {
  let best = null;
  for (const p of options) {
    let cost = prior
      ? (Math.log(p.fast / prior.fast) / 0.5) ** 2 +
        ((p.share - prior.share) / 0.1) ** 2 +
        (Math.log(p.slow / prior.slow) / 1) ** 2
      : 0;
    for (const sets of workouts) {
      const expected = replay(sets, p);
      expected.forEach((e, i) => {
        cost += ((e - sets[i + 1].reps) / noise) ** 2;
      });
    }
    if (!best || cost < best.cost) best = { ...p, cost };
  }
  return best;
}
