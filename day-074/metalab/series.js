'use strict';
const day=86400000;
function dateNumber(s) {
  const x=Date.parse(s+'T00:00:00Z');
  if(!/^\d{4}-\d\d-\d\d$/.test(s)||!Number.isFinite(x)||new Date(x).toISOString().slice(0,10)!==s)
    throw Error('Expected a real YYYY-MM-DD session date. Check '+s.slice(0,20));
  return x/day;
}
function rows(text) {
  if(typeof text!=='string'||text.length>8000000) throw Error('Use a text file under 8 MB.');
  const lines=text.trim().replace(/^\uFEFF/,'').split(/\r?\n/);
  if(lines.length<2||lines.length>25001) throw Error('Expected 1 to 25,000 data rows.');
  const delimiter=lines[0].includes('\t')?'\t':lines[0].includes(';')?';':',';
  const split=s=>s.split(delimiter).map(x=>x.trim().replace(/^"|"$/g,''));
  const header=split(lines.shift()).map(x=>x.toLowerCase().replace(/[<>/]/g,''));
  if(new Set(header).size!==header.length) throw Error('Duplicate column.');
  return {header,body:lines.map((line,i)=>{
    const cells=split(line);
    if(cells.length!==header.length) throw Error('Unexpected column count on row '+(i+2));
    return cells;
  })};
}
function read(text,single=false) {
  const {header,body}=rows(text);
  const fields=single?['date','close']:['date','xauusd','xagusd'];
  const idx=fields.map(f=>header.indexOf(f));
  if(idx.includes(-1)) throw Error('Need columns '+fields.join(', ')+'.');
  let prev=-Infinity;
  return body.map((r,i)=>{
    const date=r[idx[0]].replaceAll('.','-');
    const t=dateNumber(date);
    if(t<=prev) throw Error('Dates must be unique and ascending at '+date+'.');
    if([0,6].includes(new Date(t*day).getUTCDay())) throw Error('Use weekday session labels only. Check '+date+'.');
    if(i && t-prev>7) throw Error('Data gap over seven days before '+date+'.');
    prev=t;
    const p=idx.slice(1).map(j=>Number(r[j]));
    if(p.some(v=>!Number.isFinite(v)||v<=0||v>1e8)) throw Error('Invalid close at '+date+'.');
    return {date,t,p};
  });
}
function pair(gold,silver) {
  const a=read(gold,true), b=read(silver,true);
  if(a.length!==b.length||a.some((r,i)=>r.date!==b[i].date))
    throw Error('Different calendars. Align both D1 files to the same session dates first.');
  return a.map((r,i)=>({...r,p:[r.p[0],b[i].p[0]]}));
}
function audit(data) {
  if(data.length<320) throw Error('Provide at least 320 shared daily sessions.');
  const moves=[];
  for(let i=1;i<data.length;i++) {
    if(data[i].p.some((v,j)=>Math.abs(v/data[i-1].p[j]-1)>.15)) moves.push(data[i].date);
  }
  const first=data[0].date, last=data.at(-1).date;
  return {first,last,rows:data.length,moves};
}
module.exports={dateNumber,read,pair,audit};
