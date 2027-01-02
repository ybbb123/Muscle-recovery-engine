import { icon } from "./icons.js";
import { movement, studio, PALETTE } from "./clay.js";

// The clay figure performs each exercise live: no video. One studio draws for
// every canvas, so only the picture being watched moves.
const calm = matchMedia("(prefers-reduced-motion: reduce)");
// What a moving picture costs: full size, then less for slower computers.
// The last step is for computers that draw without a graphics card.
const sizes = [1000, 720, 540, 200],
  lamps = [24, 24, 12, 6];
const SHARP = 24; // passes that turn a resting picture into a finished render
let watching; // whoever moves now

const roleOf = (roles, only) => (region) =>
  roles.primary.includes(region) && only !== "secondary"
    ? 1
    : roles.secondary.includes(region) && only !== "primary"
      ? 2
      : 0;

// Keeps one canvas up to date: moves it, or sharpens it while it rests.
class Show {
  constructor(canvas, id, roles) {
    Object.assign(this, { canvas, id, roles, only: "", turn: 0, tilt: 0 });
    this.ctx = canvas.getContext("2d");
    this.rate = 1;
    this.at = 0;
    this.pass = 0;
    this.slow = 0;
    this.level = 0;
  }
  async open() {
    [this.studio, this.move] = await Promise.all([studio(), movement(this.id)]);
    this.at = this.move.mid;
    if (this.studio.soft) this.level = 3;
    return this;
  }
  get playing() {
    return watching === this;
  }
  play() {
    if (watching && watching !== this) watching.pause();
    watching = this;
    this.last = performance.now();
    this.onstate?.();
    this.run();
  }
  pause() {
    if (watching === this) watching = null;
    this.pass = 0;
    this.onstate?.();
    this.run();
  }
  redraw() {
    this.pass = 0;
    this.run();
  }
  close() {
    if (watching === this) watching = null;
    this.closed = true;
    cancelAnimationFrame(this.frame);
  }
  run() {
    if (!this.move || this.closed) return;
    if (this.frame) return;
    const go = () => requestAnimationFrame((t) => this.tick(t));
    // Leave room for everything else when the processor does the drawing.
    if (this.studio.soft && this.playing) this.frame = setTimeout(go, 150);
    else this.frame = go();
  }
  tick(now) {
    this.frame = 0;
    if (this.closed) return;
    if (!this.canvas.clientWidth) return this.close(); // its dialog closed
    if (this.studio.lost) {
      // The computer took the graphics card back, for example after sleep.
      studio().then((fresh) => {
        this.studio = fresh;
        this.redraw();
      }, () => this.close());
      return;
    }
    const moving = this.playing || this.held;
    if (this.playing && !this.held) {
      const dt = this.last ? now - this.last : 0;
      this.at = (this.at + (Math.min(dt, this.studio.soft ? 1000 : 250) / 1000 / this.move.duration) * this.rate) % 1;
      // A slower computer gets a smaller picture and fewer lamps.
      if (dt) this.slow += dt > 30 ? 1 : -0.5;
      this.slow = Math.max(this.slow, 0);
      if (this.slow > 14 && this.level < 2) {
        this.level++;
        this.slow = 0;
      }
      this.onseek?.();
    }
    this.last = now;
    const soft = this.studio.soft,
      wide = this.canvas.clientWidth * Math.min(devicePixelRatio, 2) || 300;
    const rest = !moving && !soft;
    const size = Math.round(
      Math.min(wide, rest ? 1200 : soft && !moving ? 320 : sizes[this.level]),
    );
    const from = rest ? this.pass : 0;
    if (from && (this.studio.owner !== this || this.size !== size)) {
      this.pass = 0;
      return this.run();
    }
    this.size = size;
    this.studio.owner = this;
    const [az, elev] = this.move.cam;
    const picture = this.studio.draw(this.move, {
      u: this.at,
      az: az + this.turn,
      elev: Math.min(Math.max(elev + this.tilt, 0.02), 1.6),
      size,
      role: roleOf(this.roles, this.only),
      colours: PALETTE,
      from,
      passes: 1,
      rough: soft,
      lights: rest ? 24 : soft && !moving ? 12 : lamps[this.level],
    });
    const { canvas, ctx } = this;
    if (canvas.width !== size) canvas.width = canvas.height = size;
    ctx.clearRect(0, 0, size, size);
    ctx.drawImage(picture, 0, 0);
    if (!this.seen) {
      this.seen = true;
      this.onseen?.();
    }
    if (this.playing && !document.hidden) this.run();
    else if (rest && ++this.pass < SHARP) this.run();
  }
}
document.addEventListener("visibilitychange", () => {
  if (!document.hidden && watching) {
    watching.last = 0;
    watching.run();
  }
});

const still = (move) => {
  const img = document.createElement("img");
  img.src = "/move-" + move.id + ".webp";
  img.alt = "";
  img.decoding = "async";
  return img;
};

// A library tile: a still picture that starts moving under the pointer.
export function tile(parent, move, roles) {
  const frame = document.createElement("span");
  frame.className = "clay";
  const img = still(move);
  img.loading = "lazy";
  frame.append(img);
  parent.append(frame);
  let show, wait;
  const start = () => {
    if (calm.matches || show) return;
    wait = setTimeout(async () => {
      const canvas = document.createElement("canvas");
      const mine = (show = new Show(canvas, move.id, roles));
      try {
        await mine.open();
      } catch {
        return stop();
      }
      if (show !== mine || mine.studio.soft) return;
      mine.onseen = () => frame.classList.add("live");
      frame.append(canvas);
      mine.play();
    }, 90);
  };
  const stop = () => {
    clearTimeout(wait);
    if (!show) return;
    show.close();
    show.canvas.remove();
    show = null;
    frame.classList.remove("live");
  };
  parent.addEventListener("pointerenter", (e) => {
    if (e.pointerType === "mouse") start();
  });
  parent.addEventListener("pointerleave", stop);
  parent.addEventListener("focus", () => {
    if (parent.matches(":focus-visible")) start();
  });
  parent.addEventListener("blur", stop);
  parent.addEventListener("click", stop);
}

// The exercise sheet: play, pause, scrub, slow down, and turn the figure.
// Returns a function that shows one role only.
export function player(parent, move, roles) {
  const make = (tag, cls) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    return n;
  };
  const frame = make("div", "player"),
    stage = make("div", "stage"),
    canvas = make("canvas"),
    hint = make("span", "hint"),
    reset = make("button", "turnBack"),
    controls = make("div", "transport"),
    toggle = make("button"),
    seek = make("input"),
    speed = make("select"),
    img = still(move);
  stage.tabIndex = 0;
  stage.setAttribute("role", "img");
  stage.setAttribute(
    "aria-label",
    move.name + ", clay figure. Use the arrow keys to turn it.",
  );
  hint.append(icon("turn"), "Drag to turn");
  reset.append(icon("turnBack"));
  reset.setAttribute("aria-label", "Reset the view");
  reset.title = "Reset the view";
  reset.hidden = true;
  const say = (glyph, text) => toggle.replaceChildren(icon(glyph), text);
  say("play", "Play");
  seek.type = "range";
  seek.min = 0;
  seek.max = 1;
  seek.step = 0.001;
  seek.setAttribute("aria-label", "Movement position");
  speed.setAttribute("aria-label", "Playback speed");
  for (const rate of [0.25, 0.5, 1, 1.5])
    speed.add(new Option(rate + "×", rate));
  speed.value = 1;
  stage.append(img, canvas, hint);
  controls.append(toggle, seek, speed);
  frame.append(stage, reset, controls);
  parent.append(frame);

  const show = new Show(canvas, move.id, roles);
  const fill = () => seek.style.setProperty("--at", seek.value * 100 + "%");
  show.onseek = () => {
    seek.value = show.at;
    fill();
  };
  show.onstate = () =>
    show.playing ? say("pause", "Pause") : say("play", "Play");
  show.onseen = () => stage.classList.add("live");
  toggle.disabled = seek.disabled = speed.disabled = true;
  const ready = show
    .open()
    .then(() => {
      toggle.disabled = seek.disabled = speed.disabled = false;
      show.onseek();
      // Someone who asked for less motion starts it themselves.
      if (calm.matches || show.studio.soft) show.redraw();
      else show.play();
    })
    .catch(() => {
      controls.remove();
      hint.remove();
      stage.removeAttribute("tabindex");
      stage.setAttribute("aria-label", move.name + ", clay figure");
      const p = make("p", "stillNote");
      p.textContent =
        "This browser can’t draw the moving figure, so here is a still picture.";
      frame.append(p);
    });
  const flip = () => (show.playing ? show.pause() : show.play());
  toggle.onclick = flip;
  seek.oninput = () => {
    if (show.playing) show.pause();
    show.at = Math.min(+seek.value, 0.9999);
    fill();
    show.redraw();
  };
  speed.onchange = () => (show.rate = +speed.value);

  // Turning
  let grab, back;
  const turned = () => {
    hint.classList.add("done");
    reset.hidden = Math.abs(show.turn) < 1 && Math.abs(show.tilt) < 0.02;
    if (!show.playing) show.redraw();
  };
  stage.onpointerdown = (e) => {
    if (e.button || !show.move) return;
    cancelAnimationFrame(back);
    grab = { x: e.clientX, y: e.clientY, turn: show.turn, tilt: show.tilt };
    stage.setPointerCapture(e.pointerId);
  };
  stage.onpointermove = (e) => {
    if (!grab) return;
    const dx = e.clientX - grab.x,
      dy = e.clientY - grab.y;
    if (!grab.on && Math.hypot(dx, dy) < 5) return;
    grab.on = show.held = true;
    stage.classList.add("turning");
    show.turn = grab.turn - (dx / stage.clientWidth) * 220;
    show.tilt = grab.tilt + (dy / stage.clientWidth) * 1.6;
    const low = show.move.cam[1];
    show.tilt = Math.min(Math.max(show.tilt, 0.02 - low), 1.6 - low);
    turned();
  };
  const drop = (e) => {
    if (!grab) return;
    const tap = !grab.on && e.type === "pointerup";
    grab = null;
    show.held = false;
    show.last = 0;
    stage.classList.remove("turning");
    if (tap) flip();
    else show.redraw();
  };
  stage.onpointerup = stage.onpointercancel = drop;
  stage.onkeydown = (e) => {
    const step = { ArrowLeft: [-15, 0], ArrowRight: [15, 0], ArrowUp: [0, 0.15], ArrowDown: [0, -0.15] }[e.key];
    if (e.key === " ") flip();
    else if (!step || !show.move) return;
    else {
      const low = show.move.cam[1];
      show.turn += step[0];
      show.tilt = Math.min(Math.max(show.tilt + step[1], 0.02 - low), 1.6 - low);
      turned();
    }
    e.preventDefault();
  };
  reset.onclick = () => {
    const turn = ((((show.turn + 180) % 360) + 360) % 360) - 180,
      tilt = show.tilt,
      t0 = performance.now(),
      time = calm.matches || show.studio.soft ? 1 : 420;
    stage.focus({ preventScroll: true });
    const ease = (now) => {
      const k = Math.min(Math.max((now - t0) / time, 0), 1),
        left = (1 - k) ** 3;
      show.turn = turn * left;
      show.tilt = tilt * left;
      turned();
      if (k < 1) back = requestAnimationFrame(ease);
    };
    back = requestAnimationFrame(ease);
  };
  new ResizeObserver(() => !show.playing && show.redraw()).observe(stage);
  return (role) => {
    show.only = role;
    ready.then(() => show.playing || show.redraw());
  };
}
