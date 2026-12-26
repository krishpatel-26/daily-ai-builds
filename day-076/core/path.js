'use strict';
const { W, H } = require('./grid');
// Vertical serpentine sweeps in panel coordinates. Turns are uncoated.
function raster(n) {
  return Array.from({ length: n }, (_, i) => ({
    lane: i,
    x: ((i + 0.5) * W) / n,
    from: i % 2 ? H : 0,
    to: i % 2 ? 0 : H,
  }));
}
module.exports = { raster };
