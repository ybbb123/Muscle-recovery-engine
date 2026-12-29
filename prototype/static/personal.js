// The trial of simple baselines and the app use the same prediction functions.
// Histories are chronological, per exercise, and use a single load unit.
export const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;
export function median(xs) {
  const s = xs.toSorted((a, b) => a - b);
  return (s[Math.floor((s.length - 1) / 2)] + s[Math.floor(s.length / 2)]) / 2;
}
export function neighbors(past, load, k, recent = Infinity) {
  return past
    .slice(-recent)
    .reverse()
    .sort((a, b) => Math.abs(a.load - load) - Math.abs(b.load - load))
    .slice(0, k);
}
export function local(past, load, k, recent) {
  return median(neighbors(past, load, k, recent).map((s) => s.y));
}

// Load changes and repeats showed different error patterns in development.
export function predict(past, load) {
  if (!past.length || !Number.isFinite(load))
    throw Error("Missing load or history");
  return Math.abs(past.at(-1).load - load) < 1e-7
    ? past.at(-1).y
    : local(past, load, 3, 6);
}
