// One engine from all usable published studies. Plan: docs/pooled/protocol.md
// Usage: node experiments/pooled.mjs docs/pooled artifacts/local/pooled
import { readFileSync, writeFileSync } from "node:fs";
import { fresh, capacity, lift, oneRep, options, published, rest } from "../prototype/static/fatigue.js";
import { mean } from "../prototype/static/personal.js";
import { around, convert, personal, usual } from "../prototype/static/session.js";
import { csv } from "./rest.mjs";

export const table = (text) => {
  const [head, ...lines] = text.trim().split(/\r?\n/).map((l) => l.split(","));
  return lines.map((l) => Object.fromEntries(head.map((k, i) => [k, l[i]])));
};
export const group = (rows, key) => {
  const out = new Map();
  for (const r of rows) {
    const k = key(r);
    if (!out.has(k)) out.set(k, []);
    out.get(k).push(r);
  }
  return out;
};
const range = (low, high, n) =>
  Array.from({ length: n }, (_, i) => low * (high / low) ** (i / (n - 1)));
export { options };

// Exploratory, added after the planned results: also learn today's capacity from
// every set done, not only the first. Each set counts the same.
export function relearn(sets, p) {
  const implied = [];
  let state = fresh();
  return sets.slice(1).map((s, i) => {
    const done = sets[i];
    // Solve reps = EPLEY (1 - load/best - fatigue) best/load for best.
    const now = (oneRep(done.load, done.reps)) / (1 - state.fast - state.slow);
    implied.push(now);
    const best = mean(implied);
    state = rest(lift(state, done.load, done.reps, best, p), s.rest, p);
    return capacity(state, s.load, best);
  });
}

// Forecast each later set. follow: use the reps actually done so far.
export function ahead(sets, p, follow = false) {
  const best = oneRep(sets[0].load, sets[0].reps);
  let state = lift(fresh(), sets[0].load, sets[0].reps, best, p);
  return sets.slice(1).map((s) => {
    state = rest(state, s.rest, p);
    const y = capacity(state, s.load, best);
    state = lift(state, s.load, follow ? s.reps : y, best, p);
    return y;
  });
}
const workout = (r) => r.reps.map((reps) => ({ load: 1, reps, rest: r.rest }));
const reps = (r, f) => mean(f.map((y, i) => Math.abs(y - r.reps[i + 1])));
const percent = (r, f) => (100 * reps(r, f)) / r.reps[0];

export function read(text) {
  return table(text).map((r) => ({
    ...r,
    rest: +r.rest,
    reps: r.reps.split(" ").map(Number),
  }));
}
// Each study counts equally, whatever number of rows it has.
export const perStudy = (rows, f) =>
  mean([...group(rows, (r) => r.study).values()].map((g) => mean(g.map(f))));

export function learner(rows) {
  const cost = new Map(rows.map((r) => [r, options.map((p) => percent(r, ahead(workout(r), p)))]));
  return (use) => {
    const studies = [...group(use, (r) => r.study).values()];
    let best = null;
    options.forEach((p, i) => {
      const score = mean(studies.map((g) => mean(g.map((r) => cost.get(r)[i]))));
      if (!best || score < best.score) best = { ...p, score };
    });
    return best;
  };
}
export const shares = (rows, base) => (k) => {
  const last = Math.max(...rows.map((r) => r.reps.length)) - 1;
  const at = Math.min(k, last);
  const seen = rows.filter((r) => r.reps.length > at);
  return perStudy(seen, (r) => r.reps[at] / (r.reps[base === "first" ? 0 : at - 1] || 1));
};
export function rates(rows, learn) {
  const of = (region) => learn(rows.filter((r) => r.region === region));
  return { all: learn(rows), upper: of("upper"), lower: of("lower") };
}

export function newLifter(rows) {
  const learn = learner(rows);
  const out = [];
  for (const [lab, test] of group(rows, (r) => r.lab)) {
    const train = rows.filter((r) => r.lab !== lab);
    const kept = shares(train, "first");
    const p = rates(train, learn);
    for (const r of test) {
      const sets = workout(r);
      const f = {
        repeat: r.reps.slice(1).map(() => r.reps[0]),
        share: r.reps.slice(1).map((_, i) => r.reps[0] * kept(i + 1)),
        published: ahead(sets, published),
        pooled: ahead(sets, p.all),
        region: ahead(sets, p[r.region]),
      };
      const line = { lab, study: r.study, exercise: r.exercise, load: r.load, rest: r.rest };
      for (const k in f) line[k] = percent(r, f[k]);
      for (const k in f) line[`${k}_reps`] = reps(r, f[k]);
      out.push(line);
    }
  }
  return out;
}

export function random(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
// Resample whole groups, then average as the score does.
export function interval(groups, score, draws = 4000, seed = 20261229) {
  const next = random(seed);
  const all = Array.from({ length: draws }, () =>
    score(groups.map(() => groups[Math.floor(next() * groups.length)])),
  ).sort((a, b) => a - b);
  return [all[Math.floor(0.025 * draws)], all[Math.floor(0.975 * draws)]];
}

// Real people. The personal rules are the app's own code.
export function people(rows, model) {
  const { p, kept } = model;
  const out = [];
  const lifters = group(
    rows.map((r) => ({ ...r, load: +r.load, reps: +r.reps, rest: +r.rest, set: +r.set })),
    (r) => `${r.study} ${r.person} ${r.exercise}`,
  );
  for (const mine of lifters.values()) {
    const { study, person, exercise, region } = mine[0];
    const visits = [...group(mine, (r) => +r.session)].sort((a, b) => a[0] - b[0]).map((v) => v[1]);
    visits.forEach((sets, v) => {
      const past = visits.slice(0, v);
      const model = ahead(sets, p[region], true);
      const again = relearn(sets, p[region]);
      sets.slice(1).forEach((s, i) => {
        const last = convert(sets[i], s.load);
        const line = {
          study, person, exercise, visit: v + 1, set: i + 2, actual: s.reps,
          repeat: last, share: last * kept(i + 1), model: model[i], relearn: again[i],
        };
        if (past.length) {
          line.usual = usual(past, sets.slice(0, i + 1), s.load).estimate;
          line.own = personal(past, sets.slice(0, i + 1), s, p[region]);
          line.blend = (line.usual + line.own) / 2;
          line.mix = (line.usual + line.relearn) / 2;
        }
        out.push(line);
      });
    });
  }
  return out;
}
// Each person counts equally within a file, each file equally.
export function files(rows, keys) {
  return [...group(rows, (r) => r.study)].map(([study, mine]) => {
    const each = [...group(mine, (r) => r.person).values()].map((g) =>
      Object.fromEntries(keys.map((k) => [k, mean(g.map((r) => Math.abs(r[k] - r.actual)))])),
    );
    return { study, each, people: each.length, sets: mine.length,
      ...Object.fromEntries(keys.map((k) => [k, mean(each.map((e) => e[k]))])) };
  });
}
export function gap(scored, a, b) {
  const diff = (f) => mean(f.each.map((e) => e[a] - e[b]));
  const next = random(20261229);
  const all = Array.from({ length: 4000 }, () =>
    mean(scored.map((f) => diff({ each: f.each.map(() => f.each[Math.floor(next() * f.each.length)]) }))),
  ).sort((x, y) => x - y);
  return { gap: mean(scored.map(diff)), low: all[100], high: all[3899] };
}

// The miss that 80% of forecasts stay within, each person counting equally within
// a file and each file equally. held_out takes it from the other files.
export function ranges(rows, rule) {
  const all = [...group(rows, (r) => r.study)].map(([study, mine]) => ({
    study, each: [...group(mine, (r) => r.person).values()] }));
  const radius = (fs) => {
    const miss = fs.flatMap((f) => f.each.flatMap((g) => g.map((r) =>
      [Math.abs(r[rule] - r.actual), 1 / fs.length / f.each.length / g.length]))).sort((a, b) => a[0] - b[0]);
    let seen = 0;
    return miss.find(([, w]) => (seen += w) >= 0.8)[0];
  };
  const inside = (f, size) => mean(f.each.map((g) => mean(g.map((r) => {
    const [low, high] = around(r[rule], size);
    return +(r.actual >= low && r.actual <= high);
  }))));
  const size = radius(all);
  return all.map((f) => ({ rule, radius: size, study: f.study, inside: inside(f, size),
    held_out: inside(f, radius(all.filter((x) => x !== f))) }));
}

export function repeats(rows) {
  const first = rows.filter((r) => +r.set === 1 && ["retest", "nitrate"].includes(r.study));
  const out = [];
  for (const [exercise, mine] of group(first, (r) => `${r.study} ${r.exercise}`)) {
    const spread = [], change = [];
    for (const g of group(mine, (r) => r.person).values())
      for (const same of group(g, (r) => r.load).values()) {
        if (same.length < 2) continue;
        const y = same.map((r) => +r.reps), m = mean(y);
        spread.push({ v: y.reduce((s, x) => s + (x - m) ** 2, 0), n: y.length - 1 });
        change.push(Math.abs(y[1] - y[0]));
      }
    const sd = Math.sqrt(spread.reduce((s, x) => s + x.v, 0) / spread.reduce((s, x) => s + x.n, 0));
    out.push({ test: exercise, people: spread.length, sd, floor: sd * Math.sqrt(2 / Math.PI), last_time: mean(change) });
  }
  return out;
}

const hours = { h24: 24, h48: 48, h72: 72 };
export function between(rows) {
  const data = rows.map((r) => {
    const c = (k) => (r[k] ? 100 * (r[k] / r.before - 1) : null);
    return { study: r.study, kind: r.kind, person: r.person, after: c("after"), h24: c("h24"), h48: c("h48"), h72: c("h72") };
  });
  const taus = range(6, 400, 60);
  const out = [];
  for (const [kind, all] of group(data, (r) => r.kind))
    for (const [study, test] of group(all, (r) => r.study)) {
      const train = all.filter((r) => r.study !== study);
      const average = {};
      for (const k in hours) {
        const seen = train.filter((r) => r[k] !== null);
        average[k] = seen.length ? perStudy(seen, (r) => r[k]) : null;
      }
      const seen = train.filter((r) => r.after !== null);
      const miss = (tau) => perStudy(seen, (r) =>
        mean(Object.keys(hours).filter((k) => r[k] !== null).map((k) => Math.abs(r[k] - r.after * Math.exp(-hours[k] / tau)))));
      const tau = seen.length ? taus.reduce((a, b) => (miss(b) < miss(a) ? b : a)) : null;
      for (const k in hours)
        for (const r of test)
          if (r[k] !== null && average[k] !== null)
            out.push({ kind, study, person: r.person, hours: hours[k], actual: r[k], none: 0, average: average[k],
              fade: r.after === null || tau === null ? null : r.after * Math.exp(-hours[k] / tau), tau });
    }
  return out;
}
export function betweenSummary(rows) {
  const out = [];
  for (const [key, mine] of group(rows, (r) => `${r.kind},${r.study},${r.hours}`)) {
    const [kind, study, h] = key.split(",");
    const err = (k) => mean([...group(mine, (r) => r.person).values()].map((g) => mean(g.map((r) => Math.abs(r[k] - r.actual)))));
    out.push({ kind, study, hours: +h, people: new Set(mine.map((r) => r.person)).size, change: mean(mine.map((r) => r.actual)),
      none: err("none"), average: err("average"), fade: mine[0].fade === null ? "" : err("fade") });
  }
  return out;
}

if (process.argv[1] === import.meta.filename) {
  const [docs, local] = process.argv.slice(2);
  const save = (name, rows) => writeFileSync(`${docs}/${name}.csv`, csv(rows));
  const rows = read(readFileSync(`${docs}/sets.csv`, "utf8"));
  const one = newLifter(rows);
  save("new-lifter", one);
  const names = ["repeat", "share", "published", "pooled", "region"];
  const totals = names.map((k) => ({ rule: k, percent: perStudy(one, (r) => r[k]), reps: perStudy(one, (r) => r[`${k}_reps`]) }));
  const labs = [...group(one, (r) => r.lab).values()];
  // A lab drawn twice counts twice.
  const drawn = (a, b) => (picked) => mean(picked.flatMap((g) => [...group(g, (r) => r.study).values()].map((s) => mean(s.map((r) => r[a] - r[b])))));
  const contrasts = names.slice(0, 4).map((k) => {
    const [low, high] = interval(labs, drawn("region", k));
    return { test: "new lifter, % of set 1", contrast: `region minus ${k}`, gap: drawn("region", k)(labs), low, high };
  });
  const p = rates(rows, learner(rows));
  save("rates", Object.entries(p).map(([group, r]) => ({ group, fast_half_life_min: Math.LN2 / r.fast / 60, slow_half_life_min: Math.LN2 / r.slow / 60, slow_share: r.share, fit_error_percent: r.score })));
  const real = table(readFileSync(`${local}/sets.csv`, "utf8"));
  const each = people(real.filter((r) => r.study !== "retest"), { p, kept: shares(rows, "previous") });
  const start = files(each.filter((r) => r.visit === 1), ["repeat", "share", "model", "relearn"]);
  const later = files(each.filter((r) => r.visit > 1), ["repeat", "share", "model", "usual", "own", "blend", "relearn", "mix"]);
  save("ranges", [...ranges(each.filter((r) => r.visit === 1), "share"),
    ...["usual", "blend"].flatMap((k) => ranges(each.filter((r) => r.visit > 1), k))]);
  const tidy = (stage, f) => f.map(({ each, ...r }) => ({ stage, ...Object.fromEntries(["study", "people", "sets", "repeat", "share", "model", "usual", "own", "blend", "relearn", "mix"].map((k) => [k, r[k] ?? ""])) }));
  save("people", [...tidy("no history", start), ...tidy("with history", later)]);
  for (const [test, f, a, b] of [
    ["people, no history, reps", start, "model", "share"], ["people, no history, reps", start, "model", "repeat"],
    ["people, with history, reps", later, "blend", "usual"], ["people, with history, reps", later, "own", "usual"], ["people, with history, reps", later, "model", "usual"],
    ["exploratory, no history, reps", start, "relearn", "share"], ["exploratory, with history, reps", later, "mix", "usual"], ["exploratory, with history, reps", later, "mix", "blend"]])
    contrasts.push({ test, contrast: `${a} minus ${b}`, ...gap(f, a, b) });
  save("new-lifter-summary", totals);
  save("repeats", repeats(real));
  const recovery = between(table(readFileSync(`${local}/days.csv`, "utf8")));
  save("recovery", betweenSummary(recovery));
  for (const kind of ["usual", "damaging"])
    for (const rule of ["average", "fade"]) {
      const seen = recovery.filter((r) => r.kind === kind && r[rule] !== null);
      const f = files(seen, ["none", rule]);
      const wins = f.filter((x) => x[rule] < x.none).length;
      contrasts.push({ test: `recovery, ${kind}, % (better in ${wins} of ${f.length} studies)`, contrast: `${rule} minus no change`, ...gap(f, rule, "none") });
    }
  save("contrasts", contrasts);
}
