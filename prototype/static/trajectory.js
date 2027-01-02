// Future strength for the existing journal, assuming no further training.
import { projectRecovery, shown } from "./recovery.js";
import { still } from "./feedback.js";

// Avoid rounding a sub-threshold median up to the target.
export const percent = (n) =>
  n < 90 && n >= 89.5 ? (n >= 89.95 ? "<90" : n.toFixed(1)) : Math.round(n);
export const confidence = (f) => {
  const n = f.confidence * 100;
  return (n > 50 && n < 50.5 ? "<51" : Math.round(n)) + "%";
};
export const answer = (f) =>
  f.trainable === null ? "Even odds" : f.trainable ? "Yes" : "No";
export const interval = (f) => f.range.map(Math.round).join("–") + "%";

export function trajectory(card, f, el, select) {
  const remaining = Math.floor(
    shown - Math.min(...f.sessions.map((s) => s.hours)),
  );
  if (remaining < 1) return;
  const box = el(card, "div", null, "trajectory");
  const header = el(box, "div", null, "line");
  el(header, "b", "Strength outlook");
  const time = el(header, "span");
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 340 104");
  svg.setAttribute("aria-hidden", "true");
  box.append(svg);
  const draw = (type, attrs) => {
    const n = document.createElementNS(svg.namespaceURI, type);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    svg.append(n);
    return n;
  };
  const slider = el(box, "input");
  slider.type = "range";
  slider.min = 0;
  slider.max = remaining;
  slider.value = 0;
  slider.setAttribute("aria-label", "Hours from now without further training");
  const scale = el(box, "div", null, "line horizon");
  el(scale, "span", "Now");
  el(scale, "span", "+" + remaining + "h");
  const result = el(box, "output");
  el(
    box,
    "p",
    "Without further training. Shading shows the 80% range. The dashed line marks the 90% target.",
  );
  let context;
  if (f.sessions.some((s) => s.kind === "unknown")) {
    context = select(
      box,
      "Prior four weeks · preview only",
      {
        unknown: "Training history unknown",
        usual: "Trained this muscle",
        unfamiliar: "Did not train this muscle",
      },
      "unknown",
    );
    context.onchange = render;
  }
  function render() {
    const sessions = f.sessions.map((s) =>
      s.kind === "unknown" && context ? { ...s, kind: context.value } : s,
    );
    const points = Array.from({ length: remaining + 1 }, (_, h) =>
      projectRecovery(sessions, h),
    );
    const x = (i) => 5 + (330 * i) / remaining;
    const y = (n) => 98 - (n - 40) * 1.3;
    const coords = (fn) => points.map((p, i) => x(i) + "," + y(fn(p)));
    svg.replaceChildren();
    draw("polygon", {
      points: [
        ...coords((p) => p.range[0]),
        ...coords((p) => p.range[1]).reverse(),
      ].join(" "),
      fill: "var(--good)",
      opacity: 0.14,
    });
    draw("line", {
      x1: 5,
      x2: 335,
      y1: y(90),
      y2: y(90),
      stroke: "var(--muted)",
      "stroke-dasharray": "4 4",
    });
    const line = draw("polyline", {
      points: coords((p) => p.estimate).join(" "),
      stroke: "var(--good)",
      "stroke-width": 2.5,
      fill: "none",
      pathLength: 1,
    });
    if (!still())
      line.animate([{ strokeDasharray: "0 1" }, { strokeDasharray: "1 1" }], {
        duration: 420,
        easing: "ease-out",
      });
    const marker = draw("circle", {
      r: 4,
      fill: "var(--ink)",
      stroke: "var(--card)",
      "stroke-width": 2,
    });
    slider.oninput = () => {
      const h = +slider.value,
        p = points[h];
      marker.setAttribute("cx", x(h));
      marker.setAttribute("cy", y(p.estimate));
      time.textContent = h ? "+" + h + "h" : "Now";
      result.textContent =
        percent(p.estimate) +
        "% (" +
        interval(p) +
        ") · " +
        answer(p) +
        " · " +
        confidence(p) +
        " confidence";
      slider.setAttribute(
        "aria-valuetext",
        time.textContent + " · " + result.textContent,
      );
    };
    slider.oninput();
  }
  render();
}
