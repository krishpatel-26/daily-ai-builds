import test from 'node:test';
import assert from 'node:assert/strict';
import {graphFromCSV} from '../trace/graph.js';
import {trace,impactCSV} from '../trace/impact.js';
import {origins} from '../trace/reach.js';
import {records} from '../examples/records.js';
import {parseCSV} from '../trace/csv.js';

const sample=graphFromCSV(records());
const graph=graphFromCSV(`id,type,parents,stage
A,lot,,
B,lot,,
P,assembly,A|B,
Q,assembly,A|?,
R,assembly,X,
T,order,Q|P,Packed
U,order,P|A,Returned
V,order,R,Shipped
W,order,B,Packed
Z,order,,Packed`);
const audit=trace(graph,['A']);
test('diamond paths count each order once',()=>assert.deepEqual(audit.counts,{linked:2,unknown:2,other:1}));
test('positive evidence retains gaps',()=>{
  const first=audit.orders[0];
  assert.equal(first.status,'linked');
  assert.deepEqual(first.gap,['Q','T']);
});
test('prefers a shortest path',()=>assert.deepEqual(audit.orders[1].path,['A','U']));
test('unknown parent IDs reach descendants',()=>assert.deepEqual(audit.orders[2].unresolved,['X']));
test('empty parent list cannot clear an order',()=>assert.equal(audit.orders[4].status,'unknown'));
test('reverse traversal finds all lots',()=>assert.deepEqual(origins(graph,'T'),{lots:['A','B'],missing:[{node:'Q',parent:'?'}]}));
test('multiple lots form a union',()=>assert.equal(trace(graph,['A','A','B']).counts.linked,3));
test('restricts seeds to known source lots',()=>assert.throws(()=>trace(graph,['P']),/existing lot/));
test('rejects empty selections',()=>assert.throws(()=>trace(graph,[])));
test('default report omits unlinked rows',()=>assert.equal(parseCSV(impactCSV(audit)).length,5));
test('full report includes all rows',()=>assert.equal(parseCSV(impactCSV(audit,true)).length,6));
test('reproduces sample sizes across two bins',()=>{
  const r=trace(sample,['N-17']);
  assert.deepEqual(r.counts,{linked:37,unknown:6,other:957});
  assert.deepEqual(r.stages,{Packed:12,Shipped:22,Returned:3});
  assert.deepEqual(r.orders[42].path,['N-17','BIN-21','KIT-1042','ORD-1042']);
});
test('changing lots changes exposure independently',()=>assert.equal(trace(sample,['S-04']).counts.linked,250));
