// Bring Hevy workouts into a journal, from the live account or an export file.
// fetchPage is injected, so this module never sees the account key.
import { settle, sync, imported } from "./journal.js";

const overlap = 60000;

// Work on a copy and return it only when everything arrived. A workout that
// cannot be read is set aside and reported, so that one odd entry cannot stop
// every later sync.
export async function refresh(
  state,
  fetchPage,
  templates,
  started = Date.now(),
  progress = () => {},
) {
  const draft = structuredClone(state);
  // Hevy's clock sets the time, so a wrong clock here cannot lose an edit.
  let clock = null;
  const since = () =>
    new Date((state.watermark ?? clock ?? started) - overlap).toISOString();
  const skipped = new Map();
  const snapshot = new Set();
  function take(event) {
    try {
      sync(draft, event, templates);
      skipped.delete(event.id);
    } catch (e) {
      skipped.set(event.id, e.message);
    }
  }
  async function scan(kind) {
    let count;
    for (let page = 1; page <= (count ?? 1); page++) {
      const response = await fetchPage({
        kind,
        page,
        pageSize: 10,
        since: kind === "events" ? since() : null,
      });
      clock ??= response.now ?? null;
      const rows = response[kind];
      if (
        !Number.isInteger(response.page_count) ||
        response.page_count < 0 ||
        response.page_count > 1000 ||
        (page > 1 && count !== response.page_count) ||
        !Array.isArray(rows) ||
        rows.length > 10
      )
        throw Error("Hevy changed while syncing. Try again in a minute.");
      count = response.page_count;
      for (const event of rows) {
        if (kind === "workouts") {
          const id = "hevy:" + event.id;
          if (!event.id || snapshot.has(id))
            throw Error("Incomplete or duplicate workout page. Retry the import.");
          snapshot.add(id);
          take(event);
        }
        else if (event.type === "updated" && event.workout) take(event.workout);
        else if (event.type === "deleted" && event.id)
          take({
            id: event.id,
            deleted_at: event.deleted_at ?? new Date(started).toISOString(),
          });
        else throw Error("Hevy sent a change Forma does not understand.");
      }
      progress(kind, page, count);
    }
  }
  if (state.watermark == null) {
    await scan("workouts");
    // Only an independently counted snapshot can remove old account rows.
    // A missing first page can otherwise masquerade as an empty account.
    const stale = Object.keys(state.feed).filter(
      id => !state.feed[id].file && !state.feed[id].deleted && !snapshot.has(id),
    );
    const replacingFile = Object.values(state.feed).some(r => r.file);
    if (stale.length || replacingFile) {
      const { total } = await fetchPage({ kind: "count", page: 1 });
      if (total !== snapshot.size || (replacingFile && total === skipped.size))
        throw Error("Could not verify the replacement history. Your previous import is unchanged.");
      for (const id of stale) delete draft.feed[id];
    }
    for (const [id, row] of Object.entries(draft.feed))
      if (row.file) delete draft.feed[id];
  }
  for (let pass = 0; pass < 3; pass++) {
    const before = JSON.stringify(draft.feed);
    await scan("events");
    if (JSON.stringify(draft.feed) === before) {
      draft.watermark = Math.max(state.watermark ?? 0, clock ?? started);
      return { state: draft, skipped: [...skipped.keys()] };
    }
  }
  throw Error("Changes are still arriving from Hevy. Try again in a minute.");
}
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

// Put a finished sync into the journal as it is now. Workouts, answers and
// forecasts added while the sync ran are kept.
export function merge(s, before, after) {
  const matches = state => s.watermark === state.watermark && same(s.feed, state.feed);
  if (!matches(before) && !matches(after))
    throw Error("The imported history changed during sync. Please retry.");
  const fresh = new Set(
    Object.keys(after.feed).filter(
      (id) => !same(before.feed[id], after.feed[id]),
    ),
  );
  s.feed = after.feed;
  if (after.watermark != null) s.watermark = after.watermark;
  for (const key of Object.keys(s.reviews)) {
    const id = key.split("|")[0];
    if (!s.feed[id] || (key in before.reviews && !(key in after.reviews)))
      delete s.reviews[key];
  }
  for (const row of imported(s)) if (fresh.has(row.id)) settle(s, row);
}

// What a sync changed, for the message after it.
export function changes(before, after) {
  const out = { added: 0, updated: 0, removed: 0 };
  for (const [id, row] of Object.entries(after.feed)) {
    const old = before.feed[id];
    if (same(old, row)) continue;
    if (row.deleted) out.removed += old && !old.deleted ? 1 : 0;
    else if (old && !old.deleted) out.updated++;
    else out.added++;
  }
  for (const [id, old] of Object.entries(before.feed))
    if (!old.deleted && !old.file && !after.feed[id]) out.removed++;
  return out;
}

// RFC 4180: quoted fields can hold commas, quotes and line breaks.
export function parse(text) {
  const rows = [];
  let row = [],
    field = "",
    quoted = false;
  text = text.replace(/^\ufeff/, "");
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c !== '"') field += c;
      else if (text[i + 1] === '"') field += text[++i];
      else quoted = false;
    } else if (c === '"') quoted = true;
    else if (c === ",") {
      row.push(field);
      field = "";
    } else if (c === "\n") {
      row.push(field);
      rows.push(row);
      row = [];
      field = "";
    } else if (c !== "\r") field += c;
  }
  if (field || row.length) rows.push([...row, field]);
  return rows.filter((r) => r.length > 1 || r[0]);
}

const months = "jan feb mar apr may jun jul aug sep oct nov dec".split(" ");
// "28 Mar 2025, 17:29", "Mar 28, 2025, 5:29 PM" or "2025-03-28 17:29:00", all in
// the phone's local time.
export function when(text) {
  const t = text.trim();
  let m = t.match(/^(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d)(?::(\d\d))?$/);
  if (m) return new Date(+m[1], m[2] - 1, +m[3], +m[4], +m[5], +(m[6] ?? 0));
  m = t.match(
    /^(?:(\d{1,2}) ([a-z]{3})[a-z]*\.?|([a-z]{3})[a-z]*\.? (\d{1,2})),? (\d{4}),? (\d{1,2}):(\d\d)(?::\d\d)?(?:\s*([ap])\.?m\.?)?$/i,
  );
  const month = m && months.indexOf((m[2] ?? m[3]).toLowerCase());
  if (!m || month < 0)
    throw Error(
      "Forma can't read the dates in this file. In Hevy, set the language to English and export again.",
    );
  const hour = m[8]
    ? (+m[6] % 12) + (m[8].toLowerCase() === "p" ? 12 : 0)
    : +m[6];
  return new Date(+m[5], month, +(m[1] ?? m[4]), hour, +m[7]);
}

// Replace any earlier file import with this export. The file has no workout
// ids, so the start time stands in for one.
export function load(state, text, templates, now = Date.now()) {
  const [head, ...rows] = parse(text);
  const at = Object.fromEntries((head ?? []).map((h, i) => [h.trim(), i]));
  const need = ["start_time", "end_time", "exercise_title", "set_index", "reps"];
  const pounds = "weight_lbs" in at;
  if (need.some((h) => !(h in at)) || (!pounds && !("weight_kg" in at)))
    throw Error(
      "This is not a Hevy workout export. In Hevy, choose Export Data, then Export Workouts.",
    );
  if (!rows.length) throw Error("This export has no workouts in it.");
  const workouts = new Map();
  for (const r of rows) {
    const get = (key) => r[at[key]]?.trim() || null;
    const figure = (key) => {
      const v = get(key);
      return v == null ? null : Number(v);
    };
    const start = when(get("start_time") ?? "");
    const id = "file-" + start.getTime();
    if (!workouts.has(id))
      workouts.set(id, {
        id,
        start_time: start.toISOString(),
        end_time: when(get("end_time") ?? "").toISOString(),
        updated_at: new Date(now).toISOString(),
        title: get("title"),
        description: get("description"),
        exercises: [],
      });
    const { exercises } = workouts.get(id);
    const title = get("exercise_title") ?? "Unmapped exercise",
      index = figure("set_index");
    let last = exercises.at(-1);
    // The same exercise twice in a row starts its set numbers again.
    if (last?.title !== title || index <= last.sets.at(-1).index)
      exercises.push(
        (last = {
          index: exercises.length,
          title,
          superset_id: get("superset_id"),
          notes: get("exercise_notes"),
          sets: [],
        }),
      );
    const weight = figure(pounds ? "weight_lbs" : "weight_kg");
    const far = "distance_miles" in at
      ? figure("distance_miles") * 1609.344
      : figure("distance_km") * 1000;
    last.sets.push({
      index,
      type: get("set_type") ?? "normal",
      weight_kg:
        weight == null || !pounds
          ? weight
          : Math.round(weight * 45359.237) / 100000,
      reps: figure("reps"),
      duration_seconds: figure("duration_seconds"),
      distance_meters: far || null,
      rpe: figure("rpe"),
    });
  }
  const draft = structuredClone(state);
  const kept = structuredClone(state.reviews);
  for (const [id, row] of Object.entries(draft.feed))
    if (row.file) delete draft.feed[id];
  const skipped = [];
  for (const w of workouts.values()) {
    try {
      sync(draft, w, templates);
      draft.feed["hevy:" + w.id].file = true;
    } catch {
      skipped.push(w.id);
    }
  }
  if (skipped.length === workouts.size)
    throw Error("None of the workouts in this file could be read.");
  draft.reviews = Object.fromEntries(
    Object.entries(kept).filter(([k]) => draft.feed[k.split("|")[0]]),
  );
  return { state: draft, skipped };
}
