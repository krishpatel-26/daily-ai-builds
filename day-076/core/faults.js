'use strict';
function transfer(pattern, lane, total, y) {
  const mid = Math.floor(total / 2);
  if (pattern === 'starved' && Math.abs(lane - mid) <= 1) return 0.32;
  if (pattern === 'patch' && Math.abs(lane - mid) <= 1 && y >= 10 && y < 30) return 0.1;
  if (pattern === 'heavy' && lane === mid) return 2;
  return 1;
}
module.exports = { transfer };
