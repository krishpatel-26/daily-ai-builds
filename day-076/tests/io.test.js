const test=require('node:test'),assert=require('node:assert/strict');
const {parse,csv}=require('../core/csv'),{first}=require('../core/first');
const text=csv(first({}));
test('lossless numeric round trip',()=>assert.deepEqual(parse(text),first({})));
test('accept CRLF',()=>assert.deepEqual(parse(text.replaceAll('\n','\r\n')),first({})));
test('reject missing row',()=>assert.throws(()=>parse(text.split('\n').slice(1).join('\n'))));
test('reject extra column',()=>assert.throws(()=>parse('1,'+text)));
test('reject bad cells',()=>{
 for(const v of ['','1e999','-1','6','NaN','=SUM(1)'])assert.throws(()=>parse(text.replace(/^[^,]+/,v)));
});
