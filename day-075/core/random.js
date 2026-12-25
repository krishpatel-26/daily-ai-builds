'use strict';
// Mulberry32. Scenario, observation and exploration streams have different seeds.
function stream(seed) {
  let x = seed >>> 0;
  function uniform() {
    x = (x + 0x6d2b79f5) | 0;
    let z = Math.imul(x ^ (x >>> 15), 1 | x);
    z = (z + Math.imul(z ^ (z >>> 7), 61 | z)) ^ z;
    return ((z ^ (z >>> 14)) >>> 0) / 4294967296;
  }
  uniform.int = (n) => Math.floor(uniform() * n);
  uniform.normal = () => Math.sqrt(-2 * Math.log(1 - uniform())) * Math.cos(2 * Math.PI * uniform());
  return uniform;
}
module.exports = { stream };
