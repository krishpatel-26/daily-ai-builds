'use strict';
const {features}=require('../metalab/signals');
function sample(n=950) {
  const a=[], day=86400000;
  let t=Date.parse('2016-01-01')/day;
  while(a.length<n) {
    const d=new Date(t*day),i=a.length;
    if(![0,6].includes(d.getUTCDay())) a.push({date:d.toISOString().slice(0,10),t,
      p:[1000*Math.exp(.0002*i+.08*Math.sin(i/43)),20*Math.exp(.19*Math.cos(i/31)-.00015*i)]});
    t++;
  }
  return {a,s:features(a),range:[a[300].date,a.at(-1).date]};
}
module.exports={sample};
