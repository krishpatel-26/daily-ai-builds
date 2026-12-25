'use strict';
const { stream } = require('../core/random');
const { observe } = require('./sensor');
const { predict, update, entropy } = require('./belief');
const { plan, wander } = require('./planner');
const threshold = 0.985,
  limit = 14;
function episode(map, { seed = 42, truth = 1, noise = 0.12, loss = 0.12, policy = 'active' } = {}) {
  if (!Number.isInteger(truth) || !map.starts[truth] || !['active', 'random'].includes(policy))
    throw Error('Invalid episode.');
  const sensor = stream(seed),
    explorer = stream(seed ^ 0xab910f4);
  const records = [];
  let x = 0,
    y = 0,
    p = map.starts.map(() => 1 / map.starts.length),
    last = null,
    distance = 0;
  for (let t = 0; t <= limit; t++) {
    const signatures = predict(map, x, y);
    const z = observe(signatures[truth], sensor, noise, loss);
    const prior = entropy(p);
    p = update(p, signatures, z, noise);
    const max = Math.max(...p),
      guess = p.indexOf(max);
    const bits = entropy(p),
      state = { x, y, p };
    const target = policy === 'active' ? plan(map, state) : null;
    const move = policy === 'active' ? target?.path[0] : wander(map, state, explorer, last);
    const status =
      max >= threshold
        ? 'locked'
        : t >= limit
          ? 'timeout'
          : !target && policy === 'active'
            ? 'ambiguous'
            : 'seeking';
    records.push({
      ...state,
      t,
      distance,
      z,
      signatures,
      guess,
      max,
      bits,
      prior,
      status,
      action: status === 'seeking' ? move?.[2] || 'Rescan' : 'Hold',
      target: status === 'seeking' ? target : null,
    });
    if (status !== 'seeking') break;
    if (move) {
      x += move[0];
      y += move[1];
      distance++;
    }
    last = move;
  }
  const end = records.at(-1);
  return {
    records,
    truth,
    policy,
    noise,
    loss,
    seed,
    outcome: end.status === 'locked' ? (end.guess === truth ? 'correct' : 'wrong') : 'unresolved',
  };
}
module.exports = { episode, threshold, limit };
