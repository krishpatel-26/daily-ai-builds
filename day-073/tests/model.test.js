import test from 'node:test';
import assert from 'node:assert/strict';
import {demoModel,demoTray} from '../examples/scenarios.js';
import {fixture} from '../examples/fixture.js';
import {classify,inspect,train,plan} from '../vision/model.js';
import {describe} from '../vision/features.js';

const model=demoModel();
const good=demoTray('good',502,144);
test('known tray matches all twelve positions',()=>assert.ok(inspect(good,model).every(r=>r.state==='match')));
test('a substitution preserves count but changes identity',()=>{
  const r=inspect(demoTray('mixed',307,150),model);
  assert.equal(r.filter(x=>x.state==='empty').length,0);
  assert.deepEqual(r.filter(x=>x.state==='wrong').map(x=>[x.slot,x.expected,x.observed]),[['B3','Hex nut','Washer']]);
});
test('two faults are independent',()=>{
  const r=inspect(demoTray('missing',303,150),model);
  assert.equal(r[3].state,'empty');assert.equal(r[8].state,'wrong');
});
test('unfamiliar square routed to review',()=>assert.equal(classify(fixture('Block',23),model).observed,'Review'));
test('a bright background is unsupported',()=>{
  const x=fixture('Empty');x.data.fill(254);
  assert.equal(classify(x,model).observed,'Review');
});
test('5-neighbor model works with an independent reference tray',()=>{
  const m=train(good);
  assert.deepEqual(inspect(demoTray('good',784,140),m).map(r=>r.observed),plan);
});
test('unusable reference cannot train',()=>assert.throws(()=>train(demoTray('missing',76,120)),/Reference/));
test('too few training examples rejected',()=>assert.throws(()=>train(good.slice(0,4),plan.slice(0,4)),/three/));
test('the expected label is absent from inference',()=>{
  const reversed=plan.slice().reverse();
  const r=inspect(good,model,reversed);
  assert.deepEqual(r.map(o=>o.observed),plan); assert.equal(r.filter(o=>o.state==='wrong').length,8);
});
test('stress regression abstains on an ambiguous screw',()=>{
  assert.equal(classify(fixture('Screw',10035,128,1),model).observed,'Review');
});
test('invalid cell shape rejected',()=>assert.throws(()=>describe({width:50,height:40,data:[]})));
