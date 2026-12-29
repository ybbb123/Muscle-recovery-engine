import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { median, local, predict } from "../prototype/static/personal.js";
import { fit } from "../prototype/static/ridge-v1.js";

const trend = (load, n) => [Math.log(load), n];
export function rules(past, load, losses) {
  const y = past.map((p) => p.y);
  const p = {
    last: y.at(-1),
    median: median(y),
    recent: median(y.slice(-3)),
    ewma: y.reduce((a, b) => 0.7 * a + 0.3 * b),
    nearest: local(past, load, 1),
    three: local(past, load, 3),
    five: local(past, load, 5),
    recent_nearest: local(past, load, 1, 6),
    recent_three: local(past, load, 3, 6),
    trend: fit(past.map(({ load, y }, i) => ({ x: trend(load, i), y })))(
      trend(load, past.length),
    ),
  };
  const choice = Object.keys(losses).length
    ? Object.keys(losses).sort((a, b) => losses[a] - losses[b])[0]
    : "nearest";
  p.online = p[choice];
  p.conditional = predict(past, load);
  return p;
}
function features(past, hours, extra) {
  const g = {
    order: [past.length],
    gap: [Math.log1p(hours - past.at(-1).hours)],
  };
  for (const tau of [24, 72]) {
    let count = 0,
      work = 0,
      missing = 0,
      rir = 0,
      absent = 0,
      regular = 0,
      regularWork = 0;
    past.forEach((event, i) => {
      const w = Math.exp((event.hours - hours) / tau);
      const fixed = Math.exp(((i - past.length) * 84) / tau);
      for (const set of event.sets) {
        count += w;
        regular += fixed;
        if (set.load != null && set.reps != null) {
          work += w * set.load * set.reps;
          regularWork += fixed * set.load * set.reps;
        } else missing += w;
        if (set.rir == null) absent += w;
        else rir += w * set.rir;
      }
    });
    g["sets" + tau] = [count];
    g["work" + tau] = [work];
    g["missing" + tau] = [missing];
    if (extra) {
      g["other" + tau] = [extra[tau === 24 ? 0 : 1]];
      g["overlap" + tau] = [extra[tau === 24 ? 2 : 3]];
    } else {
      g["effort" + tau] = [rir];
      g["unknownEffort" + tau] = [absent];
    }
    g["regular" + tau] = [regular, regularWork];
  }
  g.combined = [...g.sets24, ...g.sets72, ...g.work24, ...g.work72];
  g.fixed = [...g.regular24, ...g.regular72];
  g.all = [
    ...g.combined,
    ...g.gap,
    ...g.missing24,
    ...g.missing72,
    ...(extra
      ? [...g.other24, ...g.other72, ...g.overlap24, ...g.overlap72]
      : [
          ...g.effort24,
          ...g.effort72,
          ...g.unknownEffort24,
          ...g.unknownEffort72,
        ]),
  ];
  return g;
}
export function replay(visits) {
  const past = [],
    losses = {},
    scores = [],
    residuals = [];
  for (const { hours, sets, extra } of visits) {
    const { load, reps: y } = sets[0];
    if (past.length && hours <= past.at(-1).hours)
      throw Error("Invalid visit sequence");
    if (past.length >= 6) {
      const prev = past.at(-1);
      const predictions = rules(past, load, losses);
      for (const [k, v] of Object.entries(predictions))
        if (k !== "online" && k !== "conditional")
          losses[k] = (losses[k] || 0) + Math.abs(v - y);
      const x = features(past, hours, extra);
      const bias =
        residuals.length >= 6
          ? residuals.reduce((s, r) => s + r.y, 0) / residuals.length
          : 0;
      predictions.intercept = Math.max(0, predictions.conditional + bias);
      for (const [key, values] of Object.entries(x)) {
        // A constant feature cannot earn credit for intercept recalibration.
        const varies = values.some((_, i) =>
          residuals.some(
            (r) => Math.abs(r.x[key][i] - residuals[0].x[key][i]) > 1e-8,
          ),
        );
        const adj =
          residuals.length >= 6 && varies
            ? fit(residuals.map((r) => ({ x: r.x[key], y: r.y })))(values)
            : 0;
        predictions[key] = Math.max(0, predictions.conditional + adj);
        predictions["center_" + key] = Math.max(
          0,
          predictions.conditional + (varies ? adj - bias : 0),
        );
      }
      const errors = residuals
        .slice(-40)
        .map((r) => Math.abs(r.y))
        .sort((a, b) => a - b);
      const radius =
        errors.length >= 5 ? errors[Math.ceil(errors.length * 0.8) - 1] : 0;
      scores.push({
        predictions,
        y,
        same: load === prev.load,
        gap: hours - prev.hours,
        radius,
      });
      residuals.push({ x, y: y - predictions.conditional });
    }
    past.push({ hours, load, y, sets });
  }
  return scores;
}
if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(process.argv[1]).href
) {
  const data = JSON.parse(readFileSync(0, "utf8"));
  process.stdout.write(JSON.stringify(data.map((d) => replay(d.visits))));
}
