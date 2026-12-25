'use strict';
const { stream } = require('../core/random');
const { simulate, labels, modes } = require('./sim');
const { features, names } = require('./features');
function training(runs = 48) {
  const groups = [];
  for (let k = 0; k < labels.length; k++) {
    for (let i = 0; i < runs; i++) {
      const { data, start } = simulate(modes[k], 1000 + 200 * k + i);
      groups.push([19, 39, 59, 79].map((offset) => ({ x: features(data, start + offset), y: k })));
    }
  }
  return groups;
}
function counts(rows) {
  const freq = labels.map(() => 0);
  for (const row of rows) freq[row.y]++;
  return freq;
}
function impurity(rows) {
  if (!rows.length) return 0;
  return rows.length - counts(rows).reduce((s, n) => s + n * n, 0) / rows.length;
}
function grow(rows, random, depth = 0) {
  const freq = counts(rows);
  const leaf = () => freq.map((n) => n / rows.length);
  if (depth === 7 || rows.length < 10 || freq.includes(rows.length)) return leaf();
  const ids = new Set();
  while (ids.size < 4) ids.add(random.int(names.length));
  let best = null;
  for (const j of ids) {
    const values = rows.map((r) => r.x[j]);
    for (let a = 0; a < 10; a++) {
      const threshold = (values[random.int(rows.length)] + values[random.int(rows.length)]) / 2;
      const l = [],
        r = [];
      for (const row of rows) (row.x[j] < threshold ? l : r).push(row);
      if (l.length < 4 || r.length < 4) continue;
      const score = impurity(l) + impurity(r);
      if (!best || score < best.score) best = { score, l, r, j, threshold };
    }
  }
  if (!best) return leaf();
  return {
    j: best.j,
    t: best.threshold,
    l: grow(best.l, random, depth + 1),
    r: grow(best.r, random, depth + 1),
  };
}
function train(groups = training(), seed = 751) {
  const random = stream(seed);
  return Array.from({ length: 31 }, () => {
    const bag = groups.flatMap(() => groups[random.int(groups.length)]);
    return grow(bag, random);
  });
}
function score(forest, x) {
  if (x.length !== names.length || x.some((v) => !Number.isFinite(v))) throw Error('Invalid features.');
  const y = labels.map(() => 0);
  for (let node of forest) {
    while (!Array.isArray(node)) node = x[node.j] < node.t ? node.l : node.r;
    node.forEach((n, k) => (y[k] += n / forest.length));
  }
  const value = Math.max(...y);
  return { votes: y, leader: y.indexOf(value), value };
}
module.exports = { training, train, score };
