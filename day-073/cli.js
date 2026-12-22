import {readFileSync} from 'node:fs';
import {records} from './examples/records.js';
import {graphFromCSV} from './trace/graph.js';
import {trace,impactCSV} from './trace/impact.js';

try {
  const [, , file, ...lots]=process.argv;
  if(file==='--sample') process.stdout.write(records());
  else {
    const graph=graphFromCSV(!file||file==='--demo'?records():readFileSync(file,'utf8'));
    const result=trace(graph,!file?['N-17']:lots);
    process.stderr.write(JSON.stringify({counts:result.counts,linkedByStage:result.stages})+'\n');
    process.stdout.write(impactCSV(result));
  }
} catch(e) {
  process.stderr.write(e.message+'\nUsage: node cli.js records.csv LOT-A [LOT-B ...]\n');
  process.exitCode=1;
}
