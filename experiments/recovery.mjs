// How recovered is a muscle now? Plan: docs/recovery/protocol.md
// Usage: node experiments/recovery.mjs docs/recovery artifacts/local/pooled
import { readFileSync, writeFileSync } from "node:fs";
import { mean } from "../prototype/static/personal.js";
import { forecast, knots, ready } from "../prototype/static/recovery.js";
import { files, gap, group, table } from "./pooled.mjs";
import { csv } from "./rest.mjs";

const columns = { after: 0, h24: 24, h48: 48, h72: 72, h168: 168 };
// One result per person, hour and test, as a percentage of their own baseline.
export function results(rows) {
  return rows.flatMap((r) =>
    Object.entries(columns)
      .filter(([c]) => r[c])
      .map(([c, hours]) => ({
        study: r.study, person: r.person, hours,
        kind: r.kind === "damaging" ? "unfamiliar" : r.kind,
        actual: (100 * r[c]) / r.before,
      })),
  );
}
// Percentiles 0, 5, ... 100 of weighted values.
export function percentiles(points, n = 20) {
  const sorted = [...points].sort((a, b) => a.v - b.v);
  const total = sorted.reduce((s, p) => s + p.w, 0);
  let seen = 0;
  const mid = sorted.map((p) => ({ v: p.v, q: ((seen += p.w) - p.w / 2) / total }));
  return Array.from({ length: n + 1 }, (_, j) => {
    const q = j / n, i = mid.findIndex((m) => m.q >= q);
    if (i < 0) return mid.at(-1).v;
    if (!i) return mid[0].v;
    const [a, b] = [mid[i - 1], mid[i]];
    return a.v + ((q - a.q) / (b.q - a.q)) * (b.v - a.v);
  });
}
export function residuals(people) {
  return [...group(people, (r) => `${r.study} ${r.hours}`).values()].flatMap((g) => {
    const middle = mean(g.map((r) => r.actual));
    return g.map((r) => r.actual - middle);
  });
}
// weigh "study": every study counts equally at each hour, as planned.
// weigh "person": every person does, whichever study they were in. Exploratory.
export function points(people, groups, hours, weigh) {
  const extra = residuals(people);
  const out = [];
  for (const g of group(people.filter((r) => r.hours === hours), (r) => r.study).values()) {
    const persons = [...group(g, (r) => r.person).values()];
    const size = weigh === "person" ? persons.length : 1;
    for (const p of persons) for (const r of p) out.push({ v: r.actual, w: size / persons.length / p.length });
  }
  for (const g of group(groups.filter((r) => r.hours === hours), (r) => `${r.study} ${r.people}`).values()) {
    const halves = new Set(groups.filter((r) => r.study === g[0].study).map((r) => r.people)).size;
    const size = weigh === "person" ? g[0].people : 1 / halves;
    for (const r of g) for (const e of extra) out.push({ v: r.percent + e, w: size / g.length / extra.length });
  }
  return out;
}
export function build(people, groups, weigh = "study") {
  const scaled = (kind, hours) => {
    const use = points(people.filter((r) => r.kind === kind), groups.filter((r) => r.kind === kind), hours, weigh);
    const total = use.reduce((s, p) => s + p.w, 0);
    return use.map((p) => ({ v: p.v, w: p.w / total }));
  };
  // No file follows usual training past 72 hours, so that value is held.
  const at = (kind, h) => scaled(kind, kind === "usual" ? Math.min(h, 72) : h);
  const tables = {};
  for (const kind of ["usual", "unfamiliar"]) tables[kind] = knots.map((h) => percentiles(at(kind, h)));
  tables.unknown = knots.map((h) => percentiles([...at("usual", h), ...at("unfamiliar", h)]));
  return tables;
}
const share = (rows) => mean([...group(rows, (r) => r.study).values()].map((g) => mean(g.map((r) => +(r.actual >= ready)))));

export function leaveOut(people, groups, weigh) {
  const out = [];
  for (const [study, test] of group(people, (r) => r.study)) {
    const train = people.filter((r) => r.study !== study);
    const tables = build(train, groups, weigh);
    const later = train.filter((r) => r.hours && r.hours <= 72);
    const anyone = share(later), alike = share(later.filter((r) => r.kind === test[0].kind));
    for (const r of test.filter((r) => r.hours)) {
      const f = forecast(r.kind, r.hours, tables), u = forecast("unknown", r.hours, tables);
      const was = +(r.actual >= ready);
      const inside = (x) => +(r.actual >= x.range[0] && r.actual <= x.range[1]);
      out.push({ ...r, was, chance: f.chance, curve: (f.chance - was) ** 2, same: (anyone - was) ** 2,
        everyone: (1 - was) ** 2, kind_only: (alike - was) ** 2, unknown: (u.chance - was) ** 2,
        inside: inside(f), inside_unknown: inside(u), width: f.range[1] - f.range[0] });
    }
  }
  return out;
}
const scores = ["curve", "same", "everyone", "kind_only", "unknown", "inside", "inside_unknown", "was", "chance", "width"];
// files() scores |rule - actual|, so give it a target of zero.
const byFile = (rows) => files(rows.map((r) => ({ ...r, actual: 0 })), scores);

// Strength averages only.
export function strengthGroups(first, second) {
  const out = [];
  for (const r of first.filter((r) => r.measure === "peak torque"))
    r.hours.split(" ").forEach((h, i) => {
      if (knots.includes(+h)) out.push({ study: r.study, kind: "unfamiliar", people: +r.people, hours: +h, percent: +r.percent.split(" ")[i] });
    });
  for (const r of second.filter((r) => /MVC|torque/.test(r.measure)))
    for (const h of [24, 48, 72])
      if (r[`h${h}`]) out.push({ study: r.study, kind: r.kind, people: parseInt(r.people), sex: r.people.split(" ")[1], hours: h, percent: (100 * r[`h${h}`]) / r.before });
  return out;
}

if (process.argv[1] === import.meta.filename) {
  const [docs, local] = process.argv.slice(2);
  const load = (path) => table(readFileSync(path, "utf8"));
  const save = (name, rows) => writeFileSync(`${docs}/${name}.csv`, csv(rows));
  const people = results(load(`${local}/days.csv`));
  const groups = strengthGroups(load("docs/pooled/days.csv"), load("docs/wider/days.csv"));
  const tables = build(people, groups, "person");
  const round = Object.fromEntries(Object.entries(tables).map(([k, t]) => [k, t.map((v) => v.map((x) => +x.toFixed(1)))]));
  writeFileSync("prototype/static/recovery-curves.js",
    `// Strength as a percentage of normal. Percentiles 0, 5, ... 100 at\n` +
    `// ${knots.join(", ")} hours after a session. Written by experiments/recovery.mjs.\n` +
    `export default ${JSON.stringify(round)};\n`);
  const perFile = [], contrasts = [], calibration = [];
  for (const weigh of ["study", "person"]) {
    const counted = weigh === "study" ? "study (planned)" : "person (in the app)";
    const everything = leaveOut(people, groups, weigh);
    const scored = everything.filter((r) => r.hours <= 72);
    perFile.push(...byFile(scored).map(({ each: _, ...f }) => ({ counted, kind: scored.find((r) => r.study === f.study).kind, ...f })));
    for (const [training, use] of [["all", scored], ...["usual", "unfamiliar"].map((k) => [k, scored.filter((r) => r.kind === k)])]) {
      const f = byFile(use);
      const add = (measure, value) => contrasts.push({ counted, training, measure, value, low: "", high: "" });
      add("range holds", mean(f.map((x) => x.inside)));
      add("range holds, kind unknown", mean(f.map((x) => x.inside_unknown)));
      add("squared error", mean(f.map((x) => x.curve)));
      for (const k of ["same", "everyone", "kind_only"]) {
        const { gap: value, ...ends } = gap(f, "curve", k);
        contrasts.push({ counted, training, measure: `curve minus ${k}`, value, ...ends });
      }
      const { gap: value, ...ends } = gap(f, "unknown", "same");
      contrasts.push({ counted, training, measure: "unknown minus same", value, ...ends });
    }
    for (const kind of ["usual", "unfamiliar"])
      for (const hours of [24, 48, 72, 168]) {
        const f = byFile(everything.filter((r) => r.kind === kind && r.hours === hours));
        if (f.length) calibration.push({ counted, kind, hours, files: f.length, people: f.reduce((n, x) => n + x.people, 0),
          stated: mean(f.map((x) => x.chance)), ready: mean(f.map((x) => x.was)), range_holds: mean(f.map((x) => x.inside)) });
      }
  }
  save("files", perFile);
  save("contrasts", contrasts);
  save("calibration", calibration);
  save("forecasts", ["usual", "unfamiliar", "unknown"].flatMap((kind) => knots.map((hours) => {
    const f = forecast(kind, hours, round);
    return { kind, hours, recovered: f.estimate, low: f.range[0], high: f.range[1], chance: f.chance };
  })));
  // Group averages left out in turn: does the range hold the group's average?
  save("groups", [...group(groups, (r) => r.study)].flatMap(([study, g]) => {
    const t = build(people, groups.filter((r) => r.study !== study), "person");
    return [...group(g, (r) => `${r.people} ${r.hours}`).values()].map((m) => {
      const f = forecast(m[0].kind, m[0].hours, t), y = mean(m.map((r) => r.percent));
      return { study, people: m[0].people, sex: m[0].sex ?? "mixed", kind: m[0].kind, hours: m[0].hours, average: y, low: f.range[0], high: f.range[1], inside: +(y >= f.range[0] && y <= f.range[1]) };
    });
  }));
}
