'use strict';
const { free } = require('./maps');
const { predict, information } = require('./belief');
const moves = [
  [0, -1, 'North'],
  [1, 0, 'East'],
  [0, 1, 'South'],
  [-1, 0, 'West'],
];
function available(map, x, y) {
  return moves.filter(([dx, dy]) => map.starts.every((s) => free(map, s.x + x + dx, s.y + y + dy)));
}
// BFS over shared displacements. No ground-truth index or future observation is available.
function plan(map, { x, y, p }, horizon = 8) {
  const q = [{ x, y, path: [] }],
    seen = new Set([x + ',' + y]);
  let best = null;
  for (let i = 0; i < q.length; i++) {
    const v = q[i],
      steps = v.path.length;
    const bits = information(p, predict(map, v.x, v.y));
    const score = bits / (1 + 0.28 * steps);
    if (bits > 1e-10 && (!best || score > best.score + 1e-10)) best = { ...v, bits, score };
    if (steps === horizon) continue;
    for (const move of available(map, v.x, v.y)) {
      const nx = v.x + move[0],
        ny = v.y + move[1],
        k = nx + ',' + ny;
      if (!seen.has(k)) {
        seen.add(k);
        q.push({ x: nx, y: ny, path: v.path.concat([move]) });
      }
    }
  }
  return best;
}
function wander(map, state, rng, last) {
  const legal = available(map, state.x, state.y);
  const forward = legal.filter((m) => !last || m[0] !== -last[0] || m[1] !== -last[1]);
  const choices = forward.length ? forward : legal;
  return choices.length ? choices[rng.int(choices.length)] : null;
}
module.exports = { moves, available, plan, wander };
