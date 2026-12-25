'use strict';
const fs = require('node:fs');
const { maps, parse } = require('./echo/maps');
const { episode } = require('./echo/episode');
const { parseCSV, csv } = require('./drift/io');
const { train } = require('./drift/forest');
const { simulate } = require('./drift/sim');
const { analyze, intervals } = require('./drift/analyze');
const [cmd, file, policy = 'active', index = '1', seed = '42'] = process.argv.slice(2);
const read = (p) => fs.readFileSync(p, 'utf8');
try {
  if (cmd === 'locate') {
    const map = parse(Object.hasOwn(maps, file) ? maps[file].text : read(file));
    if (!Number.isSafeInteger(Number(seed))) throw Error('Use an integer seed.');
    console.log(JSON.stringify(episode(map, { seed: +seed, truth: +index, policy }), null, 2));
  } else if (cmd === 'diagnose') {
    const data = parseCSV(read(file)),
      steps = analyze(train(), data);
    console.log(JSON.stringify({ blocks: intervals(steps), steps }, null, 2));
  } else if (cmd === 'sample') {
    process.stdout.write(csv(simulate(file).data));
  } else
    throw Error(
      'Use locate aisles|map.txt [active|random] [start index] [seed], diagnose trace.csv or sample slip|gyro|freeze|clean.'
    );
} catch (e) {
  console.error(e.message);
  process.exitCode = 1;
}
