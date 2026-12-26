'use strict';
const fs=require('node:fs');
const {first}=require('./core/first');
const {compare}=require('./core/compare');
const {parse,csv}=require('./core/csv');
const {settings}=require('./core/config');
const [cmd,source,cap]=process.argv.slice(2);
try{
 if(cmd==='sample') process.stdout.write(csv(first(settings({pattern:source||'patch'}))));
 else if(cmd==='analyze'){
   const baseline=parse(fs.readFileSync(source,'utf8'));
   const {segments,scores,rounds,average}=compare(baseline,{},cap===undefined?.65:Number(cap));
   console.log(JSON.stringify({segments,scores,rounds,average},null,2));
 }else throw Error('Use sample [pattern] or analyze grid.csv [cap].');
}catch(e){console.error(e.message);process.exitCode=1;}
