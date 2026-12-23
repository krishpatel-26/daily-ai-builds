'use strict';
const {targets,rebalance,gross}=require('./risk');
const {settle,finance}=require('./execution');
const {assumptions}=require('./config');
function simulate(data,signals,range,scope='both',mode='trend',options={}) {
  const c=assumptions(options);
  const first=data.findIndex(r=>r.date>=range[0]);
  const end=data.findLastIndex(r=>r.date<=range[1]);
  if(first<252+c.delay||end-first<2) throw Error('Window needs more signal history or evaluation dates.');
  let equity=1, units=[0,0], peak=1;
  const ledger=[];
  for(let i=first;i<=end;i++) {
    const {date,p,t}=data[i], prior=data[i-1];
    const signal=signals[i-c.delay];
    const carry=i===first?0:finance(units,prior.p,t-prior.t,c);
    const pnl=units.map((u,k)=>u*(p[k]-prior.p[k]));
    const marked=equity+pnl[0]+pnl[1]-carry;
    if(!(marked>0)) throw Error('Account exhausted at '+date+'.');
    const actual=units.map((u,k)=>u*p[k]/marked);
    const aimed=targets(signal,scope,mode);
    const wanted=i===end?[0,0]:mode==='passive'?(i===first?aimed:[null,null]):
      rebalance(actual,aimed).map((w,k)=>w===actual[k]?null:w);
    let fill=settle(marked,units,p,wanted,c);
    if(mode!=='passive' && i!==end && gross(fill.after.map((u,k)=>u*p[k]/fill.net))>1+1e-10)
      fill=settle(marked,units,p,aimed,c);
    units=fill.after;
    const held=units.map((u,k)=>u*p[k]/fill.net);
    const ret=fill.net/equity-1;
    equity=fill.net;
    peak=Math.max(peak,equity);
    ledger.push({date,signalDate:signal.date,order:i===end?'exit':i===first?'entry':'mark',
      target:i===end?[0,0]:aimed,held,units,trades:fill.trades,cost:fill.cost,carry,pnl,
      turnover:gross(fill.trades)/marked,ret,equity,dd:equity/peak-1});
  }
  return ledger;
}
// Keep entry cost inside the first holding interval, so N marks give N-1 returns.
function intervals(log) {
  return log.slice(1).map((r,i)=>i?r.ret:r.equity-1);
}
module.exports={simulate,intervals};
