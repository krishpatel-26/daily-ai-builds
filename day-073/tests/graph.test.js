import test from 'node:test';
import assert from 'node:assert/strict';
import {graphFromCSV} from '../trace/graph.js';
import {parseCSV,toCSV} from '../trace/csv.js';

const prefix='id,type,parents,stage\nL,lot,,\n';
const suffix='O,order,L,Packed\n';
const build=s=>graphFromCSV(prefix+s+suffix);
test('quoted CSV including CRLF, BOM and escaped quotes',()=>{
  assert.deepEqual(parseCSV('\uFEFFa,b\r\n"one, two","two""s"\r\n'),[['a','b'],['one, two','two"s']]);
});
test('export quotes multiline fields and neutralizes formulas',()=>{
  assert.deepEqual(parseCSV(toCSV([['key','label'],['=1','a\nb']])),[['key','label'],["'=1",'a\nb']]);
});
test('rejects unclosed quotes',()=>assert.throws(()=>parseCSV('a,b\n"aa,b'),/Unclosed/));
test('disallows extra header fields',()=>assert.throws(()=>graphFromCSV('id,type,parents,stage,other\nL,lot,,,2'),/header/));
test('rejects duplicate keys',()=>assert.throws(()=>build('L,lot,,\n'),/Duplicate/));
test('refuses a cycle outside the selected lot',()=>assert.throws(()=>build('A,assembly,B,\nB,assembly,A,\n'),/Cycle/));
test('orders cannot feed further assemblies',()=>assert.throws(()=>build('A,assembly,O,\n'),/terminal/));
test('rejects unknown order stages',()=>assert.throws(()=>build('Z,order,L,Pending\n'),/stage/));
test('rejects duplicate parents',()=>assert.throws(()=>build('Z,assembly,L|L,\n'),/parent/));
test('rejects unsupported IDs',()=>assert.throws(()=>build('<img>,assembly,L,\n'),/Invalid/));
test('unresolved references are retained',()=>assert.deepEqual(build('X,assembly,GONE,\n').nodes.get('X').missing,['GONE']));
test('allows parents after children',()=>assert.equal(build('X,assembly,Y,\nY,assembly,L,\n').nodes.get('X').level,2));
test('limits depth independently of input order',()=>{
  const s=Array.from({length:65},(_,i)=>'A'+i+',assembly,'+(i?'A'+(i-1):'L')+',\n').reverse().join('');
  assert.throws(()=>build(s),/64/);
});
