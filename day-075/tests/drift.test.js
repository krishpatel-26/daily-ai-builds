'use strict';
const test = require('node:test'),
  assert = require('node:assert/strict');
const { simulate, labels } = require('../drift/sim');
const { csv, parseCSV } = require('../drift/io');
const { features } = require('../drift/features');
const { train, score, training } = require('../drift/forest');
const { diagnose, intervals, analyze } = require('../drift/analyze');
const { evaluate } = require('../drift/evaluate');
const { readFileSync } = require('node:fs');
const data = simulate().data,
  forest = train(),
  text = csv(data);
test('CSV round trip', () => {
  const parsed = parseCSV(text);
  assert.equal(parsed.length, 260);
  assert.ok(Math.abs(parsed[5].wheel_m - data[5].wheel_m) < 1e-8);
});
test('columns can arrive reordered', () => {
  const transposed = text
    .trim()
    .split('\n')
    .map((line) => line.split(',').reverse().join(','))
    .join('\n');
  assert.deepEqual(parseCSV(transposed), parseCSV(text));
});
test('reject missing, nonfinite and formula-like values', () => {
  for (const s of ['NaN', 'Infinity', '+1e500', '=A1', '', '0x45'])
    assert.throws(() => parseCSV(text.replace('0.10000000,', s + ',')));
});
test('reject time reversals, holes, unexpected columns and tiny logs', () => {
  for (const input of [
    text.replace('0.20000000,', '0.10000000,'),
    text.replace('0.20000000,', '0.25000000,'),
    text.replace('scan_m', 'speed'),
    text.split('\n').slice(0, 20).join('\n'),
  ])
    assert.throws(() => parseCSV(input));
});
test('causal features ignore every later sample', () => {
  const cut = data.map((x, i) => (i > 70 ? { ...x, scan_m: Infinity } : x));
  assert.deepEqual(features(data, 70), features(cut, 70));
  assert.throws(() => features(data, 18));
  assert.throws(() => features(data, 260));
});
test('fixed training split has distinct run groups', () => {
  const groups = training();
  assert.equal(groups.length, 192);
  assert.ok(groups.every((g) => g.length === 4 && g.every((v) => v.y === g[0].y)));
});
test('training and prediction are repeatable', () => {
  assert.deepEqual(train(), forest);
  assert.equal(forest.length, 31);
  for (const d of analyze(forest, data)) assert.ok(Math.abs(d.votes.reduce((x, y) => x + y) - 1) < 1e-10);
  assert.throws(() => score(forest, []));
});
for (const [j, m] of ['clean', 'slip', 'gyro', 'freeze'].entries())
  test('diagnose ' + m + ' sample without labels', () => {
    const trace = simulate(m);
    assert.equal(diagnose(forest, trace.data, 129).label, labels[j]);
  });
test('stationary and incompatible evidence can abstain', () => {
  for (const m of ['idle', 'compound'])
    assert.equal(diagnose(forest, simulate(m).data, 129).label, 'Review');
});
test('unfamiliar speed overrides model confidence', () => {
  assert.equal(
    diagnose(
      forest,
      data.map((x) => ({ ...x, wheel_m: 1 })),
      129
    ).label,
    'Review'
  );
});
test('timeline partitions the scored samples exactly', () => {
  const s = analyze(forest, data),
    b = intervals(s);
  assert.equal(b[0].first, 19);
  assert.equal(b.at(-1).last, 259);
  assert.equal(
    b.reduce((n, x) => n + x.last - x.first + 1, 0),
    s.length
  );
});
test('example file has the intended diagnosis', () => {
  const rows = parseCSV(readFileSync('examples/gyro.csv', 'utf8'));
  assert.equal(diagnose(forest, rows, 129).label, 'Gyro bias');
});
test('stress and reference metrics reproduce, including review counts', () => {
  for (const shifted of [false, true]) {
    const r = evaluate(forest, shifted);
    assert.equal(r.total, 400);
    assert.equal(r.correct + r.wrong + r.review, 400);
    assert.ok(r.counts.every((row) => row.reduce((a, b) => a + b) === 100));
    assert.deepEqual(r, require('../docs/results.json').drift[shifted ? 'shifted' : 'reference']);
  }
});
