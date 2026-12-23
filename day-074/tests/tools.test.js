const test=require('node:test'), assert=require('node:assert/strict');
const {hourly,sessionStats}=require('../metalab/session');
const {journal}=require('../metalab/journal');
const {budget}=require('../metalab/planner');
const {sample}=require('./mock');
const {csv}=require('../metalab/exports');
const p={equity:10000,riskPct:.5,entry:2000,target:2040,stop:1980,side:'long',
         spread:.4,slip:.1,commission:5,contract:100,step:.01,minLots:.01,days:0,carryPct:5};
const h='date,symbol,gross_usd,cost_usd,risk_usd\n';
test('risk rounds down, adds execution charges and never exceeds equity',()=>{
 const r=budget(p);assert.ok(r.stopLoss<=50&&r.notional<=p.equity);
 assert.ok(Math.abs(r.roundCost-.65)<1e-9);
 assert.ok(Math.abs(r.lots-.02)<1e-10);
});
test('too-small accounts get zero when minimum would overrun risk',()=>{
 assert.equal(budget({...p,equity:300}).lots,0);
});
test('target consumed by spread is blocked',()=>assert.equal(budget({...p,spread:40}).lots,0));
test('valid short reverses the stop direction',()=>{
 assert.throws(()=>budget({...p,side:'short'}));
 assert.ok(budget({...p,side:'short',stop:2020,target:1960}).lots>0);
});
test('no blank or negative commission',()=>assert.throws(()=>budget({...p,commission:-1})));
test('journal nets friction once and groups dates',()=>{
 const j=journal(h+'2020-02-03,XAUUSD,40,2,20\n2020-02-03,XAGUSD,-18,2,20');
 assert.equal(j.all.net,18);assert.equal(j.days,1);assert.equal(j.ci,null);
 assert.ok(Math.abs(j.all.avg-.45)<1e-12);
});
test('journal fails closed if R is undefined',()=>assert.throws(()=>journal(h+'2020-01-01,XAUUSD,0,0,0')));
test('grouped bootstrap returns 1R when every trade earned 1R',()=>{
 const result=journal(h+sample().a.slice(0,50).map(x=>x.date+',XAUUSD,11,1,10').join('\n'));
 assert.deepEqual(result.ci,[1,1]);
});
test('hourly parser rejects repeated dates',()=>assert.throws(()=>hourly('date,open00,open08\n2016-01-01,1,2\n2016-01-01,2,3')));
test('session economics match two fills and geometric break-even',()=>{
 const input=sample().a.slice(0,90).map(x=>({date:x.date,ratio:1.001}));
 const r=sessionStats(input);
 assert.ok(Math.abs(r.netBps-(1.001*.9997/1.0003-1)*1e4)<1e-9);
 const atCost=sessionStats(input,{gold:r.breakEven/2,slip:0});
 assert.ok(Math.abs(atCost.cagr)<1e-9);
});
test('spreadsheet formula strings are rejected while losses remain numeric',()=>{
 assert.throws(()=>csv([{id:'=1+2'}]));assert.ok(csv([{x:-.01}]).includes('-0.01'));
});
