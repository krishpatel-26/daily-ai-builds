'use strict';
const { episode } = require('./episode');
function compare(map, { trials = 120, noise = 0.12, loss = 0.12, seed = 75000 } = {}) {
  if (!Number.isInteger(trials) || trials < 1 || trials > 3000) throw Error('Use 1–3000 trials.');
  const policies = ['active', 'random'];
  return policies.map((policy) => {
    const totals = { policy, trials, correct: 0, wrong: 0, unresolved: 0 };
    const scans = [];
    for (let i = 0; i < trials; i++) {
      const r = episode(map, { truth: i % map.starts.length, seed: seed + i, noise, loss, policy });
      totals[r.outcome]++;
      if (r.outcome === 'correct') scans.push(r.records.length);
    }
    scans.sort((a, b) => a - b);
    const mid = Math.floor(scans.length / 2);
    return {
      ...totals,
      medianCorrectScans: scans.length
        ? (scans[mid] + scans[Math.floor((scans.length - 1) / 2)]) / 2
        : null,
    };
  });
}
module.exports = { compare };
