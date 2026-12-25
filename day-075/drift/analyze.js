'use strict';
const { features, size } = require('./features');
const { score } = require('./forest');
const { labels } = require('./sim');
const gate = 0.7;
function diagnose(forest, data, end) {
  const x = features(data, end);
  const { votes, leader, value } = score(forest, x);
  let reason = '';
  const recent = data.slice(end - size + 1, end + 1);
  if (
    recent.some(
      (r) =>
        Math.max(Math.abs(r.wheel_m), Math.abs(r.scan_m)) > 0.15 ||
        Math.max(Math.abs(r.wheel_rad), Math.abs(r.imu_rad), Math.abs(r.scan_rad)) > 0.12
    )
  )
    reason = 'Motion outside the model range';
  else if (Math.max(x[9], x[10]) < 0.09) reason = 'Too little travel for diagnosis';
  else if (x[0] > 0.075 && x[2] > 0.048 && x[4] > 0.04 && x[8] < 0.3) reason = 'Several signals disagree';
  else if (value < gate) reason = 'Weak model agreement';
  return {
    x,
    votes,
    value,
    leader,
    label: reason ? 'Review' : labels[leader],
    reason,
    index: end,
    time: data[end].time_s,
  };
}
function analyze(forest, data) {
  if (data.length < size) throw Error('Need at least two seconds.');
  return data.slice(size - 1).map((_, i) => diagnose(forest, data, i + size - 1));
}
function intervals(steps) {
  const blocks = [];
  for (const d of steps) {
    if (blocks.at(-1)?.label === d.label) blocks.at(-1).last = d.index;
    else blocks.push({ label: d.label, first: d.index, last: d.index });
  }
  return blocks;
}
module.exports = { gate, diagnose, analyze, intervals };
