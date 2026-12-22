import {$,drawFrame,save} from './io.js';
import {setupPhotos} from './photos.js';
import {demoModel,demoTray} from '../examples/scenarios.js';
import {demoLots} from '../examples/records.js';
import {plan,inspect,position} from '../vision/model.js';
import {assembleTray} from '../vision/frames.js';
import {describe} from '../vision/features.js';

export function setupKit(openLot) {
  const model=demoModel(), control=demoTray('good',217);
  let cells,reference,samples,report,selected,custom,occupied,timer;
  const card=(text,kind)=>'<div class="picture"><canvas></canvas><div><span>'+text+'</span><strong>'+kind+'</strong></div></div>';
  function detail() {
    const el=$('detail');
    $('handoff').hidden=true;
    if(report===null) {
      el.innerHTML='<h2>Does each part belong here?</h2><p>The count checks occupied slots. Run the inspection to compare each shape with the reference tray.</p>'+
        '<div class="pair">'+card('Row '+position(selected)[0],plan[selected])+card('Slot '+position(selected),'Input')+'</div>'+
        '<div class="micro">A · Screws &nbsp; B · Hex nuts &nbsp; C · Washers</div>';
    } else {
      const r=report[selected];
      const title={match:'Match',wrong:'Wrong part',empty:'Empty slot',review:'Check manually'}[r.state];
      const msg=r.reason || (r.state==='wrong'?'This slot is full, but the shape differs from the plan.':'The shape matches the reference class.');
      el.innerHTML='<h2 class="'+(r.state==='match'?'':'red')+'">'+r.slot+' &nbsp;·&nbsp; '+title+'</h2>'+
        '<div class="pair">'+card('Expected',r.expected)+card('Observed',r.observed)+'</div><p>'+msg+'</p>'+
        '<div class="micro">'+(r.distance==null?'Foreground '+(100*r.stats.area).toFixed(1)+'%':'Distance '+r.distance.toFixed(2)+' &nbsp;·&nbsp; Neighbor votes '+r.votes+'/5')+'</div>';
      if(!custom&&r.state!=='match') {
        const lot=demoLots[Math.floor(selected/4)];
        el.insertAdjacentHTML('beforeend','<p>Lot '+lot+' comes from the packing record. The photo cannot identify the lot.</p>');
        $('handoff').hidden=false;
        $('handoff').innerHTML='Trace planned lot '+lot+' <span>→</span>';
        $('handoff').onclick=()=>openLot(lot);
      }
      if(custom) el.insertAdjacentHTML('beforeend','<p>Photo mode has no linked order records. Use LotLens separately with your CSV.</p>');
    }
    const pictures=el.querySelectorAll('canvas');
    drawFrame(pictures[0],reference[selected]);
    drawFrame(pictures[1],cells[selected]);
  }
  function render() {
    const tray=$('tray'),rows=report||plan.map(()=>({state:''}));
    const matches=rows.filter(r=>r.state==='match').length;
    tray.classList.remove('running');tray.replaceChildren();
    $('scan').disabled=false;$('scan').hidden=!!report;
    $('again').hidden=$('report').hidden=!report;
    $('scan').innerHTML='Inspect all slots <span>→</span>';
    $('verdict').textContent=!report?'Count only':matches===12?'All matched':'Review '+(12-matches)+' / 12';
    $('verdict').className='pill '+(!report?'':matches===12?'match':'wrong');
    $('score').innerHTML='<strong>'+(report?matches:occupied)+'<small> / 12</small></strong>'+(report?'parts matched':'slots occupied');
    $('stripe').innerHTML=rows.map(r=>'<i class="'+r.state+'"></i>').join('');
    $('trayNote').textContent=report?'Select any slot to review its result':'Select a slot to compare images';
    rows.forEach((r,i)=>{
      const button=document.createElement('button');
      button.className='cell '+r.state+(i===selected?' active':'');
      button.setAttribute('aria-label',position(i)+(report?' '+r.observed+' '+r.state:''));
      button.innerHTML='<b>'+position(i)+'</b>'+(report?'<em>'+(r.state==='match'?'✓':r.state==='review'?'?':'!')+'</em>':'');
      button.prepend(drawFrame(document.createElement('canvas'),cells[i]));
      button.onclick=()=>{
        tray.querySelector('.active')?.classList.remove('active');
        button.classList.add('active');selected=i;detail();
      };
      tray.append(button);
    });
    detail();
  }
  function load(photo) {
    clearTimeout(timer);
    custom=!!photo;
    if(custom) {
      ({cells,reference,samples}=photo);
      $('scenario').value='photo';
    } else {
      cells=demoTray($('scenario').value);
      reference=control;samples=model;
    }
    $('source').textContent=custom?'LOCAL PHOTO':'SYNTHETIC TRAY';
    $('trayID').textContent=custom?'MY TRAY':'KIT-1042';
    occupied=cells.filter(c=>describe(c).stats.area>=.018).length;
    report=null;selected=0;render();
  }
  $('scenario').onchange=()=>load();
  $('again').onclick=()=>{report=null;selected=0;render();};
  $('scan').onclick=()=>{
    $('tray').classList.add('running');$('scan').disabled=true;$('scan').textContent='Inspecting shapes…';
    timer=setTimeout(()=>{
      report=inspect(cells,samples);
      selected=Math.max(0,report.findIndex(r=>r.state!=='match'));render();
    },window.matchMedia('(prefers-reduced-motion: reduce)').matches?0:870);
  };
  $('report').onclick=()=>save('inspection.json',JSON.stringify({
    source:custom?'photo':'synthetic',example:custom?null:$('scenario').value,occupied,
    referenceSamples:samples.length,results:report},null,2),'application/json');
  $('raw').onclick=()=>drawFrame(document.createElement('canvas'),assembleTray(cells)).toBlob(
    blob=>save('kit-'+$('scenario').value+'.png',blob),'image/png');
  setupPhotos(load);
  load();
}
