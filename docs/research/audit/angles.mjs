// Offline kinematic checks for the pinned Tenset figure, without rendering.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {angle, sub, sourcePose, channels, animate} from '../phase-03/visuals/render/rig.mjs';

const read = path => JSON.parse(readFileSync(process.argv[2]+'/'+path, 'utf8'));
const sk = read('data/motion-templates/skeleton.json');
const {motion} = read('src/features/figure/motion/baked/102-incline-dumbbell-press.json');
const rows = channels(motion, Buffer.from(motion.data, 'base64'));
assert.equal(rows.length, 111);
function elbows(bones) {
  return ['L','R'].map(side => {
    const [a,b,c] = ['upperarm01','lowerarm01','wrist'].map(k => bones[k+'_'+side].pos);
    return angle(sub(b,a),sub(c,b));
  });
}
const source = rows.map(q => sourcePose(sk,q));
const poses = Array.from({length:112}, (_,i) => animate(sk,source[0],rows[0],i/111));
assert.deepEqual(poses.at(-1),poses[0]);
for (const bones of [...source,...poses.map(p => p.bones)]) {
  for (const {rot,pos} of Object.values(bones)) assert([...rot,...pos].every(Number.isFinite));
}
for (const [i,expected] of [[0,13.1],[36,92.5],[60,143.5]]) {
  const values = elbows(source[i]);
  assert(values.every(v => Math.abs(v-expected) <= .05));
  console.log(i,values);
}
console.log('adapted range', ...[Math.min,Math.max].map(f => f(...poses.flatMap(p => elbows(p.bones)))));
