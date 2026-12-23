const test=require('node:test'),assert=require('node:assert/strict');
const {sample}=require('./mock');
const {base,multiply}=require('../metalab/config');
const {settle,finance}=require('../metalab/execution');
const {simulate,intervals}=require('../metalab/sim');
const {metrics}=require('../metalab/stats');
const {features}=require('../metalab/signals');
const {targets}=require('../metalab/risk');
const eq=(x,y)=>assert.ok(Math.abs(x-y)<1e-10,x+' differs from '+y);
test('flip pays for both sides',()=>{
 const r=settle(100,[1,0],[10,2],[-.1,0],base);eq(r.cost,.0003*(10+.1*r.net));
});
test('Friday carry covers three calendar days',()=>eq(finance([1,-5],[20,5],3,base),3*(20*.05+25*.02)/365));
test('a stationary entry and exit lose exactly the two half spreads plus slips',()=>{
 const {a,s,range}=sample();
 const data=a.map(r=>({...r,p:[10,20]}));
 const x=simulate(data,s,range,'gold','passive',{long:0});
 eq(x.at(-1).equity,(1-.0003)/(1+.0003));
});
test('weights are delayed and the final order closes',()=>{
 const {a,s,range}=sample();const z=simulate(a,s,range);
 assert.equal(z[0].signalDate,a[299].date);assert.deepEqual(z[0].target,targets(s[299]));
 assert.deepEqual(z.at(-1).units,[0,0]);assert.ok(z.at(-1).cost>0);
});
test('second lag shifts the decision by one more bar',()=>{
 const {a,s,range}=sample();assert.equal(simulate(a,s,range,'both','trend',{delay:2})[0].signalDate,a[298].date);
});
test('a large jump before first entry cannot earn P&L',()=>{
 const {a,range}=sample();a[300].p[0]*=2;
 eq(simulate(a,features(a),range,'both','trend',multiply(base,0))[0].equity,1);
});
test('fixed quantity passive benchmark matches entry weights',()=>{
 const {a,s,range}=sample();
 const z=simulate(a,s,range,'both','passive',multiply(base,0));
 eq(z.at(-1).equity,.5*a.at(-1).p[0]/a[300].p[0]+.5*a.at(-1).p[1]/a[300].p[1]);
});
test('no turnover when units are untouched',()=>{
 const x=settle(1,[2,-4],[.1,.1],[null,null],base);
 assert.deepEqual(x.after,[2,-4]);eq(x.cost,0);
});
test('all intervals and attributed dollars reconcile',()=>{
 const {a,s,range}=sample();
 for(const mode of ['trend','matched','passive']) {
  const z=simulate(a,s,range,'both',mode);const m=metrics(z);
  eq(1+m.cumulative,intervals(z).reduce((p,r)=>p*(1+r),1));
  eq(m.cumulative,m.goldPnl+m.silverPnl-m.funding-m.expense);
  eq(1+m.cumulative,Object.values(m.annual).reduce((p,r)=>p*(1+r),1));
 }
});
test('prefix remains identical if later prices change',()=>{
 const {a,s,range}=sample();
 const before=simulate(a,s,range);a[700].p[1]*=1.1;
 const after=simulate(a,features(a),range);
 assert.deepEqual(before.slice(0,400),after.slice(0,400));
});
test('no post-trade leverage',()=>{
 const {a,s,range}=sample();
 assert.ok(simulate(a,s,range).every(r=>r.held.reduce((sum,x)=>sum+Math.abs(x),0)<1.00000001));
});
