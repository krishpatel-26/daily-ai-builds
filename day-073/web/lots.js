import {$,notify,save} from './io.js';
import {records} from '../examples/records.js';
import {graphFromCSV} from '../trace/graph.js';
import {trace,impactCSV} from '../trace/impact.js';
import {origins} from '../trace/reach.js';

const display={linked:'Linked',unknown:'Incomplete',other:'No link found'};
const reason={
  linked:'This order shares the source lot. Inspect it before drawing conclusions.',
  unknown:'An input record is missing. Verify the lot history manually.',
  other:'The supplied records show no path from this source lot.'
};
const format=n=>n.toLocaleString('en-US');
const perPage=8;
export function setupLots() {
  const demo=graphFromCSV(records());
  let graph=demo,result,page=0,selected=null,selection;
  function select(o) {
    selected=o;
    selection?.classList.remove('selected');
    selection=$('map').querySelector('[data-id="'+o.id+'"]');
    selection?.classList.add('selected');
    $('stage').textContent=o.stage;
    $('orderId').textContent=o.id;
    const upstream=origins(graph,o.id);
    $('why').textContent=reason[o.status]+(o.status==='linked'&&o.gap.length?' A separate input is missing.':'');
    const route=o.path.length?o.path:o.gap.length?o.gap:[o.id];
    const hops=route.map(id=>[graph.nodes.get(id).type,id]);
    if(!o.path.length&&o.gap.length) hops.unshift(['Missing input',o.unresolved.join(', ')]);
    // All IDs pass the restricted ID grammar on import.
    $('path').innerHTML=hops.map(([type,id],i)=>'<div class="hop"><b>'+String(i+1).padStart(2,'0')+'</b><div><span>'+type+'</span><strong>'+id+'</strong></div></div>').join('');
    $('allLots').textContent='All recorded lots · '+(upstream.lots.join(', ')||'None')+
      (upstream.missing.length?' · Missing at '+upstream.missing.map(x=>x.node).join(', '):'');
  }
  function showList() {
    const filter=$('filter').value,query=$('query').value.toLowerCase().trim();
    const matches=result.orders.filter(o=>(filter==='all'||filter===o.status||
      (filter==='review'&&o.status!=='other'))&&o.id.toLowerCase().includes(query));
    const start=page*perPage;
    $('list').replaceChildren();
    const slice=matches.slice(start,start+perPage);
    if(!slice.length) $('list').textContent='No matching orders.';
    for(const o of slice) {
      const button=document.createElement('button');
      button.className='record';
      button.innerHTML='<span>'+o.id+'</span><span>'+o.stage+'</span><span>'+display[o.status]+'</span><span>→</span>';
      button.onclick=()=>{select(o);document.querySelector('.evidence').scrollIntoView({block:'center'});};
      $('list').append(button);
    }
    $('prev').disabled=page===0;
    $('next').disabled=start+perPage>=matches.length;
    $('page').textContent=(slice.length?start+1:0)+'–'+(start+slice.length)+' of '+format(matches.length);
  }
  function render() {
    result=trace(graph,[$('lotSelect').value]);
    const {counts,stages,orders}=result;
    $('dataset').textContent=graph===demo?'Synthetic records':'Imported records';
    $('resetData').hidden=graph===demo;
    $('totals').innerHTML=Object.keys(counts).map(key=>'<div class="stat"><i class="'+key+'"></i>'+display[key]+'<strong>'+format(counts[key])+'</strong></div>').join('');
    $('mapTitle').textContent=format(orders.length)+' orders';
    const map=$('map');
    map.replaceChildren();
    // Cap the visual overview only. Filters, evidence and exports cover all orders.
    const visible=orders.slice(0,1000);
    if(visible.length<orders.length) $('mapTitle').textContent+=' · first 1,000 shown';
    map.style.gridTemplateColumns='repeat('+Math.min(40,Math.max(8,Math.ceil(Math.sqrt(visible.length*1.6))))+',1fr)';
    for(const o of visible) {
      const square=document.createElement('button');
      square.className=o.status;square.dataset.id=o.id;
      square.title=o.id+' · '+display[o.status]+' · '+o.stage;
      square.setAttribute('aria-label',square.title);
      square.tabIndex=-1;
      square.onclick=()=>select(o);
      map.append(square);
    }
    $('stages').innerHTML=Object.entries(stages).map(([k,v])=>'<span><strong>'+format(v)+'</strong> '+k.toLowerCase()+'</span>').join('');
    $('stages').setAttribute('aria-label','Linked orders by stage');
    select(orders.find(o=>graph===demo&&o.id==='ORD-1042'&&o.status==='linked')||
      orders.find(o=>o.status==='linked')||orders.find(o=>o.status==='unknown')||orders[0]);
    $('filter').value='review';$('query').value='';page=0;showList();
  }
  function setup(data,lot) {
    graph=data;
    $('lotSelect').replaceChildren(...graph.lots.map(id=>new Option(id,id)));
    $('lotSelect').value=lot||graph.lots[0];render();
  }
  $('prev').onclick=()=>{page--;showList();};
  $('next').onclick=()=>{page++;showList();};
  $('filter').onchange=$('query').oninput=()=>{page=0;showList();};
  $('lotSelect').onchange=render;
  $('loadCSV').onclick=()=>$('fileCSV').click();
  $('fileCSV').onchange=async()=>{
    const file=$('fileCSV').files[0];
    if(!file) return;
    try {
      if(file.size>4000000) throw Error('CSV exceeds 4 MB.');
      const data=graphFromCSV(await file.text());
      setup(data);notify('Loaded '+format(data.orders.length)+' orders. Select a source lot.');
    } catch(e) {notify(e.message);}
    $('fileCSV').value='';
  };
  $('sampleCSV').onclick=()=>save('lot-records.csv',records(),'text/csv');
  $('exportCSV').onclick=()=>save('review-'+result.suspects[0]+'.csv',impactCSV(result),'text/csv');
  $('resetData').onclick=()=>setup(demo,'N-17');
  setup(demo,'N-17');
  return lot=>{
    if(graph!==demo && !confirm('Switch from your CSV to the synthetic inspection records? You can reimport your CSV later.')) return false;
    setup(demo,lot);return true;
  };
}
