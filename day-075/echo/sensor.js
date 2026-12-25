'use strict';
const { free } = require('./maps');
const rays = [
  [0, -1],
  [1, -1],
  [1, 0],
  [1, 1],
  [0, 1],
  [-1, 1],
  [-1, 0],
  [-1, -1],
];
const range = 4;
// A grid beam reports how many cell centres are clear, capped at four.
// For a diagonal, stop before touching a blocked corner.
function scan(map, x, y) {
  if (!free(map, x, y)) throw Error('Scan origin must be free.');
  return rays.map(([u, v]) => {
    let i = 0,
      a = x,
      b = y;
    while (
      i < range &&
      free(map, a + u, b + v) &&
      (!u || !v || (free(map, a + u, b) && free(map, a, b + v)))
    ) {
      a += u;
      b += v;
      i++;
    }
    return i;
  });
}
function observe(ideal, rng, noise, loss) {
  if (!(noise > 0 && noise < 0.8 && loss >= 0 && loss <= 1)) throw Error('Invalid beam model.');
  return ideal.map((q) => {
    // Consume the same draws even when a reading drops, for paired benchmarks.
    const miss = rng(),
      bad = rng(),
      offset = 1 + rng.int(range);
    return miss < loss ? null : bad < noise ? (q + offset) % (range + 1) : q;
  });
}
module.exports = { rays, range, scan, observe };
