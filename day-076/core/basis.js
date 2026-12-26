'use strict';
const { W, H } = require('./grid');
const { raster } = require('./path');
const { fan } = require('./fan');
// Five independently adjustable segments per lane, with soft longitudinal edges.
function basis(s) {
  const atoms = [];
  for (const lane of raster(s.passes))
    for (let j = 0; j < 5; j++) {
      const y0 = (lane.from === 0 ? j : 4 - j) * 8;
      const indices = [],
        weights = [];
      for (let y = Math.max(0, y0 - 1); y < Math.min(H, y0 + 9); y++)
        for (let x = 0; x < W; x++) {
          const f = fan(x + 0.5 - lane.x, s.width);
          if (f < 1e-5) continue;
          const edge = y - y0;
          const factor =
            edge === -1 || edge === 8
              ? 0.2
              : (edge === 0 && y0 > 0) || (edge === 7 && y0 + 8 < H)
                ? 0.8
                : 1;
          indices.push(y * W + x);
          weights.push(f * factor);
        }
      atoms.push({ lane: lane.lane, segment: j, y0, indices, weights });
    }
  return atoms;
}
module.exports = { basis };
