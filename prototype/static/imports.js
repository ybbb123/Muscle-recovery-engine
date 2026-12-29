// Offline transport contract. fetchPage is injected. No token or live provider access.
import { sync } from "./journal.js";
export async function refresh(
  state,
  fetchPage,
  templates,
  started = Date.now(),
) {
  const draft = structuredClone(state);
  const since =
    state.watermark == null
      ? null
      : new Date(state.watermark - 60000).toISOString();
  if (started < (state.watermark ?? 0)) throw Error("Clock moved backwards");
  async function scan(kind) {
    let count;
    for (let page = 1; page <= (count ?? 1); page++) {
      const response = await fetchPage({
        kind,
        page,
        pageSize: 10,
        since: kind === "events" ? since : null,
      });
      if (
        !Number.isInteger(response.page_count) ||
        response.page_count < 0 ||
        response.page_count > 1000 ||
        (page > 1 && count !== response.page_count) ||
        !Array.isArray(response[kind]) ||
        response[kind].length > 10
      )
        throw Error("Unstable provider page");
      count = response.page_count;
      for (const event of response[kind]) {
        if (kind === "workouts") sync(draft, event, templates);
        else if (event.type === "updated" && event.workout)
          sync(draft, event.workout, templates);
        else if (event.type === "deleted" && event.deleted_at)
          sync(
            draft,
            { id: event.id, deleted_at: event.deleted_at },
            templates,
          );
        else throw Error("Unsupported change");
      }
    }
  }
  if (!since) await scan("workouts");
  for (let pass = 0; pass < 3; pass++) {
    const before = JSON.stringify(draft.feed);
    await scan("events");
    if (JSON.stringify(draft.feed) === before) {
      draft.watermark = started;
      return draft;
    }
  }
  throw Error("Changes still arriving. Retry later.");
}
