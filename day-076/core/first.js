'use strict';
const { grid } = require('./grid');
const { settings } = require('./config');
const { raster } = require('./path');
const { fan } = require('./fan');
const { transfer } = require('./faults');
function first(options, progress = 1) {
  const s = settings(options),
    path = raster(s.passes);
  if (!(progress >= 0 && progress <= 1)) throw Error('Progress outside panel');
  return grid((x, y) =>
    path.reduce((sum, lane) => {
      const t = (y + 0.5 - lane.from) / (lane.to - lane.from);
      if (lane.lane + t > progress * path.length) return sum;
      return (
        sum +
        (s.dose / 100) * fan(x + 0.5 - lane.x, s.width) * transfer(s.pattern, lane.lane, path.length, y)
      );
    }, 0),
  );
}
module.exports = { first };
