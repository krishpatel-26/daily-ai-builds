const test=require('node:test'),assert=require('node:assert/strict');
const {first}=require('../core/first'),{basis}=require('../core/basis'),{apply}=require('../core/apply');
const {compare}=require('../core/compare'),{settings}=require('../core/config'),{metrics}=require('../core/metrics');
const {grid}=require('../core/grid');
const s=settings(),a=basis(s),f=first(s),r=compare(f,s);
test('five segments per lane',()=>assert.equal(a.length,45));
test('same dose in every segment reconstructs continuous sweeps',()=>{
 const model=apply(grid(()=>0),a,a.map(()=>.8)),ideal=first({pattern:'even'});
 assert.ok(model.every((v,i)=>Math.abs(v-ideal[i])<.00003));
});
test('coverage band includes exact limits',()=>assert.equal(metrics([.9,1.1]).inBand,1));
test('both plans receive equal input',()=>assert.ok(Math.abs(r.average*a.length-r.segments.reduce((n,v)=>n+v.dose,0))<1e-9));
test('never subtract material',()=>assert.ok(r.fields[2].every((v,i)=>v>=f[i]-1e-10)));
test('cap zero is identity',()=>assert.deepEqual(compare(f,s,0).fields[2],f));
test('no correction if already thick',()=>assert.equal(compare(grid(()=>1.4),s).average,0));
test('negative and missing doses fail',()=>{
 assert.throws(()=>apply(f,a,[]));assert.throws(()=>apply(f,a,a.map(()=>-.1)));
});
test('replay reproduces optimized field',()=>{
 const out=apply(f,a,r.segments.map(v=>v.dose));
 assert.ok(out.every((v,i)=>Math.abs(v-r.fields[2][i])<1e-10));
});
test('every preset reduces squared error or ties',()=>{
 for(const x of require('../benchmark').benchmark()){
  assert.ok(x.scores[2].rmse<=x.scores[0].rmse+1e-9);
 }
});
test('published benchmark reproduces',()=>assert.deepEqual(require('../benchmark').benchmark(),require('../docs/results.json')));
