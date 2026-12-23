'use strict';
// Browser bundle for these CommonJS modules. Only named project files are included.
const fs=require('node:fs'),path=require('node:path');
const {read,audit}=require('./metalab/series');
const {hourly}=require('./metalab/session');
const load=file=>fs.readFileSync(file,'utf8');
const source=process.argv[2]||'data/paired.csv';
const crypto=require('node:crypto');
function verify(file,digest) {
  const actual=crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  if(actual!==digest) throw Error('Study data changed. Use a custom import or inspect the archive before rebuilding.');
}
verify(source,'b70d4b7cef56d6f9f2afac66a10bb4628f2adaf35f424d7e27460aa094e5d04f');
verify(path.join(path.dirname(source),'asia.csv'),'e9eda71e72f30c1d2b1d101d30bce233b929777058cd989b9ccfcd4cec3a429a');
const data=read(load(source));
const hours=hourly(load(path.join(path.dirname(source),'asia.csv')));
const info=audit(data);
if(info.first!=='2006-03-20'||info.last!=='2026-11-30'||info.rows!==5361||hours.length!==3071)
  throw Error('Reproduce the pinned inputs first. Use the dashboard import or custom CLI for other prices.');
// Carry rebased series and intraday ratios. The report has no executable market quotes.
const pack={data:data.map(r=>[r.date,...r.p.map((v,k)=>v/data[0].p[k]*100)]),
  hours:hours.map(h=>[h.date,h.ratio])};
const modules=fs.readdirSync('metalab').filter(f=>f.endsWith('.js')).map(f=>{
  const body=load(path.join('metalab',f));
  return JSON.stringify('./'+f.slice(0,-3))+':(module,require)=>{\n'+body+'\n}';
});
const script=`(()=>{ 'use strict';
const factories={${modules.join(',\n')}},cache={};
function require(name){
  if(!Object.hasOwn(factories,name)) throw Error('Unknown module '+name);
  if(!cache[name]){
    const mod={exports:{}};
    factories[name](mod,require);
    cache[name]=mod.exports;
  }
  return cache[name];
}
const pack=${JSON.stringify(pack)};
${load('web/chart.js')}
${load('web/dashboard.js')}
})();`;
if(/<\/script/i.test(script)) throw Error('Invalid embedded script.');
const html=load('web/index.html').replace('/*CSS*/',()=>load('web/ui.css')).replace('/*JS*/',()=>script);
fs.mkdirSync('dist',{recursive:true});
fs.writeFileSync('dist/MetalsLab.html',html);
console.log('Built dist/MetalsLab.html');
