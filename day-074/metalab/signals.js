'use strict';
const horizons=[63,126,252];
function trend(data,i,k) {
  const returns=horizons.map(h=>data[i].p[k]/data[i-h].p[k]-1);
  const votes=returns.map(Math.sign);
  return {returns,votes,score:votes.reduce((a,b)=>a+b,0)/3};
}
// Keep uncentered moments. No complete-sample estimates enter the warmup.
function moments(halfLife) {
  const decay=Math.pow(.5,1/halfLife);
  let xx=0, yy=0, xy=0;
  return (x,y)=>{
    xx=decay*xx+(1-decay)*x*x;
    yy=decay*yy+(1-decay)*y*y;
    xy=decay*xy+(1-decay)*x*y;
    return {vol:[Math.sqrt(xx*252),Math.sqrt(yy*252)],rho:xx*yy?xy/Math.sqrt(xx*yy):0};
  };
}
function features(data) {
  const fast=moments(20), slow=moments(60);
  return data.map((r,i)=>{
    if(!i) return null;
    const changes=r.p.map((v,k)=>v/data[i-1].p[k]-1);
    const f=fast(...changes), s=slow(...changes);
    if(i<horizons.at(-1)) return null;
    const vol=s.vol.map((v,k)=>Math.max(.08,v,f.vol[k]));
    return {date:r.date,trend:[trend(data,i,0),trend(data,i,1)],vol,rho:.75*s.rho};
  });
}
module.exports={horizons,moments,features,trend};
