import test from 'node:test';
import assert from 'node:assert/strict';
import {projector,rectify} from '../vision/geometry.js';
import {assembleTray,splitTray} from '../vision/frames.js';
import {fixture} from '../examples/fixture.js';

const q=[[12,39],[380,0],[321,235],[45,248]];
test('all corners map exactly',()=>{
  const map=projector(q);
  [[0,0],[1,0],[1,1],[0,1]].forEach(([u,v],i)=>{
    const [x,y]=map(u,v);
    assert.ok(Math.hypot(x-q[i][0],y-q[i][1])<1e-6);
  });
});
test('degenerate and self-intersecting selections fail',()=>{
  assert.throws(()=>projector([q[0],q[2],q[1],q[3]]));
  assert.throws(()=>projector([q[0],q[0],q[2],q[3]]));
});
test('square cells survive lossless packing',()=>{
  const cells=Array.from({length:12},(_,i)=>fixture('Washer',i,45));
  assert.deepEqual(splitTray(assembleTray(cells)),cells);
});
test('rectification preserves a constant image',()=>{
  const data=new Uint8ClampedArray(400*300*4).fill(111);
  const out=rectify({width:400,height:300,data},q,32);
  assert.equal(out.width,128);
  assert.ok(out.data.every((v,i)=>v===(i%4===3?255:111)));
});
test('out of bounds corners rejected',()=>assert.throws(()=>rectify({width:200,height:200},q),/outside/));
test('wrong aspect ratio fails',()=>assert.throws(()=>splitTray({width:99,height:99})));
