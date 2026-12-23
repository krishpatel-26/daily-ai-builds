const test=require('node:test'),assert=require('node:assert/strict');
const {read,pair,audit,dateNumber}=require('../metalab/series');
const {assumptions}=require('../metalab/config');
const {sample}=require('./mock');
const h='date,xauusd,xagusd\n', d='2024-02-01,2000,24';
test('reads normalized pairs',()=>assert.deepEqual(read(h+d)[0].p,[2000,24]));
test('accepts D1 exports with MT style header',()=>{
 const txt='<DATE>\t<OPEN>\t<CLOSE>\n2024.05.01\t12\t19';
 assert.deepEqual(pair(txt,txt)[0].p,[19,19]);
});
test('calendar mismatches fail loudly',()=>assert.throws(()=>pair('date,close\n2024-04-01,4','date,close\n2024-04-02,5'),/calendars/));
test('rejects dates that would roll forward',()=>assert.throws(()=>dateNumber('2022-02-30')));
test('duplicate dates are not collapsed',()=>assert.throws(()=>read(h+d+'\n'+d),/unique/));
test('weekend labels require resolution',()=>assert.throws(()=>read(h+'2024-02-03,2,5'),/weekday/));
test('long gaps fail',()=>assert.throws(()=>read(h+d+'\n2024-02-15,2,5'),/gap/));
test('nonpositive or nonfinite values fail',()=>{
 for(const x of ['0','NaN','-3','Infinity','']) assert.throws(()=>read(h+'2024-02-01,21,'+x));
});
test('cost settings reject invalid states',()=>{
 for(const c of [{gold:-1},{long:NaN},{delay:0},{unknown:1}]) assert.throws(()=>assumptions(c));
});
test('moves above 15% stay visible',()=>{
 const {a}=sample(); a[500].p[1]*=2;
 assert.deepEqual(audit(a).moves,[a[500].date,a[501].date]);
});
