'use strict';
const {mean}=require('./stats');
function movingBlocks(a,b,{block=20,draws=4000,seed=74023}={}) {
  const n=a.length;
  if(n!==b.length||block<1||block>=n||draws<100) throw Error('Need aligned, longer paths for bootstrap.');
  const x=a.map((v,i)=>v-b[i]);
  const prefix=[0];
  for(let v of x) prefix.push(prefix.at(-1)+v);
  const random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
  const dist=[];
  for(let k=0;k<draws;k++) {
    let total=0;
    for(let offset=0;offset<n;offset+=block) {
      const start=Math.floor(random()*(n-block+1));
      total+=prefix[start+Math.min(block,n-offset)]-prefix[start];
    }
    dist.push(total*252/n);
  }
  dist.sort((x,y)=>x-y);
  return {estimate:mean(x)*252,lower:dist[Math.floor(.025*draws)],
    upper:dist[Math.ceil(.975*draws)-1],block,draws};
}
module.exports={movingBlocks};
