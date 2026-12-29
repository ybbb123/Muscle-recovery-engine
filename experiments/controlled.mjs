// One series is one participant and limb. No synthetic elapsed clock.
import { readFileSync } from "node:fs";
import { predict, local, median } from "../prototype/static/personal.js";
import { supported } from "../prototype/static/twin.js";
import { fit } from "../prototype/static/ridge-v1.js";

const inputs = {
  recovery: ["recovery"],
  soreness: ["soreness"],
  previousRPE: ["previousRPE"],
  combined: ["recovery", "soreness", "previousRPE"],
};
function ridge(past, current, extra = []) {
  const design = (s) => [
    Math.log(s.load),
    s.session,
    ...extra.map((k) => s[k]),
  ];
  return fit(past.map((s) => ({ x: design(s), y: s.y })))(design(current));
}

function ratings(past, current, fields) {
  const complete = (s) => fields.every((k) => Number.isFinite(s[k]));
  if (!complete(current)) return null;
  const training = past.filter(complete);
  if (training.length < 6) return null;
  return {
    base: ridge(training, current),
    augmented: ridge(training, current, fields),
  };
}

export function replay({ study, person, condition, visits }) {
  const past = [],
    results = [];
  for (const current of visits) {
    const { session, load } = current;
    if (past.length && session <= past.at(-1).session)
      throw Error("Non-increasing session index");
    if (past.length >= 6) {
      const models = {
        v2: predict(past, load),
        full: local(past, load, 3),
        nearest: local(past, load, 1),
        last: past.at(-1).y,
        median: median(past.map((s) => s.y)),
        firstSix: median(past.slice(0, 6).map((s) => s.y)),
      };
      const probes = {};
      const groups = [
        "all",
        Math.abs(load - past.at(-1).load) < 1e-7 ? "same" : "changed",
      ];
      if (supported(past, load)) groups.push("supported");
      if (study === "autoreg") {
        models.ten = 10;
        groups.push(condition);
        for (const [name, keys] of Object.entries(inputs))
          probes[name] = ratings(past, current, keys);
      }
      if (session > (study === "autoreg" ? 15 : 13)) groups.push("lastFive");
      results.push({
        study,
        person,
        groups,
        models,
        probes,
        trend: ridge(past, current),
        y: current.y,
      });
    }
    past.push(current);
  }
  return results;
}

if (import.meta.main) {
  const series = JSON.parse(readFileSync(0, "utf8"));
  process.stdout.write(JSON.stringify(series.flatMap(replay)));
}
