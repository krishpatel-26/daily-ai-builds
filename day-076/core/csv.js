'use strict';
const { W, H, validate } = require('./grid');
function parse(text) {
  if (text.length > 160000) throw Error('CSV too large');
  const rows = text.trim().split(/\r?\n/);
  if (rows.length !== H) throw Error('Expected exactly 40 rows');
  const values = rows.flatMap((line, i) => {
    const cells = line.split(',').map((c) => c.trim());
    if (cells.length !== W || cells.some((s) => !/^\d*\.?\d+(?:e[+-]?\d+)?$/i.test(s)))
      throw Error('Check row ' + (i + 1) + ' for 64 decimal numbers');
    return cells.map(Number);
  });
  return Float64Array.from(validate(values));
}
function csv(field) {
  return (
    Array.from({ length: H }, (_, j) => Array.from(field.slice(j * W, (j + 1) * W)).join(',')).join(
      '\n',
    ) + '\n'
  );
}
module.exports = { parse, csv };
