import { coverage } from "./coverage.js";
import { atlas, anatomy } from "./atlas.js";
const $ = (id) => document.getElementById(id);
const moves = await (await fetch("/moves")).json();
const [press, fly, push] = Object.keys(moves);
const areas = anatomy.map((g) => g.name);
const ids = anatomy.map((g) => g.id);
const labels = {
  primary: "Primary",
  secondary: "Secondary",
  mixed: "Both roles",
  none: "No data",
  day: "Under 24 hours",
  two: "24–48 hours ago",
  week: "2–7 days ago",
  older: "7+ days ago",
};
const linked = new Set(
  Object.values(moves).flatMap((move) => move[3].map((link) => link.id)),
);
let preview = false,
  swatches = {},
  focus = "front";
const dialog = $("sheet"),
  form = $("entry"),
  f = form.elements;
let mode = localStorage.studyMode || "demo",
  active = 1,
  style = 0,
  model,
  editing = null;
function initial() {
  const rows =
    mode === "demo"
      ? [press, press, fly, press, push].map((move, i) => ({
          move,
          kg: move === press ? 12 : 20,
          rir: 2,
          reps: [6, 9, 11, 8, 10][i],
          at: new Date(Date.now() - (5 - i) * 86400000).toISOString(),
          reason: "target",
          origin: "manual",
        }))
      : [];
  return { rows, presets: {}, pending: null, duplicate: null };
}
const key = () => "forma8a." + mode;
function load() {
  return JSON.parse(localStorage.getItem(key())) || initial();
}
let state = load();
const paint = atlas($("atlas"), select);
for (const [i, g] of anatomy.entries())
  if (i) $("group").add(new Option(g.name, i));
$("metric").onchange = render;
document.addEventListener("visibilitychange", () => {
  if (!document.hidden) render();
});
setInterval(() => {
  if (!document.hidden && $("metric").value === "time" && !dialog.open)
    render();
}, 60000);
$("group").onchange = () => select(Number($("group").value));
$("preview").onclick = () => {
  preview = !preview;
  if (!active) active = 1;
  render();
};
for (const b of $("palette").querySelectorAll("[data-role]")) {
  b.onclick = () => {
    swatches[ids[active]] = b.dataset.role;
    render();
  };
}
$("resetPreview").onclick = () => {
  swatches = {};
  render();
};
let side = "both",
  zoom = false,
  loading = false,
  legacyZoom = false;
const views = {
  both: "both",
  anterior: "front",
  posterior: "back",
  three: "3d",
};
for (const [id, view] of Object.entries(views)) {
  $(id).onclick = async () => {
    side = view;
    if (side === "3d") {
      preview = false;
      if (active > 3) active = 1;
    }
    if (side === "front" || side === "back") {
      focus = side;
      if (!anatomy[active][side]) active = side === "front" ? 1 : 3;
    }
    zoom = false;
    render();
    if (view === "3d" && !model && !loading) {
      loading = true;
      try {
        const { figure } = await import("./figure.js");
        model = await figure(document.querySelector("canvas"), select);
        $("compare").disabled = false;
        render();
      } catch {
        $("hint").textContent =
          "3D unavailable · switch to Both for the illustration";
      } finally {
        loading = false;
      }
    }
  };
}
function persist() {
  localStorage.setItem(key(), JSON.stringify(state));
}
function select(i, face) {
  active = i;
  focus = face || (anatomy[i].front ? "front" : "back");
  if (side !== "3d" && side !== "both" && i) side = focus;
  render();
}
function button(parent, label, click) {
  const b = document.createElement("button");
  b.textContent = label;
  b.onclick = click;
  parent.append(b);
  return b;
}
for (const i of [1, 2, 3])
  button($("areas"), i ? areas[i] : "Other", () => select(i));
for (const [i, b] of [...$("styles").children].entries())
  b.onclick = () => {
    style = i;
    render();
  };
for (const [id, [name]] of Object.entries(moves))
  f.move.add(new Option(name, id));
for (let i = 0; i <= 10; i++) f.rir.add(new Option(i, i));
function unit(move) {
  return move === press ? "kg per hand" : "kg on stack";
}
function line(parent, row, index) {
  const el = document.createElement("div"),
    label = document.createElement("div"),
    sub = document.createElement("span");
  el.className = "row";
  label.textContent = moves[row.move][0];
  sub.textContent =
    new Date(row.at).toLocaleDateString(undefined, {
      month: "short",
      day: "numeric",
    }) +
    " · " +
    row.kg +
    " " +
    unit(row.move) +
    " × " +
    row.reps;
  label.append(sub);
  if (row.origin === "mock" || row.linked) sub.append(" · Demo import");
  if (index !== undefined) {
    const detail = document.createElement("span");
    detail.textContent =
      "RIR " +
      (row.rir ?? "unknown") +
      " · " +
      [...f.reason.options].find((o) => o.value === row.reason).text;
    if (row.issue?.estimate != null)
      detail.append(" · Locked forecast " + row.issue.estimate + " reps");
    if (row.deviation) detail.append(" · Plan changed");
    if (row.corrected) detail.append(" · Edited");
    label.append(detail);
  }
  el.append(label);
  parent.append(el);
  if (
    index !== undefined &&
    row.origin === "manual" &&
    !state.duplicate &&
    !state.pending
  )
    button(el, "Edit", () => openEntry(index));
}
function render() {
  const demo = mode === "demo",
    dup = state.duplicate;
  $("mode").textContent = preview
    ? "Preview · No log changes"
    : demo
      ? "Demo · Sample sessions"
      : "My log · Local only";
  $("switch").textContent = demo ? "Use my log" : "View demo";
  $("area").textContent = areas[active];
  $("sets").replaceChildren();
  $("history").replaceChildren();
  $("duplicate").replaceChildren();
  const { groups, roles, times } = coverage(dup ? [] : state.rows, moves);
  const rows = groups[ids[active]] || [];
  const exercises = new Set(rows.map((row) => row.move)).size;
  const count = (n, what) => n + " " + what + (n === 1 ? "" : "s");
  const temporal = $("metric").value === "time" && side !== "3d" && !preview;
  $("metric").hidden = preview || side === "3d";
  $("summaryTitle").textContent = preview
    ? "Preview only"
    : "First sets by muscle";
  $("roles").hidden = temporal;
  $("times").hidden = !temporal;
  const colors = preview ? swatches : temporal ? times : roles;
  const role = colors[ids[active]] || "none";
  const supported = linked.has(ids[active]);
  $("readout").dataset.role = role;
  $("readout").textContent =
    (preview ? "Preview · " : "") +
    areas[active] +
    " · " +
    (dup && !preview ? "Check duplicate" : labels[role]);
  $("label").textContent = !supported
    ? "Anatomy only"
    : dup
      ? "Coverage paused"
      : count(rows.length, "first set") + " · " + count(exercises, "exercise");
  $("status").textContent = !supported
    ? "No exercise links for this group yet. You can highlight it in the preview."
    : dup
      ? "Resolve the possible duplicate to see your history."
      : rows.length
        ? temporal
          ? "Last logged " +
            new Date(rows[0].at).toLocaleString() +
            ". Recovery is unknown."
          : "Logged role · " +
            labels[roles[ids[active]]] +
            ". Recovery is unknown."
        : "No matching first sets logged. Recovery is unknown.";
  $("group").value = String(active);
  $("explore").hidden = side === "3d";
  $("preview").textContent = preview ? "Back to log" : "Preview colours";
  $("preview").setAttribute("aria-pressed", preview);
  $("palette").hidden = !preview;
  $("areas").hidden = preview;
  document.querySelector(".panel").hidden = preview;

  for (const b of $("palette").querySelectorAll("[data-role]"))
    b.setAttribute("aria-pressed", b.dataset.role === role);
  if (!dup) rows.slice(0, 4).forEach((row) => line($("sets"), row));
  state.rows.forEach((row, i) => line($("history"), row, i));
  if (!state.rows.length) $("history").textContent = "No sessions yet.";
  $("log").textContent = state.pending
    ? "Resume first set"
    : "＋  Log first set";
  $("quick").textContent = state.pending ? "Resume" : "＋ First set";
  $("quick").disabled = $("log").disabled = !!dup;
  $("import").hidden =
    !demo ||
    !!dup ||
    !!state.pending ||
    !state.rows.length ||
    state.rows.some((r) => r.linked || r.origin === "mock");
  if (dup) {
    const box = $("duplicate");
    box.textContent = "Possible duplicate · simulated import";
    line(box, dup);
    button(box, "Link once", () => resolve(true));
    button(box, "Keep separate", () => resolve(false));
  }
  const used = [1, 2, 3].reduce(
    (mask, i) => (groups[ids[i]] ? mask | (1 << i) : mask),
    0,
  );
  const legacy = side === "3d";
  $("legacy").hidden = !legacy;
  $("plate").hidden = legacy;
  for (const [id, view] of Object.entries(views))
    $(id).setAttribute("aria-pressed", side === view);
  $("zoom").textContent = (legacy ? legacyZoom : zoom) ? "−" : "＋";
  $("zoom").setAttribute("aria-pressed", legacy ? legacyZoom : zoom);
  if (legacy) model?.update(style, active, used);
  else paint(active, colors, side, zoom, focus);
  if (model)
    $("hint").textContent =
      style === 2
        ? "Switch views · Tap a region"
        : "Drag to rotate · Tap a region";
  [...$("areas").children].forEach((b, i) => {
    const region = i + 1;
    b.dataset.role = colors[ids[region]] || "none";
    b.setAttribute("aria-pressed", region === active);
    const label = region ? areas[region] : "Other";
    const number = document.createElement("span");
    number.textContent =
      dup || !region ? "–" : (groups[ids[region]]?.length ?? 0);
    b.replaceChildren(label, number);
    b.setAttribute("aria-label", label);
    b.setAttribute(
      "aria-description",
      dup
        ? "Check duplicate"
        : region
          ? labels[b.dataset.role] +
            " · " +
            count(groups[ids[region]]?.length ?? 0, "first set")
          : "No mapping",
    );
  });
  [...$("styles").children].forEach((b, i) =>
    b.setAttribute("aria-pressed", i === style),
  );
}
function resolve(link) {
  if (link) state.rows[0].linked = true;
  else state.rows.push(state.duplicate);
  state.duplicate = null;
  persist();
  render();
}
$("import").onclick = () => {
  state.duplicate = { ...state.rows[0], origin: "mock" };
  persist();
  render();
};
$("switch").onclick = () => {
  preview = false;
  swatches = {};
  mode = mode === "demo" ? "manual" : "demo";
  localStorage.studyMode = mode;
  state = load();
  persist();
  render();
};
$("clear").onclick = () => {
  if (confirm("Reset all entries and presets in this log?")) {
    state = initial();
    persist();
    render();
  }
};
$("front").onclick = () => model?.turn(false);
$("back").onclick = () => model?.turn(true);
$("zoom").onclick = () => {
  if (side === "3d") legacyZoom = model?.zoom() > 1;
  else zoom = !zoom;
  render();
};
$("quick").onclick = $("log").onclick = () => openEntry(null);
$("cancel").onclick = () => {
  if (state.pending) {
    state.pending = null;
    persist();
    render();
  }
  dialog.close();
};
function preset(row) {
  $("basis").textContent = unit(f.move.value);
  f.kg.value = row?.kg ?? "";
  f.rir.value = row?.rir ?? "";
}
f.move.onchange = () => preset(state.presets[f.move.value]);
function openEntry(index) {
  editing = index;
  const old = state.rows[index],
    plan = state.pending,
    record = old || plan;
  form.reset();
  f.move.value = record?.move || state.last || press;
  preset(record || state.presets[f.move.value]);
  f.move.disabled = !!record;
  f.stage.disabled = !!record;
  $("timing").hidden = !!record;
  $("step").textContent =
    (mode === "demo" ? "Demo · " : "My log · ") +
    (old ? "Correction" : plan ? "Result" : "Plan");
  $("title").textContent = old
    ? "Edit first set"
    : plan
      ? "How did it go?"
      : "First working set";
  $("outcome").hidden = !record;
  f.reps.disabled = f.reason.disabled = !record;
  if (old) {
    f.reps.value = old.reps;
    f.reason.value = old.reason;
  }
  $("save").textContent = record ? "Save result" : "Continue";
  $("error").textContent = "";
  $("cancel").textContent = plan ? "Discard plan" : "Cancel";
  const issue = plan?.issue;
  $("note").textContent = old
    ? "Corrections leave the original forecast unchanged."
    : plan
      ? (issue?.estimate != null
          ? "Locked baseline · " +
            issue.estimate +
            " reps from " +
            issue.n +
            " comparable sets. No calibrated confidence."
          : issue
            ? "No comparable baseline yet."
            : "Log only · no forecast issued.") +
        " Enter actual load and effort target."
      : "RIR means reps left at the end of the set. Use consistent equipment. Forecasts require a known effort target before warm-up.";
  if (!dialog.open) dialog.showModal();
}
form.onsubmit = async (e) => {
  e.preventDefault();
  const row = {
    move: f.move.value,
    kg: +f.kg.value,
    rir: f.rir.value === "" ? null : +f.rir.value,
    origin: "manual",
  };
  if (editing === null && !state.pending) {
    let issue = null;
    if (f.stage.value === "before" && row.rir !== null) {
      $("save").disabled = $("cancel").disabled = true;
      try {
        const response = await fetch("/forecast", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            ...row,
            rows: state.rows.filter((r) => r.origin === "manual"),
          }),
        });
        if (!response.ok) throw Error();
        issue = await response.json();
      } catch {
        $("error").textContent =
          "Forecast unavailable. Check the local server or choose log only.";
        return;
      } finally {
        $("save").disabled = $("cancel").disabled = false;
      }
    }
    state.pending = { ...row, issue };
    state.presets[row.move] = row;
    state.last = row.move;
    persist();
    render();
    openEntry(null);
    return;
  }
  const old = state.rows[editing],
    plan = old?.plan || state.pending;
  const result = {
    ...old,
    ...row,
    plan,
    issue: old?.issue ?? plan?.issue,
    at: old?.at || new Date().toISOString(),
    reps: +f.reps.value,
    reason: f.reason.value,
    corrected: !!old,
  };
  if (plan && (plan.kg !== row.kg || plan.rir !== row.rir))
    result.deviation = true;
  if (old) state.rows[editing] = result;
  else state.rows.push(result);
  state.pending = null;
  persist();
  dialog.close();
  preview = false;
  select(ids.indexOf(moves[row.move][3][0].id));
};
dialog.oncancel = (e) => {
  if ($("save").disabled) e.preventDefault();
};
$("compare").onclick = () => {
  $("grid").replaceChildren();
  model.compare().forEach((pair, i) => {
    const card = document.createElement("section");
    const name = $("styles").children[i].textContent;
    card.textContent = name;
    pair.forEach((view, j) => {
      view.setAttribute("aria-label", name + (j ? " back" : " front"));
      card.append(view);
    });
    $("grid").append(card);
  });
  $("gallery").showModal();
};
$("close").onclick = () => $("gallery").close();
persist();
render();
