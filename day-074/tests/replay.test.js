'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { sample } = require('./mock');
const { simulate } = require('../metalab/sim');
const { monday, weekYear, summarize, replay, scale, scenarios } = require('../replay/weekly');

test('a cross-year trading week has a stable Monday and ISO week year', () => {
  assert.equal(monday('2008-01-01'), '2007-12-31');
  assert.equal(monday('2016-01-01'), '2015-12-28');
  assert.equal(monday('2024-02-29'), '2024-02-26');
  assert.equal(monday('2026-11-30'), '2026-11-30');
  assert.equal(weekYear('2007-12-31'), '2008');
  assert.equal(weekYear('2015-12-28'), '2015');
});

test('attribution divides all cash flows by the same starting balance', () => {
  const marks = [
    {equity:104,pnl:[10,-4],cost:1,carry:1,dd:0,held:[.2,-.3],trades:[-5,0]},
    {equity:102,pnl:[-6,5],cost:.75,carry:.25,dd:-.02,held:[0,0],trades:[-12,7]}
  ];
  assert.deepEqual(summarize(marks, 100), {
    net:2000000, gold:4000000, silver:1000000, fees:1750000, carry:1250000,
    floor:-2000000, gross:50000000, fills:3
  });
  assert.throws(() => summarize(marks, 0), /opening/);
  assert.throws(() => summarize([], 1), /opening/);
  assert.throws(() => summarize([{...marks[0], carry:NaN}], 1), /Invalid weekly/);
});

test('weekly net changes compound to each continuous account including entry and liquidation', () => {
  const {a,s,range} = sample();
  const rows = replay(a, {example:range});
  for (const [name, [mode, costs]] of Object.entries(scenarios)) {
    const path = simulate(a, s, range, 'both', mode, costs);
    const terminal = rows.reduce((value, row) => value * (1 + row.parts[0][name].net / scale), 1);
    assert.ok(Math.abs(terminal - path.at(-1).equity) < 0.000002, name);
    const fills = path.reduce((n, row) => n + row.trades.filter(x => x !== 0).length, 0);
    assert.equal(rows.reduce((n, {parts}) => n + parts[0][name].fills, 0), fills);
    assert.equal(rows.reduce((n, {parts}) => n + parts[0].n, 0), path.length);
  }
});

test('an intraweek boundary keeps each window in a separate account', () => {
  const {a} = sample();
  const i = a.findIndex((d,k) => k > 320 && new Date(d.date).getUTCDay() === 3);
  const ranges = {one:[a[i-12].date,a[i].date],two:[a[i+1].date,a[i+12].date]};
  const split = replay(a,ranges).find(r => r.parts.length === 2);
  assert.deepEqual(split.parts.map(p => p.period), ['one','two']);
  assert.deepEqual(split.parts[0], replay(a,{one:ranges.one}).at(-1).parts[0]);
  assert.deepEqual(split.parts[1], replay(a,{two:ranges.two})[0].parts[0]);
});
