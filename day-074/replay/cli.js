'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');
const { read } = require('../metalab/series');
const { replay } = require('./weekly');
const { load, validate, compare } = require('./catalog');

function reference(file) {
  const input = fs.readFileSync(file);
  const digest = createHash('sha256').update(input).digest('hex');
  if (digest !== 'b70d4b7cef56d6f9f2afac66a10bb4628f2adaf35f424d7e27460aa094e5d04f')
    throw Error('Unexpected input digest. Run python archive.py in day-074 to restore the pinned file.');
  return replay(read(input.toString('utf8')));
}

function run(args) {
  const [mode = '--check', file = path.join(__dirname, '..', 'data', 'paired.csv')] = args;
  if (!['--offline', '--check', '--emit'].includes(mode) || args.length > 2 ||
      (mode === '--offline' && args.length > 1))
    throw Error('Usage: node replay/cli.js [--offline | --check [file] | --emit [file]]');
  if (mode === '--emit') {
    const rows = reference(file);
    validate(rows);
    for (const row of rows) console.log(JSON.stringify(row));
    return;
  }
  const rows = load();
  const totals = validate(rows);
  const parts = rows.reduce((n, r) => n + r.parts.length, 0);
  console.log(rows.length, 'weeks,', parts, 'window segments,', Object.values(totals).reduce((a,b)=>a+b), 'sessions');
  if (mode === '--offline') {
    console.log('Catalog integrity passed. The historical simulation was skipped.');
    return;
  }
  compare(rows, reference(file));
  console.log('All four historical paths agree with the catalog.');
}

if (require.main === module) {
  try { run(process.argv.slice(2)); }
  catch (error) { console.error(error.message); process.exitCode = 1; }
}
module.exports = { reference };
