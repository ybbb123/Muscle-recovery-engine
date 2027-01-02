// The Hevy panel: connect, sync, import a file and match exercises. The key goes
// once to the local server and never comes back to the page.
import { ask, enter, toast } from "./feedback.js";
import { disconnect, rematch } from "./journal.js";
import { changes, load, merge, refresh } from "./imports.js";
import { match, titleKey } from "./hevy-exercises.js";

const minute = 60000;
const plural = (n, word) => n.toLocaleString() + " " + word + (n === 1 ? "" : "s");

async function call(path, data = {}) {
  let body;
  try {
    const r = await fetch("/hevy/" + path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    if (!r.ok) throw Error();
    body = await r.json();
  } catch {
    throw Error("Forma's local server did not answer. Restart it and try again.");
  }
  if (body.error) throw Object.assign(Error(body.error), { code: body.code });
  return body;
}
async function page(request) {
  try {
    return await call("page", request);
  } catch (e) {
    if (!["hevy", "offline"].includes(e.code)) throw e;
    await new Promise((done) => setTimeout(done, 1500));
    return call("page", request);
  }
}

export function hevyLink({
  $,
  el,
  row,
  note,
  button,
  input,
  modal,
  content,
  ui,
}) {
  const { read, commit, library, db } = ui;
  let connected = false,
    busy = null, // the running sync, if any
    message = "",
    tried = 0,
    retryAt = 0,
    warning = "",
    trouble = "";

  const settings = () => read().state.hevy ?? {};
  const finder = (state) => (x) =>
    match(
      x.title,
      state.hevy?.templates?.[x.exercise_template_id],
      state.hevy?.picks,
    );
  const rows = () =>
    Object.values(read().state.feed).filter((r) => !r.deleted);
  const cardio = (i) =>
    settings().templates?.[i.template]?.primary_muscle_group === "cardio" ||
    i.sets.every((s) => s.distance && s.reps == null);
  // Exercises with no muscles to count towards, most used first.
  function unmatched() {
    const seen = new Map();
    for (const r of rows())
      for (const i of r.items)
        if (!i.muscles && !i.move && !cardio(i))
          seen.set(i.custom, (seen.get(i.custom) ?? 0) + 1);
    const { picks = {} } = settings();
    return [...seen]
      .filter(([title]) => !Object.hasOwn(picks, titleKey(title)))
      .sort((a, b) => b[1] - a[1]);
  }

  // Muscle groups for exercises Forma does not know, such as custom ones.
  async function groups(state) {
    const known = state.hevy?.templates ?? {};
    const missing = new Set();
    for (const r of Object.values(state.feed))
      for (const i of r.items ?? [])
        if (!i.move && !i.muscles && i.template && !(i.template in known))
          missing.add(i.template);
    if (!missing.size) return;
    const found = { ...known };
    for (let n = 1, count = 1; n <= count; n++) {
      const body = await page({ kind: "templates", page: n });
      count = Math.min(body.page_count, 50);
      for (const t of body.templates)
        if (missing.has(t.id))
          found[t.id] = {
            primary_muscle_group: t.primary_muscle_group,
            secondary_muscle_groups: t.secondary_muscle_groups,
          };
    }
    // A temporary omission must be retried on the next sync.
    if ([...missing].some(id => !found[id]))
      warning = "Some exercises still need matching.";
    state.hevy = { ...state.hevy, templates: found };
    rematch(state, finder(state));
  }

  // quiet syncs run by themselves, so they speak only about changes.
  function sync({ quiet = false, over = false } = {}) {
    if (Date.now() < retryAt) {
      if (!quiet) toast("Hevy is limiting requests. Please wait before retrying.", "error");
      return busy;
    }
    busy ??= (async () => {
      tried = Date.now();
      const before = read().state;
      const start = structuredClone(before);
      if (over) delete start.watermark;
      message = "Checking Hevy…";
      draw();
      try {
        const { state: after, skipped } = await refresh(
          start,
          page,
          finder(before),
          Date.now(),
          (kind, n, count) => {
            if (kind === "workouts" && count > 1) {
              message = `Importing workouts, page ${n} of ${count}…`;
              draw();
            }
          },
        );
        // Muscle groups are an extra. Losing them must not lose the workouts.
        warning = "";
        await groups(after).catch((error) => {
          if (error.code === "wait") retryAt = Date.now() + 5 * minute;
          warning = "Exercise matching incomplete. " + error.message;
        });
        if (read().mode !== "mine") return;
        const diff = changes(before, after);
        const moved = diff.added + diff.updated + diff.removed;
        commit((s) => {
          merge(s, before, after);
          s.hevy = {
            ...s.hevy,
            templates: after.hevy?.templates,
            synced: Date.now(),
            skipped: skipped.length,
          };
          // Exercises may have been matched by hand while this ran.
          rematch(s, finder(s));
        });
        trouble = "";
        if (moved || !quiet)
          toast(
            moved
              ? [
                  diff.added && plural(diff.added, "workout") + " added",
                  diff.updated && diff.updated + " updated",
                  diff.removed && diff.removed + " removed",
                ]
                  .filter(Boolean)
                  .join(", ") + " from Hevy."
              : "Hevy is up to date.",
          );
      } catch (e) {
        if (e.code === "wait") retryAt = Date.now() + 5 * minute;
        trouble = e.message;
        if (!quiet) toast(e.message, "error");
      } finally {
        busy = null;
        message = "";
        draw();
      }
    })();
    return busy;
  }

  // Sync on opening the app, on coming back to it, and every ten minutes.
  function wake() {
    if (
      connected &&
      !document.hidden &&
      read().mode === "mine" &&
      Date.now() - tried > 2 * minute
    )
      sync({ quiet: true });
  }
  document.addEventListener("visibilitychange", wake);
  setInterval(() => Date.now() - tried > 10 * minute && wake(), minute);
  const ready = call("status")
    .then((s) => (connected = s.connected))
    .catch(() => {});
  ready.then(() => {
    draw();
    wake();
  });

  const ago = (t) => {
    const m = Math.floor((Date.now() - t) / minute);
    return m < 1
      ? "just now"
      : m < 60
        ? m + " min ago"
        : m < 2880
          ? Math.floor(m / 60) + " h ago"
          : Math.floor(m / 1440) + " days ago";
  };
  function summary() {
    if (busy) return message;
    if (trouble) return "Last sync failed. " + trouble;
    const n = rows().length,
      { synced } = settings();
    if (connected)
      return synced
        ? [plural(n, "workout") + " · synced " + ago(synced), warning].filter(Boolean).join(" · ")
        : "Connected. Ready for the first sync.";
    return n
      ? plural(n, "workout") + " from a Hevy file"
      : "Bring in your workouts and RPE, so forecasts start from your history.";
  }
  // The strip above the training log, and the open panel if there is one.
  function draw() {
    const strip = $("hevy");
    strip.hidden = read().mode !== "mine";
    strip.dataset.state = trouble ? "trouble" : busy ? "busy" : "idle";
    strip.replaceChildren();
    const words = el(strip, "div");
    el(words, "b", "Hevy");
    note(words, summary()).setAttribute("role", "status");
    const tools = el(strip, "div", null, "stack");
    if (connected) {
      const now = button(tools, "Sync now", () => sync(), "border");
      now.disabled = !!busy;
    }
    button(
      tools,
      connected || rows().length ? "Manage" : "Connect Hevy",
      open,
      connected ? "" : "border",
    );
    if (content.dataset.panel === "hevy" && $("sheet").open) panel();
  }

  function card(title, about) {
    const box = el(content, "section", null, "hevyCard");
    el(box, "h3", title);
    if (about) note(box, about);
    return box;
  }
  function open() {
    modal("Hevy");
    content.dataset.panel = "hevy";
    panel();
  }
  let typed = "";
  $("sheet").addEventListener("close", () => {
    typed = "";
    const key = content.querySelector('[data-part="key"]');
    if (key) key.value = "";
  });
  function panel() {
    const focus = content.contains(document.activeElement)
      ? document.activeElement.dataset.part
      : null;
    content.replaceChildren();
    if (read().mode !== "mine") {
      note(
        content,
        "This is the demo journal. Your Hevy workouts go in your own journal.",
      );
      button(
        content,
        "Switch to my journal",
        () => {
          $("mode").click();
          open();
        },
        "strong",
      );
      return;
    }
    if (connected) account();
    else {
      signIn();
      byFile();
    }
    const loose = unmatched();
    if (loose.length) matches(loose);
    if (!connected && rows().length) {
      const box = card("Remove the import");
      button(
        box,
        "Remove Hevy workouts",
        () => drop("Remove Hevy workouts?", "Remove workouts"),
        "risk",
      );
    }
    if (focus) content.querySelector(`[data-part="${focus}"]`)?.focus();
  }
  function account() {
    const box = card("Your account");
    const line = note(box, summary());
    line.setAttribute("role", "status");
    const { skipped } = settings();
    if (skipped && !busy)
      note(
        box,
        plural(skipped, "workout") +
          " could not be read and " +
          (skipped === 1 ? "was" : "were") +
          " left out. Importing everything again may fix it.",
      );
    const tools = row(box);
    const now = button(tools, "Sync now", () => sync(), "strong");
    now.dataset.part = "sync";
    const all = button(tools, "Import everything again", () =>
      sync({ over: true }),
    );
    const off = button(
      tools,
      "Disconnect",
      () => drop("Disconnect Hevy?", "Disconnect"),
      "risk",
    );
    now.disabled = all.disabled = off.disabled = !!busy;
    note(
      box,
      "Syncs when you open Forma and every ten minutes while it is open. Forma only reads from Hevy. Your key is kept in a private file on this computer, and your workouts stay in this browser.",
    );
  }
  function signIn() {
    const box = card(
      "Sync automatically",
      "Needs Hevy Pro. Copy your API key from Hevy and paste it here. New workouts, edits and deletions then follow by themselves.",
    );
    const link = el(box, "a", "Get your key from Hevy");
    link.href = "https://developers.hevy.com/api-key";
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    const form = el(box, "form", null, "keyForm");
    const key = input(form, "API key", typed, "password");
    key.autocomplete = "off";
    key.spellcheck = false;
    key.dataset.part = "key";
    key.oninput = () => (typed = key.value);
    const go = el(form, "button", "Connect", "strong");
    const error = el(box, "p", null, "keyError");
    error.setAttribute("role", "alert");
    form.onsubmit = async (e) => {
      e.preventDefault();
      if (!key.value.trim()) {
        error.textContent = "Paste your API key first.";
        return key.focus();
      }
      go.disabled = true;
      go.textContent = "Connecting…";
      error.textContent = "";
      try {
        const { unit } = await call("connect", { key: key.value });
        typed = "";
        connected = true;
        if (unit) commit((s) => (s.hevy = { ...s.hevy, unit }));
        await sync();
      } catch (e) {
        error.textContent = e.message;
        enter(error);
        go.disabled = false;
        go.textContent = "Connect";
        key.focus();
      }
    };
  }
  function byFile() {
    const box = card(
      "Import a file",
      "Works with free Hevy. In the app, open Profile, Settings, Export & Import Data, Export Data, then Export Workouts. Each import replaces the last one.",
    );
    const file = input(box, "Hevy export (.csv)", "", "file");
    file.accept = ".csv,text/csv";
    file.onchange = async () => {
      const source = file.files[0];
      if (!source) return;
      try {
        if (source.size > 20000000) throw Error("Choose a file up to 20 MB.");
        const before = read().state;
        const text = await source.text();
        const { state: after, skipped } = load(before, text, finder(before));
        const pounds = /^[^\n]*weight_lbs/.test(text);
        commit((s) => {
          merge(s, before, after);
          s.hevy = { ...s.hevy, unit: pounds ? "lb" : "kg" };
          rematch(s, finder(s));
        });
        trouble = "";
        toast(
          plural(rows().length, "workout") +
            " imported from Hevy." +
            (skipped.length
              ? " " + skipped.length + " could not be read."
              : ""),
        );
        draw();
      } catch (e) {
        ui.fail(e);
      } finally {
        file.value = "";
      }
    };
  }
  function matches(loose) {
    const box = card(
      "Match your exercises",
      "Forma does not know which muscles these work. Their sets still count in your history.",
    );
    for (const [title, n] of loose.slice(0, 8)) {
      const line = el(box, "div", null, "matchLine");
      const words = el(line, "div");
      el(words, "b", title);
      note(words, plural(n, "workout"));
      const tools = el(line, "div", null, "stack");
      const choose = (move) => {
        commit((s) => {
          const picks = { ...s.hevy?.picks, [titleKey(title)]: move };
          s.hevy = { ...s.hevy, picks };
          rematch(s, finder(s));
        });
        open();
      };
      button(tools, "Match", () =>
        library((i) => i.move && choose(i.move), open),
      ).setAttribute("aria-label", "Match " + title);
      button(tools, "Skip", () => choose(0), "plain").setAttribute(
        "aria-label",
        "Skip " + title,
      );
    }
    if (loose.length > 8)
      note(box, "And " + plural(loose.length - 8, "more exercise") + ".");
  }
  async function drop(title, action) {
    if (
      !(await ask(
        title,
        "Removes the synced workouts and any forecasts locked on them from Forma. Nothing changes in Hevy, and workouts you logged here stay.",
        action,
      ))
    )
      return;
    if (connected) await call("disconnect");
    connected = false;
    retryAt = 0;
    warning = "";
    trouble = "";
    commit((s) => disconnect(s));
    toast("Hevy workouts removed.");
    draw();
  }
  return { draw, open, wake };
}
