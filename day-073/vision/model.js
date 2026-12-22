import {describe} from './features.js';

export const labels=['Screw','Hex nut','Washer'];
export const plan=Array.from({length:12},(_,i)=>labels[Math.floor(i/4)]);
export function position(i) {return 'ABC'[Math.floor(i/4)]+(i%4+1);}

export function train(cells,classes=plan) {
  if(cells.length!==classes.length) throw Error('Training labels do not match the sample count.');
  const samples=cells.map((cell,i)=>{
    const {issue,vector}=describe(cell);
    if(issue) throw Error('Reference '+position(i%12)+': '+issue+'. Try again on a matte dark tray.');
    if(!labels.includes(classes[i])) throw Error('Unknown part class');
    return {label:classes[i],vector};
  });
  if(labels.some(l=>samples.filter(s=>s.label===l).length<3)) throw Error('Provide at least three examples of each part.');
  return samples;
}

export function classify(cell,samples,{limit=.72,margin=.22}={}) {
  const {issue,vector,stats}=describe(cell);
  if(issue) return {observed:issue.startsWith('No foreground')?'Empty':'Review',reason:issue,stats};
  const neighbors=samples.map(({label,vector:v})=>({
    label, distance:Math.sqrt(v.reduce((s,x,i)=>s+(x-vector[i])**2,0))
  })).sort((a,b)=>a.distance-b.distance);
  const {label,distance}=neighbors[0];
  const gap=neighbors.find(n=>n.label!==label).distance-distance;
  const votes=neighbors.slice(0,5).filter(n=>n.label===label).length;
  let reason='';
  if(distance>limit) reason='Outside reference range';
  else if(gap<margin||votes<3) reason='Ambiguous neighbors';
  return {observed:reason?'Review':label,reason,stats,distance,gap,votes};
}

export function inspect(cells,samples,expected=plan) {
  if(cells.length!==12 || expected.length!==12) throw Error('Expected 12 positions.');
  return cells.map((cell,i)=>{
    const finding=classify(cell,samples);
    const state=finding.observed==='Review'?'review':finding.observed==='Empty'?'empty':
      finding.observed===expected[i]?'match':'wrong';
    return {...finding,slot:position(i),expected:expected[i],state};
  });
}
