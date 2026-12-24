'use strict';

const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const { windows } = require('../metalab/config');
const { dateNumber } = require('../metalab/series');
const { scale, monday, weekYear } = require('./weekly');

const models = ['trend', 'matched', 'stress', 'delay'];
const fields = ['net', 'gold', 'silver', 'fees', 'carry', 'floor', 'gross', 'fills'];
const totals = { development: 2078, validation: 1292, holdout: 1526 };

function load(dir = path.join(__dirname, 'weeks')) {
  return fs.readdirSync(dir).filter(f => f.endsWith('.jsonl')).sort().flatMap(file =>
    fs.readFileSync(path.join(dir, file), 'utf8').trimEnd().split(/\r?\n/).map((s, i) => {
      try {
        const row = JSON.parse(s);
        assert.equal(file, weekYear(row.week) + '.jsonl', 'Wrong week year');
        return row;
      } catch (error) {
        throw Error(file + ' line ' + (i+1) + ' — ' + error.message);
      }
    }));
}

function keys(value, expected, where) {
  assert.deepEqual(Object.keys(value).sort(), [...expected].sort(), 'Unexpected fields in ' + where);
}

function checkModel(x, n, where) {
  keys(x, fields, where);
  for (const key of fields) assert.ok(Number.isSafeInteger(x[key]), where + ' invalid ' + key);
  assert.ok(x.gross >= 0 && x.gross <= scale, where + ' gross exposure');
  assert.ok(x.floor >= -scale && x.floor <= 0 && x.net >= -scale, where + ' wealth');
  assert.ok(x.fees >= 0 && x.carry >= 0, where + ' negative charges');
  assert.ok(x.fills >= 0 && x.fills <= 2*n, where + ' fill count');
  // Five independently rounded values have at most two integer units of residual.
  const residual = x.net - x.gold - x.silver + x.fees + x.carry;
  assert.ok(Math.abs(residual) <= 2, where + ' attribution residual ' + residual);
}

function validate(rows) {
  const count = { development: 0, validation: 0, holdout: 0 };
  let last = '';
  let next = dateNumber('2007-12-31');
  for (const row of rows) {
    const { week, parts } = row;
    keys(row, ['week', 'parts'], week);
    assert.equal(dateNumber(week), next, 'Missing or repeated week near ' + week);
    next += 7;
    assert.ok(Array.isArray(parts) && parts.length > 0, 'Empty week ' + week);
    const seen = new Set();
    for (const part of parts) {
      const { period, first, last: end, n } = part;
      const where = week + ' ' + period;
      keys(part, ['period','first','last','n', ...models], where);
      assert.ok(Object.hasOwn(totals, period) && !seen.has(period), where + ' period');
      seen.add(period);
      const [a,b] = windows[period];
      assert.ok(first >= a && end <= b && first > last && end >= first, where + ' window');
      assert.ok(monday(first) === week && monday(end) === week && dateNumber(end) < next-2, where + ' weekdays');
      const span = dateNumber(end) - dateNumber(first) + 1;
      assert.ok(Number.isInteger(n) && n <= span && n >= Math.min(2,span), where + ' sessions');
      for (const model of models) checkModel(part[model], n, where + ' ' + model);
      count[period] += n;
      last = end;
    }
  }
  assert.equal(rows.length, 988, 'Incomplete week count');
  assert.equal(last, '2026-11-30', 'Missing terminal mark');
  assert.deepEqual(count, totals, 'Session totals changed');
  return count;
}

function compare(expected, actual) {
  assert.equal(actual.length, expected.length, 'Week count changed');
  expected.forEach(({week, parts}, i) => {
    assert.equal(actual[i].week, week, 'Calendar changed near ' + week);
    assert.equal(actual[i].parts.length, parts.length, 'Window split changed in ' + week);
    parts.forEach((part, j) => {
      const found = actual[i].parts[j];
      for (const field of ['period', 'first', 'last', 'n'])
        assert.equal(found[field], part[field], week + ' ' + field);
      for (const model of models) {
        for (const key of fields) {
          const label = [week, part.period, model, key].join(' ');
          assert.equal(found[model][key], part[model][key],
            label + ' expected ' + part[model][key] + ' got ' + found[model][key]);
        }
      }
    });
  });
}

module.exports = { load, validate, compare };
