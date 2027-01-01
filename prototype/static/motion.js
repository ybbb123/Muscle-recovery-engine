import { icon } from "./icons.js";

// Keep the original MP4 and a native controls fallback. While a role is
// isolated, desaturate the other colour in the source animation, frame by
// frame. These are the illustrator's two colours, not muscle measurements.
export function player(parent, move) {
  const frame = document.createElement("div");
  frame.className = "player";
  const video = document.createElement("video");
  video.src = "/demo-" + move.id + ".mp4";
  video.loop = true;
  video.muted = true;
  video.playsInline = true;
  video.controls = true;
  video.preload = "auto";
  video.setAttribute("aria-label", move.name + " movement example");
  const canvas = document.createElement("canvas");
  canvas.hidden = true;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  frame.append(video, canvas);
  parent.append(frame);
  if (ctx && video.requestVideoFrameCallback) {
    video.controls = false;
    const controls = document.createElement("div"),
      toggle = document.createElement("button"),
      seek = document.createElement("input"),
      speed = document.createElement("select");
    controls.className = "transport";
    const say = (glyph, text) => toggle.replaceChildren(icon(glyph), text);
    say("play", "Play");
    seek.type = "range";
    seek.value = 0;
    seek.step = 0.01;
    seek.max = 1;
    seek.setAttribute("aria-label", "Movement position");
    speed.setAttribute("aria-label", "Playback speed");
    for (const rate of [0.25, 0.5, 1, 1.5])
      speed.add(new Option(rate + "×", rate));
    speed.value = 1;
    controls.append(toggle, seek, speed);
    frame.append(controls);
    const fill = () =>
      seek.style.setProperty("--at", (seek.value / seek.max) * 100 + "%");
    speed.onchange = () => (video.playbackRate = +speed.value);
    video.onloadedmetadata = () => (seek.max = video.duration);
    video.ontimeupdate = () => {
      seek.value = video.currentTime;
      fill();
    };
    video.onpause = () => say("play", "Play");
    video.onplaying = () => say("pause", "Pause");
    seek.oninput = () => {
      video.currentTime = +seek.value;
      fill();
    };
    toggle.onclick = video.onclick = () =>
      video.paused
        ? video.play().catch(() => say("play", "Retry"))
        : video.pause();
  }
  let filter = "",
    request;
  function draw() {
    if (!filter || video.readyState < 2 || !frame.isConnected) return;
    if (
      canvas.width !== video.videoWidth ||
      canvas.height !== video.videoHeight
    ) {
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
    }
    ctx.drawImage(video, 0, 0);
    const image = ctx.getImageData(0, 0, canvas.width, canvas.height);
    const d = image.data;
    for (let i = 0; i < d.length; i += 4) {
      const r = d[i],
        g = d[i + 1],
        b = d[i + 2];
      if (r - b < 20 || r - g < 10) continue;
      const primary = g - b < 0.25 * (r - b);
      if (primary === (filter === "primary")) continue;
      d[i] = d[i + 1] = d[i + 2] = 0.68 * r + 0.32 * g;
    }
    ctx.putImageData(image, 0, 0);
    canvas.hidden = false;
  }
  function animate() {
    draw();
    if (filter && frame.isConnected && !video.paused)
      request = video.requestVideoFrameCallback(animate);
  }
  function refresh() {
    if (request != null) video.cancelVideoFrameCallback(request);
    if (!filter) return;
    animate();
  }
  video.onloadeddata = video.onseeked = video.onplay = refresh;
  video.onerror = () => {
    canvas.hidden = true;
    frame.textContent = "Video unavailable in this browser.";
  };
  return (role) => {
    filter = ctx && video.requestVideoFrameCallback ? role : "";
    canvas.hidden = true;
    refresh();
  };
}
