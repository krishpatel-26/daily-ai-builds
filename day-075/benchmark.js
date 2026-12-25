'use strict';
const { train } = require('./drift/forest');
const { evaluate } = require('./drift/evaluate');
const { maps, parse } = require('./echo/maps');
const { compare } = require('./echo/compare');
function run(forest = train()) {
  return {
    echo: Object.fromEntries(
      Object.entries(maps).map(([name, m]) => [name, compare(parse(m.text), { trials: 300 })])
    ),
    drift: { reference: evaluate(forest), shifted: evaluate(forest, true) },
  };
}
if (require.main === module) console.log(JSON.stringify(run(), null, 2));
module.exports = { run };
