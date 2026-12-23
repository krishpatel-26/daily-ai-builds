'use strict';
const fs=require('node:fs'),path=require('node:path');
const {read,audit}=require('./metalab/series');
const {features}=require('./metalab/signals');
const {windows}=require('./metalab/config');
const {evaluate,official}=require('./metalab/study');
const {hourly,sections,sessionStats}=require('./metalab/session');
const {trades,csv,brief}=require('./metalab/exports');
const {journal}=require('./metalab/journal');
function run() {
  const [file='data/paired.csv',folder='out',extra,until]=process.argv.slice(2);
  const load=p=>fs.readFileSync(p,'utf8');
  if(file==='--journal') return console.log(JSON.stringify(journal(load(folder)),null,2));
  const d=read(load(file)), info=audit(d), s=features(d);
  const out={data:info,daily:{}};
  fs.mkdirSync(folder,{recursive:true});
  const save=(name,txt)=>fs.writeFileSync(path.join(folder,name),txt);
  const from=extra||windows.holdout[0], end=until||windows.holdout[1];
  if(!extra) {
    const ref=official(d,s);
    out.gate=ref.gate;
    for(const key of Object.keys(windows)) out.daily[key]=brief(ref[key]);
    const intraday=path.join(path.dirname(file),'asia.csv');
    if(fs.existsSync(intraday)) {
      const h=hourly(load(intraday));
      out.intraday={};
      for(const [key,range] of Object.entries(sections)) {
        const r=sessionStats(h,{},range);
        out.intraday[key]=brief(r);
        if(key==='full') save('session.csv',csv(r.log));
      }
    }
  }
  for(const scope of ['both','gold','silver']) {
    const r=evaluate(d,s,[from,end],scope);
    out.daily[scope]=brief(r);
    save(scope+'.csv',trades(r.log));
    save(scope+'-control.csv',trades(r.control));
    console.log(scope,r.trend.from,r.trend.to,'CAGR',(r.trend.cagr*100).toFixed(2)+'%');
  }
  save('results.json',JSON.stringify(out,null,2)+'\n');
  console.log(out.gate?'Reference criteria passed: '+out.gate.pass:'Custom dates, no reference decision.');
}
try {run();} catch(err) {console.error(err.message);process.exitCode=1;}
