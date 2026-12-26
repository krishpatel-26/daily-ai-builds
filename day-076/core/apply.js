'use strict';
function add(field, atom, dose) {
  for (let k = 0; k < atom.indices.length; k++) field[atom.indices[k]] += dose * atom.weights[k];
}
function apply(input, atoms, doses) {
  if (atoms.length !== doses.length || doses.some((z) => !Number.isFinite(z) || z < 0 || z > 1))
    throw Error('Expected one bounded dose per segment');
  const field = Float64Array.from(input);
  atoms.forEach((a, i) => add(field, a, doses[i]));
  return field;
}
module.exports = { add, apply };
