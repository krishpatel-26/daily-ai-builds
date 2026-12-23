const test=require('node:test'),assert=require('node:assert/strict');
const {sample}=require('./mock');
const {features,moments}=require('../metalab/signals');
const {targets,vol,rebalance,gross}=require('../metalab/risk');
test('252 return warmup',()=>{
 const {s}=sample();assert.equal(s[251],null);assert.equal(s[252].trend.length,2);
});
test('future price changes cannot revise earlier features',()=>{
 const {a,s}=sample();a[705].p=[1,2];
 assert.deepEqual(features(a).slice(0,705),s.slice(0,705));
});
test('constant prices give zero exposure and a floor',()=>{
 const {a}=sample(310);
 const f=features(a.map(x=>({...x,p:[1,1]}))).at(-1);
 assert.deepEqual(f.vol,[.08,.08]);assert.equal(gross(targets(f)),0);
});
test('an impulse loses half its variance over one half life',()=>{
 const m=moments(20),initial=m(.1,.2).vol[0];let v;
 for(let i=0;i<20;i++) v=m(0,0).vol[0];
 assert.ok(Math.abs(v*v/(initial*initial)-.5)<1e-10);
});
test('inverse vol, correlation and cap bound forecast risk',()=>{
 const {s}=sample();
 for(const f of s.slice(252)) {
  const w=targets(f);
  assert.ok(gross(w)<=1+1e-12);
  assert.ok(vol(w,f.vol,Math.max(0,f.rho))<=.10001);
  assert.deepEqual(w.map(Math.abs),targets(f,'both','matched'));
 }
});
test('single instrument portfolio never uses second leg',()=>{
 const f=sample().s.at(-1);assert.equal(Math.abs(targets(f,'gold')[1]),0);
});
test('trading band preserves unit holdings',()=>assert.deepEqual(rebalance([.50,.20],[.51,.15]),[.50,.15]));
test('sign changes bypass buffer',()=>assert.deepEqual(rebalance([.01,.02],[-.01,0]),[-.01,0]));
test('cap overrides buffer',()=>assert.deepEqual(rebalance([.51,.5],[.50,.50]),[.50,.50]));
