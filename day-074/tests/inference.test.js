const test=require('node:test'),assert=require('node:assert/strict');
const {movingBlocks}=require('../metalab/bootstrap');
const {evaluate,gate,official}=require('../metalab/study');
const {sample}=require('./mock');
test('identical paths have exactly zero excess',()=>{
 const a=new Array(200).fill(.0001);
 const b=movingBlocks(a,a);
 assert.equal(b.upper,0);assert.equal(b.lower,0);assert.equal(b.estimate,0);
});
test('annualized constant spread survives partial final block',()=>{
 const a=new Array(91).fill(.0005);
 const q=movingBlocks(a,a.map(()=>0));assert.ok(Math.abs(q.lower-.126)<1e-10);
});
test('reproducible resampling',()=>{
 const a=Array.from({length:103},(_,i)=>Math.sin(i));
 const b=a.map(x=>x*.5);
 assert.deepEqual(movingBlocks(a,b),movingBlocks(a,b));
});
test('rejects unpaired histories',()=>assert.throws(()=>movingBlocks([0,1],[1])));
test('gating requires all comparisons to pass',()=>{
 const good={trend:{cagr:.02},stress:{cagr:.01},diff:{lower:.00001}};
 assert.ok(gate(good,good).pass);
 assert.equal(gate(good,{...good,diff:{lower:0}}).pass,false);
});
test('short records cannot impersonate historical study',()=>{
 const {a,s}=sample();assert.throws(()=>official(a,s),/Incomplete/);
});
test('cost stresses keep the same dates',()=>{
 const {a,s,range}=sample(),r=evaluate(a,s,range);
 assert.equal(r.trend.n,r.stress.n);assert.equal(r.frictionless.funding,0);assert.equal(r.frictionless.expense,0);
});
