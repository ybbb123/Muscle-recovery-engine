import { still } from "./feedback.js";
import { icon } from "./icons.js";

// Switching fades the whole page at once. Without this each card, border and
// label would cross over at its own speed.
function choose(next) {
  if (!document.startViewTransition || still()) return theme.set(next);
  document.documentElement.classList.add("repaint");
  document
    .startViewTransition(() => theme.set(next))
    .finished.finally(() =>
      document.documentElement.classList.remove("repaint"),
    );
}

const quick = document.getElementById("theme");
function label() {
  const other = theme.mode === "dark" ? "light" : "dark";
  quick.replaceChildren(icon(other === "dark" ? "moon" : "sun"));
  quick.setAttribute("aria-label", `Switch to ${other} mode`);
  quick.title = `Switch to ${other} mode`;
}
quick.onclick = () => choose(theme.mode === "dark" ? "light" : "dark");
addEventListener("themechange", label);
label();

// The full choice, for Settings.
export function appearance(line) {
  const group = document.createElement("div");
  group.className = "segments";
  group.setAttribute("role", "group");
  group.setAttribute("aria-label", "Appearance");
  for (const [value, name] of [
    ["device", "Device"],
    ["light", "Light"],
    ["dark", "Dark"],
  ]) {
    const option = document.createElement("button");
    option.textContent = name;
    option.dataset.value = value;
    option.onclick = () => choose(value);
    group.append(option);
  }
  const mark = () => {
    if (!group.isConnected) return removeEventListener("themechange", mark);
    for (const option of group.children)
      option.setAttribute(
        "aria-pressed",
        option.dataset.value === theme.choice,
      );
  };
  line.append(group);
  addEventListener("themechange", mark);
  mark();
}
