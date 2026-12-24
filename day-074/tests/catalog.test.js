'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { load, validate, compare } = require('../replay/catalog');
const { reference } = require('../replay/cli');
const rows = load();

test('offline catalog includes all study sessions and four internally balanced paths', () => {
  assert.deepEqual(validate(rows), {development:2078,validation:1292,holdout:1526});
  assert.equal(rows.filter(x => x.parts.length > 1).length, 1);
  assert.equal(rows[0].parts[0].first, '2008-01-01');
  assert.equal(rows.at(-1).parts[0].n, 1);
});

test('missing, duplicated and truncated weekly records fail', () => {
  const gap = rows.slice();
  gap.splice(7, 1);
  assert.throws(() => validate(gap), /Missing or repeated/);
  assert.throws(() => validate([rows[0], ...rows]), /Missing or repeated/);
  assert.throws(() => validate(rows.slice(0, -1)), /Incomplete week count/);
});

test('a broken fee, exposure or date cannot pass an offline audit', () => {
  const bad = structuredClone(rows[0]);
  const part = bad.parts[0];
  const check = () => validate([bad,...rows.slice(1)]);
  part.trend.fees += 3 + Math.abs(part.trend.net - part.trend.gold - part.trend.silver + part.trend.fees + part.trend.carry);
  assert.throws(check, /attribution residual/);
  part.trend = {...rows[0].parts[0].trend};
  part.matched.gross = 100000001;
  assert.throws(check, /gross exposure/);
  part.matched = {...rows[0].parts[0].matched};
  part.last = '2008-01-05';
  assert.throws(check, /weekdays/);
});

test('historical comparison identifies a single changed field even if attribution still balances', () => {
  const bad = structuredClone(rows[0]);
  bad.parts[0].delay.carry++;
  bad.parts[0].delay.net--;
  assert.throws(() => compare(rows, [bad,...rows.slice(1)]), /2007-12-31 development delay net expected/);
});

test('the pinned source check rejects unrelated bytes', () => {
  assert.throws(() => reference(__filename), /Unexpected input digest/);
});
