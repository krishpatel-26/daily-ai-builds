'use strict';
const windows = {
  development:['2008-01-01','2015-12-31'],
  validation:['2016-01-01','2020-12-31'],
  holdout:['2021-01-01','2026-11-30']
};
const base = Object.freeze({gold:2, silver:5, slip:1, long:5, short:2, delay:1});
function assumptions(overrides={}) {
  const c={...base,...overrides};
  for (const key of Object.keys(c)) {
    if (!(key in base) || !Number.isFinite(c[key]) || c[key]<0 || c[key]>100)
      throw Error('Use costs between 0 and 100. Check '+key+'.');
  }
  if (![1,2].includes(c.delay)) throw Error('Delay must be one or two sessions.');
  return c;
}
function multiply(c,k) {
  return assumptions(Object.fromEntries(Object.entries(c).map(([key,v])=>[key,key==='delay'?v:v*k])));
}
module.exports={base,windows,assumptions,multiply};
