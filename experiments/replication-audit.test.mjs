import test from "node:test";
import assert from "node:assert/strict";
import { adjusted, intervalScore, replaySets, strengthScores } from "./replication-audit.mjs";

test("rest support requires independent studies at the same position", () => {
  const row = {study:"a",rest:180,reps:[10,8]};
  const b = {...row,study:"b"};
  assert.equal(adjusted([row,row],180,1,6,10),6);
  assert.equal(adjusted([row,b],60,1,6,10),6);
  assert.equal(adjusted([row,b],180,2,6,10),6);
  assert.equal(adjusted([row,b],180,1,6,10),7);
});

test("lab exclusion prevents a held-out series from moving its own correction", () => {
  const train = ["a","b","c"].map(lab=>({lab,study:lab,rest:180,reps:[10,8]}));
  const run = () => replaySets([["a",1,180,[10,7]]],train,true);
  const first = run();
  train[0].reps[1]=1;
  assert.deepEqual(run(),first);
  assert.equal(first[0].base,1);
});

test("paired observations give equal weight to each person and include exactly 90%", () => {
  const result = strengthScores([["s",1,24,100,90],["s",1,24,100,100],["s",2,24,100,70]]);
  const fixed = result.find(r=>r.model==="fixed");
  assert.equal(fixed.people,2);
  assert.equal(fixed.ready,0.5);
  assert.equal(fixed.mae,17.5);
  assert.equal(fixed.brier,0.5);
  assert.equal(intervalScore([3,7],9),24);
  assert.equal(intervalScore([3,7],3),4);
});
