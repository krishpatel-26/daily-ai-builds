'use strict';

const { load } = require('./catalog');
const { summarizeCatalog } = require('./totals');

function report(accounts) {
  const pct = x => (100 * x).toFixed(2) + '%';
  const rows = [];
  for (const [period, models] of Object.entries(accounts)) {
    for (const [model, x] of Object.entries(models)) {
      rows.push({
        period, model, fills: x.fills,
        'total return': pct(x.growth),
        'max drawdown': pct(x.maxDrawdown),
        'fees per $10k': (x.fees * 10000).toFixed(2),
        'carry per $10k': (x.carry * 10000).toFixed(2),
        'worst segment start': x.worstSegment.first,
        'segment return': pct(x.worstSegment.growth)
      });
    }
  }
  return rows;
}

if (require.main === module) {
  const args = process.argv.slice(2);
  if (args.length > 1 || (args.length === 1 && args[0] !== '--json')) {
    console.error('Usage: node replay/summary.js [--json]');
    process.exitCode = 1;
  } else {
    const accounts = summarizeCatalog(load());
    if (args[0]) console.log(JSON.stringify(accounts, null, 2));
    else console.table(report(accounts));
  }
}
module.exports = { report };
