'use strict';
const {dateNumber}=require('./series');
const {movingBlocks}=require('./bootstrap');
const {assumptions}=require('./config');
const {mean}=require('./stats');
const sections={
  full:['2015-01-01','2026-11-30'],
  earlier:['2015-01-01','2024-07-21'],
  paper:['2024-07-22','2026-08-07'],
  later:['2026-08-08','2026-11-30']
};
function hourly(text) {
  const lines=text.trim().split(/\r?\n/);
  if(lines.shift()!=='date,open00,open08') throw Error('Use output of sessions.py.');
  let last=-Infinity;
  return lines.map(line=>{
    const [date,x,y]=line.split(','), t=dateNumber(date);
    if(!(t>last&&Number(x)>0&&Number(y)>0&&isFinite(Number(x))&&isFinite(Number(y)))) throw Error('Check hourly inputs.');
    last=t;
    return {date,ratio:Number(y)/Number(x)};
  });
}
function sessionStats(marks,settings={},range=sections.full) {
  const c=assumptions(settings);
  const rows=marks.filter(x=>x.date>=range[0]&&x.date<=range[1]);
  if(rows.length<21) throw Error('At least 21 observed sessions required.');
  const gross=rows.map(x=>x.ratio), r=(c.gold+c.slip)/10000;
  const net=gross.map(x=>x*(1-r)/(1+r)-1);
  const annual={},log=[];
  let equity=1,peak=1,dd=0;
  rows.forEach(({date},i)=>{
    equity*=1+net[i];peak=Math.max(peak,equity);
    dd=Math.min(dd,equity/peak-1);
    const year=date.slice(0,4);
    annual[year]=(annual[year]??1)*(1+net[i]);
    log.push({date,gross:gross[i]-1,net:net[i],equity});
  });
  const from=rows[0].date,to=rows.at(-1).date;
  const years=(dateNumber(to)-dateNumber(from)+1)/365.25;
  const geometric=Math.exp(mean(gross.map(Math.log)));
  const annualize=fee=>Math.expm1((Math.log(geometric)+Math.log1p(-fee)-Math.log1p(fee))*gross.length/years);
  const interval=movingBlocks(net,net.map(()=>0));
  return {from,to,years,n:gross.length,dd,log,cumulative:equity-1,
    costBps:2*r*10000,breakEven:2*(geometric-1)/(geometric+1)*10000,
    grossBps:mean(gross.map(x=>x-1))*10000,netBps:mean(net)*10000,
    cagr:annualize(r),stress:annualize(2*r),raw:annualize(0),interval,
    wins:net.filter(x=>x>0).length/net.length,
    annual:Object.fromEntries(Object.entries(annual).map(([k,v])=>[k,v-1]))};
}
module.exports={hourly,sections,sessionStats};
