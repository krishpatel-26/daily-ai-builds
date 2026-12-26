const {first}=require('./first'),{settings}=require('./config'),{metrics}=require('./metrics');
const {compare}=require('./compare'),{parse,csv}=require('./csv');
const $=id=>document.getElementById(id),pct=x=>(100*x).toFixed(1)+'%';
let correction=false,mode=2,imported=null,current,result,timer;
const inputs=[['passes','Passes',4,14,9],['width','Fan width · cells',4,14,8],['dose','First dose · %',25,110,80],['cap','Correction limit · %',0,100,65]];
$('sliders').innerHTML=inputs.map(([id,name,min,max,v])=>'<label id="box'+id+'">'+name+'<b id="out'+id+'"></b><input type="range" id="'+id+'" min="'+min+'" max="'+max+'" value="'+v+'"></label>').join('');
function config(){
 return settings({passes:+$('passes').value,width:+$('width').value,dose:+$('dose').value,pattern:imported?'even':$('pattern').value});
}
function stop(){clearInterval(timer);timer=null;$('run').textContent='▶  Play passes';}
function render(){
 const s=config(),p=+$('progress').value/1000;
 for(const [id] of inputs)$('out'+id).textContent=$(id).value;
 $('boxcap').hidden=!correction;$('boxdose').hidden=!!imported;
 $('title').textContent=correction?'Second coat optimization':'Spray path simulation';
 $('one').classList.toggle('chosen',!correction);$('two').classList.toggle('chosen',correction);
 $('side').textContent=correction?'Correction settings':'Sweep settings';
 $('next').textContent=correction?'← Inspect first coat':'Plan second coat →';
 $('motion').hidden=correction||!!imported;$('modes').hidden=!correction;
 $('pct').textContent=Math.round(p*100)+'%';
 const baseline=imported||first(s,correction?1:p);
 if(correction)result=compare(baseline,s,+$('cap').value/100);
 current=correction?result.fields[mode]:baseline;
 $('caption').textContent=correction?['Input coverage','Uniform correction','Optimized correction'][mode]:imported?'Imported grid':'First coat';
 $('probe').textContent='64 × 40 cells';
 ['before','normal','smart'].forEach((id,i)=>$(id).classList.toggle('chosen',mode===i));
 const m=metrics(current);
 $('scores').innerHTML=[['Within target',pct(m.inBand)],['Too thin',pct(m.low)],['Too thick',pct(m.high)],['RMS error',m.rmse.toFixed(3)]].map(([name,v])=>'<div class="metric">'+name+'<strong>'+v+'</strong></div>').join('');
 $('message').textContent=correction?'In target · '+result.scores.map(v=>pct(v.inBand)).join(' / ')+' for input, uniform and optimized. Both corrections use the same total dose.':imported?'Imported measurements stay fixed. Set the correction geometry before planning.':'Dashed lines show the sweep centres. Select PatchIQ to correct the complete first coat.';
 draw(current,s,p,!correction&&!imported);
}
function tab(v){stop();correction=v;mode=2;$('progress').value=1000;render();}
$('one').onclick=()=>tab(false);$('two').onclick=()=>tab(true);$('next').onclick=()=>tab(!correction);
['before','normal','smart'].forEach((id,i)=>$(id).onclick=()=>{mode=i;render();});
inputs.forEach(([id])=>$(id).oninput=render);
$('progress').oninput=()=>{stop();render();};
$('pattern').onchange=()=>{imported=null;tab(correction);};
$('reset').onclick=()=>{imported=null;$('pattern').value='starved';for(const [id,,,,v] of inputs)$(id).value=v;tab(false);};
$('run').onclick=()=>{
 if(timer){stop();return;}
 const slider=$('progress');if(+slider.value===1000)slider.value=0;
 $('run').textContent='Ⅱ  Pause';
 timer=setInterval(()=>{slider.value=+slider.value+8;render();if(+slider.value>=1000)stop();},45);
};
$('load').onclick=()=>$('file').click();
$('file').onchange=async e=>{
 const f=e.target.files[0];if(!f)return;
 try{
  if(f.size>160000)throw Error('File too large');
  imported=parse(await f.text());$('pattern').value='csv';tab(true);
 }catch(err){$('message').textContent=err.message;}
 e.target.value='';
};
$('download').onclick=()=>{
 const a=document.createElement('a');
 a.download=correction?'PatchIQ.json':'PassPlan.csv';
 const content=correction?JSON.stringify({source:imported?'csv':'simulation',settings:config(),cap:+$('cap').value/100,segments:result.segments,scores:result.scores,field:Array.from(current),view:mode},null,2):csv(current);
 a.href=URL.createObjectURL(new Blob([content],{type:correction?'application/json':'text/csv'}));
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500);
};
plot.onpointermove=e=>{
 const b=plot.getBoundingClientRect(),x=Math.min(W-1,Math.max(0,Math.floor(W*(e.clientX-b.left)/b.width))),y=Math.min(H-1,Math.max(0,Math.floor(H*(e.clientY-b.top)/b.height)));
 $('probe').textContent=(x+1)+' × '+(y+1)+' · '+current[y*W+x].toFixed(3);
};
$('help').onclick=()=>$('modal').showModal();$('close').onclick=()=>$('modal').close();
window.onresize=render;render();
