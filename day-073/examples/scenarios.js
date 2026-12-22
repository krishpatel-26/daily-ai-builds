import {fixture} from './fixture.js';
import {plan,train,labels} from '../vision/model.js';

export function demoModel() {
  const classes=Array.from({length:72},(_,i)=>labels[i%3]);
  return train(classes.map((kind,i)=>fixture(kind,i+10,112)),classes);
}
export function demoTray(name='mixed',seed=302,w=224) {
  const kinds=plan.slice();
  if(name==='mixed') kinds[6]='Washer';
  else if(name==='missing') {kinds[3]='Empty';kinds[8]='Screw';}
  else if(name==='unknown') kinds[1]='Block';
  else if(name!=='good') throw Error('Unknown scenario');
  return kinds.map((k,i)=>fixture(k,seed+i,w));
}
