// Does wider research make the engine more accurate? Plan: docs/wider/protocol.md
// Usage: node experiments/wider.mjs docs/wider artifacts/local/wider artifacts/local/pooled
import { readFileSync, writeFileSync } from "node:fs";
import { oneRep, pooled, replay } from "../prototype/static/fatigue.js";
import { mean } from "../prototype/static/personal.js";
import { around, radius, usual } from "../prototype/static/session.js";
import { ahead, between, files, gap, group, interval, learner, people, perStudy, rates, read, shares, table } from "./pooled.mjs";
import { csv } from "./rest.mjs";

const off = (r, f) => (100 * mean(f.map((y, i) => Math.abs(y - r.reps[i + 1])))) / r.reps[0];
const sets = (r) => r.reps.map((reps) => ({ load: 1, reps, rest: r.rest }));

// Test 1. Everything is frozen as fitted to the first 18 studies.
export function newGroups(rows, old, p = pooled) {
  const kept = shares(old, "first");
  return rows.map((r) => {
    const engine = ahead(sets(r), p[r.region]);
    const share = r.reps.slice(1).map((_, i) => r.reps[0] * kept(i + 1));
    const later = r.reps.slice(1);
    return {
      lab: r.lab, study: r.study, exercise: r.exercise, people: r.people, load: r.load, rest: r.rest,
      repeat: off(r, later.map(() => r.reps[0])), share: off(r, share), engine: off(r, engine),
      share_reps: (off(r, share) * r.reps[0]) / 100, engine_reps: (off(r, engine) * r.reps[0]) / 100,
      // Positive means the engine expects more reps than were done.
      engine_bias: (100 * mean(engine.map((y, i) => y - later[i]))) / r.reps[0],
    };
  });
}
const byStudy = (key) => (picked) =>
  mean(picked.flatMap((g) => [...group(g, (r) => r.study).values()].map((s) => mean(s.map(key)))));
export function labGap(scored, key) {
  const labs = [...group(scored, (r) => r.lab).values()];
  const [low, high] = interval(labs, byStudy(key));
  return { gap: byStudy(key)(labs), low, high };
}
// Error on each old lab, fitted with and without the new studies.
export function adding(old, fresh) {
  const all = [...old, ...fresh];
  const learn = learner(all);
  return [...group(old, (r) => r.lab)].flatMap(([lab, test]) => {
    const fit = (rows) => rates(rows.filter((r) => r.lab !== lab), learn);
    const [a, b] = [fit(old), fit(all)];
    return test.map((r) => ({
      lab, study: r.study, exercise: r.exercise, rest: r.rest,
      without: off(r, ahead(sets(r), a[r.region])), with: off(r, ahead(sets(r), b[r.region])),
    }));
  });
}

// Test 2, groups. Reps left is stated, or what Epley allows at this load minus set 1.
export function early(rows, old) {
  const kept = shares(old, "first");
  return rows.map((r) => {
    const at = r.at.split(" ").map(Number), y = r.reps.split(" ").map(Number);
    const rir = r.rir === "" ? Math.max(0, 30 * (100 / r.load - 1) - y[0]) : +r.rir;
    const plan = Array.from({ length: at.at(-1) }, (_, i) => ({ load: 1, rest: +r.rest, rir, ...(i ? {} : { reps: y[0] }) }));
    const engine = replay(plan, pooled[r.region]);
    const miss = (f) => (100 * mean(at.slice(1).map((k, i) => Math.abs(f(k) - y[i + 1])))) / y[0];
    return {
      study: r.study, exercise: r.exercise, people: r.people, rest: r.rest, stop: r.stop, rir,
      repeat: miss(() => y[0]), share: miss((k) => y[0] * kept(k - 1)), engine: miss((k) => engine[k - 2]),
      last: y.at(-1), engine_last: engine.at(-1),
    };
  });
}
// Test 2, real people. History is earlier weeks of the same lift and speed-loss group.
export function earlyPeople(rows, kept) {
  const out = [];
  for (const mine of group(rows, (r) => `${r.person} ${r.group} ${r.exercise}`).values()) {
    const days = [...group(mine, (r) => `${r.week} ${r.day}`).values()].map((d) => {
      const sorted = d.map((r) => ({ set: +r.set, load: 1, reps: +r.reps, left: +r.left })).sort((a, b) => a.set - b.set);
      const end = sorted.findIndex((s, i) => s.set !== i + 1);
      return { week: +d[0].week, sets: end < 0 ? sorted : sorted.slice(0, end) };
    });
    for (const { week, sets: today } of days) {
      const past = days.filter((d) => d.week < week).sort((a, b) => a.week - b.week).map((d) => d.sets);
      today.slice(1).forEach((s, i) => {
        const done = today.slice(0, i + 1), drop = usual(past, done, 1);
        if (!drop.seen) return;
        out.push({ study: "velocity", person: mine[0].person, exercise: mine[0].exercise, group: mine[0].group,
          female: mine[0].female, visits: past.length, actual: s.reps,
          repeat: done.at(-1).reps, share: done.at(-1).reps * kept(i + 1), usual: drop.estimate });
      });
    }
  }
  return out;
}

// Test 5. Forecasts come only from the first sweep's people.
export function recovery(groups, first) {
  const change = (r, k) => (r[k] ? 100 * (r[k] / r.before - 1) : null);
  const hours = ["h24", "h48", "h72"];
  const average = (kind, k) => {
    const seen = first.filter((r) => r.kind === kind && r[k]);
    return seen.length ? perStudy(seen, (r) => change(r, k)) : null;
  };
  return [...group(groups, (r) => `${r.study},${r.people}`).values()].flatMap((g) =>
    hours.flatMap((k) => {
      const seen = g.filter((r) => r[k]), { study, kind, people: who } = g[0];
      const expected = average(kind, k);
      return seen.length ? [{ study, kind, people: who, hours: +k.slice(1), change: mean(seen.map((r) => change(r, k))), average: expected ?? "" }] : [];
    }));
}

if (process.argv[1] === import.meta.filename) {
  const [docs, local, first] = process.argv.slice(2);
  const load = (path) => table(readFileSync(path, "utf8"));
  const save = (name, rows) => writeFileSync(`${docs}/${name}.csv`, csv(rows));
  const old = read(readFileSync("docs/pooled/sets.csv", "utf8"));
  const fresh = read(readFileSync(`${docs}/sets.csv`, "utf8"));
  const contrasts = [], totals = [];
  const total = (test, rows, names, each = (k) => perStudy(rows, (r) => r[k])) =>
    names.forEach((rule) => totals.push({ test, studies: new Set(rows.map((r) => r.study)).size, rule, error: each(rule) }));

  const one = newGroups(fresh, old);
  save("groups", one);
  const engines = ["repeat", "share", "engine"];
  total("1. groups to failure (new labs) % of set 1", one.filter((r) => r.lab !== "katowice"), engines);
  total("1. groups to failure (known lab) % of set 1", one.filter((r) => r.lab === "katowice"), engines);
  const unseen = one.filter((r) => r.lab !== "katowice");
  const studied = ["bench press", "squat", "half squat", "knee extension"];
  for (const [name, rows] of [["all new labs", unseen], ["lifts already in the app", unseen.filter((r) => studied.includes(r.exercise))], ["curls and calf raises", unseen.filter((r) => !studied.includes(r.exercise))]])
    contrasts.push({ test: `1. groups to failure (${name}) % of set 1`, contrast: "engine minus average share", ...labGap(rows, (r) => r.engine - r.share) });
  const added = adding(old, fresh);
  save("adding", added);
  total("1. old labs % of set 1", added, ["without", "with"]);
  contrasts.push({ test: "1. old labs % of set 1", contrast: "fitted with new studies minus without", ...labGap(added, (r) => r.with - r.without) });

  const stopped = early(load(`${docs}/early.csv`), old);
  save("early-groups", stopped);
  for (const [study, rows] of group(stopped, (r) => r.study)) total(`2. groups stopping early (${study}) % of set 1`, rows, engines);
  const kept = shares(old, "previous");
  const live = earlyPeople(load(`${local}/early.csv`), kept);
  const keys = ["repeat", "share", "usual"];
  const tidy = (test, f, names) => f.map(({ each, ...r }) => ({ test, study: r.study, people: r.people, sets: r.sets, ...Object.fromEntries(["repeat", "share", "model", "relearn", "both", "usual", "blend"].map((k) => [k, names.includes(k) ? r[k] : ""])) }));
  const scored = [];
  for (const [name, rows] of [["stopped early", live], ...["bench press", "squat"].map((e) => [`stopped early ${e}`, live.filter((r) => r.exercise === e)]), ...["low", "high"].map((g) => [`stopped early ${g} speed loss`, live.filter((r) => r.group === g)]), ["stopped early women", live.filter((r) => r.female === "1")], ["stopped early after six visits", live.filter((r) => r.visits >= 6)]]) {
    const f = files(rows, keys);
    scored.push(...tidy(name, f, keys));
    if (name === "stopped early") for (const b of ["repeat", "share"]) contrasts.push({ test: "2. people stopping early (reps)", contrast: `usual drop minus ${b === "repeat" ? "repeat last set" : "average share"}`, ...gap(f, "usual", b) });
  }

  const each = people(load(`${local}/sets.csv`), { p: pooled, kept }).map((r) => ({ ...r, both: (r.share + r.relearn) / 2, study: r.study === "calling" ? `calling ${r.exercise}` : r.study }));
  const start = ["repeat", "share", "model", "relearn", "both"], later = [...start.slice(0, 4), "usual", "blend"];
  const fileOf = (rows) => rows.map((r) => ({ ...r, study: r.study.split(" ")[0] }));
  const begin = each.filter((r) => r.visit === 1), after = each.filter((r) => r.visit > 1);
  scored.push(...tidy("to failure first session", files(begin, start), start), ...tidy("to failure later sessions", files(after, later), later));
  save("people", scored);
  const two = files(fileOf(begin), start), three = files(after, later);
  for (const [a, b] of [["relearn", "share"], ["both", "share"], ["model", "share"], ["repeat", "share"]])
    contrasts.push({ test: "3. people to failure first session (reps)", contrast: `${a} minus ${b}`, ...gap(two, a, b) });
  for (const [a, b] of [["blend", "usual"], ["blend", "share"], ["usual", "share"]])
    contrasts.push({ test: "3. people to failure later sessions (reps)", contrast: `${a} minus ${b}`, ...gap(three, a, b) });
  const inside = (rows, rule, size) => mean([...group(rows, (r) => r.person).values()].map((g) => mean(g.map((r) => {
    const [low, high] = around(r[rule], size);
    return +(r.actual >= low && r.actual <= high);
  }))));
  save("ranges", [...[...group(begin, (r) => r.study)].map(([study, g]) => ({ study, session: "first", rule: "average", range: radius.average, inside: inside(g, "share", radius.average) })),
    ...["usual", "blend"].map((k) => ({ study: "squat90", session: "later", rule: k, range: radius[k], inside: inside(after, k, radius[k]) }))]);

  const calls = load(`${local}/calls.csv`);
  save("calls", [...group(calls, (r) => `${r.exercise},${r.set}`).values()].flatMap((g) => ["three", "one"].map((k) => {
    const seen = g.filter((r) => r[k] !== "").map((r) => +r[k]);
    return { exercise: g[0].exercise, set: g[0].set, called: k, lifters: seen.length, miss: mean(seen.map(Math.abs)), direction: mean(seen), within_one: mean(seen.map((y) => +(Math.abs(y) <= 1))) };
  })));

  const days = recovery(load(`${docs}/days.csv`), load(`${first}/days.csv`));
  save("recovery", days);
  // Hours count equally within a group, and groups within a study.
  for (const [study, rows] of group(days, (r) => r.study))
    total(`5. recovery after ${rows[0].kind} training (${study}) points`, rows, ["none", "average"], (rule) =>
      mean([...group(rows, (r) => r.people).values()].map((g) => mean(g.map((r) => Math.abs(r.change - (rule === "none" ? 0 : r.average)))))));
  save("totals", totals);
  save("contrasts", contrasts);
}
