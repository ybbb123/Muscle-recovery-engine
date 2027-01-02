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
export function step({ nodes, lines, tall }, heat) {
  for (let i = 0; i < nodes.length; i++) {
    const a = nodes[i];
    for (let j = i + 1; j < nodes.length; j++) {
      const b = nodes[j];
      const dx = b.x - a.x || 0.01;
      if (dx > 420 || dx < -420) continue;
      const dy = b.y - a.y || 0.01;
      if (dy > 420 || dy < -420) continue;
      const gap = dx * dx + dy * dy;
      let push =
        ((a.hub ? 3 : 1) * (b.hub ? 3 : 1) * 150 * heat) / Math.max(gap, 30);
      // Points that touch part until there is air between them.
      const room = a.r + b.r + 7;
      if (gap < room * room) push += (room / Math.sqrt(gap + 0.01) - 1) * 0.16;
      a.vx -= dx * push;
      a.vy -= dy * push;
      b.vx += dx * push;
      b.vy += dy * push;
    }
    // A weaker pull one way gives the picture the shape of the screen.
    a.vx -= a.x * (tall ? 0.015 : 0.006) * heat;
    a.vy -= a.y * (tall ? 0.009 : 0.019) * heat;
  }
  for (const { a, b, hub } of lines) {
    const dx = b.x - a.x,
      dy = b.y - a.y;
    const far = Math.hypot(dx, dy) || 1;
    // Busy points pull each line less, so they do not collapse into a knot.
    // Normalize each endpoint independently. A large topic can now have
    // hundreds of leaves, each with a single spring. Sum bounded pulls.
    const busy = Math.min(a.near.size, b.near.size);
    const pull = (((far - (hub ? 46 : 92)) / far) * heat * 0.3) / busy;
    const left = pull * Math.min(1, (6 * busy) / a.near.size);
    const right = pull * Math.min(1, (6 * busy) / b.near.size);
    a.vx += dx * left;
    a.vy += dy * left;
    b.vx -= dx * right;
    b.vy -= dy * right;
  }
  for (const n of nodes) {
    n.vx *= 0.62;
    n.vy *= 0.62;
    if (n.held) continue;
    n.x += n.vx;
    n.y += n.vy;
  }
}

/** A round glow in one colour, drawn once and then copied for every point. */
function glow(colour, strength) {
  const dot = document.createElement("canvas");
  dot.width = dot.height = 96;
  const pen = dot.getContext("2d");
  pen.fillStyle = colour;
  for (let i = 24; i > 0; i--) {
    pen.globalAlpha = strength * 0.075 * (1 - i / 25);
    pen.beginPath();
    pen.arc(48, 48, i * 2, 0, 7);
    pen.fill();
  }
  return dot;
}

/** Draw the graph and let people explore it. onpick gets a point or null. */
export function graph({ box, canvas, net, onpick }) {
  const pen = canvas.getContext("2d");
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const view = { x: 0, y: 0, k: 1 };
  let heat = 1,
    aim = null,
    rise = calm ? 1 : 0,
    shown = null,
    picked = null,
    over = null,
    moved = false,
    seen = true,
    frame = 0,
    last = 0,
    width = 0,
    height = 0,
    look = {};
  for (const n of net.nodes) n.on = 1;
  for (const l of net.lines) l.on = 1;
  for (const n of net.nodes) {
    if (!n.hub) continue;
    // A topic's cloud takes the colour most of its sources have.
    const count = {};
    for (const s of n.near)
      count[s.source.use] = (count[s.source.use] || 0) + 1;
    n.use = Object.keys(count).sort((a, b) => count[b] - count[a])[0];
  }

  /** Read every colour from the styles, so a theme can change them. */
  function dress() {
    const style = getComputedStyle(box);
    const get = (name) => style.getPropertyValue("--" + name).trim();
    look = {
      back: get("graph-back"),
      line: get("graph-line"),
      lit: get("graph-lit"),
      ring: get("graph-ring"),
      text: get("graph-text"),
      quiet: get("graph-quiet"),
      strong: +get("graph-strength") || 1,
      halo: +get("graph-halo") || 0,
      dots: {},
      glows: {},
    };
    for (const use of ["fit", "test", "read", "out", "own"]) {
      look.dots[use] = get("dot-" + use);
      look.glows[use] = glow(look.dots[use], look.halo);
    }
    wake();
  }

  function cool(steps) {
    while (steps-- > 0 && heat > 0.01) {
      step(net, heat);
      heat *= 0.985;
    }
  }
  // Settle most of the way before the first picture, but never hold up the page.
  net.tall = canvas.clientWidth > 0 && canvas.clientWidth < 500;
  const until = performance.now() + (calm ? 900 : 120);
  while (heat > (calm ? 0.01 : 0.08) && performance.now() < until) cool(10);

  /** The view that shows all of these points. */
  function frameFor(points) {
    const xs = points.map((n) => n.x),
      ys = points.map((n) => n.y);
    const left = Math.min(...xs),
      right = Math.max(...xs),
      top = Math.min(...ys),
      low = Math.max(...ys);
    const small = width < 500;
    const k = Math.min(
      (width - (small ? 50 : 150)) / (right - left + 1),
      (height - (small ? 150 : 120)) / (low - top + 1),
      2.2,
    );
    return {
      k,
      x: width / 2 - (small ? 0 : 22) - ((left + right) / 2) * k,
      y: height / 2 - (small ? 0 : 18) - ((top + low) / 2) * k,
    };
  }
  function go(to) {
    if (calm) Object.assign(view, to);
    else aim = to;
    wake();
  }
  const wake = () => {
    if (!frame && seen) frame = requestAnimationFrame(tick);
  };
  function tick(now) {
    frame = 0;
    if (!width) return;
    // Ease by time passed, so it looks the same on fast and slow screens.
    const passed = Math.min(50, now - last || 16);
    last = now;
    const ease = calm ? 1 : 1 - Math.exp(-passed / 85);
    let busy = false;
    if (heat > 0.01) {
      cool(1);
      busy = true;
      if (!moved) Object.assign(view, frameFor(net.nodes));
    }
    if (rise < 1) {
      rise = Math.min(1, rise + passed / 900);
      busy = true;
    }
    if (aim) {
      // Zoom by ratio, so moving in and out feel alike.
      view.x += (aim.x - view.x) * ease;
      view.y += (aim.y - view.y) * ease;
      view.k *= (aim.k / view.k) ** ease;
      if (
        Math.abs(aim.x - view.x) + Math.abs(aim.y - view.y) < 0.4 &&
        Math.abs(aim.k / view.k - 1) < 0.002
      )
        aim = null;
      busy = true;
    }
    const centre = over || picked;
    const lit = (n) =>
      centre
        ? n === centre || centre.near.has(n)
        : !shown || (n.hub ? shown.topics.has(n.hub) : shown.ids.has(n.id));
    const turn = (thing, on) => {
      const gap = on - thing.on;
      if (Math.abs(gap) < 0.01) thing.on = on;
      else {
        thing.on += gap * ease;
        busy = true;
      }
    };
    for (const n of net.nodes) turn(n, lit(n) ? 1 : 0);
    for (const l of net.lines)
      turn(
        l,
        (centre ? l.a === centre || l.b === centre : lit(l.a) && lit(l.b))
          ? 1
          : 0,
      );
    draw(centre, lit, now);
    // Small lights run along a picked point's lines.
    if (busy || (centre && !calm)) wake();
    else last = 0;
  }

  function draw(centre, lit, now) {
    const ratio = Math.min(2, devicePixelRatio || 1);
    const grown = 1 - (1 - rise) ** 3;
    const zoomed = view.k * (0.82 + 0.18 * grown);
    const midX = width / 2,
      midY = height / 2;
    const at = (n) => [
      (n.x * view.k + view.x - midX) * (zoomed / view.k) + midX,
      (n.y * view.k + view.y - midY) * (zoomed / view.k) + midY,
    ];
    for (const n of net.nodes) [n.px, n.py] = at(n);
    const out = (x, y, far) =>
      x < -far || y < -far || x > width + far || y > height + far;
    pen.setTransform(ratio, 0, 0, ratio, 0, 0);
    pen.clearRect(0, 0, width, height);
    const size = Math.min(1.7, Math.max(0.66, Math.sqrt(view.k)));

    for (const n of net.nodes) {
      if (!n.hub || !look.halo) continue;
      const far = (50 + Math.sqrt(n.near.size) * 26) * view.k;
      if (out(n.px, n.py, far)) continue;
      pen.globalAlpha = 0.34 * grown * (0.2 + 0.8 * n.on);
      pen.drawImage(
        look.glows[n.use],
        n.px - far,
        n.py - far,
        far * 2,
        far * 2,
      );
    }

    // Lines bend a little, so ones that share an end stay apart.
    for (const l of net.lines) {
      const { a, b } = l;
      const faint = l.hub ? 0.16 : 0.3;
      const alpha = (0.035 + l.on * (centre ? 0.8 : faint)) * grown;
      pen.globalAlpha = Math.min(1, alpha * look.strong);
      pen.strokeStyle = centre && l.on > 0.3 ? look.lit : look.line;
      pen.lineWidth = centre && l.on > 0.3 ? 0.8 + l.on * 0.7 : 0.9;
      const bend = l.hub ? 0 : 0.09;
      l.cx = (a.px + b.px) / 2 - (b.py - a.py) * bend;
      l.cy = (a.py + b.py) / 2 + (b.px - a.px) * bend;
      pen.beginPath();
      pen.moveTo(a.px, a.py);
      pen.quadraticCurveTo(l.cx, l.cy, b.px, b.py);
      pen.stroke();
      if (!centre || calm || l.on < 0.5) continue;
      const out = l.a === centre;
      const t = (now / 1700 + (l.hub ? 0.5 : 0)) % 1;
      const s = out ? t : 1 - t;
      const r = 1 - s;
      pen.globalAlpha = Math.sin(t * Math.PI) * l.on;
      pen.fillStyle = look.text;
      pen.beginPath();
      pen.arc(
        r * r * a.px + 2 * r * s * l.cx + s * s * b.px,
        r * r * a.py + 2 * r * s * l.cy + s * s * b.py,
        1.5,
        0,
        7,
      );
      pen.fill();
    }

    for (const n of net.nodes) {
      const bigger = n === over ? 1.25 : 1;
      const r = n.r * size * bigger * (0.4 + 0.6 * grown);
      if (out(n.px, n.py, r * 4)) continue;
      const alpha = (0.15 + 0.85 * n.on) * grown;
      if (n.hub) {
        // Clear the lines under a ring, then draw it.
        pen.globalAlpha = 1;
        pen.fillStyle = look.back;
        pen.beginPath();
        pen.arc(n.px, n.py, r, 0, 7);
        pen.fill();
        pen.globalAlpha = alpha;
        pen.strokeStyle = look.ring;
        pen.lineWidth = 2;
        pen.stroke();
        pen.fillStyle = look.dots[n.use];
        pen.beginPath();
        pen.arc(n.px, n.py, r * 0.42, 0, 7);
        pen.fill();
      } else {
        const wide = r * 3.6;
        pen.globalAlpha = alpha * (0.25 + 0.75 * n.on);
        pen.drawImage(
          look.glows[n.source.use],
          n.px - wide,
          n.py - wide,
          wide * 2,
          wide * 2,
        );
        // A thin gap in the background colour keeps points crisp over lines.
        pen.globalAlpha = 1;
        pen.fillStyle = look.back;
        pen.beginPath();
        pen.arc(n.px, n.py, r + 1.2, 0, 7);
        pen.fill();
        pen.globalAlpha = alpha;
        pen.fillStyle = look.dots[n.source.use];
        pen.beginPath();
        pen.arc(n.px, n.py, r, 0, 7);
        pen.fill();
      }
      if (n === picked) {
        pen.globalAlpha = 1;
        pen.beginPath();
        pen.arc(n.px, n.py, r + 5, 0, 7);
        pen.strokeStyle = look.text;
        pen.lineWidth = 1.6;
        pen.stroke();
      }
    }
    if (rise > 0.5) label(lit, centre, size);
    pen.globalAlpha = 1;
  }

  // Names that would overlap an earlier, more important name are left out.
  const order = [...net.nodes].sort((a, b) => !!b.hub - !!a.hub || b.r - a.r);
  function label(lit, centre, size) {
    const taken = [];
    const few = shown && shown.ids.size < 25;
    const rings = order.filter((n) => n.hub).length;
    const dots = order
      .filter((n) => n.hub || lit(n))
      .map((n) => {
        const r = n.r * size;
        return [n.px - r, n.py - r, n.px + r, n.py + r];
      });
    const clear = (area, others) =>
      !others.some(
        (t) =>
          t[0] < area[2] && t[2] > area[0] && t[1] < area[3] && t[3] > area[1],
      );
    pen.textAlign = "center";
    pen.textBaseline = "top";
    pen.lineJoin = "round";
    for (const n of centre ? [centre, ...order] : order) {
      if (!lit(n) || (n === centre && taken.length)) continue;
      if (!n.hub && !centre && !few && view.k < 1.35) continue;
      const x = n.px,
        y = n.py;
      if (x < -20 || x > width + 20 || y < -20 || y > height + 20) continue;
      const big = n.hub || n === centre;
      const font =
        (!big ? "620 11px" : width < 500 ? "760 10.5px" : "760 12.5px") +
        " Manrope, sans-serif";
      pen.font = font;
      if (n.font !== font) {
        n.font = font;
        n.wide = pen.measureText(n.name).width / 2;
      }
      const half = n.wide;
      const reach = n.r * size + 6;
      // Below the point, else above, right or left of it. Best is a place that
      // covers no point, then no ring, then at least no other name.
      const spots = [
        [x, y + reach],
        [x, y - reach - 13],
        [x + reach + half, y - 7],
        [x - reach - half, y - 7],
      ]
        .map(([cx, top]) => {
          // Keep a name near the edge inside the picture.
          const mid = Math.max(half + 6, Math.min(width - half - 6, cx));
          return [
            mid,
            top,
            [mid - half - 3, top - 1, mid + half + 3, top + 14],
          ];
        })
        .filter(([, , area]) => clear(area, taken));
      const spot =
        spots.find(([, , area]) => clear(area, dots)) ||
        spots.find(([, , area]) => clear(area, dots.slice(0, rings))) ||
        spots[0];
      if (!spot) continue;
      const [left, top, area] = spot;
      taken.push(area);
      pen.globalAlpha = n.on * Math.min(1, (rise - 0.5) * 2);
      pen.strokeStyle = look.back;
      pen.lineWidth = 4;
      pen.strokeText(n.name, left, top);
      pen.fillStyle = big ? look.text : look.quiet;
      pen.fillText(n.name, left, top);
    }
  }

  function zoom(by, x, y) {
    // Buttons glide. Fingers and wheels already move smoothly.
    const from = x == null && aim ? aim : view;
    const k = Math.min(6, Math.max(0.15, from.k * by));
    const midX = x ?? width / 2,
      midY = y ?? height / 2;
    const to = {
      k,
      x: midX - ((midX - from.x) * k) / from.k,
      y: midY - ((midY - from.y) * k) / from.k,
    };
    moved = true;
    if (x == null) return go(to);
    aim = null;
    Object.assign(view, to);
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
      const to = frameFor([node, ...node.near]);
      // Stop drifting, so the points stay where the view was aimed.
      heat = 0;
      go(to);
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
    aim = null;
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
    const ratio = Math.min(2, devicePixelRatio || 1);
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    if (!moved || Math.abs(was - width) > 40)
      Object.assign(view, frameFor(net.nodes));
    wake();
  }).observe(canvas);
  // Rest while out of sight.
  new IntersectionObserver(([e]) => {
    seen = e.isIntersecting;
    wake();
  }).observe(canvas);
  document.fonts?.ready.then(() => {
    for (const n of net.nodes) n.font = null;
    wake();
  });
  addEventListener("themechange", dress);
  new MutationObserver(dress).observe(box, {
    attributeFilter: ["style", "data-palette"],
  });
  dress();

  return {
    pick,
    zoom,
    reset() {
      moved = false;
      pick(null);
      go(frameFor(net.nodes));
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
