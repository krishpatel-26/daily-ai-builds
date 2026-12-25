'use strict';
const { range, scan } = require('./sensor');
const entropy = (p) => p.reduce((s, w) => (w > 0 ? s - w * Math.log2(w) : s), 0);
const predict = (map, x, y) => map.starts.map((s) => scan(map, x + s.x, y + s.y));
function update(prior, signatures, z, noise) {
  if (
    prior.length !== signatures.length ||
    !(noise > 0 && noise < 0.8) ||
    z.length !== 8 ||
    z.some((q) => q !== null && (!Number.isInteger(q) || q < 0 || q > range))
  )
    throw Error('Invalid observation.');
  const scores = signatures.map((beams, i) =>
    beams.reduce(
      (s, q, k) => (z[k] === null ? s : s + Math.log(z[k] === q ? 1 - noise : noise / range)),
      Math.log(prior[i])
    )
  );
  const top = Math.max(...scores);
  const weights = scores.map((s) => Math.exp(s - top));
  const sum = weights.reduce((a, b) => a + b);
  return weights.map((w) => w / sum);
}
// For an ideal sensor H(scan | start) = 0, so I(start;scan) = H(scan).
function information(p, signatures) {
  const groups = new Map();
  signatures.forEach((s, i) => {
    const k = s.join(',');
    groups.set(k, (groups.get(k) || 0) + p[i]);
  });
  return entropy([...groups.values()]);
}
module.exports = { entropy, predict, update, information };
