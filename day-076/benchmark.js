'use strict';
const {first}=require('./core/first');
const {compare}=require('./core/compare');
const {settings}=require('./core/config');
function benchmark(){
 return ['starved','patch','heavy','even'].map(pattern=>{
  const options=settings({pattern});
  const {rounds,average,scores}=compare(first(options),options);
  return {options,cap:.65,rounds,average,scores};
 });
}
if(require.main===module)console.log(JSON.stringify(benchmark(),null,2));
module.exports={benchmark};
