'use strict';
const {dateNumber}=require('./series');
const {mean,sum}=require('./stats');
// Re-sample consecutive *active dates* to keep trades opened on the same date together.
function uncertainty(groups,seed=7461) {
  const n=groups.length;
  if(n<40) return null;
  const sample=[];
  for(let i=0;i<4000;i++) {
    let totalR=0,count=0;
    for(let j=0;j<n;j+=5) {
      seed=(Math.imul(1664525,seed)+1013904223)>>>0;
      const start=Math.floor(seed/4294967296*(n-4));
      for(let k=0;k<Math.min(5,n-j);k++) {
        const block=groups[start+k];
        totalR+=block.total;count+=block.n;
      }
    }
    sample.push(totalR/count);
  }
  sample.sort((x,y)=>x-y);
  return [sample[100],sample[3899]];
}
function journal(text) {
  if(!text||text.length>3000000) throw Error('Provide a trade log under 3 MB.');
  const lines=text.trim().replace(/^\uFEFF/,'').split(/\r?\n/);
  if(lines.shift().trim().toLowerCase()!=='date,symbol,gross_usd,cost_usd,risk_usd'||!lines.length)
    throw Error('Use the journal template with at least one trade.');
  const sessions=new Map(), trades=[];
  let last=-Infinity;
  for(const [i,row] of lines.entries()) {
    const cols=row.split(',').map(x=>x.trim());
    const [date,symbol]=cols;
    const t=dateNumber(date);
    if(t<last) throw Error('Sort by open date first.');
    last=t;
    const [pnl,cost,risk]=cols.slice(2).map(Number);
    if(cols.length!==5||cols.includes('')||![pnl,cost,risk].every(Number.isFinite)||
       !['XAUUSD','XAGUSD'].includes(symbol)||risk<=0||cost<0||!Number.isFinite((pnl-cost)/risk))
      throw Error('Invalid symbol, gross, cost or risk at row '+(i+2)+'.');
    const r=(pnl-cost)/risk;
    const day=sessions.get(date)||{total:0,n:0};
    sessions.set(date,{total:day.total+r,n:day.n+1});
    trades.push({symbol,pnl,cost,risk,r});
  }
  function stats(a) {
    if(!a.length) return null;
    return {n:a.length,win:a.filter(x=>x.r>0).length/a.length,
      gross:sum(a.map(x=>x.pnl)),cost:sum(a.map(x=>x.cost)),
      net:sum(a.map(x=>x.pnl-x.cost)),avg:mean(a.map(x=>x.r)),
      stress:mean(a.map(x=>x.r-x.cost/x.risk)),worst:Math.min(...a.map(x=>x.r))};
  }
  return {all:stats(trades),days:sessions.size,ci:uncertainty([...sessions.values()]),
    gold:stats(trades.filter(x=>x.symbol==='XAUUSD')),silver:stats(trades.filter(x=>x.symbol==='XAGUSD'))};
}
module.exports={journal};
