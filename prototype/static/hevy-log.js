// How a synced workout reads in the training log: as it does in Hevy.
const kinds = { warmup: "Warm-up", dropset: "Drop set", failure: "Failure" };
const trim = (n, places = 2) => +n.toFixed(places);
const two = (n) => String(n).padStart(2, "0");

export function time(seconds) {
  const s = Math.round(seconds),
    h = Math.floor(s / 3600),
    m = Math.floor((s % 3600) / 60);
  return h ? h + ":" + two(m) + ":" + two(s % 60) : m + ":" + two(s % 60);
}
function far(meters, unit) {
  if (unit === "lb") return trim(meters / 1609.344) + " mi";
  return meters < 1000 ? trim(meters) + " m" : trim(meters / 1000) + " km";
}
// Everything logged for one set. No weight, or none added, is left unsaid.
export function result(set, unit) {
  const load = set.load ? trim(set.load) + " " + unit : null;
  const reps =
    set.reps == null ? null : set.reps + (set.reps === 1 ? " rep" : " reps");
  return (
    [
      load && reps ? load + " × " + reps : (load ?? reps),
      set.distance ? far(set.distance, unit) : null,
      set.seconds ? time(set.seconds) : null,
      set.customMetric ? trim(set.customMetric) + " floors or steps" : null,
    ]
      .filter(Boolean)
      .join(" · ") || "No result logged"
  );
}
// Set numbers skip warm-ups, and every other kind is named.
export function steps(sets) {
  let n = 0;
  return sets.map((s) => {
    if (s.kind !== "warmup") n++;
    return kinds[s.kind] ?? "Set " + n;
  });
}
export function length(row) {
  const m = Math.round((row.at - row.start) / 60000);
  if (!(m > 0)) return null;
  return m < 60 ? m + " min" : Math.floor(m / 60) + " h " + (m % 60) + " min";
}
export function begun(t, now = Date.now()) {
  const year = new Date(t).getFullYear() !== new Date(now).getFullYear();
  return new Date(t).toLocaleString(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric",
    ...(year ? { year: "numeric" } : {}),
    hour: "numeric",
    minute: "2-digit",
  });
}
// Supersets are numbered in the order they come up.
export function pairs(items) {
  const seen = [...new Set(items.map((i) => i.superset).filter((x) => x != null))];
  return items.map((i) =>
    i.superset == null ? null : "Superset " + (seen.indexOf(i.superset) + 1),
  );
}

export function drawSets(body, row, { el, note }) {
  const group = pairs(row.items);
  row.items.forEach((item, k) => {
    const box = el(body, "section", null, "lift");
    el(box, "b", item.custom);
    if (group[k]) el(box, "span", group[k], "pair");
    if (item.notes) note(box, item.notes).className = "said";
    const table = el(box, "ol", null, "setList"),
      names = steps(item.sets);
    item.sets.forEach((set, j) => {
      const line = el(table, "li");
      line.dataset.kind = set.kind;
      el(line, "span", names[j]);
      el(line, "span", result(set, item.unit));
      el(line, "span", set.rpe == null ? "" : "RPE " + set.rpe);
    });
  });
}
