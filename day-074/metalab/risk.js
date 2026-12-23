'use strict';
function gross(x) { return Math.abs(x[0])+Math.abs(x[1]); }
function vol(w,v,rho) {
  const a=w[0]*v[0], b=w[1]*v[1];
  return Math.sqrt(Math.max(0,a*a+b*b+2*a*b*rho));
}
function targets(f,scope='both',mode='trend') {
  if(!['gold','silver','both'].includes(scope)||!['trend','matched','passive'].includes(mode))
    throw Error('Invalid portfolio.');
  if(!f) throw Error('At least 253 bars needed to form a signal.');
  const use=[scope!=='silver',scope!=='gold'];
  if(mode==='passive') return use.map(x=>x?1/use.filter(Boolean).length:0);
  const inverse=f.vol.map((v,k)=>use[k]?1/v:0);
  const weights=inverse.map(x=>x/gross(inverse));
  const scale=Math.min(1,.10/vol(weights,f.vol,Math.max(0,f.rho)));
  return weights.map((w,k)=>{
    const score=f.trend[k].score;
    return w*scale*(mode==='matched'?Math.abs(score):score);
  });
}
// Keep units inside the band unless a gross constraint overrides the band.
function rebalance(actual,target) {
  const candidate=target.map((w,k)=>{
    const a=actual[k];
    return w===0||w*a<=0||Math.abs(a-w)>=.03?w:a;
  });
  if(gross(actual)>1 || gross(candidate)>1) return [...target];
  return candidate;
}
module.exports={targets,rebalance,gross,vol};
