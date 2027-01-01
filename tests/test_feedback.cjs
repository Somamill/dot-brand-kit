"use strict";
const { validate } = require("../scripts/check-feedback.cjs");
const sample = require("../fixtures/feedback/success.json");
const assert = require("node:assert/strict");
const copy = () => JSON.parse(JSON.stringify(sample));
let checks = 0;
const pass = x => { assert.equal(validate(x), true); ++checks; };
const reject = x => { assert.throws(() => validate(x)); ++checks; };
pass(copy());
for (const outcome of ["failed", "cancelled", "noop"]) {
  const x = copy(); x.events[1].outcome = outcome; x.events[2].outcome = outcome;
  reject(x);
  Object.assign(x.events[2], { motion: false, haptic: false, sound: false }); pass(x);
}
for (const order of [[0,2,1],[0,1,1,2],[0,1,2,2],[0,0,1,2],[1,2],[0,1]]) {
  const x = copy(); x.events = order.map(i => x.events[i]); reject(x);
}
for (const patch of [{visual:false},{accessible:false},{outcome:"failed"},{haptic:1},{personalText:"not allowed"}]) {
  const x = copy(); Object.assign(x.events[2], patch); reject(x);
}
for (const [patch, channel] of [[{reduceMotion:true},"motion"],[{haptics:false},"haptic"],[{sound:false},"sound"],[{foreground:false},"motion"],[{quiet:true},"haptic"]]) {
  const x = copy(); x.events[2][channel] = true;
  x.events.splice(2,0,{kind:"preferences",values:{...x.preferences,...patch}}); reject(x);
  Object.assign(x.events[3], {motion:false,haptic:false,sound:false}); pass(x);
}
const retry = copy(); retry.events.push(...retry.events.map(e => ({...e,id:"fixture-2"}))); pass(retry);
for (const patch of [{id:"person123"},{readingTitle:"not allowed"},{kind:"unknown"},{id:42}]) {
  const x=copy(); Object.assign(x.events[0], patch); reject(x);
}
for (const version of [true, 2, "1"]) { const x = copy(); x.schemaVersion=version; reject(x); }
console.log(checks + " synthetic feedback assertions passed (not native validation)");
