import { colourSettings, paintMap } from "./map-colours.js";
import { benchmark } from "./evidence.js";
import { sources } from "./sources.js";
import { icon } from "./icons.js";
import { appearance } from "./appearance.js";
import { player } from "./motion.js";
import { begun, drawSets, length } from "./hevy-log.js";
import { hevyLink } from "./hevy-link.js";
import { levels, studio } from "./studio.js";
import { demo as sample } from "./fixture.js";
import { follow } from "./session.js";
import { learn } from "./twin.js";
import { atlas, anatomy } from "./atlas.js";
import { recency } from "./coverage.js";
import { regionalForecasts } from "./recovery.js";
import {
  ask,
  clearToast,
  enter,
  reflow,
  segmented,
  shake,
  toast,
} from "./feedback.js";
import {
  empty,
  first,
  comparable,
  save,
  remove,
  project,
  reconcile,
  reference,
  lock,
  settle,
  sync,
  disconnect,
  LOGGED,
  work,
  review,
} from "./journal.js";
const $ = (id) => document.getElementById(id),
  content = $("content"),
  sheet = $("sheet");
const list = await (await fetch("/catalogue.json")).json(),
  db = new Map(list.map((m) => [m.id, m]));
// Exercises the clay figure can perform, with the muscles to colour.
const clips = new Map(
  Object.entries(await (await fetch("/moves.json")).json()).map(([id, r]) => [
    +id,
    r ?? db.get(+id),
  ]),
);
const regions = anatomy.slice(1),
  area = (id) => regions.find((x) => x.id === id)?.name;
const label = (i) => area(i.region) || db.get(i.move)?.name || i.custom;
const day = 86400000,
  fmt = (t) =>
    new Date(t).toLocaleString(undefined, {
      month: "short",
      day: "numeric",
      hour: "numeric",
      minute: "2-digit",
    });
const local = (t) =>
  new Date(t - new Date(t).getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 16);
const roles = {
  primary: "Primary",
  secondary: "Secondary",
  mixed: "Mixed",
  reported: "Reported",
};
function el(parent, tag, text, cls) {
  const n = document.createElement(tag);
  if (text != null) n.textContent = text;
  if (cls) n.className = cls;
  parent.append(n);
  return n;
}
const row = (p) => el(p, "div", null, "row"),
  note = (p, t) => el(p, "p", t);
function fail(e) {
  if (!sheet.open) return toast(e.message, "error");
  $("error").textContent = e.message;
  $("error").scrollIntoView({ block: "nearest" });
  shake($("error"));
}
function button(p, t, fn, cls) {
  const b = el(p, "button", t, cls);
  b.onclick = async () => {
    try {
      await fn();
    } catch (e) {
      fail(e);
    }
  };
  return b;
}
// Put an icon before a button's text, or show the icon alone.
function glyph(b, name, only) {
  if (only) {
    b.setAttribute("aria-label", b.textContent);
    b.title = b.textContent;
    b.textContent = "";
    b.classList.add("iconOnly");
  }
  b.prepend(icon(name));
  return b;
}
function input(p, t, v = "", type = "text") {
  const i = el(el(p, "label", t), "input");
  i.type = type;
  i.value = v ?? "";
  if (type === "number") {
    i.min = 0;
    i.step = "any";
    i.inputMode = "decimal";
  }
  return i;
}
function select(p, t, options, v) {
  const i = el(el(p, "label", t), "select");
  i.setAttribute("aria-label", t);
  for (const [k, s] of Object.entries(options)) i.add(new Option(s, k));
  if (v != null) i.value = v;
  return i;
}
function modal(title) {
  delete content.dataset.panel; // a running sync redraws only its own panel
  sheet.className = "";
  content.querySelectorAll("video").forEach((v) => v.pause());
  content.oninput = null;
  $("title").textContent = title;
  content.replaceChildren();
  $("error").textContent = "";
  delete content.dataset.draft;
  clearToast();
  if (!sheet.open) sheet.showModal();
  else enter(content);
  sheet.scrollTop = 0;
  $("close").focus();
}
sheet.addEventListener("scroll", () =>
  sheet.classList.toggle("scrolled", sheet.scrollTop > 4),
);
// The open workout form, and how it looked before anything was entered.
let form = null;
function unsaved() {
  if (!form) return false;
  try {
    form.read();
  } catch {
    return true; // A half-typed entry is still an entry.
  }
  return JSON.stringify(form.draft) !== form.start;
}
async function leave() {
  if (
    unsaved() &&
    !(await ask(
      "Discard your changes?",
      "This workout has not been saved.",
      "Discard changes",
      "Keep editing",
    ))
  )
    return;
  form = null;
  sheet.close();
}
$("close").onclick = leave;
sheet.addEventListener("keydown", (e) => {
  // Escape in an open dropdown closes only the dropdown.
  if (e.key !== "Escape" || e.defaultPrevented || e.target.closest("option"))
    return;
  e.preventDefault();
  leave();
});
// Other ways to dismiss a dialog, such as the Android back gesture.
sheet.addEventListener("cancel", (e) => {
  if (e.target !== sheet) return;
  e.preventDefault();
  leave();
});
sheet.addEventListener("input", () => ($("error").textContent = ""));
sheet.onclose = () =>
  content.querySelectorAll("video").forEach((v) => v.pause());
paintMap();
let mode = localStorage.formaMode === "mine" ? "mine" : "sample",
  historyLimit = 15,
  active = 1,
  view = "both",
  zoom = false,
  focus = "front",
  state,
  stored;
const key = () => "forma.journal.v1." + mode;
function load() {
  stored = localStorage.getItem(key());
  state = stored ? JSON.parse(stored) : mode === "sample" ? sample() : empty();
}
function write(fn) {
  if (localStorage.getItem(key()) !== stored)
    throw Error("This journal changed in another tab. Reload before editing.");
  const next = structuredClone(state);
  fn(next);
  const raw = JSON.stringify(next);
  if (new Blob([raw]).size > 3900000)
    throw Error(
      "Journal too large for this browser. Remove old entries or the Hevy import.",
    );
  localStorage.setItem(key(), raw);
  stored = raw;
  state = next;
  return next;
}
function change(fn, message, stay) {
  write(fn);
  form = null;
  if (!stay) sheet.close();
  render();
  if (message) toast(message);
}
load();
$("mode").onclick = () => {
  mode = mode === "mine" ? "sample" : "mine";
  localStorage.formaMode = mode;
  load();
  render();
  link.wake();
  toast(
    mode === "mine" ? "Showing your journal." : "Showing the demo journal.",
  );
};
const paint = atlas($("atlas"), (i, face, side) => {
  focus = face;
  app.inspect(i, $("metric").value === "Recovery now" ? side : undefined);
});
regions.forEach((g, i) => $("region").add(new Option(g.name, i + 1)));
$("region").onchange = (e) => {
  active = +e.target.value;
  focus = anatomy[active].front ? "front" : "back";
  if (view !== "both") view = focus;
  render();
};
const slide = segmented($("views"));
for (const b of $("views").children)
  b.onclick = () => {
    view = b.textContent.toLowerCase();
    zoom = false;
    if (view !== "both") {
      focus = view;
      if (!anatomy[active][view]) active = view === "front" ? 1 : 3;
    }
    render();
  };
$("zoom").onclick = () => {
  zoom = !zoom;
  render();
};
$("coverageInfo").onclick = () => {
  modal("Data coverage");
  note(content, "This map shows which muscles have enough logged lifts for a personal first-set rep forecast. To see whether a muscle is ready to train, choose Recovery now.");
  for (const [role, name, text] of [
    ["above", "Established", "At least one lift has 6 or more comparable first sets. Forma can use your history to estimate reps at supported weights."],
    ["uncertain", "Early", "A lift has 3–5 comparable first sets at the same weight. Forma uses your median rep count as a starting estimate."],
    ["missing", "No baseline", "No lift has enough matching sets for a forecast yet. Grey says nothing about your strength or recovery."],
  ]) {
    const row = el(content, "div", null, "coverageKey");
    row.dataset.role = role;
    el(row, "b", name);
    note(row, text);
  }
  note(content, "Each muscle shows the strongest baseline among lifts that train it directly. Log the same exercise with a consistent setup, side and effort target across workouts. Extra sets in one workout don’t count as separate visits.");
};
$("metric").onchange = $("days").onchange = () => render();
const summary = (r) =>
  r.items
    .map((i) => (r.origin === "hevy" ? i.custom : label(i)) + " × " + work(i))
    .join(" · ") || "No exercises";
function render() {
  const now = Date.now();
  // Keep the untouched example relative to today. Once edited, the journal
  // advances in real time and retains the original times of every workout.
  if (mode === "sample" && !stored) state = sample(now);
  const { visible, pending, linked } = reconcile(state);
  $("mode").textContent =
    mode === "mine" ? "View demo" : "Switch to my journal";
  const range = project(visible, db, now - day * +$("days").value, now);
  const forecasts = regionalForecasts(pending.length ? [] : visible, db, now);
  const signals = app.render({
    forecasts,
    state,
    range,
    now,
    mode,
    active,
    visible,
    pending,
  });
  const metric = $("metric").value;
  const historyMode = metric === "Data coverage",
    byRecovery = metric === "Recovery now";
  $("coverageInfo").hidden = !historyMode;
  const labels = {
    Established: "above",
    Early: "uncertain",
    "No baseline": "missing",
  };
  const times = metric === "Last trained";
  const recovered = byRecovery && forecasts;
  const shown = times
    ? Object.fromEntries(
        Object.entries(range.groups).map(([id, a]) => [
          id,
          recency(new Date(a[0].row.at).toISOString(), now),
        ]),
      )
    : range.roles;
  paint(active, shown, view, zoom, focus);
  for (const path of $("atlas").querySelectorAll("path")) {
    const side = path.dataset.side === "L" ? "left" : "right";
    const items = (range.groups[path.dataset.region] ?? []).filter(
      ({ item }) =>
        !["left", "right"].includes(item.side) || item.side === side,
    );
    const unique = new Set(items.map((x) => x.role));
    const role =
      items.length === 0
        ? "none"
        : times
          ? recency(new Date(items[0].row.at).toISOString(), now)
          : unique.size === 1
            ? items[0].role
            : "mixed";
    const forecast = forecasts[side][path.dataset.region];
    const modeRole = historyMode
        ? labels[signals(path.dataset.region, side)]
        : recovered
          ? pending.length ? "none" : (forecast?.level ?? "none")
          : role;
    path.dataset.role = modeRole;
    path.classList.toggle("logged", modeRole !== "none");
  }
  $("region").value = active;
  $("zoom").setAttribute("aria-label", zoom ? "Reset zoom" : "Zoom in");
  $("zoom").setAttribute("aria-pressed", zoom);
  $("atlas").classList.toggle("focused", zoom);
  for (const b of $("views").children)
    b.setAttribute("aria-pressed", b.textContent.toLowerCase() === view);
  slide();
  $("legend").replaceChildren();
  const legend = recovered
    ? { ready: "Recovered", partial: "Borderline", wait: "Not recovered", none: levels.none }
    : historyMode
      ? {
          above: "Established",
          uncertain: "Early",
          missing: "No baseline",
        }
      : times
        ? {
            day: "<24h",
            two: "24–48h",
            week: "2–7d",
            ...($("days").value !== "7" ? { older: "7d+" } : {}),
            none: "No log",
          }
        : roles;
  for (const [k, t] of Object.entries(legend))
    el($("legend"), "span", t).dataset.role = k;
  const details = $("details"),
    id = anatomy[active].id,
    rows = range.groups[id] ?? [];
  details.replaceChildren();
  $("summary").textContent =
    range.total +
    " work sets · " +
    range.unknown +
    " unmapped" +
    (pending.length ? " · partial" : "");
  $("count").textContent = rows.reduce((n, r) => n + r.n, 0) + " sets";
  if (!rows.length)
    note(details, "No matching entries in this window. Grey means unknown.");
  for (const { row: r, item, role, n } of rows) {
    const box = el(details, "div", null, "record");
    el(box, "b", label(item) + " × " + n);
    note(
      box,
      roles[role] + " · " + fmt(r.at) + (item.side ? " · " + item.side : ""),
    );
  }
  $("limits").textContent =
    "Estimated involvement from logged work. Recovery comes from study averages, not from measuring you. Unspecified sides appear on both.";
  const c = $("conflict");
  c.hidden = !pending.length;
  c.replaceChildren();
  for (const { key, x, y } of pending) {
    el(c, "b", "Possible overlap · both totals paused");
    note(c, "Manual · " + summary(y));
    note(c, (mode === "sample" ? "Simulated Hevy · " : "Hevy · ") + summary(x));
    const buttons = row(c);
    for (const [v, t] of [
      ["same", "Same · keep manual"],
      ["distinct", "Separate workouts"],
    ])
      button(buttons, t, () =>
        change(
          (s) => {
            s.reviews[key] = { id: y.id, choice: v };
          },
          v === "same" ? "Kept the manual workout." : "Kept as two workouts.",
        ),
      );
  }
  link.draw();
  reflow($("log"), () => drawLog(visible, pending, linked));
  drawHistory();
}
function drawLog(visible, pending, linked) {
  const log = $("log");
  log.replaceChildren();
  if (!visible.length)
    note(
      log,
      pending.length
        ? "Review possible duplicates above."
        : "Start with a muscle, an exercise or individual sets.",
    );
  for (const r of visible.slice(0, historyLimit)) {
    const box = el(log, "div", null, "record");
    box.dataset.key = r.id;
    const body = el(box, "div"),
      synced = r.origin === "hevy";
    el(
      body,
      "h3",
      r.title ??
        (r.items.length ? label(r.items[0]) : "Workout") +
          (r.items.length > 1 ? " + " + (r.items.length - 1) + " more" : ""),
    );
    el(
      body,
      "b",
      (synced
        ? [begun(r.start), length(r)].filter(Boolean).join(" · ")
        : fmt(r.at)) +
        " · " +
        (r.origin === "hevy"
          ? mode === "sample"
            ? "Hevy simulation"
            : "Hevy"
          : linked.has(r.id)
            ? "Manual + linked"
            : "Manual") +
        " · " +
        r.items.reduce((n, i) => n + work(i), 0) +
        " sets",
    );
    note(body, summary(r));
    if (r.notes) note(body, r.notes).className = "said";
    const detailed = r.items.filter((i) => i.sets);
    if (detailed.length) {
      const disclosure = el(body, "details");
      el(disclosure, "summary", "Set details");
      if (synced) {
        drawSets(el(disclosure, "div", null, "synced"), r, { el, note });
        continue;
      }
      for (const i of detailed) {
        el(
          disclosure,
          "b",
          [label(i), i.setup, i.basis, i.side].filter(Boolean).join(" · "),
        );
        for (const [j, set] of i.sets.entries())
          note(
            disclosure,
            [
              j + 1 + ". " + set.kind,
              set.load == null ? null : set.load + " " + i.unit,
              set.reps == null ? null : set.reps + " reps",
              set.seconds == null ? null : set.seconds + " s",
              set.rpe != null
                ? "RPE " + set.rpe
                : set.rir == null
                  ? null
                  : set.rir + " RIR",
              set.reason,
            ]
              .filter(Boolean)
              .join(" · "),
          );
      }
    }
    if (r.origin === "manual") {
      const buttons = row(box);
      button(buttons, "Edit", () => edit(structuredClone(r)));
      button(buttons, "Repeat", () =>
        edit({
          id: crypto.randomUUID(),
          origin: "manual",
          at: Date.now(),
          items: r.items.map((i) =>
            i.sets
              ? {
                  ...i,
                  sets: i.sets.map((x) => ({
                    ...x,
                    reps: null,
                    seconds: null,
                    reason: "unknown",
                    asked: false,
                  })),
                }
              : { ...i, effort: "unknown" },
          ),
        }),
      );
      button(
        buttons,
        "Delete",
        async () => {
          if (
            await ask(
              "Delete this workout?",
              "This also deletes its revisions and the comparisons that depend on it.",
              "Delete workout",
            )
          )
            change((s) => remove(s, r.id), "Workout deleted.");
        },
        "weak risk",
      );
      if (r.rev > 1)
        button(buttons, "Revisions", () => {
          modal("Workout revisions");
          for (const h of state.sessions.find((a) => a[0].id === r.id)) {
            note(content, fmt(h.saved) + " · " + summary(h));
            button(content, "Restore as new revision", () =>
              edit(structuredClone(h)),
            );
          }
        });
    }
  }
  if (visible.length > historyLimit) {
    note(
      log,
      "Showing the latest " +
        historyLimit +
        " of " +
        visible.length +
        " workouts.",
    );
    button(log, "Load earlier workouts", () => {
      historyLimit += 50;
      render();
    });
  }
}
function drawHistory() {
  const history = $("history");
  history.replaceChildren();
  const issue = state.issues.at(-1);
  if (state.issues.length > 1)
    button(history, "All comparisons", () => {
      modal("Comparison history");
      for (const entry of state.issues.toReversed()) {
        const box = el(content, "div", null, "record");
        el(box, "b", label(entry.target) + " · " + entry.status);
        note(
          box,
          fmt(entry.issued) +
            " · " +
            entry.values.length +
            " prior attempts · " +
            entry.median +
            " reps reference" +
            (entry.outcome != null ? " · " + entry.outcome + " observed" : ""),
        );
        if (entry.personal)
          note(
            box,
            "Locked model · " +
              (entry.personal.model === "matched-ridge-v1" ? "legacy · " : "") +
              entry.personal.estimate.toFixed(1) +
              " reps",
          );
      }
    });
  if (issue) {
    el(history, "b", label(issue.target) + " · " + issue.status);
    note(
      history,
      fmt(issue.at) +
        " · " +
        issue.median +
        " reps reference" +
        (issue.outcome != null ? " · " + issue.outcome + " observed" : ""),
    );
    if (issue.personal)
      note(
        history,
        "Locked model · " +
          (issue.personal.model === "matched-ridge-v1" ? "legacy · " : "") +
          issue.personal.estimate.toFixed(1) +
          " reps" +
          (issue.personal.band
            ? " · " + issue.personal.band.join("–") + " range"
            : ""),
      );
    const version = issue.personal?.model;
    const result = review(
      {
        ...state,
        issues: state.issues.filter((x) => x.personal?.model === version),
      },
      issue.target,
    );
    if (result.paired)
      note(
        history,
        "Same " +
          result.paired.n +
          " locked attempts · model error " +
          result.paired.model.toFixed(2) +
          " reps · median error " +
          result.paired.median.toFixed(2) +
          " reps.",
      );
    if (result.flagged)
      note(
        history,
        result.flagged + " comparison(s) excluded after edits or overlap.",
      );
    if (result.errors)
      note(
        history,
        "Mean absolute error over " +
          result.used +
          " of " +
          result.attempts +
          " attempts at this setup · rolling median " +
          result.errors.rolling.toFixed(1) +
          " reps · last result " +
          result.errors.last.toFixed(1) +
          " · initial median " +
          result.errors.frozen.toFixed(1) +
          ". Descriptive only.",
      );
    if (
      issue.status === "open" &&
      Math.abs(Date.now() - issue.at) <= issue.window
    ) {
      button(history, "Log planned workout", () => {
        const { move, unit, basis, setup, side, load, rir } = issue.target;
        const draft = newSession();
        draft.items.push({
          move,
          unit,
          basis,
          setup,
          side,
          sets: [{ kind: "normal", load, rir, reason: "unknown" }],
        });
        edit(draft);
      });
    }
    if (issue.status === "open")
      button(history, "Skip this attempt", () =>
        change((s) => {
          s.issues.at(-1).status = "skipped";
          s.issues.at(-1).closed = Date.now();
        }, "Attempt skipped."),
      );
  } else
    note(
      history,
      "Compare matching first sets at the same load, setup and effort before you train.",
    );
}
function library(pick, cancel) {
  modal(pick ? "Choose an exercise" : "Exercise library");
  if (cancel)
    glyph(button(content, "Back to workout", cancel, "weak back"), "back");
  const q = input(
    content,
    "Search " + list.length + " exercises or aliases",
    "",
    "search",
  );
  const choices = el(content, "div", null);
  choices.id = "choices";
  q.oninput = () => {
    choices.replaceChildren();
    const words = q.value.trim().toLowerCase().split(/\s+/);
    const results = list.filter((m) =>
      words.every((w) =>
        [m.name, ...m.aliases, ...m.equipment]
          .join(" ")
          .toLowerCase()
          .includes(w),
      ),
    );
    for (const m of results)
      button(choices, m.name + (m.primary ? "" : " · log only"), () =>
        pick ? pick({ move: m.id, count: 1 }) : info(m),
      );
    if (pick && q.value.trim())
      button(choices, "Custom · " + q.value, () =>
        pick({ custom: q.value.trim(), count: 1 }),
      );
  };
  q.oninput();
  q.focus();
}
function info(m) {
  modal(m.name);
  sheet.className = "demoSheet";
  note(
    content,
    [m.action, ...m.equipment].filter(Boolean).join(" · ").replaceAll("_", " "),
  );
  const media = el(content, "div", null, "media");
  let filter = () => {};
  if (clips.has(m.id)) {
    filter = player(media, m, clips.get(m.id));
  }
  const side = el(media, "div", null, "roleMap");
  if (m.primary) {
    const svg = $("atlas").cloneNode(true);
    svg.removeAttribute("id");
    svg.setAttribute("viewBox", "0 0 1774 1774");
    svg.classList.remove("focused");
    svg.classList.add("movement");
    svg.querySelector("g").removeAttribute("clip-path");
    svg.querySelectorAll("[id]").forEach((n) => n.removeAttribute("id"));
    side.append(svg);
    for (const k of ["primary", "secondary"])
      if (m[k].length) {
        const key = el(
          side,
          "p",
          roles[k] + " · " + m[k].map(area).join(", "),
          "roleKey",
        );
        key.dataset.role = k;
      }
    const actions = row(side);
    function highlight(which) {
      filter(which);
      for (const path of svg.querySelectorAll("path")) {
        const role = m.primary.includes(path.dataset.region)
          ? "primary"
          : m.secondary.includes(path.dataset.region)
            ? "secondary"
            : "none";
        path.dataset.role = role;
        path.classList.remove("selected");
        path.classList.toggle(
          "logged",
          role !== "none" && (!which || which === role),
        );
      }
      for (const b of actions.children)
        b.setAttribute("aria-pressed", b.dataset.key === which);
    }
    if (!m.secondary.length) actions.hidden = true;
    for (const [key, name] of [
      ["", "Both roles"],
      ["primary", "Primary"],
      ["secondary", "Secondary"],
    ])
      if (!key || m[key].length)
        button(actions, name, () => highlight(key)).dataset.key = key;
    highlight("");
    note(content, "Both figures use provisional muscle roles.");
  } else
    note(
      side,
      "Log only. Muscle mapping pending." +
        (clips.has(m.id)
          ? " The colours on the figure follow Tenset’s exercise record."
          : ""),
    );
  if (clips.has(m.id)) {
    const credits = el(
      content,
      "p",
      "Movement: Tenset / Vladyslav Okuskov. Figure: human-muscle-rig / Robin Neubauer, from BodyParts3D. CC BY 4.0. ",
    );
    el(credits, "a", "Credits").href = "/credits.txt";
  }
  button(
    content,
    "Log exercise",
    () => {
      const draft = newSession();
      draft.items.push({ move: m.id, count: 1 });
      edit(draft);
    },
    "strong",
  );
  button(content, "Back to exercises", () =>
    location.hash === "#exercises" ? sheet.close() : library(),
  );
}
$("library").onclick = () => library();
const newSession = () => ({
  id: crypto.randomUUID(),
  at: Date.now(),
  origin: "manual",
  items: [],
});
$("add").onclick = () => edit(newSession());
const bases = {
  unknown: "Unknown",
  total: "Total",
  "per hand": "Per hand",
  machine: "Machine",
  added: "Added",
  assisted: "Assistance",
};
const sides = {
  unknown: "Unknown",
  both: "Both",
  left: "Left",
  right: "Right",
};
const numberValue = (i) => (i.value === "" ? null : i.valueAsNumber);
function fields(parent, item) {
  const line = row(parent),
    unit = select(line, "Unit", { kg: "kg", lb: "lb" }, item.unit),
    basis = select(line, "Weight basis", bases, item.basis),
    side = select(line, "Side", sides, item.side);
  const setup = input(
    parent,
    "Setup · angle, grip, machine, range",
    item.setup,
  );
  return () =>
    Object.assign(item, {
      unit: unit.value,
      basis: basis.value,
      side: side.value,
      setup: setup.value.trim(),
    });
}
function startProbe() {
  library((i) => {
    if (db.get(i.move)?.unit !== "reps") {
      modal("Choose an exercise measured in reps");
      button(content, "Choose again", startProbe);
      return;
    }
    const draft = newSession();
    draft.items.push({
      move: i.move,
      sets: [{ kind: "normal", reason: "unknown" }],
    });
    edit(draft);
  });
}
function expected(draft, item, j) {
  if (item.sets[j].reps != null) return "";
  const action = db.get(item.move)?.action;
  const next = follow(state, draft, item, j, Date.now(), action);
  if (!next) return "";
  const range = next.range ? ", likely " + next.range.join(" to ") : "";
  const why =
    next.method === "average"
      ? ", going by the average drop in studies"
      : next.method === "blend"
        ? ", from your past sets and " +
          +(next.rest / 60).toFixed(1) +
          " min rest"
        : next.change < 0
          ? ", allowing for your usual drop"
          : "";
  return (
    "Expect about " + Math.round(next.estimate) + " reps" + range + why + "."
  );
}
// Lets the editor recognise the same exercise or set after it redraws.
const keys = new WeakMap();
let lastKey = 0;
function keyed(node, entry) {
  if (!keys.has(entry)) keys.set(entry, "k" + ++lastKey);
  node.dataset.key = keys.get(entry);
  node.tabIndex = -1;
}
// Redraw the editor in place. Focus moves to the entry that changed.
function edit(draft, changed) {
  let read;
  if (content.dataset.draft !== draft.id) read = drawEditor(draft);
  else {
    const top = sheet.scrollTop;
    reflow(content, () => {
      read = drawEditor(draft);
      sheet.scrollTop = top;
    });
  }
  content.dataset.draft = draft.id;
  if (form?.draft !== draft) {
    // Read once so that fields left alone do not count as changes.
    form = { draft, read };
    read();
    form.start = JSON.stringify(draft);
  } else form.read = read;
  const target =
    changed && content.querySelector(`[data-key="${keys.get(changed)}"]`);
  target?.focus({ preventScroll: true });
  target?.scrollIntoView({ block: "nearest" });
}
function drawEditor(draft) {
  modal(draft.rev ? "Edit workout" : "Log workout");
  if (mode === "sample")
    note(
      content,
      "Demo only · switch to My journal before logging your own training.",
    );
  const at = input(content, "Workout start", local(draft.at), "datetime-local"),
    reads = [];
  function read() {
    if (!at.value) throw Error("Enter the workout start time.");
    if (local(draft.at) !== at.value) draft.at = new Date(at.value).getTime();
    reads.forEach((fn) => fn());
  }
  const update = (fn) => () => {
    read();
    edit(draft, fn());
  };
  for (const [idx, i] of draft.items.entries()) {
    const box = el(content, "div", null, "record");
    keyed(box, i);
    const head = el(box, "div", null, "entry");
    el(head, "b", idx + 1 + ". " + label(i));
    if (idx)
      glyph(
        button(
          head,
          "Move up",
          update(() => {
            draft.items.splice(idx, 1);
            draft.items.splice(idx - 1, 0, i);
            return i;
          }),
        ),
        "up",
        true,
      );
    glyph(
      button(
        head,
        "Remove",
        update(() => {
          draft.items.splice(idx, 1);
          return draft.items[Math.min(idx, draft.items.length - 1)];
        }),
        "risk",
      ),
      "trash",
      true,
    );
    if (i.sets) {
      const hints = [];
      reads.push(fields(box, i));
      const tag = input(box, "Superset label (optional)", i.superset);
      reads.push(() => (i.superset = tag.value.trim()));
      for (const [j, r] of i.sets.entries()) {
        const part = el(box, "div", null, "set"),
          a = row(part);
        keyed(part, r);
        const kind = select(
          a,
          "Set " + (j + 1),
          { normal: "Work", warmup: "Warm-up", dropset: "Drop" },
          r.kind,
        );
        const timed = i.move && db.get(i.move)?.unit !== "reps";
        const load = input(a, "Weight", r.load, "number"),
          reps = input(
            a,
            timed ? "Seconds" : "Reps",
            timed ? r.seconds : r.reps,
            "number",
          );
        const b = row(part),
          rir = input(b, "Target RIR", r.rir, "number"),
          reason = select(
            b,
            "Stopped at",
            {
              unknown: "Unknown",
              target: "Target effort",
              cap: "Rep cap",
              changed: "Changed plan",
              stop: "Interrupted",
            },
            r.reason,
          );
        reads.push(() =>
          Object.assign(r, {
            kind: kind.value,
            load: numberValue(load),
            reps: timed ? null : numberValue(reps),
            seconds: timed ? numberValue(reps) : null,
            rir: numberValue(rir),
            reason: reason.value,
          }),
        );
        if (j) {
          // Stored in seconds. Sharpens forecasts for sets to failure.
          const rest = input(
            b,
            "Rest (min)",
            r.rest == null ? null : r.rest / 60,
            "number",
          );
          reads.push(() => {
            const minutes = numberValue(rest);
            r.rest = minutes == null ? null : Math.round(minutes * 60);
          });
        }
        if (j) {
          const hint = el(part, "p");
          hint.setAttribute("aria-live", "polite");
          hints.push(() => {
            const text = expected(draft, i, j);
            if (hint.textContent !== text) hint.textContent = text;
            hint.hidden = !text;
          });
        }
        reason.parentElement.className = j ? "stop" : "wide";
        if (i.sets.length > 1) {
          const drop = button(
            a,
            "Remove set",
            update(() => {
              i.sets.splice(j, 1);
              return i.sets[Math.min(j, i.sets.length - 1)];
            }),
            "risk",
          );
          glyph(drop, "trash", true);
        }
      }
      const refresh = () => hints.forEach((fn) => fn());
      refresh();
      box.oninput = () => {
        // A half-typed entry leaves the last forecast up.
        try {
          read();
        } catch {
          return;
        }
        refresh();
      };
      const more = button(
        box,
        "Add set",
        update(() => {
          i.sets.push({
            ...i.sets.at(-1),
            reps: null,
            seconds: null,
            rest: null,
            asked: false,
            reason: "unknown",
          });
          return i.sets.at(-1);
        }),
      );
      glyph(more, "plus");
    } else {
      const a = row(box),
        count = input(a, "Working sets", i.count, "number");
      reads.push(() => (i.count = numberValue(count)));
      if (i.region) {
        const effort = select(
          a,
          "Effort",
          {
            unknown: "Unknown",
            easy: "Easy",
            moderate: "Moderate",
            hard: "Hard",
          },
          i.effort,
        );
        reads.push(() => (i.effort = effort.value));
        button(box, "Replace with exercise", () => {
          read();
          library(
            (x) => {
              draft.items[idx] = { ...x, count: i.count };
              edit(draft, draft.items[idx]);
            },
            () => edit(draft),
          );
        });
      } else
        button(
          a,
          "Add set details",
          update(() => {
            if (!Number.isInteger(i.count) || i.count < 1 || i.count > 200)
              throw Error("Choose 1–200 sets.");
            i.sets = Array.from({ length: i.count }, () => ({}));
            delete i.count;
            return i;
          }),
        );
    }
  }
  const actions = row(content);
  const addMove = button(actions, "Add exercise", () => {
    read();
    library(
      (i) => {
        draft.items.push(i);
        edit(draft, i);
      },
      () => edit(draft),
    );
  });
  glyph(addMove, "plus");
  const addRegion = button(actions, "Add muscle", () => {
    read();
    modal("Quick entry");
    const selectRegion = select(
      content,
      "Muscle",
      Object.fromEntries(regions.map((x) => [x.id, x.name])),
      anatomy[active].id,
    );
    button(
      content,
      "Add muscle",
      () => {
        draft.items.push({ region: selectRegion.value, count: 1 });
        edit(draft, draft.items.at(-1));
      },
      "strong",
    );
  });
  glyph(addRegion, "plus");
  note(
    content,
    "RIR means reps in reserve. Forecasts use your first working set with a known setup, side, weight basis, load and target effort. Leave uncertain details blank.",
  );
  function commit() {
    change((s) => {
      save(s, draft);
      if (!draft.rev) settle(s, freshCopy(s));
    });
    const r = first(draft);
    const prefix =
      mode === "sample" ? "Demo workout saved. " : "Workout saved. ";
    if (r && comparable(r, r)) {
      const n = reference(state, r).values.length;
      toast(
        prefix + n + " comparable first " + (n === 1 ? "set" : "sets") + ".",
      );
    } else if (r?.move && r.reason === "target" && r.reps != null) {
      toast(
        prefix +
          "For forecasts, include setup, side, weight basis, load and target RIR.",
      );
    } else toast(prefix + "No comparable first set.");
  }
  const freshCopy = (s) => s.sessions.at(-1).at(-1);
  button(
    el(content, "div", null, "foot"),
    "Save workout",
    () => {
      read();
      const attempt = draft.items
        .flatMap((i) => i.sets ?? [{}])
        .find((r) => r.kind !== "warmup");
      if (
        state.prompts &&
        !attempt?.asked &&
        attempt?.kind === "normal" &&
        attempt?.reason === "unknown" &&
        attempt.rir != null &&
        attempt.reps != null
      ) {
        if (!draft.items.length) return;
        const check = structuredClone(state);
        save(check, draft);
        modal("What ended your first work set?");
        note(
          content,
          "Optional · " +
            attempt.reps +
            " reps at a planned " +
            attempt.rir +
            " RIR",
        );
        for (const [key, t] of [
          ["cap", "Rep cap"],
          ["target", "Target effort"],
          ["unknown", "Skip"],
        ])
          button(row(content), t, () => {
            attempt.asked = true;
            attempt.reason = key;
            commit();
          });
      } else commit();
    },
    "strong",
  );
  return read;
}

function plan(item) {
  modal("Before warm-up");
  el(content, "b", label(item));
  const synced = item.basis === LOGGED;
  const read = synced ? () => {} : fields(content, item),
    line = row(content);
  const load = input(line, "Weight", item.load, "number"),
    rir = input(line, "Target RIR", item.rir, "number");
  const time = input(
    content,
    "Planned workout start · ±1 hour",
    local(Date.now() + 900000),
    "datetime-local",
  );
  const out = el(content, "div");
  function show() {
    read();
    Object.assign(item, { load: numberValue(load), rir: numberValue(rir) });
    const ref = reference(state, item);
    out.replaceChildren();
    note(
      out,
      ref.blocked
        ? "Resolve overlaps first."
        : ref.median == null
          ? ref.values.length +
            (synced
              ? " matches. Need three synced workouts that start this lift at this weight."
              : " matches. Need three independent first sets with the same setup, side, weight basis, load and RIR.")
          : ref.median +
            " reps median · " +
            ref.values.length +
            " matches · past range " +
            Math.min(...ref.values) +
            "–" +
            Math.max(...ref.values),
    );
    if (!ref.blocked) {
      const at = new Date(time.value).getTime(),
        now = Date.now();
      const fit = learn(state, item, db, now);
      if (
        fit &&
        fit.model !== "median" &&
        at > now &&
        at - now <= 72 * 3600000
      ) {
        const point = fit.forecast(at);
        note(
          out,
          (ref.median == null ? "Preview only · " : "Personal baseline · ") +
            point.estimate.toFixed(1) +
            " reps" +
            (point.band
              ? " · " + point.band.join("–") + " range"
              : " · range pending"),
        );
      }
    }
    if (ref.median != null)
      button(
        out,
        "Lock reference",
        () => {
          change((s) => {
            const now = Date.now(),
              at = new Date(time.value).getTime();
            lock(s, item, at, now);
            const personal = learn(s, item, db, now);
            if (
              personal &&
              personal.model !== "median" &&
              at - now <= 72 * 3600000
            )
              s.issues.at(-1).personal = {
                ...personal.forecast(at),
                model: personal.model,
                sources: personal.sources,
              };
          }, "Forecast locked.");
          location.hash = "model";
        },
        "strong",
      );
  }
  content.oninput = show;

  note(
    content,
    synced
      ? "Train and log it in Hevy as usual. The next synced workout that starts within an hour of this time records the result. Leave RIR blank for your usual effort."
      : "First work exercise only. The next new manual workout in this window records a match or deviation. With six comparable first sets, locking also saves the personal baseline for tests within 72 hours.",
  );
  show();
}
$("plan").onclick = () =>
  library((i) => {
    if (db.get(i.move)?.unit !== "reps") {
      modal("Unavailable");
      note(content, "Choose an exercise measured in reps.");
      return;
    }
    const { linked, visible } = reconcile(state);
    const previous = visible
      .filter((r) => r.origin === "manual" && !linked.has(r.id))
      .flatMap((r) => r.items)
      .find((x) => x.move === i.move && x.sets);
    if (previous) {
      const { basis, unit, side, setup } = previous;
      const set = previous.sets.find((x) => x.kind === "normal");
      Object.assign(i, {
        basis,
        unit,
        side,
        setup,
        load: set?.load,
        rir: set?.rir,
      });
    }
    plan(i);
  });
$("scenario").onclick = () =>
  library((i) => {
    modal("Workout comparison");
    const m = db.get(i.move);
    el(content, "b", label(i));
    if (!m?.primary) {
      note(content, "Muscle links unavailable for this exercise.");
      return;
    }
    const n = input(content, "Proposed working sets", 3, "number");
    const out = el(content, "div");
    n.oninput = () => {
      out.replaceChildren();
      if (!Number.isInteger(+n.value) || +n.value < 1 || +n.value > 500) return;
      const { visible, pending } = reconcile(state);
      if (pending.length) {
        note(out, "Review overlapping entries first.");
        return;
      }
      const now = Date.now(),
        from = now - day * +$("days").value;
      const count = (rows) => project(rows, db, from, now).groups;
      const before = count(visible),
        after = count([
          ...visible,
          { at: now, items: [{ ...i, count: +n.value }] },
        ]);
      for (const id of [...m.primary, ...m.secondary]) {
        const sum = (g) => (g[id] ?? []).reduce((s, r) => s + r.n, 0);
        el(
          out,
          "div",
          area(id) + " · " + sum(before) + " → " + sum(after) + " sets",
          "record",
        );
      }
    };
    n.oninput();
    note(
      content,
      "Current window with and without this exercise. These are involvement counts. No changes are saved and no recovery effect is assumed.",
    );
  });
$("settings").onclick = () => {
  modal("Journal settings");
  note(
    content,
    "Local to this browser. Demo and personal entries are kept separate. Clearing browser data deletes them.",
  );
  function setting(name, about) {
    const line = el(content, "div", null, "setting"),
      words = el(line, "div");
    el(words, "b", name);
    note(words, about);
    return line;
  }
  appearance(setting("Appearance", "Device follows your phone or computer."));
  colourSettings(content, el, button);
  const checks = button(
    setting(
      "Check-ins",
      "After saving, ask what ended your first set if you left it out.",
    ),
    "",
    () => {
      change((s) => (s.prompts = !s.prompts), "", true);
      checks.setAttribute("aria-checked", !!state.prompts);
    },
    "switch",
  );
  checks.setAttribute("role", "switch");
  checks.setAttribute("aria-label", "Check-ins");
  checks.setAttribute("aria-checked", !!state.prompts);
  button(
    setting("Comparisons", "Clear locked forecasts. Your workouts stay."),
    "Reset comparisons",
    async () => {
      if (
        await ask(
          "Clear saved comparisons?",
          "Your workouts stay. Locked forecasts and their results are removed.",
          "Clear comparisons",
        )
      )
        change((s) => (s.issues = []), "Comparisons cleared.");
    },
    "risk",
  );
  const backup = setting(
    "Back up",
    "Contains private workout data. Keep it on a trusted device. Hevy workouts are left out, because Hevy keeps them.",
  );
  button(backup, "Export journal", () => {
    const copy = structuredClone(state);
    disconnect(copy);
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([JSON.stringify({ mode, version: 1, data: copy })], {
        type: "application/json",
      }),
    );
    a.download = "forma-" + mode + ".json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    exported.replaceChildren(icon("check"), "Download started · " + a.download);
    enter(exported);
  });
  const exported = el(backup.firstChild, "p", null, "outcome");
  exported.setAttribute("role", "status");
  const file = input(
    setting("Restore", "Replaces everything in this journal."),
    "Backup file",
    "",
    "file",
  );
  file.accept = "application/json";
  file.onchange = async () => {
    try {
      const source = file.files[0];
      if (!source || source.size > 4000000)
        throw Error("Choose a backup up to 4 MB.");
      const x = JSON.parse(await source.text());
      if (!sheet.open || !file.isConnected) return;
      if (
        x.version !== 1 ||
        x.mode !== mode ||
        !Array.isArray(x.data.issues) ||
        !Array.isArray(x.data.sessions)
      )
        throw Error("Wrong backup or journal.");
      const check = empty();
      for (const history of x.data.sessions) {
        if (!history.length) throw Error("Missing workout");
        for (const r of history) {
          if (
            r.id !== history[0].id ||
            r.rev !==
              (check.sessions.find((h) => h[0].id === r.id)?.length ?? 0) + 1 ||
            !Number.isFinite(r.saved) ||
            r.saved > Date.now()
          )
            throw Error("Invalid revision");
          save(check, r, r.saved);
        }
      }
      for (const h of check.sessions)
        for (const r of h)
          for (const i of r.items) {
            if (
              (i.region && !area(i.region)) ||
              (i.move && !db.has(i.move)) ||
              (i.custom && typeof i.custom !== "string")
            )
              throw Error("Unknown exercise or region");
          }
      if (check.sessions.length !== x.data.sessions.length)
        throw Error("Duplicate workout");
      for (const issue of x.data.issues)
        if (
          !issue.target ||
          !Array.isArray(issue.values) ||
          !Array.isArray(issue.sources) ||
          issue.sources.some((pair) => !Array.isArray(pair)) ||
          !db.has(issue.target.move) ||
          !Number.isFinite(issue.at) ||
          (issue.personal &&
            (!Array.isArray(issue.personal.sources) ||
              issue.personal.sources.some((pair) => !Array.isArray(pair)) ||
              !Number.isFinite(issue.personal.estimate) ||
              (issue.personal.band != null &&
                (!Array.isArray(issue.personal.band) ||
                  !issue.personal.band.every(Number.isFinite)))))
        )
          throw Error("Invalid comparison");
      for (const issue of x.data.issues)
        if (
          issue.values.length < 3 ||
          !issue.values.every(Number.isFinite) ||
          !Number.isFinite(issue.median) ||
          issue.sources.length !== issue.values.length
        )
          throw Error("Incomplete reference");
      check.issues = x.data.issues;
      check.prompts = x.data.prompts === true;
      if (
        await ask(
          "Replace this journal?",
          "The backup replaces every workout and comparison in this journal.",
          "Replace journal",
        )
      )
        change((s) => {
          Object.assign(s, check);
          // A backup holds no Hevy workouts, so the next sync fetches them all.
          delete s.watermark;
        }, "Backup restored.");
    } catch (e) {
      fail(e);
    } finally {
      // Lets the same file be chosen again.
      file.value = "";
    }
  };
  const hevy = setting(
    mode === "sample" ? "Hevy · simulation" : "Hevy",
    mode === "sample"
      ? "Try an overlapping import. Your real account connects to your own journal."
      : "Sync your workouts, or import a file.",
  );
  if (mode !== "sample") button(hevy, "Open Hevy", link.open);
  if (mode === "sample") {
    const tools = el(hevy, "div", null, "stack");
    button(tools, "Connect my Hevy", link.open);
    button(tools, "Simulate delayed import", () =>
      change((s) => {
        const r = s.sessions.find((x) => x[0].id === "legs")?.at(-1);
        if (!r) throw Error("Reset the sample to try this example.");
        sync(
          s,
          {
            id: "demo",
            updated_at: new Date(r.saved).toISOString(),
            start_time: new Date(r.at).toISOString(),
            end_time: new Date(r.at + 1000).toISOString(),
            exercises: r.items.map((i, index) => ({
              index,
              title: label(i),
              exercise_template_id: i.move,
              sets: Array.from({ length: work(i) }, (_, index) => ({
                index,
                type: "normal",
              })),
            })),
          },
          (x) => ({ move: x.exercise_template_id }),
        );
      }, "Simulated import added."),
    );
    button(tools, "Disconnect simulation", () =>
      change(disconnect, "Simulation disconnected."),
    );
  }
  button(
    mode === "sample"
      ? setting("Start over", "Undo your changes to the demo.")
      : setting("Erase", "Delete every workout and comparison."),
    mode === "sample" ? "Reset sample" : "Erase my journal",
    async () => {
      const demo = mode === "sample";
      if (
        await ask(
          demo ? "Reset the demo journal?" : "Erase your journal?",
          demo
            ? "Your changes to the demo are removed. Your own journal stays."
            : "Every workout, revision and comparison is deleted. Export a backup first if you might want them.",
          demo ? "Reset demo" : "Erase journal",
        )
      )
        if (demo) {
          localStorage.removeItem(key());
          load();
          form = null;
          sheet.close();
          render();
          toast("Demo journal reset.");
        } else change((s) => Object.assign(s, empty()), "Journal erased.");
    },
    "risk",
  );
};
const link = hevyLink({
  $,
  el,
  row,
  note,
  button,
  input,
  modal,
  content,
  ui: {
    db,
    library,
    fail,
    read: () => ({ state, mode }),
    // Saves behind whatever is open, so a sync never closes an unsaved form.
    commit(fn) {
      if (localStorage.getItem(key()) !== stored) load();
      write(fn);
      render();
    },
  },
});
const app = studio({
  db,
  clips,
  el,
  note,
  button,
  input,
  select,
  row,
  modal,
  content,
  info,
  edit,
  newSession,
  startProbe,
  plan,
});
setInterval(() => {
  if (
    !$("overview").hidden &&
    !sheet.open &&
    !document.hidden &&
    document.activeElement === document.body
  )
    render();
}, 60000);
render();

benchmark({ el, note }).catch(() =>
  note($("benchmark"), "Benchmark unavailable. Reload to retry."),
);
sources({ el, note, modal, content }).catch(() =>
  note($("sourceList"), "Sources unavailable. Reload to retry."),
);
