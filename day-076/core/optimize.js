'use strict';
const { add } = require('./apply');
// Cyclic coordinate descent on a convex, bounded least-squares problem.
// Maintain the predicted field so each coordinate update is sparse.
function optimize(input, atoms, cap, iterations = 50) {
  if (!Number.isFinite(cap) || cap < 0 || cap > 1) throw Error('Invalid correction cap');
  const field = Float64Array.from(input);
  const doses = atoms.map(() => 0);
  const denom = atoms.map((a) => a.weights.reduce((s, w) => s + w * w, 0));
  let rounds = 0;
  for (let r = 0; r < iterations; r++) {
    let delta = 0;
    atoms.forEach(({ indices, weights }, j) => {
      let residual = 0;
      for (let k = 0; k < indices.length; k++) residual += weights[k] * (1 - field[indices[k]]);
      const next = Math.max(0, Math.min(cap, doses[j] + residual / denom[j]));
      const step = next - doses[j];
      if (step) add(field, atoms[j], step);
      doses[j] = next;
      delta = Math.max(delta, Math.abs(step));
    });
    rounds++;
    if (delta < 1e-7) break;
  }
  return { field, doses, rounds };
}
module.exports = { optimize };
