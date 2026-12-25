'use strict';
const fields = ['time_s', 'wheel_m', 'scan_m', 'wheel_rad', 'imu_rad', 'scan_rad'];
function parseCSV(text) {
  if (typeof text !== 'string' || text.length > 4000000) throw Error('Choose a CSV under 4 MB.');
  const lines = text
    .trim()
    .replace(/^\uFEFF/, '')
    .split(/\r?\n/);
  if (lines.length < 21 || lines.length > 20001) throw Error('Provide 20 to 20,000 samples.');
  const header = lines
    .shift()
    .split(',')
    .map((x) => x.trim());
  const order = fields.map((k) => header.indexOf(k));
  if (header.length !== fields.length || order.includes(-1))
    throw Error('Use the six columns in the example CSV.');
  let prev;
  return lines.map((line, i) => {
    const cells = line.split(',').map((x) => x.trim());
    if (
      cells.length !== fields.length ||
      cells.some((s) => !/^[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?$/i.test(s) || !Number.isFinite(+s))
    )
      throw Error('Invalid number or width on line ' + (i + 2) + '.');
    const row = Object.fromEntries(fields.map((k, j) => [k, +cells[order[j]]]));
    const t = row.time_s;
    if (t < 0 || t > 1e11 || (i && Math.abs(t - prev - 0.1) > 0.00501))
      throw Error('Expected ascending 10 Hz timestamps on line ' + (i + 2) + '.');
    if (fields.slice(1).some((k) => Math.abs(row[k]) > 10))
      throw Error('Check units on line ' + (i + 2) + '.');
    prev = t;
    return row;
  });
}
const csv = (rows) =>
  [fields.join(','), ...rows.map((row) => fields.map((k) => row[k].toFixed(8)).join(','))].join('\n') +
  '\n';
module.exports = { fields, parseCSV, csv };
