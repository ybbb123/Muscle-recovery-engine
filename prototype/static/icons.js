const paths = {
  overview: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  log: "M6 4H4v16h16V4h-2 M8 3h8v4H8z M8 11h8m-8 4h5",
  bar: "M2 10v4M5 7v10M8 5v14M8 12h8m0-7v14m3-12v10m3-7v4",
  pulse: "M2 12h5l3-9 4 18 3-9h5",
  settings:
    "M9.5 3l.6-1h3.8l.9 2.7 2.3 1.4 2.8-.6 1.8 3.2-1.9 2.1v2.5l1.9 2.2-1.8 3.1-2.8-.5-2.3 1.2-.9 2.7h-3.8l-.9-2.7-2.3-1.2-2.8.5-1.8-3.1 1.9-2.2v-2.5L2.3 8.7l1.8-3.2 2.8.6 2.3-1.4z M15.5 12a3.5 3.5 0 1 1-7 0 3.5 3.5 0 1 1 7 0",
  user: "M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M5 21v-1a7 5 0 0 1 14 0v1",
  down: "m6 9 6 6 6-6",
  right: "M4 12h16m-6-6 6 6-6 6",
  next: "m9 6 6 6-6 6",
  simulate: "M3 7h5m4 0h9M8 4h4v6H8zM3 17h10m4 0h4m-8-3h4v6h-4z",
  plus: "M5 12h14M12 5v14",
  close: "m6 6 12 12M6 18 18 6",
  expand: "M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5",
  info: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M12 11v5m0-9v.3",
  sun: "M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M12 2.5v2m0 15v2M2.5 12h2m15 0h2M5.3 5.3l1.4 1.4m10.6 10.6 1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4",
  moon: "M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z",
  calendar: "M4 5h16v16H4z M8 3v4m8-4v4M4 10h16",
  play: "M8 5v14l11-7z",
  minus: "M5 12h14",
  reset: "M4 4v6h6M4.6 10a8 8 0 1 1-.4 4",
  graph:
    "M8 6a2 2 0 1 1-4 0 2 2 0 1 1 4 0M20 9a2 2 0 1 1-4 0 2 2 0 1 1 4 0M12 18a2 2 0 1 1-4 0 2 2 0 1 1 4 0M8 6.5l8 2M7 7.8l2.3 8.3M16.700 10.500l-5.300 6",
  paper: "M6 3h8l5 5v13H6z M14 3v5h5 M9 13h7m-7 4h7",
  table: "M4 5h16v14H4z M4 10h16M4 14.5h16M10 5v14",
  code: "m8 7-5 5 5 5m8-10 5 5-5 5M14 4l-4 16",
  download: "M12 4v11m-5-5 5 5 5-5M5 20h14",
  open: "M14 4h6v6m0-6-9 9M18 14v6H4V6h6",
  pause: "M9 5v14M15 5v14",
  trash: "M4 7h16M9 7V4h6v3M6.5 7l1 13h9l1-13M10 11v5m4-5v5",
  up: "M12 20V5m-6 6 6-6 6 6",
  back: "M20 12H5m6-6-6 6 6 6",
  turn: "M4 12c0-2 3.6-3.5 8-3.5s8 1.5 8 3.5-3 3.3-7 3.5m2.5-3L13 15.5l2.5 3M4 12c0 1.5 1.6 2.6 4.5 3.2",
  turnBack: "M4 5v5h5M4.5 10a8 8 0 1 1-.5 4",
  check: "m5 12.5 4.5 4.5L19 7",
};
export function icon(key) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const p = document.createElementNS(svg.namespaceURI, "path");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  p.setAttribute("d", paths[key]);
  svg.append(p);
  return svg;
}
document
  .querySelectorAll("[data-icon]")
  .forEach((n) => n.prepend(icon(n.dataset.icon)));
