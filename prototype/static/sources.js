// The Sources page. Data comes from prototype/sources.py.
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
  data: ["Datasets", "Open study data we tested or reviewed."],
  logs: [
    "Training logs",
    "Public workout logs, one presumed lifter each. Some state no licence, so check before reusing them.",
  ],
  code: ["Open-source projects", "Software we use or reviewed."],
  ours: ["Our own results", "What this project found, with the full numbers."],
};
export const uses = {
  fit: "In the engine",
  test: "Used in tests",
  read: "Background",
  out: "Not used",
  own: "Our work",
};
const glyphs = { data: "table", logs: "table", code: "code" };

export function find(list, text, topic, use) {
  const words = text.toLowerCase().trim().split(/\s+/);
  return list.filter((s) => {
    const all = [s.title, s.by, s.where, s.year, s.note]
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
    const name = s.abstract
      ? "Read summary"
      : s.doi || /pmc\.ncbi|doi\.org|arxiv/.test(s.url)
        ? "Read paper"
        : "Open page";
    link(box, name, s.url, "open");
    if (s.pdf) link(box, "Download PDF", s.pdf, "download");
    if (s.data) link(box, s.data[0], s.data[1], "table");
  }
  function preview(s) {
    modal(s.title);
    note(content, detail(s));
    links(content, s);
    const image = el(content, "img", null, "sourcePage");
    image.src = "/" + s.preview;
    image.alt = "First page of the paper";
    note(content, "First page, unchanged, shared under " + s.licence + ".");
  }
  function card(parent, s) {
    const item = el(parent, "article", null, "source");
    if (s.preview) {
      const open = el(item, "button", null, "sourceThumb");
      open.setAttribute("aria-label", "Preview " + s.title);
      open.onclick = () => preview(s);
      const image = el(open, "img");
      image.loading = "lazy";
      image.alt = "";
      image.src = "/" + s.preview;
    } else
      el(item, "div", null, "sourceThumb").append(
        icon(glyphs[s.topic] || "paper"),
      );
    const body = el(item, "div");
    el(body, "h3", s.title);
    el(body, "div", detail(s), "sourceBy");
    if (s.retracted) el(body, "b", "Retracted", "sourceAlert");
    note(body, s.note);
    const tags = el(body, "div", null, "sourceTags");
    el(tags, "span", uses[s.use]).dataset.use = s.use;
    if (s.licence) el(tags, "span", s.licence);
    links(body, s);
  }
  function show() {
    const found = find(
      list,
      $("sourceSearch").value,
      $("sourceTopic").value,
      $("sourceUse").value,
    );
    $("sourceCount").textContent =
      found.length + (found.length === 1 ? " source" : " sources");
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
  $("sourceUse").onchange = show;
  show();
}
