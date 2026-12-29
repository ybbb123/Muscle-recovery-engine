// Pure display summaries. No physiological parameters or training targets.
export function recency(at, now) {
  const hours = (now - Date.parse(at)) / 3600000;
  if (!Number.isFinite(hours) || hours < 0) return "none";
  if (hours < 24) return "day";
  if (hours < 48) return "two";
  if (hours < 168) return "week";
  return "older";
}

export function coverage(rows, moves, now = Date.now()) {
  const roles = {},
    times = {},
    groups = {};
  for (const row of rows) {
    for (const { id, display } of moves[row.move][3]) {
      (groups[id] ??= []).push(row);
      roles[id] = roles[id] && roles[id] !== display ? "mixed" : display;
    }
  }
  for (const [id, items] of Object.entries(groups)) {
    items.sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
    times[id] = recency(items[0].at, now);
  }
  return { groups, roles, times };
}
