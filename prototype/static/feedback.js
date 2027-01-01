import { icon } from "./icons.js";

// Shared interaction feedback. Motion confirms a change, so nothing here may
// delay one: the page always updates first and the animation follows.
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const ease = "cubic-bezier(0.2, 0.8, 0.2, 1)";
const box = document.getElementById("saved");

// iOS Safari applies :active only once the page listens for touches.
document.addEventListener("touchstart", () => {}, { passive: true });

export const still = () => calm.matches;
function play(node, frames, duration = 220) {
  if (!still()) node.animate(frames, { duration, easing: ease });
}
export const enter = (node) =>
  play(node, [{ opacity: 0, transform: "translateY(8px)" }, {}]);
export const shake = (node) =>
  play(
    node,
    [0, -5, 4, -2, 0].map((x) => ({ transform: `translateX(${x}px)` })),
    280,
  );

// Rebuild a list, then slide kept entries from their old places and raise new
// ones. Entries carry data-key. An empty or hidden list updates plainly.
export function reflow(root, build) {
  const entries = () => [...root.querySelectorAll("[data-key]")];
  const top = (n) => n.getBoundingClientRect().top;
  const shown = root.getClientRects().length > 0;
  const old = new Map(
    shown ? entries().map((n) => [n.dataset.key, top(n)]) : [],
  );
  build();
  if (!old.size || still()) return;
  const moved = new Map();
  for (const n of entries())
    moved.set(
      n,
      old.has(n.dataset.key) ? old.get(n.dataset.key) - top(n) : null,
    );
  for (const [n, y] of moved) {
    const outer = n.parentElement.closest("[data-key]");
    // A nested entry already travels with the one around it.
    const carried = moved.get(outer);
    if (y === null) {
      if (carried !== null) enter(n);
    } else {
      const own = y - (carried ?? 0);
      if (Math.abs(own) > 1)
        play(n, [{ transform: `translateY(${own}px)` }, {}]);
    }
  }
}

let timer;
export function toast(text, kind = "done") {
  clearTimeout(timer);
  box.replaceChildren(icon(kind === "done" ? "check" : "info"), text);
  box.dataset.kind = kind;
  box.classList.remove("leaving");
  play(box, [{ opacity: 0, transform: "translateY(12px) scale(0.97)" }, {}]);
  timer = setTimeout(() => {
    box.classList.add("leaving");
    timer = setTimeout(() => box.replaceChildren(), still() ? 0 : 180);
  }, 5600);
}

// A message from the last screen would sit blurred behind a new dialog.
export function clearToast() {
  clearTimeout(timer);
  box.replaceChildren();
}

// In-app replacement for confirm(). Resolves to true only on the named action.
const sheet = document.createElement("dialog");
sheet.id = "ask";
sheet.setAttribute("role", "alertdialog");
sheet.setAttribute("aria-labelledby", "askTitle");
sheet.setAttribute("aria-describedby", "askText");
const heading = document.createElement("h2"),
  text = document.createElement("p"),
  actions = document.createElement("div"),
  cancel = document.createElement("button"),
  go = document.createElement("button");
heading.id = "askTitle";
text.id = "askText";
actions.className = "row";
cancel.autofocus = true;
go.className = "strong";
actions.append(cancel, go);
sheet.append(heading, text, actions);
document.body.append(sheet);
export function ask(title, detail, action, stay = "Cancel") {
  heading.textContent = title;
  text.textContent = detail;
  go.textContent = action;
  cancel.textContent = stay;
  sheet.returnValue = "";
  sheet.showModal();
  return new Promise((resolve) => {
    cancel.onclick = () => sheet.close();
    go.onclick = () => sheet.close("go");
    sheet.onclose = () => resolve(sheet.returnValue === "go");
  });
}

// Slide one highlight between the options of a segmented control.
export function segmented(group) {
  const place = () => {
    const on = group.querySelector('[aria-pressed="true"]');
    if (!on?.offsetWidth) return;
    group.style.setProperty("--x", on.offsetLeft + "px");
    group.style.setProperty("--w", on.offsetWidth + "px");
    if (!group.classList.contains("sliding")) {
      group.getBoundingClientRect();
      group.classList.add("sliding");
    }
  };
  const sizes = new ResizeObserver(place);
  for (const n of [group, ...group.children]) sizes.observe(n);
  return place;
}
