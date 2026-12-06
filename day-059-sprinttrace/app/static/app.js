'use strict';
const $=id=>document.getElementById(id);
const stages=['Backlog','To Do','In Progress','In Review','Done'];
let items=[];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function request(path,options={}){
 const r=await fetch(path,{...options,headers:{'Content-Type':'application/json',...(options.headers||{})}});
 const d=await r.json();if(!r.ok)throw Error(d.detail||('HTTP '+r.status));return d;
}
function toast(msg){$('toast').textContent=msg;$('toast').style.display='block';setTimeout(()=>$('toast').style.display='none',3000)}
async function load(){
 try{items=await request('/api/issues');const m=await request('/api/metrics');
 $('mTotal').textContent=m.total;$('mDone').textContent=m.done;$('mBlocked').textContent=m.blocked;$('mCoverage').textContent=m.coverage_percent+'%';
 renderBoard();renderTrace();if(!$('activityView').hidden)renderActivity();
 }catch(e){toast(e.message)}
}
function renderBoard(){
 const q=$('search').value.toLowerCase(),type=$('typeFilter').value;
 $('board').innerHTML=stages.map(st=>{
  const all=items.filter(x=>x.status===st);
  const match=all.filter(x=>(!type||x.type===type)&&(!q||[x.title,x.key,x.assignee,x.description].join(' ').toLowerCase().includes(q)));
  return '<section class="lane"><div class="laneHeader"><span>'+esc(st)+'</span><span>'+all.length+'</span></div>'+
   match.map(x=>'<button class="ticket" data-id="'+x.id+'"><div class="ticketTop"><span class="key">'+esc(x.key)+'</span><span class="pill '+esc(x.priority.toLowerCase())+'">'+esc(x.priority)+'</span></div><h3>'+esc(x.title)+'</h3><div class="ticketBottom"><span>'+esc(x.type)+' · '+x.points+'pt</span><span>'+esc(x.assignee)+'</span></div>'+(x.blocked?'<div class="blocked">⛓ Blocked by dependency</div>':'')+'</button>').join('')+'</section>';
 }).join('');
 document.querySelectorAll('.ticket').forEach(b=>b.onclick=()=>openEditor(Number(b.dataset.id)));
}
function renderTrace(){
 const reqs=items.filter(x=>x.type==='Requirement');
 $('traceList').innerHTML=(reqs.length?reqs:items).map(x=>'<div class="traceCard"><div class="eyebrow">'+esc(x.key)+' · '+esc(x.type)+'</div><h3>'+esc(x.title)+'</h3><div class="detail">'+esc(x.status)+' · '+esc(x.assignee)+'</div><div>'+x.evidence.map(e=>'<span class="tag '+esc(e.outcome.toLowerCase())+'">'+esc(e.kind)+' · '+esc(e.reference)+' · '+esc(e.outcome)+'</span>').join('')+'</div><button class="outlineBtn" data-id="'+x.id+'">Manage evidence</button></div>').join('');
 $('traceList').querySelectorAll('button').forEach(b=>b.onclick=()=>openEditor(Number(b.dataset.id)));
}
async function renderActivity(){
 try{const events=await request('/api/activities');$('activityList').innerHTML=events.map(e=>'<div class="traceCard"><div class="eyebrow">SPT-'+String(e.issue_id).padStart(3,'0')+' · '+esc(e.action)+'</div><div>'+esc(e.detail)+'</div><div class="detail">'+esc(e.created_at)+'</div></div>').join('')}catch(e){toast(e.message)}
}
function openEditor(id){
 $('issueForm').reset();$('formError').textContent='';$('triageReason').textContent='';$('iid').value=id||'';
 const x=items.find(z=>z.id===id);$('dialogTitle').textContent=x?x.key:'New issue';$('related').hidden=!x;
 for(const k of ['title','description','type','priority','assignee','points'])$(k).value=x?x[k]:({title:'',description:'',type:'Task',priority:'Medium',assignee:'Unassigned',points:3}[k]);
 $('statusField').value=x?.status||'Backlog';
 $('existing').textContent=x?'Dependencies: '+x.dependencies.join(', ')+'; evidence: '+x.evidence.length:'';
 $('editor').showModal();
}
$('newBtn').onclick=()=>openEditor();
$('cancelBtn').onclick=()=>$('editor').close();
$('search').oninput=renderBoard;$('typeFilter').onchange=renderBoard;
document.querySelectorAll('.nav').forEach(btn=>btn.onclick=()=>{
 document.querySelectorAll('.nav').forEach(n=>n.classList.toggle('active',n===btn));
 for(const key of ['board','trace','activity'])$(key+'View').hidden=key!==btn.dataset.tab;
 $('crumb').textContent=({'board':'SPRINT BOARD','trace':'EVIDENCE & TRACEABILITY','activity':'ACTIVITY LOG'})[btn.dataset.tab];
 if(btn.dataset.tab==='activity')renderActivity();
});
$('triageBtn').onclick=async()=>{
 try{const r=await request('/api/triage',{method:'POST',body:JSON.stringify({description:$('title').value+' '+$('description').value})});
 $('priority').value=r.priority;$('triageReason').textContent=r.priority+': '+r.reason+'. '+r.method+'; no LLM used.'}catch(e){$('formError').textContent=e.message}
};
$('issueForm').onsubmit=async e=>{
 e.preventDefault();const id=$('iid').value;
 const data={title:$('title').value,description:$('description').value,type:$('type').value,priority:$('priority').value,status:$('statusField').value,points:Number($('points').value),assignee:$('assignee').value};
 try{await request(id?'/api/issues/'+id:'/api/issues',{method:id?'PATCH':'POST',body:JSON.stringify(data)});$('editor').close();toast(id?'Updated':'Created');await load()}catch(e){$('formError').textContent=e.message}
};
$('evidenceBtn').onclick=async()=>{const id=$('iid').value;try{await request('/api/issues/'+id+'/evidence',{method:'POST',body:JSON.stringify({kind:'Test',reference:$('evidenceRef').value,outcome:$('evidenceOutcome').value})});await load();openEditor(Number(id));toast('Evidence linked')}catch(e){$('formError').textContent=e.message}};
$('dependencyBtn').onclick=async()=>{const id=$('iid').value;try{await request('/api/issues/'+id+'/dependencies',{method:'POST',body:JSON.stringify({depends_on:Number($('dependsOn').value)})});await load();openEditor(Number(id));toast('Dependency linked')}catch(e){$('formError').textContent=e.message}};
(async()=>{await load();if(!items.length){await request('/api/demo/seed',{method:'POST'});await load();toast('Loaded synthetic EvidenceDock backlog')}})();
