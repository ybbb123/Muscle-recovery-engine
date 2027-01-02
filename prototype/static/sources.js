// The Sources page. Data comes from prototype/sources.py.
import { graph, network, short } from "./graph.js";
import { icon } from "./icons.js";

export const topics = {
  sets: ["Reps from set to set", "How many reps people lose as sets go on."],
  days: ["Recovery between days", "Strength in the days after training."],
  effort: ["Effort and reps in reserve", "How close to failure a set is."],
  damage: [
    "Muscle damage",
    "What happens in the muscle, and how it is measured.",
  ],
  food: ["Sleep and food", "Not used in forecasts."],
  models: ["Fatigue and recovery models", "The maths we considered."],
  moves: ["Exercises and anatomy", "Which muscles a lift works."],
  data: ["Datasets", "Repository records and study data. Check file licences before reuse."],
  logs: [
    "Training logs",
    "Public workout logs, one presumed lifter each. Some state no licence, so check before reusing them.",
  ],
  code: ["Open-source projects", "Software we use or reviewed."],
  ours: ["Our own results", "What this project found, with the full numbers."],
  new: ["Just added", "Linked from our documents and not sorted yet."],
};
export const uses = {
  fit: "In the engine",
  test: "Used in tests",
  read: "Background",
  out: "Not used",
  own: "Our work",
};


export function find(list, text, topic, use) {
  const words = text.toLowerCase().trim().split(/\s+/);
  return list.filter((s) => {
    const all = [s.title, s.by, s.where, s.year, s.note, s.id, s.doi, s.audit, ...(s.screens ?? [])]
      .join(" ")
      .toLowerCase();
    return (
      (!topic || s.topic === topic) &&
      (!use || s.use === use) &&
      words.every((w) => all.includes(w))
    );
  });
}

export async function sources({ el, note, modal, content }) {
  const $ = (id) => document.getElementById(id);
  const response = await fetch("/sources.json");
  if (!response.ok) throw Error("Sources unavailable");
  const list = await response.json();
  const net = network(list, topics, await (await fetch("/links.json")).json());
  for (const [id, [name]] of Object.entries(topics))
    $("sourceTopic").add(new Option(name, id));
  for (const [id, name] of Object.entries(uses))
    $("sourceUse").add(new Option(name, id));

  const detail = (s) => [s.by, s.where, s.year].filter(Boolean).join(" · ");
  function link(parent, text, url, glyph) {
    const a = el(parent, "a", null, "sourceLink");
    a.href = url;
    a.target = "_blank";
    a.rel = "noreferrer";
    a.append(icon(glyph), text);
    a.setAttribute("aria-label", text + " (opens in a new tab)");
  }
  function links(parent, s) {
    const box = el(parent, "div", null, "sourceLinks");
    const name = s.topic === "data" ? "Open dataset" : s.abstract
      ? "Read summary"
      : s.doi || /pmc\.ncbi|doi\.org|arxiv/.test(s.url)
        ? "Read paper"
        : "Open page";
    link(box, name, s.url, "open");
    if (s.article) link(box, "Full text", s.article, "open");
    if (s.pdf) link(box, "Download PDF", s.pdf, "download");
    if (s.data) link(box, s.data[0], s.data[1], "table");
  }
  function preview(s) {
    modal(s.title);
    note(content, detail(s));
    links(content, s);
    note(content, s.note);
    if (s.retracted) el(content, "b", "Retracted", "sourceAlert");
    artwork(content, s, true);
  }
  function artwork(parent, s, large) {
    const box = el(parent, "div", null, large ? "sourcePage" : "sourceMini");
    function cover() {
      box.replaceChildren();
      box.classList.add("citationCover");
      el(box, "span", "Citation");
      el(box, "strong", s.title);
      el(box, "small", [s.by, s.year].filter(Boolean).join(" · ") || topics[s.topic][0]);
      if (large) note(parent, "Citation preview only. Use the source link to open the original.");
    }
    if (!s.preview) return cover();
    const image = el(box, "img");
    image.alt = large ? "First page of the paper" : "";
    if (!large) image.loading = "lazy";
    image.onerror = cover;
    if (large) image.onload = () =>
      note(parent, "First page, unchanged, shared under " + s.licence + ".");
    image.src = "/" + s.preview;
  }
  function card(parent, s) {
    const item = el(parent, "article", null, "source");
    const thumb = el(item, "button", null, "sourceThumb");
    thumb.setAttribute("aria-label", "Preview " + s.title);
    thumb.onclick = () => preview(s);
    artwork(thumb, s, false);
    const body = el(item, "div");
    el(body, "h3", s.title);
    el(body, "div", detail(s), "sourceBy");
    if (s.retracted) el(body, "b", "Retracted", "sourceAlert");
    note(body, s.note);
    const tags = el(body, "div", null, "sourceTags");
    el(tags, "span", uses[s.use]).dataset.use = s.use;
    for (const screen of s.screens ?? []) el(tags, "span", screen);
    if (s.audit) el(tags, "span", s.audit);
    if (s.licence) el(tags, "span", s.licence);
    links(body, s);
    const near = net.byId.get(s.id).near.size - 1;
    if (!near) return;
    const open = el(body.lastChild, "button", null, "sourceLink plain");
    open.append(icon("graph"), near + (near === 1 ? " link" : " links"));
    open.setAttribute("aria-label", open.textContent + " in the graph");
    open.onclick = () => {
      map.pick(net.byId.get(s.id), true);
      $("sourceGraph").scrollIntoView({ block: "center" });
    };
  }

  const box = $("sourceGraph"),
    info = box.querySelector(".graphInfo"),
    key = box.querySelector(".graphKey");
  for (const [id, name] of Object.entries(uses))
    el(key, "span", name).dataset.use = id;
  /** What the selected point is, and everything it is joined to. */
  function explain(node) {
    info.replaceChildren();
    info.scrollTop = 0;
    if (!node) {
      el(info, "h3", "How the sources connect");
      note(
        info,
        "Pick a dot to see what it links to. Lines join papers that cite each other, and our results to the sources they link to. Rings are topics.",
      );
      return;
    }
    const s = node.source;
    el(info, "h3", s ? s.title : node.name);
    if (s) {
      el(info, "div", detail(s), "sourceBy");
      if (s.retracted) el(info, "b", "Retracted", "sourceAlert");
      if (s.audit) note(info, s.audit);
      note(info, s.note);
      links(info, s);
      {
        const open = el(info, "button", s.preview ? "Preview first page" : "Preview citation", "border");
        open.onclick = () => preview(s);
      }
    } else note(info, topics[node.hub][1]);
    const joined = (from, to, kind) =>
      net.lines
        .filter((l) => l[from] === node && (kind ? l.kind === kind : l.hub))
        .map((l) => l[to]);
    const groups = s
      ? [
          ["Links to", joined("a", "b", "uses")],
          ["In our results", joined("b", "a", "uses")],
          ["Cites", joined("a", "b", "cites")],
          ["Cited by", joined("b", "a", "cites")],
          ["Topic", joined("b", "a")],
        ]
      : [["Sources", joined("a", "b")]];
    for (const [name, found] of groups) {
      if (!found.length) continue;
      el(info, "h4", name + (found.length > 1 ? " · " + found.length : ""));
      const row = el(info, "div", null, "graphNear");
      for (const n of found) {
        const go = el(row, "button", n.source ? short(n.source) : n.name);
        go.title = n.source ? n.source.title : n.name;
        if (n.source) go.dataset.use = n.source.use;
        go.onclick = () => map.pick(n, true);
      }
    }
  }
  const map = graph({
    box,
    canvas: box.querySelector("canvas"),
    net,
    onpick: explain,
  });
  explain(null);
  function full(on) {
    box.classList.toggle("full", on);
    document.body.style.overflow = on ? "hidden" : "";
    const b = box.querySelector('[data-graph="full"]');
    b.setAttribute("aria-pressed", on);
    b.setAttribute("aria-label", on ? "Leave full screen" : "Full screen");
  }
  for (const b of box.querySelectorAll("[data-graph]"))
    b.onclick = () =>
      ({
        in: () => map.zoom(1.4),
        out: () => map.zoom(1 / 1.4),
        reset: map.reset,
        full: () => full(!box.classList.contains("full")),
      })[b.dataset.graph]();
  addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !document.querySelector("dialog[open]"))
      full(false);
  });
  addEventListener("hashchange", () => full(false));

  function show() {
    const screen = $("sourceScreen").value;
    const found = find(
      screen ? list.filter(s => s.screens?.includes(screen)) : list,
      $("sourceSearch").value,
      $("sourceTopic").value,
      $("sourceUse").value,
    );
    $("sourceCount").textContent =
      found.length + (found.length === 1 ? " source" : " sources");
    map.show(found.length === list.length ? null : found);
    const box = $("sourceList");
    box.replaceChildren();
    for (const [id, [name, about]] of Object.entries(topics)) {
      // Most used first, then papers with a page to preview.
      const order = (s) =>
        Object.keys(uses).indexOf(s.use) * 2 + (s.preview ? 0 : 1);
      const group = found
        .filter((s) => s.topic === id)
        .sort((a, b) => order(a) - order(b));
      if (!group.length) continue;
      el(box, "h2", name);
      note(box, about);
      const grid = el(box, "div", null, "sourceGrid");
      for (const s of group) card(grid, s);
    }
    if (!found.length) note(box, "Nothing matches. Try fewer words.");
  }
  $("sourceSearch").oninput = show;
  $("sourceTopic").onchange = show;
  $("sourceScreen").onchange = show;
  $("sourceUse").onchange = show;
  show();
}
