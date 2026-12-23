'use strict';
function csv(records) {
  if(!records.length) throw Error('No rows to export.');
  const cols=Object.keys(records[0]);
  const clean=x=>{
    const s=typeof x==='number'?String(Number(x.toPrecision(12))):String(x??'');
    if(typeof x!=='number'&&/^[\s]*[-+=@]/.test(s)) throw Error('Unsafe text value.');
    return /[",\r\n]/.test(s)?'"'+s.replaceAll('"','""')+'"':s;
  };
  return [cols.join(','),...records.map(r=>cols.map(k=>clean(r[k])).join(','))].join('\r\n')+'\r\n';
}
function trades(log) {
  return csv(log.map(x=>({
    date:x.date,signal_date:x.signalDate,event:x.order,
    gold_weight:x.held[0],silver_weight:x.held[1],gold_trade:x.trades[0],silver_trade:x.trades[1],
    gold_pnl:x.pnl[0],silver_pnl:x.pnl[1],execution_cost:x.cost,financing:x.carry,
    net_return:x.ret,equity:x.equity,drawdown:x.dd
  })));
}
function brief(r) {
  return Object.fromEntries(Object.entries(r).filter(([k])=>!['log','passive','control'].includes(k)));
}
module.exports={csv,trades,brief};
