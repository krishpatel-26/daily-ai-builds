const {assumptions,windows,base}=require('./config');
const {read,pair,audit,dateNumber}=require('./series');
const {features}=require('./signals');
const {evaluate,official}=require('./study');
const {sessionStats,sections}=require('./session');
const {budget}=require('./planner');
const {journal}=require('./journal');
const {trades,csv}=require('./exports');
const {targets}=require('./risk');
const $=id=>document.getElementById(id);
const money=x=>x.toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2});
const num=(v,k=2)=>v==null?'—':v.toFixed(k);
const pct=v=>num(v*100)+'%';
const bp=v=>num(v)+' bp';
const tone=v=>v>0?'pos':v<0?'neg':'';
const tile=(name,value,note,style='')=>'<div class="tile"><span>'+name+'</span><strong class="'+style+'">'+value+'</strong><small>'+note+'</small></div>';
const row=(name,value,style='')=>'<div class="pair"><span>'+name+'</span><b class="'+style+'">'+value+'</b></div>';
function table(head,body) {
  return '<div class="scroll"><table><thead><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+
    body.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
}
function save(name,contents){
  const a=document.createElement('a');
  const u=URL.createObjectURL(new Blob([contents],{type:'text/csv'}));
  a.href=u;a.download=name;document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(u),30000);
}
let alertTimeout;
function problem(err) {
  $('issue').textContent=err.message;
  $('issue').hidden=false;
  clearTimeout(alertTimeout);alertTimeout=setTimeout(()=>$('issue').hidden=true,6000);
}
const data=pack.data.map(([date,...p])=>({date,t:dateNumber(date),p}));
const signal=features(data);
const hrs=pack.hours.map(([date,ratio])=>({date,ratio}));
const reference=official(data,signal);
const result=reference.gate;
$('gate').innerHTML='<strong class="big '+(result.pass?'pos':'neg')+'">'+(result.pass?'Further tests only':'Failed validation')+'</strong>'+
result.checks.map(([name,ok])=>row(name,ok?'PASS':'FAIL',ok?'pos':'neg')).join('');
let source=data,f=signal,cost=assumptions(),study,session;
const defaults=$('window').innerHTML;
function daily(){
  const scope=$('scope').value,key=$('window').value;
  const custom=source!==data;
  const range=custom?[source[254].date,source.at(-1).date]:key==='all'?[windows.development[0],windows.holdout[1]]:windows[key];
  const info=audit(source);
  const r=evaluate(source,f,range,scope,cost);
  study=r;
  const m=r.trend;
  $('dataInfo').textContent=(custom?'Custom D1 · ': 'Archive · ')+m.from+' — '+m.to+' · '+m.n.toLocaleString('en-US')+' return intervals';
  $('summary').innerHTML=tile('Net annual growth',pct(m.cagr),'After modeled costs',tone(m.cagr))+
    tile('Maximum drawdown',pct(m.dd),'Trough on '+m.trough,'neg')+
    tile('Annualized Sharpe',num(m.sharpe),'Zero cash rate')+
    tile('Double-cost growth',pct(r.stress.cagr),'Annualized stress case',tone(r.stress.cagr));
  $('viewTag').textContent=custom?'CUSTOM HISTORY':Object.keys(base).some(k=>cost[k]!==base[k])?'CUSTOM COSTS':'BASE COSTS';
  chart('growth',r.log,r.control,['Trend','Control']);
  $('stress').innerHTML=[
    ['Zero cost',r.frictionless.cagr],['After costs',m.cagr],['Double all costs',r.stress.cagr],
    ['Fill one session later',r.delay.cagr],['Five best intervals set to zero',m.withoutBestFive],
    ['Long-only control',r.matched.cagr],['Long-only at double cost',r.matchedStress.cagr],['Passive hold with financing',r.hold.cagr]
  ].map(([name,v])=>row(name,pct(v),tone(v))).join('')+'<p class="hint">Annualized compound growth. The best-five stress edits net returns without rerunning holdings.</p>';
  const y=Object.keys(m.annual);
  if(y.length>=3){
    const best=y.reduce((a,b)=>m.annual[b]>m.annual[a]?b:a);
    const rest=(1+m.cumulative)/(1+m.annual[best])-1;
    $('concentration').innerHTML='The strongest calendar segment was '+best+' ('+pct(m.annual[best])+'). Compounding the other segments alone gives '+pct(rest)+' in total. This is a hindsight sensitivity check.';
  }else $('concentration').textContent='';
  const q=r.diff;
  $('inference').innerHTML='<strong class="big '+tone(q.estimate)+'">'+pct(q.estimate)+'</strong><p>Annualized arithmetic return difference, trend minus long-only control</p>'+
    row('95% block interval',pct(q.lower)+' to '+pct(q.upper))+row('Realized volatility',pct(m.vol))+row('Worst interval',pct(m.worst),'neg')+
    row('Mean of worst 5%',pct(m.es95),'neg')+row('Annual turnover',num(m.turnover,1)+'×')+
    '<p class="hint">4,000 paired draws of 20-session blocks. An interval spanning zero cannot establish the sign of the edge. A new market regime can invalidate these estimates.</p>';
  $('years').innerHTML=table(['Year','Trend','Control','Passive'],Object.keys(m.annual).map(y=>[y,pct(m.annual[y]),pct(r.matched.annual[y]),pct(r.hold.annual[y])]));
  $('attribution').innerHTML=[['Gold gross',m.goldPnl],['Silver gross',m.silverPnl],['Execution',-m.expense],['Financing',-m.funding],['Net result',m.cumulative]].map(([label,x])=>row(label,money(x*10000),tone(x))).join('')+row('Leg fills',m.fills)+row('Mean gross exposure',pct(m.gross));
  $('asof').textContent='HISTORICAL · '+m.to;
  const last=f[source.findIndex(x=>x.date===m.to)],weight=targets(last,scope);
  $('signals').innerHTML=table(['Metal','63 days','126 days','252 days','Volatility','Model weight'],
    last.trend.map((t,k)=>[k?'XAG/USD':'XAU/USD',...t.returns.map(pct),pct(last.vol[k]),pct(weight[k])]))+
    '<p class="hint">Input checks found '+info.moves.length+' daily moves above 15% in the full loaded history. '+info.moves.slice(0,5).join(' · ')+'</p>';
}
function asia(){
  const section=sections[$('section').value];
  const fee=Number($('feeSlider').value);
  session=sessionStats(hrs,{gold:fee/2,slip:0},section);
  const s=session;
  $('sessionTiles').innerHTML=tile('Before costs',pct(s.raw),'Annual growth',tone(s.raw))+
  tile('After costs',pct(s.cagr),'Annual growth',tone(s.cagr))+tile('Round trip',bp(fee),'Spread and slippage')+tile('Maximum drawdown',pct(s.dd),s.n.toLocaleString('en-US')+' sessions','neg');
  let raw=1;
  chart('hour',s.log,s.log.map(r=>({equity:raw*=1+r.gross})),['Net','Gross']);
  $('threshold').innerHTML='<strong class="big accent">'+bp(s.breakEven)+'</strong><p>'+(s.breakEven<0?'The window lost money before costs.':'Historical round-trip cost that would bring compound profit to zero.')+'</p>'+
      row('Cost per $10,000',money(fee))+row('Average net per session',bp(s.netBps),tone(s.netBps))+row('Net win rate',pct(s.wins))+
      row('Cumulative return',pct(s.cumulative),tone(s.cumulative));
  $('hourNote').textContent=s.from+' to '+s.to+' · '+s.n+' observed dates · USD 10,000 initial value.';
  $('fees').innerHTML=table(['Round trip','Net CAGR','Max drawdown'],[0,.5,1,2,4,6,10].map(x=>{
    const z=sessionStats(hrs,{gold:x/2,slip:0},section);
    return [bp(x),pct(z.cagr),pct(z.dd)];
  }));
  $('hrStats').textContent='95% block interval for the annualized arithmetic net return versus idle cash is '+pct(s.interval.lower)+' to '+pct(s.interval.upper)+'. This interval measures sampling uncertainty under the model.';
}
function fields(id,groups) {
  $(id).innerHTML=groups.map(([key,label,val])=>'<label>'+label+'<input type="number" id="in-'+key+'" step="any" value="'+val+'"></label>').join('');
}
function values(groups){
  return Object.fromEntries(groups.map(([key])=>[key,$('in-'+key).valueAsNumber]));
}
const prices=[['gold','Gold half spread · bp',2],['silver','Silver half spread · bp',5],['slip','Slippage per side · bp',1],['long','Long cost · % / yr',5],['short','Short cost · % / yr',2]];
const sizing=[['equity','Equity · USD',10000],['riskPct','Risk budget · %',.5],['contract','Ounces per lot',100],
  ['entry','Entry midpoint',2000],['stop','Stop midpoint',1980],['target','Target midpoint',2040],
  ['spread','Full spread · $/oz',.4],['slippage','Slip per side · $/oz',.1],['commission','Round-trip fee · $/lot',5],
  ['step','Lot step',.01],['minLots','Minimum lots',.01],['days','Calendar days',0],['carryPct','Annual cost · %',5]];
function size(){
 try {
  const p=values(sizing),r=budget({...p,slip:p.slippage,side:$('side').value});
  $('sized').innerHTML='<strong class="big '+(r.lots?'accent':'neg')+'">'+(r.lots?Number(r.lots.toFixed(8))+' lots':'Zero size')+'</strong><p>'+r.reason+'</p>'+
    row('Ounces',num(r.oz,4))+row('Entry notional',money(r.notional))+row('Budget',money(r.allowance))+
    row('Cost per ounce',money(r.roundCost))+row('Minimum lot risk',money(r.minRisk))+
    row('Loss at stop',money(r.stopLoss),'neg')+row('If the gap doubles the move',money(r.adverseGap),'neg')+
    row('Net gain at target',money(r.targetGain),'pos')+row('Break-even win rate',r.breakEven===null?'None':pct(r.breakEven));
 } catch(e){$('sized').textContent=e.message;}
}
function costUpdate() {
 try {
  const next=assumptions(values(prices));
  if(Object.values(next).some(v=>v>50)) throw Error('Use inputs up to 50 for the double-cost test.');
  const old=cost;cost=next;
  try {daily();} catch(e){cost=old;throw e;}
  $('feeSlider').max=Math.max(20,2*(cost.gold+cost.slip));$('feeSlider').value=2*(cost.gold+cost.slip);asia();
  $('costState').textContent='Applied. Funding and trade costs are assumptions.';
 } catch(e){problem(e);$('costState').textContent='Check inputs. Prior results retained.';}
}
fields('costFields',prices);fields('sizeFields',sizing);
$('costFields').oninput=()=>$('costState').textContent='Changes pending. Recalculate to update.';
$('sizeFields').oninput=$('side').onchange=size;
$('sampleSize').onclick=()=>{fields('sizeFields',sizing);$('side').value='long';size();};
$('base').onclick=()=>{fields('costFields',prices);costUpdate();};
$('apply').onclick=costUpdate;
$('scope').onchange=$('window').onchange=()=>{try{daily();}catch(e){problem(e);}};
$('dailyExport').onclick=()=>save('daily-'+study.scope+'-'+study.trend.from+'.csv',trades(study.log));
$('hourExport').onclick=()=>save('gold-session-'+session.from+'.csv',csv(session.log));
$('section').onchange=$('feeSlider').oninput=asia;
$('syncFee').onclick=()=>{$('feeSlider').max=Math.max(20,2*(cost.gold+cost.slip));$('feeSlider').value=2*(cost.gold+cost.slip);asia();};
for(const b of document.querySelectorAll('nav button')){
 b.onclick=()=>{
   for(const item of document.querySelectorAll('nav button')) {
     item.setAttribute('aria-pressed',String(item===b));
     $(item.dataset.page).hidden=item!==b;
   }
   window.scrollTo(0,0);
 };
}
$('loadData').onclick=()=>{
 for(const id of ['combined','goldD','silverD']) $(id).value='';
 $('importErr').textContent='';$('importer').showModal();
};
$('closeModal').onclick=()=>$('importer').close();
async function load(id){
 const file=$(id).files[0];
 if(!file||file.size>8000000) throw Error('Select the required files, up to 8 MB each.');
 return file.text();
}
$('importNow').onclick=async()=>{
 try {
   const merged=$('combined').files.length;
   if(merged&&($('goldD').files.length||$('silverD').files.length)) throw Error('Choose one import format.');
   const custom=merged?read(await load('combined')):pair(await load('goldD'),await load('silverD'));
   const info=audit(custom);
   if(info.last>=new Date().toISOString().slice(0,10)) throw Error('Remove today and future dates. Only completed historical sessions are accepted.');
   const sig=features(custom);
   evaluate(custom,sig,[custom[254].date,info.last],$('scope').value,cost);
   source=custom;f=sig;
   $('window').innerHTML='<option>Custom history</option>';$('window').disabled=true;
   $('resetImport').hidden=false;daily();$('importer').close();
 } catch(e){$('importErr').textContent=e.message;}
};
$('resetImport').onclick=()=>{
 source=data;f=signal;$('resetImport').hidden=true;$('window').innerHTML=defaults;$('window').disabled=false;daily();
};
$('template').onclick=()=>save('paper-trades.csv','date,symbol,gross_usd,cost_usd,risk_usd\r\n');
$('loadTrades').onclick=()=>$('tradeFile').click();
$('tradeFile').onchange=async()=>{
 if(!$('tradeFile').files.length)return;
 try{
  const r=journal(await load('tradeFile')),m=r.all;
  $('personal').innerHTML='<div class="tiles">'+tile('Net P&L',money(m.net),m.n+' trades',tone(m.net))+
    tile('Win rate',pct(m.win),r.days+' active dates')+tile('Net expectancy',num(m.avg,3)+'R','Average per trade',tone(m.avg))+
    tile('Double costs',num(m.stress,3)+'R','Average per trade',tone(m.stress))+'</div>'+
    '<article><h2>Closed trades</h2>'+table(['Market','Trades','Gross','Costs','Net','Worst R'],
     [['Gold',r.gold],['Silver',r.silver],['Both',m]].filter(x=>x[1]).map(([name,v])=>[name,v.n,money(v.gross),money(v.cost),money(v.net),num(v.worst)]))+
    '<p>'+(r.ci?'95% resampled range for net expectancy is '+num(r.ci[0],3)+'R to '+num(r.ci[1],3)+'R.':'Fewer than 40 active dates. No uncertainty interval shown.')+'</p></article><br>';
 }catch(e){$('personal').textContent=e.message;}
 $('tradeFile').value='';
};
daily();asia();size();
