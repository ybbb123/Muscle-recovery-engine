// What a logged RPE is worth. Evidence: docs/effort/README.md.
// RPE is a feeling, so it only ever adjusts a forecast when the lifter plans a
// different effort from the one they logged. Sets without a rating still count.
export const TRUST = 1; // reps moved per rated rep, the most the test supports
export const DOUBT = 0.5; // extra reps of range per rated rep moved

// Reps left. Hevy's scale starts at 6, and a set marked as failure had none.
export function left(rpe, kind) {
  if (kind === "failure") return 0;
  return Number.isFinite(rpe) && rpe >= 6 && rpe <= 10 ? 10 - rpe : null;
}
// Reps a past set is worth at the planned effort. Both efforts must be known.
export const moved = (reps, then, planned) =>
  then == null || planned == null
    ? reps
    : Math.max(0, reps + TRUST * (then - planned));
