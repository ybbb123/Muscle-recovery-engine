// How recovered a muscle is likely to be, from published studies of maximal
// strength. Evidence and limits: docs/recovery/README.md.
import curves from "./recovery-curves.js";
import { project } from "./journal.js";
import { hour } from "./twin.js";

export const recoveryVersion = "study-curves-v2";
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

// Apply the decision to unrounded probabilities. A tie is not evidence
// for either outcome. This is a prediction of strength, not medical clearance.
export function decision(chance) {
  if (!Number.isFinite(chance) || chance < 0 || chance > 1)
    throw new RangeError("Expected a probability from 0 to 1");
  const trainable = chance === 0.5 ? null : chance > 0.5;
  // Match the UI's <51% confidence label. This display band never
  // changes the binary decision, the recovery estimate or future forecasts.
  const confidence = Math.max(chance, 1 - chance);
  return {
    trainable,
    confidence,
    level: confidence < 0.51 ? "partial" : trainable ? "ready" : "wait",
  };
}

// History for another muscle does not establish a break in this one.
function familiarity(entry, previous) {
  if (previous === undefined) return "unknown";
  return entry.row.at - previous <= familiar ? "usual" : "unfamiliar";
}

// A trajectory uses the same history at every horizon. Once the limiting
// session changes or ages out, another logged session may take its place.
export function projectRecovery(sessions, ahead = 0) {
  if (!Number.isFinite(ahead) || ahead < 0)
    throw new RangeError("Invalid horizon");
  let least;
  for (const session of sessions) {
    const hours = session.hours + ahead;
    if (hours > shown) continue;
    const f = forecast(session.kind, hours);
    if (
      !least ||
      f.chance < least.chance ||
      (f.chance === least.chance && hours < least.hours)
    )
      least = { ...session, ...f, hours, ahead, ...decision(f.chance) };
  }
  return least;
}

export function recovery(rows, db, now, side) {
  const out = {};
  const { groups } = project(rows, db, 0, now);
  for (const [id, entries] of Object.entries(groups)) {
    const mine = entries.filter(
      ({ item }) =>
        !side || !["left", "right"].includes(item.side) || item.side === side,
    );
    // Sort a filtered copy. Exercises logged at the same instant do not
    // establish familiarity with each other, even when input is unordered.
    const sessions = [];
    let last, previous;
    for (const entry of mine.sort((a, b) => a.row.at - b.row.at)) {
      if (entry.row.at !== last) {
        previous = last;
        last = entry.row.at;
      }
      const hours = (now - entry.row.at) / hour;
      if (hours <= shown)
        sessions.push({
          kind: familiarity(entry, previous),
          hours,
          entry,
          side,
          issuedAt: now,
          model: recoveryVersion,
        });
    }
    if (sessions.length)
      out[id] = { ...projectRecovery(sessions), sessions, side };
  }
  return out;
}

// First whole hour with a Yes. Missing data beyond day seven is not a Yes.
export function wait(f) {
  for (let h = 0; h <= shown; h++) {
    const next = projectRecovery(f.sessions, h);
    if (!next) return null;
    if (next.trainable) return h;
  }
  return null;
}

// Collapse sides only when the contributing sessions and history agree.
export function regionalForecasts(rows, db, now) {
  const left = recovery(rows, db, now, "left"),
    right = recovery(rows, db, now, "right");
  const regions = {};
  for (const id of new Set([...Object.keys(left), ...Object.keys(right)])) {
    const a = left[id],
      b = right[id];
    const same =
      a &&
      b &&
      a.sessions.length === b.sessions.length &&
      a.sessions.every(
        (s, i) =>
          s.entry.item === b.sessions[i].entry.item &&
          s.kind === b.sessions[i].kind,
      );
    regions[id] = same ? [{ ...a, side: "both" }] : [a, b].filter(Boolean);
  }
  return { left, right, regions };
}
