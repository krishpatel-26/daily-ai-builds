'use strict';
const { validate } = require('./grid');
const { settings } = require('./config');
const { basis } = require('./basis');
const { apply } = require('./apply');
const { optimize } = require('./optimize');
const { metrics } = require('./metrics');
function compare(input, options, cap = 0.65) {
  validate(input);
  const atoms = basis(settings(options));
  const opt = optimize(input, atoms, cap);
  const average = opt.doses.reduce((s, x) => s + x, 0) / atoms.length;
  const uniform = apply(
    input,
    atoms,
    atoms.map(() => average),
  );
  const segments = atoms.map(({ lane, segment, y0 }, i) => ({ lane, segment, y0, dose: opt.doses[i] }));
  return {
    segments,
    rounds: opt.rounds,
    average,
    fields: [input, uniform, opt.field],
    scores: [input, uniform, opt.field].map(metrics),
  };
}
module.exports = { compare };
