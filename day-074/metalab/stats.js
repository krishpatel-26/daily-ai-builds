'use strict';
const {gross}=require('./risk');
const {intervals}=require('./sim');
function sum(a){return a.reduce((x,y)=>x+y,0);}
function mean(a){return sum(a)/a.length;}
function sd(a) {
  const m=mean(a);
  return Math.sqrt(sum(a.map(x=>(x-m)**2))/(a.length-1));
}
function yearly(log) {
  const byYear={};
  for(const r of log) {
    const y=r.date.slice(0,4);
    byYear[y]=(byYear[y]??1)*(1+r.ret);
  }
  return Object.fromEntries(Object.entries(byYear).map(([y,x])=>[y,x-1]));
}
function metrics(log) {
  const ret=intervals(log), end=log.at(-1), start=log[0];
  const years=(Date.parse(end.date)-Date.parse(start.date))/(365.25*86400000);
  const sigma=sd(ret);
  const trough=log.reduce((worst,x)=>x.dd<worst.dd?x:worst,log[0]);
  const recovery=log.find(x=>x.date>trough.date && x.dd===0);
  const tail=ret.slice().sort((a,b)=>a-b);
  return {from:start.date,to:end.date,n:ret.length,years,cumulative:end.equity-1,
    cagr:end.equity**(1/years)-1,vol:sigma*Math.sqrt(252),
    sharpe:sigma>1e-12?mean(ret)/sigma*Math.sqrt(252):null,dd:trough.dd,
    trough:trough.date,recovery:recovery?.date??null,worst:tail[0],
    es95:mean(tail.slice(0,Math.max(1,Math.ceil(tail.length*.05)))),
    turnover:sum(log.map(r=>r.turnover))/years,
    fills:sum(log.map(r=>r.trades.filter(v=>Math.abs(v)>1e-10).length)),
    gross:mean(log.slice(0,-1).map(r=>gross(r.held))),
    expense:sum(log.map(r=>r.cost)),funding:sum(log.map(r=>r.carry)),
    goldPnl:sum(log.map(r=>r.pnl[0])),silverPnl:sum(log.map(r=>r.pnl[1])),
    annual:yearly(log),
    withoutBestFive:tail.slice(0,-5).reduce((a,r)=>a*(1+r),1)**(1/years)-1};
}
module.exports={sum,mean,sd,metrics,yearly};
