// Ordered from No to Even odds to Yes. The same colours show the three
// baseline states in Data coverage. Involvement uses its own exercise colours.
export const palettes = {
  Mint: ["#F87171", "#FBBF24", "#34D399"],
  Meadow: ["#E97670", "#EAB653", "#59BB8B"],
  Peach: ["#F38A78", "#F4B469", "#68C6A3"],
  Honey: ["#DB6565", "#E7AD38", "#2EAA81"],
  Fern: ["#E97969", "#DDB34D", "#72B474"],
  Rose: ["#E46F86", "#F1BD64", "#43B79F"],
  Apricot: ["#ED8065", "#F0A155", "#49B68B"],
  Lemon: ["#ED7474", "#EACD55", "#66BD88"],
  Lagoon: ["#DB6973", "#ECAE57", "#37ADA1"],
  Melon: ["#F58C8C", "#F5C562", "#75CBA1"],
};
const warm = {
  Flame: ["#ffd5ad", "#ff9a56", "#ff5428"],
  Coral: ["#ffc9b9", "#ff8771", "#fa354a"],
  Mango: ["#ffe69a", "#ffb51c", "#ff7100"],
  Poppy: ["#ffb99e", "#ff683b", "#d91e17"],
  Sunset: ["#ffdc85", "#ff8842", "#ed285b"],
};
const defaultPalette = "Meadow";
const choices = { ...palettes, ...warm };
const roles = ["wait", "partial", "ready"];

export function paintMap() {
  const saved = localStorage.formaMap;
  const name = Object.hasOwn(choices, saved) ? saved : defaultPalette;
  choices[name].forEach((color, i) =>
    document.documentElement.style.setProperty("--map-" + roles[i], color),
  );
  return name;
}

// Reuse the live map geometry, including its left/right transforms. These
// standalone copies have no event handlers, forecast data or journal writes.
function example(face, history) {
  const art = document.getElementById(face + "Art").cloneNode(true);
  art.removeAttribute("transform");
  art.removeAttribute("id");
  const svg = document.createElementNS(art.namespaceURI, "svg");
  svg.setAttribute("viewBox", "0 0 887 1774");
  svg.setAttribute("aria-hidden", "true");
  for (const path of art.querySelectorAll("path")) {
    const id = path.dataset.region;
    const i = /pectoralis|triceps|upper_back|hamstrings/.test(id) ? 0
      : /deltoid|abdominis|obliques|trapezius|gluteus/.test(id) ? 1 : 2;
    path.removeAttribute("class");
    path.dataset.role = history ? ["above", "missing", "uncertain"][i] : roles[i];
  }
  svg.append(art);
  return svg;
}

export function colourSettings(content, el, button) {
  const box = el(content, "fieldset", null, "colourSettings");
  el(box, "legend", "Map colours");
  const samples = el(box, "div", null, "mapSamples");
  let face = "front";
  const figures = ["Recovery now", "Data coverage"].map((title, i) => {
    const cell = el(samples, "div");
    el(cell, "b", title);
    const figure = el(cell, "div");
    figure.append(example(face, i === 1));
    return figure;
  });
  const tools = el(box, "div", null, "sampleTools");
  el(tools, "span", "Examples · All three states");
  const flip = button(tools, "Show back", () => {
    face = face === "front" ? "back" : "front";
    figures.forEach((figure, i) => figure.replaceChildren(example(face, i === 1)));
    flip.textContent = face === "front" ? "Show back" : "Show front";
  }, "plain");
  for (const [role, title, description, history] of [
    ["ready", "Recovered", "Ready to train", "Established"],
    ["partial", "Borderline", "Under 51% confidence", "Early"],
    ["wait", "Not recovered", "Needs more recovery", "No baseline"],
  ]) {
    const line = el(box, "div", null, "sampleKey");
    line.dataset.role = role;
    const label = el(line, "div");
    el(label, "b", title);
    el(label, "small", description);
    el(line, "span", history).dataset.role = role === "wait" ? "missing" : role;
  }
  const selected = paintMap();
  function grid(parent, options) {
    const list = el(parent, "div", null, "mapColors");
    for (const [name, colors] of Object.entries(options)) {
      const option = button(list, name, () => {
        if (name === defaultPalette) localStorage.removeItem("formaMap");
        else localStorage.formaMap = name;
        paintMap();
        for (const b of box.querySelectorAll(".mapColors button"))
          b.setAttribute("aria-pressed", b === option);
      }, "border");
      option.setAttribute("aria-pressed", name === selected);
      const swatch = el(option, "span");
      for (const color of colors) el(swatch, "i").style.background = color;
    }
  }
  grid(box, palettes);
  const more = el(box, "details");
  el(more, "summary", "Warm palettes");
  more.open = Object.hasOwn(warm, selected);
  grid(more, warm);
}
