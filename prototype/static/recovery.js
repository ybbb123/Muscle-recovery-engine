// How recovered a muscle is likely to be, from published studies of maximal
// strength. Evidence and limits: docs/recovery/README.md.
import curves from "./recovery-curves.js";
import { project } from "./journal.js";
import { hour } from "./twin.js";

export const ready = 90; // percent of normal strength
export const knots = [0, 24, 48, 72, 168];
// From a day after usual training, one chance fits better than one that climbs.
export const steady = 0.9;
export const shown = 7 * 24; // hours shown after a session
// Muscles are protected from unfamiliar work for weeks. Four is an assumption.
const familiar = 28 * 24 * hour;

// Percentiles at any hour up to a week, moving in a straight line between the
// studied hours.
export function spread(table, hours) {
  const h = Math.min(Math.max(hours, 0), knots.at(-1));
  const i = Math.max(
    1,
    knots.findIndex((k) => h <= k),
  );
  const part = (h - knots[i - 1]) / (knots[i] - knots[i - 1]);
  return table[i - 1].map((v, j) => v + part * (table[i][j] - v));
}
// The percentiles are evenly spaced, from 0 to 100.
export function quantile(values, q) {
  const at = q * (values.length - 1),
    i = Math.min(Math.floor(at), values.length - 2);
  return values[i] + (at - i) * (values[i + 1] - values[i]);
}
export function above(values, line) {
  if (line <= values[0]) return 1;
  const i = values.findIndex((v) => v >= line);
  if (i < 0) return 0;
  const part = (line - values[i - 1]) / (values[i] - values[i - 1]);
  return 1 - (i - 1 + part) / (values.length - 1);
}
// What the studies' percentiles say alone. The research scripts score this.
export function curve(kind, hours, tables = curves) {
  const values = spread(tables[kind], hours);
  return {
    estimate: quantile(values, 0.5),
    range: [quantile(values, 0.1), quantile(values, 0.9)],
    chance: above(values, ready),
  };
}
// What the app shows. Within the first day the chance climbs to the steady one.
export function forecast(kind, hours, tables = curves) {
  const f = curve(kind, hours, tables);
  if (kind !== "usual") return f;
  const start = above(tables.usual[0], ready);
  const part = Math.min(Math.max(hours, 0) / 24, 1);
  return { ...f, chance: start + part * (steady - start) };
}

// A muscle counts as used to training if it worked in the four weeks before.
// A journal that does not reach back that far cannot tell.
function familiarity(entry, earlier, began) {
  if (earlier.some((e) => entry.row.at - e.row.at <= familiar)) return "usual";
  return entry.row.at - began >= familiar ? "unfamiliar" : "unknown";
}
// Under a day is always "wait": only hours 0 and 24 were measured.
export const level = (f) =>
  f.hours < 24 || f.chance < 0.5
    ? "wait"
    : f.chance < 0.75
      ? "partial"
      : "ready";

// Every muscle worked in the last week, from the journal's visible workouts.
// The session with the lowest chance counts, or the latest of equals. Sessions
// are not added together.
// side is "left" or "right", or empty for both.
export function recovery(rows, db, now, side) {
  const began = Math.min(...rows.map((r) => r.at));
  const out = {};
  const { groups } = project(rows, db, 0, now);
  for (const [id, entries] of Object.entries(groups)) {
    const mine = entries.filter(
      ({ item }) =>
        !side || !["left", "right"].includes(item.side) || item.side === side,
    );
    for (const entry of mine) {
      const hours = (now - entry.row.at) / hour;
      if (hours > shown) continue;
      const earlier = mine.filter((e) => e.row.at < entry.row.at);
      const kind = familiarity(entry, earlier, began);
      const f = { ...forecast(kind, hours), kind, hours, entry };
      const least = out[id];
      if (
        !least ||
        f.chance < least.chance ||
        (f.chance === least.chance && hours < least.hours)
      )
        out[id] = f;
    }
    if (out[id]) out[id].level = level(out[id]);
  }
  return out;
}
// Hours until a muscle is likely ready, or null if not within a week.
export function wait(f) {
  for (let h = Math.ceil(f.hours); h <= shown; h++)
    if (level({ hours: h, chance: forecast(f.kind, h).chance }) === "ready")
      return h - f.hours;
  return null;
}
