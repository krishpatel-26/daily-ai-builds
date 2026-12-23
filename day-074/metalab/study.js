'use strict';
const {assumptions,multiply,windows}=require('./config');
const {simulate,intervals}=require('./sim');
const {metrics}=require('./stats');
const {movingBlocks}=require('./bootstrap');
function evaluate(data,signals,range,scope='both',settings={}) {
  const c=assumptions(settings);
  const run=(mode,opts=c)=>simulate(data,signals,range,scope,mode,opts);
  const log=run('trend'), control=run('matched'), passive=run('passive');
  const trend=metrics(log), matched=metrics(control), hold=metrics(passive);
  const matchedStress=metrics(run('matched',multiply(c,2)));
  const stress=metrics(run('trend',multiply(c,2)));
  const delay=metrics(run('trend',{...c,delay:2}));
  const frictionless=metrics(run('trend',multiply(c,0)));
  const diff=movingBlocks(intervals(log),intervals(control));
  return {scope,c,trend,matched,hold,matchedStress,stress,delay,frictionless,diff,log,control,passive};
}
function gate(validation,holdout) {
  const checks=[
    ['Validation CAGR above zero',validation.trend.cagr>0],
    ['Holdout CAGR above zero',holdout.trend.cagr>0],
    ['Doubled-cost CAGR above zero',holdout.stress.cagr>0],
    ['Lower excess bound above zero',holdout.diff.lower>0]
  ];
  return {checks,pass:checks.every(([,ok])=>ok)};
}
function official(data,signals) {
  if(data[0].date>windows.development[0]||data.at(-1).date<windows.holdout[1]) throw Error('Incomplete reference history.');
  const results={};
  for(const [key,dates] of Object.entries(windows)) results[key]=evaluate(data,signals,dates);
  return {...results,gate:gate(results.validation,results.holdout)};
}
module.exports={evaluate,gate,official};
