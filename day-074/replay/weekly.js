'use strict';

const { dateNumber } = require('../metalab/series');
const { features } = require('../metalab/signals');
const { simulate } = require('../metalab/sim');
const { base, multiply, windows } = require('../metalab/config');
const { gross } = require('../metalab/risk');

const scale = 1e8;
const scenarios = {
  trend: ['trend', base],
  matched: ['matched', base],
  stress: ['trend', multiply(base, 2)],
  delay: ['trend', { ...base, delay: 2 }]
};

const isoDay = day => new Date(day * 86400000).toISOString().slice(0, 10);
function monday(date) {
  const t = dateNumber(date);
  return isoDay(t - new Date(t * 86400000 + 6 * 86400000).getUTCDay());
}
// ISO week years follow Thursday, even when the Monday is in December.
const weekYear = week => isoDay(dateNumber(week) + 3).slice(0, 4);

function fixed(value) {
  const n = Math.round(value * scale);
  if (!Number.isSafeInteger(n)) throw Error('Invalid weekly statistic');
  return n || 0;
}

function summarize(marks, opening) {
  if (!marks.length || !Number.isFinite(opening) || opening <= 0) throw Error('Invalid opening balance or marks');
  const sum = field => fixed(marks.reduce((v, row) => v + field(row), 0) / opening);
  return {
    net: fixed(marks.at(-1).equity / opening - 1),
    gold: sum(x => x.pnl[0]),
    silver: sum(x => x.pnl[1]),
    fees: sum(x => x.cost),
    carry: sum(x => x.carry),
    floor: fixed(Math.min(...marks.map(x => x.dd))),
    gross: fixed(Math.max(...marks.map(x => gross(x.held)))),
    fills: marks.reduce((n, x) => n + x.trades.filter(t => t !== 0).length, 0)
  };
}

function replay(data, periods = windows) {
  const signals = features(data);
  const weeks = new Map();
  for (const [period, range] of Object.entries(periods)) {
    // Run the whole window before slicing. The first mark of a new week
    // must retain Friday's positions, financing and high-water mark.
    const paths = Object.entries(scenarios).map(([key, [mode, costs]]) =>
      [key, simulate(data, signals, range, 'both', mode, costs)]);
    const dates = paths[0][1].map(row => row.date);
    for (let i = 0, j; i < dates.length; i = j) {
      const week = monday(dates[i]);
      j = i + 1;
      while (j < dates.length && monday(dates[j]) === week) j++;
      const part = { period, first: dates[i], last: dates[j-1], n: j-i };
      for (const [key, path] of paths) {
        const marks = path.slice(i, j);
        if (path.length !== dates.length || marks.some((row, k) => row.date !== dates[i+k]))
          throw Error('Mismatched scenario calendar in ' + week);
        part[key] = summarize(marks, i ? path[i-1].equity : 1);
      }
      if (!weeks.has(week)) weeks.set(week, { week, parts: [] });
      weeks.get(week).parts.push(part);
    }
  }
  return Array.from(weeks.values());
}

module.exports = { scale, scenarios, monday, weekYear, summarize, replay };
