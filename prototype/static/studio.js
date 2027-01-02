import { icon } from "./icons.js";
import { anatomy } from "./atlas.js";
import { learn, targets, hour, signal } from "./twin.js";
import { LOGGED, project } from "./journal.js";
import { ahead } from "./session.js";
import { enter, still } from "./feedback.js";
import { tile } from "./motion.js";
import {
  answer,
  confidence,
  interval,
  percent,
  trajectory,
} from "./trajectory.js";
import { ready, wait, projectRecovery } from "./recovery.js";

const $ = (id) => document.getElementById(id);
export const levels = {
  wait: "Trainable · No",
  partial: "Borderline",
  ready: "Trainable · Yes",
  none: "No estimate",
};

const dec = (n) => n.toFixed(1);
const setText = (n) => n + (n === 1 ? " set" : " sets");
const area = (id) => anatomy.find((g) => g.id === id)?.name;
const total = (entries) => entries.reduce((n, r) => n + r.n, 0);
const age = (at, now) => {
  const hours = Math.floor((now - at) / hour);
  return hours < 1
    ? "Just now"
    : hours < 48
      ? hours + "h ago"
      : Math.floor(hours / 24) + "d ago";
};
// Equally spaced observation indices avoid implying a continuous recovery curve.
function chart(parent, p, next, show) {
  const history = p.observations,
    n = history.length;
  const points = [...history.map((h) => h.y), next.estimate];
  const min = Math.min(...points, ...(next.band || [])),
    max = Math.max(...points, ...(next.band || []));
  const lo = Math.max(0, Math.floor(min) - 1),
    step = Math.max(1, Math.ceil((max - lo + 1) / 3));
  // Drawn at its real width, so it lines up with the card and text stays even.
  const wide = parent.clientWidth || 456,
    left = 24,
    span = wide - left - 22;
  const x = (i) => left + (i * span) / n,
    y = (v) => 115 - (100 * (v - lo)) / (step * 3);
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", `0 0 ${wide} 150`);
  svg.setAttribute("class", "plot");
  function draw(tag, props, label) {
    const el = document.createElementNS(svg.namespaceURI, tag);
    for (const [k, v] of Object.entries(props)) el.setAttribute(k, v);
    if (label != null) el.textContent = label;
    svg.append(el);
    return el;
  }
  for (let j = 0; j < 4; j++) {
    const value = lo + j * step;
    draw("line", {
      x1: left,
      x2: wide,
      y1: y(value),
      y2: y(value),
      class: "guide",
    });
    draw("text", { x: 0, y: y(value) + 4 }, value);
  }
  const line = history.map((h, i) => x(i) + "," + y(h.y)).join(" ");
  draw("polygon", {
    points: line + " " + x(n - 1) + ",115 " + x(0) + ",115",
    fill: "var(--peach)",
  });
  draw("polyline", {
    points: line,
    fill: "none",
    stroke: "var(--trace)",
    "stroke-width": 2.4,
    "stroke-linejoin": "round",
  });
  for (let i = 0; i < n; i++)
    draw("circle", {
      cx: x(i),
      cy: y(points[i]),
      r: 3.5,
      stroke: "var(--trace)",
      fill: "var(--card)",
      "stroke-width": 1.8,
    });
  if (next.band)
    draw("rect", {
      x: x(n) - 12,
      y: y(next.band[1]),
      width: 24,
      height: y(next.band[0]) - y(next.band[1]),
      rx: 7,
      class: "ribbon",
    });
  draw("line", {
    x1: x(n - 1),
    y1: y(points[n - 1]),
    x2: x(n),
    y2: y(points[n]),
    stroke: "var(--next)",
    "stroke-dasharray": "4 3",
    "stroke-width": 1.7,
  });
  draw("circle", { cx: x(n), cy: y(points[n]), r: 4, fill: "var(--ink)" });
  const date = (i) =>
    new Date(history[i].at).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
    });
  draw("text", { x: left - 4, y: 140 }, date(0));
  draw(
    "text",
    { x: left + span / 2, y: 140, "text-anchor": "middle" },
    "Last " + n + " sets",
  );
  draw("text", { x: x(n), y: 140, "text-anchor": "middle" }, "Next");
  const marker = draw("circle", {
    class: "marker",
    r: 6,
    fill: "var(--trace)",
    stroke: "var(--card)",
    "stroke-width": 2,
  });
  let selected = n;
  const move = (i) => {
    selected = Math.min(n, Math.max(0, i));
    marker.setAttribute("cx", x(selected));
    marker.setAttribute("cy", y(points[selected]));
    svg.setAttribute("aria-valuenow", selected);
    svg.setAttribute(
      "aria-valuetext",
      (selected === n ? "Next" : date(selected)) +
        ", " +
        points[selected] +
        " reps",
    );
    show(selected === n ? null : history[selected]);
  };
  svg.setAttribute("role", "slider");
  svg.setAttribute("tabindex", 0);
  svg.setAttribute("aria-label", "Recorded first sets and next estimate");
  svg.setAttribute("aria-valuemin", 0);
  svg.setAttribute("aria-valuemax", n);
  svg.onpointermove = svg.onpointerdown = (e) => {
    const pos = new DOMPoint(e.clientX, e.clientY).matrixTransform(
      svg.getScreenCTM().inverse(),
    );
    move(Math.round(((pos.x - left) * n) / span));
  };
  svg.onpointerleave = svg.onblur = () => move(n);
  svg.onkeydown = (e) => {
    const delta = {
      ArrowRight: 1,
      ArrowLeft: -1,
      ArrowUp: 1,
      ArrowDown: -1,
      Home: -n,
      End: n,
    }[e.key];
    if (delta != null) {
      e.preventDefault();
      move(selected + delta);
    }
  };
  move(n);
  parent.append(svg);
}

export function studio({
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
}) {
  const list = [...db.values()];
  let selected = 0,
    limit = 12,
    page = "",
    current;
  const moves = [...anatomy.slice(1)];
  const pages = {
    overview: "Recovery overview",
    journal: "Training log",
    exercises: "Exercise library",
    model: "Model & evidence",
    sources: "Research sources",
  };
  const fromHevy = (t) => t.basis === LOGGED;
  const name = (t) =>
    fromHevy(t) ? t.setup : (db.get(t.move)?.name ?? t.custom);
  const desc = (t) =>
    fromHevy(t)
      ? t.load + " " + t.unit + " · from Hevy"
      : t.load + " " + t.unit + " " + t.basis + " · " + t.rir + " RIR";
  const title = (t) =>
    fromHevy(t)
      ? name(t) + " · " + desc(t)
      : name(t) + " · " + desc(t) + " · " + t.setup + " · " + t.side;
  // The effort planned for the next set of a Hevy lift, kept for this visit.
  const planned = new Map();
  const efforts = {
    "": "Usual effort",
    0: "RPE 10 · nothing left",
    1: "RPE 9 · 1 rep left",
    2: "RPE 8 · 2 reps left",
    3: "RPE 7 · 3 reps left",
  };
  const plural = (n, word) => n + " " + word + (n === 1 ? "" : "s");

  function route() {
    const dest = location.hash.slice(1);
    page = Object.hasOwn(pages, dest) ? dest : "overview";
    document
      .querySelectorAll(".page")
      .forEach((p) => (p.hidden = p.id !== page));
    document.querySelectorAll("nav a").forEach((a) => {
      if (a.hash === "#" + page) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    $("heading").textContent = pages[page];
    document.title = pages[page] + " · Forma";
    if (page === "exercises") library();
    else $("shelf").replaceChildren();
    if (page === "overview" && current) {
      ranking($("ranking"));
      recoveries($("recovery"));
      forecast();
    }
    window.scrollTo(0, 0);
  }
  for (const g of moves) $("filter").add(new Option(g.name, g.id));
  // Show more adds tiles and leaves the ones on screen alone.
  function library(more) {
    const q = $("search").value.toLowerCase().trim().split(/\s+/),
      id = $("filter").value;
    const found = list.filter(
      (m) =>
        (!id || m.primary?.includes(id) || m.secondary?.includes(id)) &&
        q.every((w) =>
          [m.name, ...m.aliases, ...m.equipment]
            .join(" ")
            .toLowerCase()
            .replaceAll("_", " ")
            .includes(w),
        ),
    );
    $("results").textContent = found.length + " exercises";
    const shelf = $("shelf");
    if (!more) shelf.replaceChildren();
    for (const m of found.slice(shelf.children.length, limit)) {
      const b = button(shelf, null, () => info(m), "tile");
      if (clips.has(m.id)) {
        tile(b, m, clips.get(m.id));
        b.append(icon("play"));
      } else el(b, "span", "Log only", "noClip");
      el(b, "b", m.name);
      el(b, "span", m.primary?.map(area).join(", ") || "Unmapped");
      if (more) enter(b);
    }
    if (!found.length)
      note(shelf, "No matches. Try another muscle or equipment name.");
    $("more").hidden = found.length <= limit;
  }
  $("search").oninput = $("filter").onchange = () => {
    limit = 12;
    library();
  };
  $("more").onclick = () => {
    limit += 12;
    library(true);
  };
  for (const a of document.querySelectorAll("nav a"))
    a.addEventListener("click", (e) => {
      if (!a.hasAttribute("aria-current")) return;
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: still() ? "auto" : "smooth" });
    });
  window.addEventListener("hashchange", route);
  let width = 0;
  new ResizeObserver(() => {
    const now = $("forecast").clientWidth;
    if (!now || now === width) return;
    const first = !width;
    width = now;
    // Leave an open dropdown alone.
    if (!first && current && !$("forecast").matches(":focus-within"))
      forecast();
  }).observe($("forecast"));
  route();

  function addTarget(t) {
    const draft = newSession();
    draft.items.push({
      ...t,
      sets: [{ kind: "normal", load: t.load, rir: t.rir, reason: "unknown" }],
    });
    edit(draft);
  }
  function learnMore(t, p, parent) {
    el(parent, "b", name(t));
    note(
      parent,
      fromHevy(t) ? desc(t) : desc(t) + " · " + t.setup + " · " + t.side,
    );
    note(parent, p.n + " comparable workouts · " + p.exact + " at this weight");
    if (p.outsideRange)
      note(
        parent,
        "Excluded " +
          p.outsideRange +
          (p.outsideRange === 1 ? " set" : " sets") +
          " outside the weight range known at the time.",
      );
    if (!p.mae)
      return note(
        parent,
        "More matching first sets are needed for retrospective checks.",
      );
    note(
      parent,
      "Mean absolute error in reps across " +
        p.checks +
        (p.checks === 1 ? " eligible first set" : " eligible first sets") +
        ". Lower is better.",
    );
    for (const [key, label] of Object.entries({
      model: "Current estimator",
      closest3: "Closest three · full history",
      median: "Median of all earlier sets",
      last: "Last set",
      frozen: "First six median",
    })) {
      const r = el(parent, "div", null, "line score");
      el(r, "span", label);
      el(r, "b", dec(p.mae[key]));
    }
    if (p.calibration) {
      const { hits, count, width } = p.calibration;
      note(
        parent,
        "Reconstructed ranges included " +
          hits +
          " of " +
          count +
          " later results. Average width was " +
          dec(width) +
          " reps.",
      );
    }
  }
  // Animate a figure only when it shows something new. The overview redraws
  // every minute.
  function renew(node, signature) {
    node.classList.toggle("fresh", node.dataset.shown !== signature);
    node.dataset.shown = signature;
  }
  // The forecast for a lift at the effort chosen for it.
  function model(i) {
    const { ts, models, state, now } = current,
      t = ts[i];
    return t && planned.has(t.setup)
      ? learn(state, { ...t, rir: planned.get(t.setup) }, db, now)
      : models[i];
  }
  function effort(parent, p, t) {
    const pick = el(parent, "select", null, "lift effort");
    pick.setAttribute("aria-label", "Planned effort");
    for (const [k, text] of Object.entries(efforts))
      pick.add(new Option(text, k));
    pick.value = planned.get(t.setup) ?? "";
    pick.onchange = () => {
      if (pick.value === "") planned.delete(t.setup);
      else planned.set(t.setup, +pick.value);
      forecast();
      $("forecast").querySelector(".effort").focus();
    };
    if (!planned.has(t.setup)) return;
    const size = dec(Math.abs(p.shift));
    note(
      parent,
      !p.rated
        ? "Your recent sets have no RPE, so this is the forecast at your usual effort."
        : +size
          ? "Your logged RPE moves this " +
            (p.shift > 0 ? "up " : "down ") +
            size +
            (size === "1" ? " rep" : " reps") +
            ". RPE is a feeling, so the range is wider."
          : "Your logged RPE already matches this effort.",
    );
  }
  function forecast() {
    const { ts, now } = current;
    const f = $("forecast"),
      t = ts[selected],
      p = model(selected);
    renew(f, t ? title(t) + (p?.n ?? t.n) : "");
    f.replaceChildren();
    if (!t) {
      el(f, "h3", "Build your baseline");
      note(
        f,
        "Record three comparable first sets with weight, setup, target RIR and stopping reason. Six unlock the load-based rule.",
      );
      button(f, "Log first set", startProbe, "border");
      return;
    }
    const picker = el(f, "select", null, "lift");
    picker.setAttribute("aria-label", "Forecast exercise");
    for (const [i, x] of ts.entries())
      picker.add(
        new Option(
          name(x) +
            (!fromHevy(x) && ts.filter((j) => j.move === x.move).length > 1
              ? " · " + desc(x) + " · " + x.setup + " · " + x.side
              : ""),
          i,
        ),
      );
    picker.value = selected;
    picker.onchange = () => {
      selected = +picker.value;
      forecast();
      $("forecast").querySelector("select").focus();
    };
    el(f, "span", desc(t), "setup");
    if (!p) {
      note(
        f,
        fromHevy(t)
          ? "Synced from " +
              plural(t.n, "workout") +
              ". A forecast needs three at this weight, or six with weights on both sides of it."
          : t.n +
              " of 3 comparable first sets logged. Repeat this setup to establish a baseline.",
      );
      if (!fromHevy(t)) button(f, "Repeat first set", () => addTarget(t));
      return;
    }
    const summary = el(f, "div", null, "prediction");
    const count = el(summary, "strong"),
      label = el(summary, "span"),
      range = el(summary, "span", null, "range");
    const base = el(f, "div", null, "line footnote");
    const status = el(base, "span");
    const point = p.forecast(now);
    chart(f, p, point, (record) => {
      status.textContent = record
        ? new Date(record.at).toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
            year: "numeric",
          })
        : point.method + " · " + p.n + " first sets";
      count.textContent = dec(record?.y ?? point.estimate);
      label.textContent = record ? "reps logged" : "reps next set";
      range.textContent = record
        ? dec(record.load / (t.unit === "lb" ? 0.45359237 : 1)) + " " + t.unit
        : point.band
          ? point.band.join("–") + " rep range"
          : "Range pending";
    });
    if (fromHevy(t)) {
      const later = ahead(current.state, t, point.estimate, now);
      if (later.length)
        note(
          f,
          "Then about " +
            later.map((n) => Math.round(n)).join(", ") +
            " on your next sets, if each goes as forecast.",
        ).className = "later";
      effort(f, p, t);
    }
    f.append(base);
    const b = button(
      base,
      "Details",
      () => $("forecastInfo").click(),
      "plain arrow",
    );
    b.append(icon("right"));
  }
  $("forecastInfo").onclick = () => {
    const t = current.ts[selected],
      p = model(selected);
    modal("First-set forecast");
    if (p) learnMore(t, p, content);
    note(
      content,
      "With six comparable sets, the estimator repeats your last result at the same weight. For a new weight within your range, it takes median reps from the three closest loads in your last six sets. With fewer sets, it uses the median at this weight. Rep ranges use past errors, including estimates at weights outside your previous range.",
    );
    if (t && fromHevy(t))
      note(
        content,
        "This uses the first work set of " +
          name(t) +
          " in each synced workout. Your logged RPE changes the forecast only when you plan a different effort. In tests on two public logs, adjusting for RPE every time made forecasts worse.",
      );
    const foot = el(content, "div", null, "foot");
    if (t) {
      if (p)
        button(
          foot,
          p.exact >= 3 ? "Lock a forecast" : "Preview a weight",
          () => plan({ ...t, rir: planned.get(t.setup) ?? t.rir }),
          "strong",
        );
      if (!fromHevy(t)) button(foot, "Log this setup", () => addTarget(t));
    }
    button(foot, "How it works", () => {
      $("sheet").close();
      location.hash = "model";
    });
  };

  // Common strength scale includes the full 10th–90th percentile band.
  function track(parent, f) {
    const at = (n) => ((n - 40) / 70) * 100;
    const bar = el(parent, "span", null, "track");
    bar.dataset.role = f.level;
    bar.setAttribute("aria-hidden", "true");
    const fill = el(bar, "i");
    fill.style.left = at(f.range[0]) + "%";
    fill.style.right = 100 - at(f.range[1]) + "%";
    el(bar, "b").style.left = at(f.estimate) + "%";
  }
  function recovered(f, box, side) {
    const card = el(box, "div", null, "recovered");
    if (side && side !== "both")
      el(card, "b", side === "left" ? "Left side" : "Right side");
    if (current.paused)
      return note(
        card,
        "Recovery is paused until you review the possible overlap above.",
      );
    if (!f)
      return note(
        card,
        "No logged work in the last 7 days. Studies of recovery stop there, so there is no estimate.",
      );
    const top = el(card, "div", null, "line");
    el(top, "strong", percent(f.estimate) + "%");
    el(top, "span", "recovered");
    el(top, "span", levels[f.level], "level").dataset.role = f.level;
    if (f.level === "partial")
      note(card, "Trainable · " + answer(f) + ". Neither outcome reaches 51% confidence.");
    track(card, f);
    const ends = el(card, "div", null, "line scale");
    el(ends, "span", "40% of normal strength");
    el(ends, "span", "110%");
    for (const [label, value] of [
      ["Estimated 80% range", interval(f)],
      ["Confidence in " + answer(f), confidence(f)],
    ]) {
      const r = el(card, "div", null, "line score");
      el(r, "span", label);
      el(r, "b", value);
    }
    const left = f.trainable ? 0 : wait(f);
    if (left)
      note(
        card,
        "First predicted Yes in about " +
          (left < 48
            ? Math.ceil(left) + (left <= 1 ? " hour." : " hours.")
            : Math.round(left / 24) + " days."),
      );
    const { item, row, role } = f.entry;
    note(
      card,
      (item.move ? name(item) : "Logged work") +
        ", " +
        age(row.at, current.now).toLowerCase() +
        (role === "secondary" ? " · assisting muscle" : ""),
    );
    if (f.kind !== "usual")
      note(card, "Limited evidence · confidence may be unreliable.");
    trajectory(card, f, el, select);
    const details = el(card, "details", null, "reason");
    el(details, "summary", "How this estimate works");
    note(
      details,
      "Yes means a greater than 50% chance of reaching at least " +
        ready +
        "% of normal strength. Confidence is an estimate from studies, not safety advice.",
    );
    note(
      details,
      {
        usual: "You trained this muscle in the four weeks before.",
        unfamiliar:
          "The previous logged session was over four weeks earlier. Missing workouts or easier sessions can make the estimate too low.",
        unknown:
          "The journal has no earlier session for this muscle. We give familiar and unfamiliar work equal weight.",
      }[f.kind],
    );
    if (f.hours < 24)
      note(
        details,
        "First day · values between 0 and 24 hours are interpolated.",
      );
    if (f.kind === "usual" && f.hours >= 24)
      note(
        details,
        "The 90% chance is a separate study estimate held constant after one day.",
      );
    if (role === "secondary")
      note(details, "Assisting muscles count as fully trained.");
    if (f.sessions.length > 1)
      note(
        details,
        "The workout with the lowest estimated chance of reaching the target determines this forecast. We do not add fatigue across workouts.",
      );
    note(
      details,
      "Most studies tested the chest, thighs or elbow flexors. All regions use shared curves. Training volume and effort do not change this estimate.",
    );
  }
  function regional(id, box, side) {
    const records = current.forecasts.regions[id] ?? [];
    if (side) recovered(current.forecasts[side][id], box, side);
    else if (!records.length) recovered(null, box);
    else for (const f of records) recovered(f, box, f.side);
    const probes = current.probes.get(id) || [];
    el(box, "b", "Data coverage · " + signal(probes));
    for (const p of probes)
      note(
        box,
        name(p.t) +
          " · " +
          p.t.side +
          " · " +
          dec(p.estimate) +
          " reps next set" +
          (p.band ? " (" + p.band.join("–") + ")" : " · range pending") +
          " at " +
          desc(p.t),
      );
    note(
      box,
      probes.length
        ? "These lifts involve this region. They forecast reps, not recovery."
        : "No matching primary lift with enough history.",
    );
  }
  function inspect(i, side) {
    $("tip").hidden = true;
    $("region").value = i;
    $("region").dispatchEvent(new Event("change"));
    modal(anatomy[i].name);
    el(
      content,
      "b",
      $("count").textContent + " · " + $("days").selectedOptions[0].text,
    );
    regional(anatomy[i].id, content, side);
    content.append(
      ...Array.from($("details").children, (n) => n.cloneNode(true)),
    );
    button(row(content), "Browse exercises", () => {
      $("sheet").close();
      $("filter").value = anatomy[i].id;
      $("search").value = "";
      location.hash = "exercises";
    });
  }
  function thumbnail(parent, g) {
    const thumb = el(parent, "span", null, "thumb");
    const art = $(g.front ? "frontArt" : "backArt");
    const path = art.querySelector('[data-region="' + g.id + '"]');
    const { x, y, width, height } = path.getBBox();
    const size = Math.max(width, height) * 1.76;
    const svg = document.createElementNS(art.namespaceURI, "svg");
    svg.setAttribute(
      "viewBox",
      [x + width / 2 - size / 2, y + height / 2 - size / 2, size, size].join(
        " ",
      ),
    );
    svg.setAttribute("aria-hidden", "true");
    svg.append(art.querySelector("image").cloneNode(), path.cloneNode());
    thumb.append(svg);
    return thumb;
  }
  // Least ready first. Muscles with no recent work have no estimate.
  function recoveries(parent, all = false) {
    const entries = moves
      .flatMap((g, j) =>
        (current.forecasts.regions[g.id] ?? []).map((f) => ({
          g,
          i: j + 1,
          f,
        })),
      )
      .sort((a, b) => a.f.chance - b.f.chance || a.f.hours - b.f.hours);
    const list = all ? entries : entries.slice(0, 4);
    renew(parent, list.map((r) => r.g.id + r.f.level).join());
    parent.replaceChildren();
    if (!list.length)
      return note(
        parent,
        current.paused
          ? "Paused until you review the possible overlap above."
          : "Log a workout to see how recovered each muscle is likely to be.",
      );
    const head = el(parent, "div", null, "recoveryHead");
    el(head, "span", "Recovered");
    el(head, "span", "Trainable");
    el(head, "span", "Confidence");
    for (const { g, i, f } of list) {
      const b = button(
        parent,
        null,
        () => inspect(i, f.side === "both" ? undefined : f.side),
        "regionLine recoveryLine",
      );
      b.dataset.region = g.id;
      thumbnail(b, g).dataset.role = f.level;
      const title = el(b, "span", null, "who");
      el(title, "b", g.name);
      el(
        title,
        "small",
        (f.side === "both" ? "" : f.side + " · ") + interval(f),
      );
      track(b, f);
      el(b, "span", percent(f.estimate) + "%", "sets");
      el(b, "span", answer(f), "verdict").dataset.role = f.level;
      el(b, "span", confidence(f), "when");
      b.append(icon("next"));
    }
  }
  $("allRecovery").onclick = () => {
    modal("Recovery now");
    note(
      content,
      "The range estimates strength relative to normal. Confidence is the estimated chance the Yes or No is correct. The target is at least " +
        ready +
        "% of normal strength. Muscles without work in the last 7 days are not listed.",
    );
    recoveries(el(content, "div"), true);
  };
  $("recoveryInfo").onclick = () => {
    location.hash = "model";
  };
  function ranking(parent, all = false) {
    const { range, now } = current;
    const entries = moves
      .map((g, j) => {
        const rows = range.groups[g.id] || [];
        return { g, rows, n: total(rows), i: j + 1 };
      })
      .sort(
        (a, b) =>
          b.n - a.n || (b.rows[0]?.row.at || 0) - (a.rows[0]?.row.at || 0),
      );
    renew(parent, entries.map((r) => r.g.id + r.n).join());
    parent.replaceChildren();
    for (const { g, n, i, rows } of all
      ? entries
      : entries.filter((r) => r.n).slice(0, 4)) {
      const b = button(parent, null, () => inspect(i), "regionLine");
      thumbnail(b, g);
      el(b, "b", g.name);
      const bars = el(b, "span", null, "bars");
      bars.dataset.role = rows[0]
        ? now - rows[0].row.at < hour * 24
          ? "day"
          : now - rows[0].row.at < hour * 48
            ? "two"
            : "week"
        : "none";
      for (let j = 0; j < 18; j++)
        el(
          bars,
          "i",
          null,
          j < Math.round((n / Math.max(1, entries[0].n)) * 18) ? "filled" : "",
        );
      el(b, "span", setText(n), "sets");
      el(b, "span", n ? age(rows[0].row.at, now) : "—", "when");
      b.append(icon("next"));
    }
    if (!parent.children.length)
      note(
        parent,
        "No mapped work in this window. Add an exercise or a muscle to see its load.",
      );
  }
  $("all").onclick = () => {
    modal("Muscle load");
    note(
      content,
      "Working sets involving each muscle. A compound exercise can count toward several regions.",
    );
    ranking(el(content, "div"), true);
  };
  $("profile").onclick = () => {
    modal("Training journal");
    note(
      content,
      current.mode === "sample"
        ? "Demo mode uses synthetic training history. Switch journals before recording personal results."
        : "Personal workouts stay in this browser. Use Settings to export a backup.",
    );
    button(
      content,
      $("mode").textContent,
      () => {
        $("sheet").close();
        $("mode").click();
      },
      "strong",
    );
    button(content, "Settings", () => $("settings").click());
  };
  $("simulate").onclick = () => {
    const { ts, models, now } = current;
    modal("Simulate workout");
    $("sheet").className = "simulation";
    note(
      content,
      "Preview planned work and the muscles involved. Your journal stays unchanged.",
    );
    const split = el(content, "div", null, "split"),
      controls = el(split, "div");
    const options = ts.map((t, i) => [i, title(t)]).filter(([i]) => models[i]);
    const target = options.length
      ? select(
          controls,
          "Reference exercise",
          Object.fromEntries(options),
          models[selected] ? selected : options[0][0],
        )
      : null;
    const items = [];
    const form = el(controls, "div"),
      actions = row(controls);
    const start = input(actions, "Start in hours", 0, "number");
    const test = input(actions, "Test in hours", 36, "number");
    const output = el(split, "div", null, "comparison");
    function add() {
      const t = ts[target?.value];
      const box = el(form, "div", null, "record");
      const move = select(
        box,
        "Exercise",
        Object.fromEntries(
          list
            .filter((m) => m.primary && m.unit === "reps")
            .map((m) => [m.id, m.name]),
        ),
        t?.move || 101,
      );
      const fields = row(box);
      const sets = input(fields, "Sets", 3, "number"),
        load = input(fields, "Weight", t?.load ?? 0, "number"),
        reps = input(fields, "Reps", 8, "number"),
        rir = input(fields, "Target RIR", 2, "number");
      const units = el(box, "p");
      const item = { box, move, sets, load, reps, rir, units };
      items.push(item);
      if (items.length > 1)
        button(
          box,
          "Remove",
          () => {
            items.splice(items.indexOf(item), 1);
            box.remove();
            update();
          },
          "weak risk",
        );
      move.onchange = () => {
        load.value = +move.value === t?.move ? t.load : 0;
        update();
      };
    }
    function update() {
      const t = ts[target?.value],
        p = models[target?.value],
        proposal = [];
      output.replaceChildren();
      const valid = (field, min, max, integer = true) =>
        field.value !== "" &&
        field.valueAsNumber >= min &&
        field.valueAsNumber <= max &&
        (!integer || Number.isInteger(field.valueAsNumber));
      if (!valid(start, 0, 71) || !valid(test, +start.value + 1, 72))
        return note(
          output,
          "Choose whole hours with a test after the workout, within 72 hours.",
        );
      for (const r of items) {
        const move = +r.move.value,
          same = move === t?.move;
        r.units.textContent = same
          ? "Using " + t.unit + " " + t.basis + " · " + t.setup + " · " + t.side
          : t
            ? "Sets contribute to the involvement preview."
            : "Set counts show added muscle involvement.";
        r.load.parentElement.hidden =
          r.reps.parentElement.hidden =
          r.rir.parentElement.hidden =
            !same;
        if (
          !valid(r.sets, 1, 100) ||
          (same &&
            (!valid(r.load, 0, 100000, false) ||
              !valid(r.reps, 1, 1000) ||
              !valid(r.rir, 0, 10, false)))
        )
          return note(
            output,
            "Enter 1–100 sets, a nonnegative load, 1–1,000 reps and 0–10 RIR.",
          );
        proposal.push({
          ...(same ? t : {}),
          move,
          sets: Array.from({ length: +r.sets.value }, () => ({
            kind: "normal",
            load: +r.load.value,
            reps: +r.reps.value,
            rir: +r.rir.value,
          })),
        });
      }
      const plan = [{ at: now + hour * +start.value, items: proposal }];
      const at = now + hour * +test.value;
      if (p) {
        const base = p.forecast(at);
        const same = proposal
          .filter((item) => item.move === t.move)
          .flatMap((item) => item.sets);
        const reps = same.reduce((v, s) => v + s.reps, 0);
        const volume = same.reduce((v, s) => v + s.load * s.reps, 0);
        el(
          output,
          "h3",
          same.length
            ? volume.toLocaleString("en-US") + " " + t.unit + " × reps"
            : "Planned session",
        );
        if (same.length)
          note(output, name(t) + " · " + reps + " planned reps · " + t.basis);
        const line = el(output, "div", null, "line score");
        el(line, "b", "Personal baseline");
        el(line, "span", dec(base.estimate) + " reps");
        note(output, desc(t) + " · " + name(t));
        note(
          output,
          "From +" +
            start.value +
            "h to +" +
            test.value +
            "h · " +
            (test.value - start.value) +
            " hours apart. The effect on later reps is unknown.",
        );
      } else
        note(output, "No baseline yet. Showing proposed involvement only.");
      el(output, "h3", "Added involvement");
      note(
        output,
        "At test time · recovery without this plan. The effect of added sets on strength is unknown.",
      );
      for (const [id, entries] of Object.entries(
        project(plan, db, now, at).groups,
      )) {
        const line = el(output, "div", null, "line score");
        el(line, "span", area(id));
        el(line, "b", "+" + setText(total(entries)));
        for (const f of current.forecasts.regions[id] ?? []) {
          const next = projectRecovery(f.sessions, +test.value);
          if (next)
            note(
              output,
              (f.side === "both" ? "" : f.side + " · ") +
                percent(next.estimate) +
                "% recovered · " +
                answer(next) +
                " · " +
                confidence(next) +
                " confidence",
            );
        }
      }
    }
    button(actions, "Add exercise", () => {
      add();
      update();
      const { box, move } = items.at(-1);
      enter(box);
      move.focus();
    });
    if (target)
      target.onchange = () => {
        items.length = 0;
        form.replaceChildren();
        add();
        update();
      };
    content.oninput = update;
    add();
    update();
  };
  function render({
    forecasts,
    state,
    range,
    now,
    mode,
    active,
    visible,
    pending,
  }) {
    const previous = current?.mode === mode ? current.ts[selected] : null;
    const ts = targets(state, now).filter((t) => fromHevy(t) || db.has(t.move));
    selected = Math.max(
      0,
      ts.findIndex((t) => previous && title(t) === title(previous)),
    );
    const models = ts.map((t) => learn(state, t, db, now));
    const probes = new Map();
    ts.forEach((t, i) => {
      const p = models[i];
      if (!p) return;
      for (const id of db.get(t.move)?.primary || []) {
        if (!probes.has(id)) probes.set(id, []);
        probes.get(id).push({ ...p.forecast(now), n: p.n, t });
      }
    });
    const paused = pending.length > 0;
    current = {
      ts,
      models,
      now,
      range,
      probes,
      state,
      mode,
      paused,
      visible,
      forecasts,
    };
    $("status").textContent = mode === "sample" ? "Demo journal" : "My journal";
    const today = $("today");
    today.replaceChildren(
      icon("calendar"),
      new Date(now).toLocaleDateString("en-US", {
        weekday: "long",
        month: "long",
        day: "numeric",
        year: "numeric",
      }),
    );
    if (mode === "sample") el(today, "span", "Synthetic data");
    $("probe").replaceChildren();
    regional(anatomy[active].id, $("probe"));
    ranking($("ranking"));
    recoveries($("recovery"));
    forecast();
    const accuracy = $("accuracy");
    accuracy.replaceChildren();
    note(
      accuracy,
      "Checks use earlier records available at each first set. Locked forecasts preserve the original estimate.",
    );
    if (!models.some(Boolean))
      note(
        accuracy,
        "No eligible targets yet. Add three matching first sets to start.",
      );
    models.forEach((p, i) => {
      if (p) learnMore(ts[i], p, el(accuracy, "div", null, "record"));
    });
    return known;
  }
  // What the map knows about one side of a muscle.
  const known = (id, side) =>
    signal(
      (current.probes.get(id) || []).filter(
        (p) => p.t.side === "both" || p.t.side === side,
      ),
    );
  const tip = $("tip");
  function onMap(id, side) {
    const f = current.forecasts[side][id];
    if (!f) return levels.none;
    return (
      percent(f.estimate) +
      "% recovered · " +
      answer(f) +
      " · " +
      confidence(f) +
      " confidence"
    );
  }
  for (const path of $("atlas").querySelectorAll("path")) {
    path.onpointermove = (e) => {
      if (e.pointerType === "touch" || $("sheet").open) return;
      const rect = $("stage").getBoundingClientRect(),
        id = path.dataset.region,
        side = path.dataset.side === "L" ? "left" : "right";
      tip.hidden = false;
      const entries = current.range.groups[id] || [];
      tip.textContent =
        area(id) +
        " · " +
        ($("metric").value === "Recovery now"
          ? onMap(id, side)
          : $("metric").value === "Data coverage"
            ? known(id, side)
            : setText(total(entries)));
      tip.style.left =
        Math.min(rect.width - tip.offsetWidth - 5, e.clientX - rect.left + 12) +
        "px";
      tip.style.top = Math.max(0, e.clientY - rect.top - 42) + "px";
    };
    path.onpointerleave = () => (tip.hidden = true);
  }
  return { render, inspect };
}
