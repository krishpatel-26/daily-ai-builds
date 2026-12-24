'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { account, summarizeCatalog } = require('../replay/totals');
const { report } = require('../replay/summary');
const { load } = require('../replay/catalog');
const accounts = summarizeCatalog(load());

test('contributions are cash flows relative to each segment opening balance', () => {
  const row = (first, gold, fees) => ({
    first, last:first, n:1,
    trend:{net:gold-fees, gold, silver:0, fees, carry:0, fills:1, floor:0}
  });
  const x = account([row('2020-02-03',11000000,1000000),row('2020-02-10',0,1000000)],'trend');
  assert.equal(x.growth, .089);
  assert.equal(x.fees, .021);
  assert.equal(x.worstSegment.first, '2020-02-10');
  assert.throws(() => account([], 'trend'), /history/);
  assert.throws(() => account([{}], 'other'), /history/);
});

test('weekly aggregation reproduces the holdout from the independent daily report', () => {
  const x = accounts.holdout.trend;
  assert.equal(Math.round((1+x.growth)*1000000), 1107164);
  assert.equal(Math.round(x.fees*1000000), 23602);
  assert.equal(Math.round(x.carry*1000000), 83562);
  assert.equal(Math.round(x.maxDrawdown*10000), -2633);
  // Compare before rounding to cents. The daily ledger is just above the half cent.
  assert.ok(Math.abs(1 + accounts.holdout.matched.growth - 1.30560050032) < 1e-7);
});

test('all twelve accounts reconcile to within one cent per $10,000', () => {
  const rows = report(accounts);
  assert.equal(rows.length, 12);
  for (const [period, models] of Object.entries(accounts)) {
    for (const [model, x] of Object.entries(models)) {
      assert.ok(Math.abs(x.roundingResidual) < .000001, period + ' ' + model);
      const line = rows.find(r => r.period === period && r.model === model);
      assert.equal(line.fills, x.fills);
    }
  }
  assert.deepEqual(accounts, require('../replay/accounts.json'));
});
