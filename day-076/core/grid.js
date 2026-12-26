'use strict';
const W = 64,
  H = 40,
  N = W * H;
function grid(fn) {
  return Float64Array.from({ length: N }, (_, i) => fn(i % W, Math.floor(i / W)));
}
function validate(a) {
  if (a.length !== N || !Array.from(a).every((x) => Number.isFinite(x) && x >= 0 && x <= 5))
    throw Error('Use 40 rows of 64 coverage values between 0 and 5.');
  return a;
}
module.exports = { W, H, N, grid, validate };
