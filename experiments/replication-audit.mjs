import { readFileSync, writeFileSync } from "node:fs";
import { forecast } from "../prototype/static/recovery.js";
import { failureSet, around, radius } from "../prototype/static/session.js";
import { mean } from "../prototype/static/personal.js";
import { group, random, read, shares, table } from "./pooled.mjs";
import { csv } from "./rest.mjs";
import { score } from "./trainability.mjs";

const by = (rows, key) => [...group(rows, key).values()];
const avg = (rows, key) => mean(rows.map(r => r[key]));
function interval(gaps) {
  const rng = random(7007);
  const draws = Array.from({length: 4000}, () =>
    mean(gaps.map(() => gaps[Math.floor(rng() * gaps.length)]))
  ).sort((a,b) => a-b);
  return {gap:mean(gaps), low:draws[99], high:draws[3899]};
}

// Shrink the exact-rest share toward the baseline. No holdout labels enter training.
export function adjusted(rows, rest, position, baseline, last) {
  const eligible = rows.filter(r => r.rest === rest && r.reps.length > position);
  if (new Set(eligible.map(r => r.study)).size < 2) return baseline;
  return (baseline + last * shares(eligible, "previous")(position)) / 2;
}

export function intervalScore([lo,hi], y) {
  return hi-lo+10*Math.max(lo-y,0,y-hi);
}
export function replaySets(sets, train, fold = false) {
  const records = [];
  for (const [study, person, rest, reps] of sets) {
    const pool = fold ? train.filter(r => r.lab !== study) : train;
    const today = [];
    reps.forEach((y, i) => {
      if (i) {
        const last = reps[i-1];
        const base = fold ? last * shares(pool, "previous")(i)
          : failureSet([], today, {load:1, rest}, "lower").estimate;
        const candidate = adjusted(pool, rest, i, base, last);
        const hit = x => {
          const [l,h] = around(x, radius.average);
          return +(l <= y && y <= h);
        };
        const old = around(base,radius.average);
        const rounded = [Math.max(0,Math.round(base-radius.average)),Math.round(base+radius.average)];
        records.push({oldScore:intervalScore(old,y), newScore:intervalScore(rounded,y),
          newHit:+(rounded[0]<=y && y<=rounded[1]), study, person, repeat:Math.abs(last-y), base:Math.abs(base-y),
          candidate:Math.abs(candidate-y), coverage:hit(base), revised:hit(candidate)});
      }
      today.push({load:1, rest, reps:y});
    });
  }
  return by(records,r=>r.study).map(rows => {
    const people = by(rows,r=>r.person);
    const metrics = Object.fromEntries(["repeat","base","candidate","coverage","revised"]
      .map(k=>[k,mean(people.map(p=>avg(p,k)))]));
    if (!fold) {
      const delta = interval(people.map(p=>avg(p,"newScore")-avg(p,"oldScore")));
      Object.assign(metrics, {roundedCoverage:mean(people.map(p=>avg(p,"newHit"))),
        oldScore:mean(people.map(p=>avg(p,"oldScore"))), newScore:mean(people.map(p=>avg(p,"newScore"))),
        scoreLow:delta.low, scoreHigh:delta.high});
    } else {
      delete metrics.coverage;
      delete metrics.revised;
    }
    return {study:rows[0].study, units:people.length, sets:rows.length,...metrics,
      ...interval(people.map(p=>avg(p,"candidate")-avg(p,"base")))};
  });
}

export function strengthScores(rows) {
  return by(rows,r=>r[0]+":"+r[2]).flatMap(bucket=>{
    const [study,,hour] = bucket[0];
    const current = forecast("unknown",hour);
    const models = {unknown:current, usual:forecast("usual",hour),
      unfamiliar:forecast("unfamiliar",hour), fixed:{estimate:100,chance:1},
      even:{estimate:100,chance:0.5}};
    const people = by(bucket,r=>r[1]);
    return Object.entries(models).map(([model,f])=>{
      const scores = people.map(p=>p.map(([,,,a,b])=>score(f,100*b/a)));
      const metric = k=>mean(scores.map(p=>avg(p,k)));
      return {study,hour,model,people:people.length,observed:metric("strength"),estimate:f.estimate,
        mae:metric("mae"),ready:metric("ready"),chance:f.chance,brier:metric("brier"),
        coverage:f.range?metric("coverage"):"",falseYes:metric("falseYes"),falseNo:metric("falseNo"),
        ...interval(people.map((p,i)=>avg(scores[i],"mae")-
          mean(p.map(([,,,a,b])=>score(current,100*b/a).mae))))};
    });
  });
}

if (process.argv[1] === import.meta.filename) {
  const file = path=>readFileSync(path,"utf8");
  const save = (name,rows)=>writeFileSync("docs/replication-audit/"+name+".csv",csv(rows));
  const {strength,sets,means}=JSON.parse(file(process.argv[2]));
  const train=read(file("docs/pooled/sets.csv"));
  save("strength",strengthScores(strength));
  save("sets",replaySets(sets,train));
  const old=["pooled","wider"].flatMap(s=>table(file(process.argv[3]+"/"+s+"/sets.csv")));
  const visits=by(old.filter(r=>+r.session===1 && r.study!=="retest"),r=>[r.study,r.person,r.exercise].join("|"));
  const development=visits.filter(v=>v.every(r=>r.load===v[0].load)).map(v=>{
    if (!v.every((r,i)=>+r.set===i+1 && r.load===v[0].load)) throw Error("Check load or order");
    return [v[0].study,v[0].person,+v[0].rest,v.map(r=>+r.reps)];
  });
  save("development",replaySets(development,train));
  const labs=replaySets(train.map(r=>[r.lab,r.study,r.rest,r.reps]),train,true);
  save("labs",labs);
  console.log("Lab-wise paired gap",interval(labs.map(r=>r.gap)));
  const matched=by(means,r=>r[0]+":"+r[2]).filter(p=>p.some(r=>r[1]==="Short") && p.some(r=>r[1]==="Long"));
  save("length",by(matched,p=>p[0][0]).map(pairs=>{
    const at = key=>mean(pairs.map(p=>p.find(r=>r[1]===key)[3]));
    return {study:pairs[0][0][0],hours:pairs.length,long:at("Long"),short:at("Short"),gap:at("Long")-at("Short")};
  }));
}
