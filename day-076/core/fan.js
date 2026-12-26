'use strict';
// Gaussian cross-track intensity. Width is the full width at half maximum.
function fan(offset, width) {
  return Math.exp(-4 * Math.LN2 * (offset / width) ** 2);
}
module.exports = { fan };
