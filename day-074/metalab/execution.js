'use strict';
// All amounts use a normalized USD account. Positions are signed ounces.
function finance(units,prices,days,c) {
  return units.reduce((sum,u,k)=>sum+Math.abs(u*prices[k])*(u<0?c.short:c.long)*days/36500,0);
}
function settle(equity,units,prices,weights,c) {
  const rates=[c.gold,c.silver].map(x=>(x+c.slip)/10000);
  if(!(equity>0)) throw Error('Account exhausted before a fill.');
  // Target post-cost weights. null leaves the corresponding quantity untouched.
  const next=net=>weights.map((w,k)=>w===null?units[k]:w*net/prices[k]);
  const expense=q=>q.reduce((s,u,k)=>s+Math.abs(u-units[k])*prices[k]*rates[k],0);
  let net=equity;
  for(let j=0;j<12;j++) net=equity-expense(next(net));
  if(!(net>0)) throw Error('Insufficient equity after costs.');
  const after=next(net);
  const trades=after.map((u,k)=>(u-units[k])*prices[k]);
  return {net,after,trades,cost:expense(after)};
}
module.exports={finance,settle};
