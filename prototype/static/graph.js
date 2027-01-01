// The graph of sources. Positions come from a small force layout: linked
// points pull together, all points push apart.

const golden = Math.PI * (3 - Math.sqrt(5));

/** Points and lines for the graph. Every topic gets a hub joined to its sources. */
export function network(list, topics, links) {
  const nodes = [];
  const byId = new Map();
  const add = (node) => {
    nodes.push(node);
    byId.set(node.id, node);
  };
  const used = Object.keys(topics).filter((t) =>
    list.some((s) => s.topic === t),
  );
  used.forEach((topic, i) => {
    const angle = (i / used.length) * 2 * Math.PI;
    const x = Math.cos(angle) * 260,
      y = Math.sin(angle) * 260;
    const group = list.filter((s) => s.topic === topic);
    add({ id: "topic:" + topic, hub: topic, name: topics[topic][0], x, y });
    nodes.at(-1).r = 5 + Math.sqrt(group.length);
    group.forEach((source, k) => {
      const far = 14 * Math.sqrt(k + 1);
      add({
        id: source.id,
        source,
        name: short(source),
        x: x + Math.cos(k * golden) * far,
        y: y + Math.sin(k * golden) * far,
      });
    });
  });
  const edges = [];
  for (const s of list)
    edges.push({ a: "topic:" + s.topic, b: s.id, hub: true });
  for (const kind of ["cites", "uses"])
    for (const [a, b] of links[kind]) edges.push({ a, b, kind });
  for (const n of nodes) Object.assign(n, { vx: 0, vy: 0, near: new Set() });
  const lines = [];
  for (const e of edges) {
    const a = byId.get(e.a),
      b = byId.get(e.b);
    if (!a || !b) continue;
    a.near.add(b);
    b.near.add(a);
    lines.push({ ...e, a, b });
  }
  for (const n of nodes) n.r ??= 3 + Math.sqrt(n.near.size - 1) * 1.1;
  return { nodes, lines, byId };
}

/** "Refalo 2023" for a paper, the title for anything else. */
export function short(s) {
  const paper = /^(pmid|PMC|doi|arxiv|osf)/.test(s.id) && s.year;
  if (paper) return s.by.split(/,| et al| &/)[0] + " " + s.year;
  return s.title.length > 34 ? s.title.slice(0, 32).trimEnd() + "…" : s.title;
}

/** Move everything one step. Heat runs from 1 down to 0. */
export function step({ nodes, lines }, heat) {
  for (let i = 0; i < nodes.length; i++) {
    const a = nodes[i];
    for (let j = i + 1; j < nodes.length; j++) {
      const b = nodes[j];
      const dx = b.x - a.x || 0.01,
        dy = b.y - a.y || 0.01;
      const gap = Math.max(dx * dx + dy * dy, 30);
      if (gap > 250000) continue;
      const push = ((a.hub ? 3 : 1) * (b.hub ? 3 : 1) * 130 * heat) / gap;
      a.vx -= dx * push;
      a.vy -= dy * push;
      b.vx += dx * push;
      b.vy += dy * push;
    }
    a.vx -= a.x * 0.008 * heat;
    a.vy -= a.y * 0.018 * heat;
  }
  for (const { a, b, hub } of lines) {
    const dx = b.x - a.x,
      dy = b.y - a.y;
    const far = Math.hypot(dx, dy) || 1;
    // Busy points pull each line less, so they do not collapse into a knot.
    const busy = Math.min(a.near.size, b.near.size);
    const pull = (((far - (hub ? 46 : 90)) / far) * heat * 0.3) / busy;
    a.vx += dx * pull;
    a.vy += dy * pull;
    b.vx -= dx * pull;
    b.vy -= dy * pull;
  }
  for (const n of nodes) {
    n.vx *= 0.62;
    n.vy *= 0.62;
    if (n.held) continue;
    n.x += n.vx;
    n.y += n.vy;
  }
}

const tones = {
  fit: "#ff6a3d",
  test: "#3fc1b0",
  read: "#a9afba",
  out: "#626873",
  own: "#f5c451",
};

/** Draw the graph and let people explore it. onpick gets a point or null. */
export function graph({ box, canvas, net, onpick }) {
  const pen = canvas.getContext("2d");
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const view = { x: 0, y: 0, k: 1 };
  let heat = 1,
    shown = null,
    picked = null,
    over = null,
    moved = false,
    frame = 0,
    width = 0,
    height = 0;

  function cool(steps) {
    while (steps-- > 0 && heat > 0.01) {
      step(net, heat);
      heat *= 0.985;
    }
  }
  cool(calm ? 400 : 170);

  function fit(points = net.nodes) {
    if (!width) return;
    const xs = points.map((n) => n.x),
      ys = points.map((n) => n.y);
    const left = Math.min(...xs),
      right = Math.max(...xs),
      top = Math.min(...ys),
      low = Math.max(...ys);
    view.k = Math.min(
      (width - (width < 500 ? 50 : 130)) / (right - left + 1),
      (height - 120) / (low - top + 1),
      2.2,
    );
    view.x = width / 2 - (width < 500 ? 0 : 20) - ((left + right) / 2) * view.k;
    view.y = height / 2 - 22 - ((top + low) / 2) * view.k;
  }
  const wake = () => (frame ||= requestAnimationFrame(tick));
  function tick() {
    frame = 0;
    if (!width) return;
    if (heat > 0.01) {
      cool(1);
      if (!moved) fit();
      wake();
    }
    draw();
  }
  function draw() {
    const ratio = devicePixelRatio || 1;
    pen.setTransform(ratio, 0, 0, ratio, 0, 0);
    pen.clearRect(0, 0, width, height);
    const centre = over || picked;
    const lit = (n) =>
      centre
        ? n === centre || centre.near.has(n)
        : !shown || (n.hub ? shown.topics.has(n.hub) : shown.ids.has(n.id));
    const at = (n) => [n.x * view.k + view.x, n.y * view.k + view.y];
    for (const { a, b, hub } of net.lines) {
      const on = centre ? a === centre || b === centre : lit(a) && lit(b);
      pen.strokeStyle = on && centre ? "#ff8f6b" : "#c9d0dc";
      pen.globalAlpha = on ? (centre ? 0.75 : hub ? 0.13 : 0.26) : 0.04;
      pen.lineWidth = on && centre ? 1.3 : 0.9;
      pen.beginPath();
      pen.moveTo(...at(a));
      pen.lineTo(...at(b));
      pen.stroke();
    }
    const size = Math.min(1.5, Math.max(0.62, Math.sqrt(view.k)));
    for (const n of net.nodes) {
      const [x, y] = at(n);
      pen.globalAlpha = lit(n) ? 1 : 0.14;
      pen.beginPath();
      pen.arc(x, y, n.r * size, 0, 7);
      if (n.hub) {
        pen.fillStyle = "#17191e";
        pen.strokeStyle = "#e9ecf1";
        pen.lineWidth = 1.8;
        pen.fill();
        pen.stroke();
      } else {
        pen.fillStyle = tones[n.source.use];
        pen.fill();
      }
      if (n === picked) {
        pen.beginPath();
        pen.arc(x, y, n.r * size + 4, 0, 7);
        pen.strokeStyle = "#ffffff";
        pen.lineWidth = 1.6;
        pen.stroke();
      }
    }
    label(at, lit, centre, size);
    pen.globalAlpha = 1;
  }
  // Names that would overlap an earlier, more important name are left out.
  function label(at, lit, centre, size) {
    const taken = [];
    const rank = (n) => (n === centre ? 0 : n.hub ? 1 : 2);
    const few = shown && shown.ids.size < 25;
    pen.textAlign = "center";
    pen.textBaseline = "top";
    pen.lineJoin = "round";
    for (const n of [...net.nodes].sort(
      (a, b) => rank(a) - rank(b) || b.r - a.r,
    )) {
      if (!lit(n)) continue;
      if (!n.hub && !centre && !few && view.k < 1.35) continue;
      const big = n.hub || n === centre;
      pen.font =
        (!big ? "600 11px" : width < 500 ? "750 10.5px" : "750 12.5px") +
        " Manrope, sans-serif";
      const [x, y] = at(n);
      const half = pen.measureText(n.name).width / 2;
      if (x < -20 || x > width + 20) continue;
      const reach = n.r * size + 5;
      // Below the point, else above, right or left of it, wherever is free.
      const spots = [
        [x, y + reach],
        [x, y - reach - 13],
        [x + reach + half, y - 7],
        [x - reach - half, y - 7],
      ].map(([mid, top]) => {
        // Keep a name near the edge inside the picture.
        mid = Math.max(half + 6, Math.min(width - half - 6, mid));
        return [mid - half - 3, top - 1, mid + half + 3, top + 14, mid, top];
      });
      const area = spots.find(
        (s) =>
          !taken.some(
            (t) => t[0] < s[2] && t[2] > s[0] && t[1] < s[3] && t[3] > s[1],
          ),
      );
      if (!area) continue;
      const [mid, top] = area.slice(4);
      taken.push(area);
      pen.globalAlpha = 1;
      pen.strokeStyle = "#17191e";
      pen.lineWidth = 4;
      pen.strokeText(n.name, mid, top);
      pen.fillStyle = big ? "#ffffff" : "#c8cdd6";
      pen.fillText(n.name, mid, top);
    }
  }

  function zoom(by, x = width / 2, y = height / 2) {
    const k = Math.min(6, Math.max(0.15, view.k * by));
    view.x = x - ((x - view.x) * k) / view.k;
    view.y = y - ((y - view.y) * k) / view.k;
    view.k = k;
    moved = true;
    wake();
  }
  function hit(x, y, reach) {
    let best = null,
      near = Infinity;
    for (const n of net.nodes) {
      const far = Math.hypot(
        n.x * view.k + view.x - x,
        n.y * view.k + view.y - y,
      );
      if (far < n.r + reach && far < near) {
        best = n;
        near = far;
      }
    }
    return best;
  }
  function pick(node, centre) {
    picked = node;
    if (node && centre) {
      over = null;
      moved = true;
      fit([node, ...node.near]);
      // Stop drifting, so the points stay where the view was aimed.
      heat = 0;
    }
    onpick(node);
    wake();
  }

  const fingers = new Map();
  let drag = null;
  const place = (e) => {
    const r = canvas.getBoundingClientRect();
    return [e.clientX - r.left, e.clientY - r.top];
  };
  const spread = () => {
    const [a, b] = [...fingers.values()];
    return {
      far: Math.hypot(a[0] - b[0], a[1] - b[1]),
      x: (a[0] + b[0]) / 2,
      y: (a[1] + b[1]) / 2,
    };
  };
  canvas.onpointerdown = (e) => {
    const [x, y] = place(e);
    canvas.setPointerCapture(e.pointerId);
    fingers.set(e.pointerId, [x, y]);
    if (fingers.size > 1) {
      if (drag?.node) drag.node.held = false;
      drag = null;
      return;
    }
    const node = hit(x, y, e.pointerType === "mouse" ? 5 : 14);
    drag = { node, x, y, far: 0 };
  };
  canvas.onpointermove = (e) => {
    const [x, y] = place(e);
    if (fingers.size === 2 && fingers.has(e.pointerId)) {
      const old = spread();
      fingers.set(e.pointerId, [x, y]);
      const now = spread();
      view.x += now.x - old.x;
      view.y += now.y - old.y;
      return zoom(now.far / (old.far || 1), now.x, now.y);
    }
    if (!drag) {
      const was = over;
      over = e.pointerType === "mouse" ? hit(x, y, 5) : null;
      canvas.style.cursor = over ? "pointer" : "grab";
      if (over !== was) wake();
      return;
    }
    const dx = x - drag.x,
      dy = y - drag.y;
    drag.far += Math.abs(dx) + Math.abs(dy);
    drag.x = x;
    drag.y = y;
    if (drag.far < 5) return;
    moved = true;
    if (drag.node) {
      drag.node.held = true;
      drag.node.x += dx / view.k;
      drag.node.y += dy / view.k;
      if (!calm) heat = Math.max(heat, 0.25);
    } else {
      view.x += dx;
      view.y += dy;
    }
    wake();
  };
  const drop = (e) => {
    fingers.delete(e.pointerId);
    if (!drag) return;
    if (drag.node) drag.node.held = false;
    if (e.type === "pointerup" && drag.far < 5) pick(drag.node);
    drag = null;
  };
  canvas.onpointerup = drop;
  canvas.onpointercancel = drop;
  canvas.onpointerleave = () => {
    if (!over) return;
    over = null;
    wake();
  };
  // A plain scroll moves the page unless the graph fills the screen.
  canvas.addEventListener(
    "wheel",
    (e) => {
      if (!e.ctrlKey && !e.metaKey && !box.classList.contains("full")) return;
      e.preventDefault();
      zoom(Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0022)), ...place(e));
    },
    { passive: false },
  );
  new ResizeObserver(() => {
    const was = width;
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    if (!width) return;
    const ratio = devicePixelRatio || 1;
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    if (!moved || Math.abs(was - width) > 40) fit();
    draw();
    wake();
  }).observe(canvas);
  document.fonts?.ready.then(wake);

  return {
    pick,
    zoom,
    reset() {
      moved = false;
      pick(null);
      fit();
    },
    /** Dim everything except these sources. Pass null to light them all. */
    show(found) {
      shown = found && {
        ids: new Set(found.map((s) => s.id)),
        topics: new Set(found.map((s) => s.topic)),
      };
      wake();
    },
  };
}
