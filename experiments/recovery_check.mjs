// Does "Recovery now" hold on new people? Plan: docs/recovery-check/protocol.md
// Usage: node experiments/recovery_check.mjs docs/recovery-check artifacts/local/recovery-check artifacts/local/pooled
import { readFileSync, writeFileSync } from "node:fs";
import { mean } from "../prototype/static/personal.js";
import curves from "../prototype/static/recovery-curves.js";
import { curve, ready, steady } from "../prototype/static/recovery.js";
import { files, gap, group, random, table } from "./pooled.mjs";
import { build, percentiles, results, strengthGroups } from "./recovery.mjs";
import { csv } from "./rest.mjs";

export const read = (rows) =>
  rows.map((r) => ({ ...r, hours: +r.hours, soreness: r.soreness === "" ? null : +r.soreness, actual: (100 * r.now) / r.before }));

export function score(rows, tables, kind, fixed, other = tables) {
  return rows.map((r) => {
    const f = curve(kind ?? r.kind, r.hours, tables), g = curve(kind ?? r.kind, r.hours, other);
    const was = +(r.actual >= ready);
    return { ...r, was, chance: f.chance, error: (f.chance - was) ** 2, other: (g.chance - was) ** 2,
      fixed: (fixed - was) ** 2, everyone: (1 - was) ** 2, width: f.range[1] - f.range[0],
      inside: +(r.actual >= f.range[0] && r.actual <= f.range[1]), strength: r.actual, middle: f.estimate };
  });
}
const keys = ["error", "other", "fixed", "everyone", "inside", "was", "chance", "width", "strength", "middle"];
// files() scores |rule - actual|, so give it a target of zero.
export const byFile = (rows) => files(rows.map((r) => ({ ...r, actual: 0 })), keys);

// Difference between two groups of people, files equal, people resampled.
export function difference(rows, split, draws = 4000) {
  const person = (g) => [...group(g, (r) => r.person).values()].map((p) => mean(p.map((r) => r.actual)));
  const each = [...group(rows, (r) => r.study)].map(([study, g]) => ({ study, a: person(g.filter((r) => split(r))), b: person(g.filter((r) => !split(r))) }));
  const next = random(20270101), pick = (v) => mean(v.map(() => v[Math.floor(next() * v.length)]));
  const all = Array.from({ length: draws }, () => mean(each.map((e) => pick(e.a) - pick(e.b)))).sort((x, y) => x - y);
  return { files: each.length, first: each.reduce((n, e) => n + e.a.length, 0), second: each.reduce((n, e) => n + e.b.length, 0),
    difference: mean(each.map((e) => mean(e.a) - mean(e.b))), low: all[Math.round(draws * 0.025)], high: all[Math.round(draws * 0.975) - 1] };
}
export function correlation(pairs, draws = 4000) {
  const r = (v) => {
    const x = mean(v.map((p) => p[0])), y = mean(v.map((p) => p[1]));
    const s = (i, j) => v.reduce((t, p) => t + (p[i] - [x, y][i]) * (p[j] - [x, y][j]), 0);
    return s(0, 1) / Math.sqrt(s(0, 0) * s(1, 1));
  };
  const next = random(20270101);
  const all = Array.from({ length: draws }, () => r(pairs.map(() => pairs[Math.floor(next() * pairs.length)]))).sort((a, b) => a - b);
  return { r: r(pairs), low: all[Math.round(draws * 0.025)], high: all[Math.round(draws * 0.975) - 1] };
}
const spread = (rows) => {
  const p = percentiles(rows.map((r) => ({ v: r.actual, w: 1 })));
  return { middle: p[10], low: p[2], high: p[18] };
};

if (process.argv[1] === import.meta.filename) {
  const [docs, local, pooled] = process.argv.slice(2);
  const load = (path) => table(readFileSync(path, "utf8"));
  const save = (name, rows) => writeFileSync(`${docs}/${name}.csv`, csv(rows));
  const fresh = read(load(`${local}/people.csv`));
  const old = results(load(`${pooled}/days.csv`));
  const oldGroups = strengthGroups(load("docs/pooled/days.csv"), load("docs/wider/days.csv"));
  const newGroups = strengthGroups([], load(`${docs}/groups.csv`).map((r) => ({ ...r, measure: "MVC" })));
  const planned = build(old, oldGroups, "study"); // the version fixed before any scoring
  const share = (kind) => mean(byFile(score(old.filter((r) => r.kind === kind && r.hours && r.hours <= 72), curves, kind, 0)).map((f) => f.was));

  // Tests 1 to 3 and 9.
  const main = [], hours = [], tests = [];
  for (const kind of ["usual", "unfamiliar", "overload"]) {
    const as = kind === "overload" ? "usual" : kind;
    const rows = score(fresh.filter((r) => r.kind === kind && r.hours <= 72), curves, as, share(as), planned);
    const f = byFile(rows);
    main.push(...f.map(({ each: _, ...x }) => ({ kind, ...x })));
    for (const h of [24, 48, 72]) {
      const at = byFile(rows.filter((r) => r.hours === h));
      if (at.length) hours.push({ kind, hours: h, files: at.length, people: at.reduce((n, x) => n + x.people, 0), stated: mean(at.map((x) => x.chance)),
        ready: mean(at.map((x) => x.was)), range_holds: mean(at.map((x) => x.inside)), middle_forecast: mean(at.map((x) => x.middle)), average_strength: mean(at.map((x) => x.strength)) });
    }
    const add = (measure, value, low = "", high = "") => tests.push({ kind, measure, value, low, high });
    add("range holds", mean(f.map((x) => x.inside)));
    add("stated chance", mean(f.map((x) => x.chance)));
    add("share ready", mean(f.map((x) => x.was)));
    add("squared error", mean(f.map((x) => x.error)));
    for (const [k, name] of [["fixed", "one fixed chance"], ["everyone", "everybody is ready"], ["other", "studies counted equally"]]) {
      const g = gap(f, "error", k);
      add(`squared error minus ${name}`, g.gap, g.low, g.high);
    }
  }
  save("files", main);
  save("hours", hours);
  save("tests", tests);

  // Not in the plan: the steady chance the app now shows, chosen after the scores.
  const usual = score([...old, ...fresh].filter((r) => r.kind === "usual" && r.hours && r.hours <= 72), curves, null, steady);
  const even = byFile(usual), better = gap(even, "fixed", "error");
  save("steady", [
    ...even.map((f) => ({ what: f.study, people: f.people, ready: f.was, curve_error: f.error, steady_error: f.fixed, low: "", high: "" })),
    ...[24, 48, 72].map((h) => {
      const f = byFile(usual.filter((r) => r.hours === h)), people = f.reduce((n, x) => n + x.people, 0);
      return { what: `people at ${h} h`, people, ready: f.reduce((n, x) => n + x.was * x.people, 0) / people, curve_error: "", steady_error: "", low: "", high: "" };
    }),
    { what: "steady minus curve", people: even.reduce((n, x) => n + x.people, 0), ready: "", curve_error: "", steady_error: better.gap, low: better.low, high: better.high },
  ]);

  // Test 4.
  const source = load(`${docs}/groups.csv`);
  const averages = [...group(newGroups, (r) => `${r.study}|${r.people}|${r.hours}`).values()].map((g) => {
    const f = curve(g[0].kind, g[0].hours, curves), average = mean(g.map((r) => r.percent));
    const muscle = [...new Set(source.filter((r) => r.study === g[0].study).map((r) => r.muscle))].join(" and ");
    return { study: g[0].study, kind: g[0].kind, people: g[0].people, sex: g[0].sex, muscle, hours: g[0].hours, average, middle: f.estimate,
      low: f.range[0], high: f.range[1], inside: +(average >= f.range[0] && average <= f.range[1]) };
  });
  save("averages", averages);
  save("muscles", [...group(averages, (r) => `${r.kind}|${r.muscle}`).values()].map((g) => ({ kind: g[0].kind, muscle: g[0].muscle,
    studies: new Set(g.map((r) => r.study)).size, points: g.length, inside: mean(g.map((r) => r.inside)),
    too_high_by: mean([...group(g, (r) => r.study).values()].map((s) => mean(s.map((r) => r.middle - r.average)))) })));

  // Tests 5 to 9.
  const more = [];
  const add = (test, detail, x) => more.push({ test, detail, people: x.people ?? "", value: x.value, low: x.low ?? "", high: x.high ?? "" });
  for (const h of [24, 48]) {
    const r = fresh.filter((r) => r.kind === "none" && r.hours === h), s = spread(r);
    add("no training", `share ready at ${h} h`, { people: r.length, value: mean(r.map((x) => +(x.actual >= ready))) });
    add("no training", `middle and 80% of people at ${h} h`, { people: r.length, value: s.middle, low: s.low, high: s.high });
  }
  const sexed = fresh.filter((r) => ["velocity", "cooling", "overload"].includes(r.study));
  const say = (test, detail, d) => add(test, detail, { people: `${d.first} and ${d.second}`, value: d.difference, low: d.low, high: d.high });
  say("women minus men", "all three files at 24 h", difference(sexed.filter((r) => r.hours === 24), (r) => r.sex === "women"));
  for (const [study, h] of [["velocity", 24], ["cooling", 24], ["cooling", 48], ["cooling", 72], ["overload", 24], ["overload", 96]])
    say("women minus men", `${study} at ${h} h`, difference(sexed.filter((r) => r.study === study && r.hours === h), (r) => r.sex === "women"));
  const speed = fresh.filter((r) => r.study === "velocity");
  say("40% minus 20% loss of speed", "both sessions", difference(speed, (r) => r.arm === "40%"));
  for (const t of ["first", "second"]) say("40% minus 20% loss of speed", `${t} session`, difference(speed.filter((r) => r.test === t), (r) => r.arm === "40%"));
  for (const h of [24, 48, 72]) {
    const p = fresh.filter((r) => r.study === "cooling" && r.hours === h && r.soreness !== null).map((r) => [r.soreness, r.actual]), c = correlation(p);
    add("soreness and strength", `correlation at ${h} h`, { people: p.length, value: c.r, low: c.low, high: c.high });
  }
  for (const t of ["1RM squat", "1RM bench", "MVIC squat", "MVIC bench"]) for (const h of [24, 96]) {
    const r = fresh.filter((r) => r.study === "overload" && r.test === t && r.hours === h);
    add("hard week", `${t} at ${h} h: average`, { people: r.length, value: mean(r.map((x) => x.actual)) });
    add("hard week", `${t} at ${h} h: share ready`, { people: r.length, value: mean(r.map((x) => +(x.actual >= ready))) });
  }
  save("more", more);

  // Test 10. Each file from the others: the first studies only, or all of them.
  const usable = fresh.filter((r) => ["usual", "unfamiliar"].includes(r.kind));
  const everyone = [...old, ...usable], refit = [];
  for (const [study, test] of group(everyone.filter((r) => r.hours), (r) => r.study)) {
    const others = (rows) => rows.filter((r) => r.study !== study);
    const before = build(others(old), oldGroups, "person"), after = build(others(everyone), [...oldGroups, ...newGroups], "person");
    const use = test.filter((r) => r.hours <= 72);
    const a = byFile(score(use, before, null, 0, after))[0], b = byFile(score(use, after, null, 0))[0];
    refit.push({ kind: test[0].kind, study, new: +!old.some((r) => r.study === study), people: a.people, first_error: a.error, all_error: b.error,
      first_range: a.inside, all_range: b.inside, first_chance: a.chance, all_chance: b.chance, ready: a.was, each: a.each });
  }
  save("refit", refit.map(({ each: _, ...r }) => r));
  save("refit-summary", ["usual", "unfamiliar"].map((kind) => {
    const f = refit.filter((r) => r.kind === kind), g = gap(f, "other", "error"), m = (k) => mean(f.map((r) => r[k]));
    return { kind, files: f.length, people: f.reduce((n, r) => n + r.people, 0), first_error: m("first_error"), all_error: m("all_error"), change: g.gap, low: g.low, high: g.high,
      first_range: m("first_range"), all_range: m("all_range"), first_chance: m("first_chance"), all_chance: m("all_chance"), ready: m("ready") };
  }));
  const tables = build(everyone, [...oldGroups, ...newGroups], "person");
  save("refit-forecasts", ["usual", "unfamiliar"].flatMap((kind) => [24, 48, 72].map((h) => {
    const f = curve(kind, h, curves), g = curve(kind, h, tables);
    return { kind, hours: h, now: f.estimate, now_low: f.range[0], now_high: f.range[1], now_chance: f.chance, all: g.estimate, all_low: g.range[0], all_high: g.range[1], all_chance: g.chance };
  })));
}
