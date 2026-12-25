'use strict';
const { labels, modes, simulate } = require('./sim');
const { diagnose } = require('./analyze');
function evaluate(forest, shift = false, n = 100) {
  const counts = labels.map(() => [0, 0, 0, 0, 0]);
  const startSeed = shift ? 30000 : 20000;
  for (let y = 0; y < labels.length; y++)
    for (let i = 0; i < n; i++) {
      const { data, start } = simulate(modes[y], startSeed + 1000 * y + i, shift);
      const output = diagnose(forest, data, start + 49);
      counts[y][output.reason ? 4 : output.leader]++;
    }
  const total = n * 4;
  const correct = counts.reduce((s, row, i) => s + row[i], 0);
  const review = counts.reduce((s, row) => s + row[4], 0);
  return { total, correct, review, wrong: total - review - correct, counts };
}
module.exports = { evaluate };
