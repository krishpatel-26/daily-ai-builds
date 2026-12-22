import {demoModel} from './examples/scenarios.js';
import {fixture} from './examples/fixture.js';
import {classify,labels} from './vision/model.js';

// Never feed the generator's class or seed to the classifier.
const samples=demoModel();
for(const [profile,difficulty,base] of [['nominal',0,17001],['stress',1,22001]]) {
  const truth=[...labels,'Empty','Block'];
  const columns=[...labels,'Empty','Review'];
  const matrix=Object.fromEntries(truth.map(t=>[t,Object.fromEntries(columns.map(c=>[c,0]))]));
  for(const [k,kind] of truth.entries()) {
    for(let i=0;i<100;i++) {
      const cell=fixture(kind,base+100*k+i,128,difficulty);
      const {observed}=classify(cell,samples);
      matrix[kind][observed]++;
    }
  }
  console.log(profile);
  console.table(matrix);
}
