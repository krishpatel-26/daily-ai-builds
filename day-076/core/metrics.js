'use strict';
function metrics(field) {
  let low = 0,
    high = 0,
    error = 0,
    mean = 0;
  for (const z of field) {
    if (z < 0.9) low++;
    if (z > 1.1) high++;
    error += (z - 1) ** 2;
    mean += z;
  }
  const n = field.length;
  return {
    inBand: (n - low - high) / n,
    low: low / n,
    high: high / n,
    rmse: Math.sqrt(error / n),
    mean: mean / n,
  };
}
module.exports = { metrics };
