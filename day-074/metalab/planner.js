'use strict';
// A standalone hypothetical trade. Never derives an order from a model signal.
// Quotes are midpoints in USD per troy ounce. Both fills pay half the spread.
function budget(p) {
  const {equity,riskPct,entry,stop,target,side,spread,slip,commission,contract,step,minLots,days,carryPct}=p;
  for (const [key,x] of Object.entries({equity,riskPct,entry,stop,target,contract,step,minLots}))
    if(!Number.isFinite(x)||x<=0||x>1e9) throw Error('Enter a positive '+key+'.');
  for (const [key,x] of Object.entries({spread,slip,commission,days,carryPct}))
    if(!Number.isFinite(x)||x<0||x>1e8) throw Error('Check '+key+'.');
  if(!Number.isInteger(days)||days>365||riskPct>100||carryPct>100||step<1e-8)
    throw Error('Check risk, step and calendar day settings.');
  if(!['long','short'].includes(side)) throw Error('Select a side.');
  const sign=side==='long'?1:-1;
  if((entry-stop)*sign<=0||(target-entry)*sign<=0) throw Error('The stop and target are on the wrong sides of entry.');
  const roundCost=spread+2*slip+commission/contract+entry*carryPct*days/36500;
  const loss=(entry-stop)*sign+roundCost;
  const gain=(target-entry)*sign-roundCost;
  const allowance=equity*riskPct/100;
  const ceiling=Math.min(allowance/loss,equity/entry)/contract;
  let lots=Math.floor(ceiling/step+1e-10)*step;
  if(lots>ceiling+1e-10||lots+1e-12<minLots||gain<=0) lots=0;
  const oz=contract*lots;
  return {lots,oz,loss,gain,allowance,roundCost,notional:oz*entry,
    stopLoss:oz*loss,targetGain:oz*gain,
    minRisk:Math.ceil(minLots/step-1e-10)*step*contract*loss,
    adverseGap:oz*(loss+Math.abs(entry-stop)),breakEven:gain>0?loss/(gain+loss):null,
    reason:gain<=0?'Costs absorb the target.':!lots?'Minimum tradable size exceeds the risk or notional limit.':'Illustrative size only. Gaps can exceed the modeled stop loss.'};
}
module.exports={budget};
