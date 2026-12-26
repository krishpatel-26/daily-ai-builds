const test=require('node:test'),assert=require('node:assert/strict');
const {fan}=require('../core/fan'),{raster}=require('../core/path'),{first}=require('../core/first');
const {settings}=require('../core/config');
test('peak is one',()=>assert.equal(fan(0,9),1));
test('half-width is half peak',()=>assert.equal(fan(-4,8),.5));
test('footprint is symmetric',()=>assert.equal(fan(3,8),fan(-3,8)));
test('turns alternate edges',()=>{
 const s=raster(9);assert.equal(s.length,9);
 s.slice(1).forEach((v,i)=>assert.equal(v.from,s[i].to));
});
test('empty start',()=>assert.ok(first({},0).every(v=>v===0)));
test('partial deposition is monotone',()=>{
 const mid=first({},.51);assert.ok(first({}).every((v,i)=>v>=mid[i]));
});
test('reject unsupported inputs',()=>{
 for(const o of [{width:0},{passes:3},{dose:111},{pattern:'typo'}])assert.throws(()=>settings(o));
});
test('weak delivery reduces the middle',()=>assert.ok(first({})[32]<first({pattern:'even'})[32]));
