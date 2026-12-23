function chart(id,series,alt,labels) {
  const root=$(id),readout=$(id+'Read');
  const canvas=document.createElement('canvas');
  canvas.setAttribute('role','img');
  canvas.setAttribute('aria-label',labels.join(' compared with ')+' in US dollars');
  root.replaceChildren(canvas);
  const rows=series.map((v,i)=>[v.date,v.equity*10000,alt[i].equity*10000]);
  const all=rows.flatMap(r=>r.slice(1));
  const min=Math.min(10000,...all),max=Math.max(10000,...all);
  const pad=Math.max(1,(max-min)*.08),lo=min-pad,hi=max+pad;
  let index=null;
  function draw(){
    const w=root.clientWidth,h=root.clientHeight;
    if(!w||!h)return;
    const dpr=window.devicePixelRatio||1;
    canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
    const ctx=canvas.getContext('2d');ctx.scale(dpr,dpr);
    const gx=58, top=12, bottom=h-29, right=w-9;
    const X=i=>gx+(right-gx)*i/(rows.length-1);
    const Y=v=>top+(bottom-top)*(hi-v)/(hi-lo);
    ctx.font='11px monospace';
    ctx.textBaseline='middle';
    ctx.textAlign='right';
    for(let i=0;i<=4;i++){
      const mark=lo+(hi-lo)*i/4, y=Y(mark);
      ctx.strokeStyle='#293d49';ctx.beginPath();ctx.moveTo(gx,y);ctx.lineTo(right,y);ctx.stroke();
      ctx.fillStyle='#a1b2bc';ctx.fillText('$'+Math.round(mark).toLocaleString('en-US'),gx-8,y);
    }
    ctx.strokeStyle='#49606a';ctx.setLineDash([3,3]);ctx.beginPath();ctx.moveTo(gx,Y(10000));ctx.lineTo(right,Y(10000));ctx.stroke();ctx.setLineDash([]);
    const n=w<550?3:5;
    for(let j=0;j<=n;j++){
      const i=Math.round(j*(rows.length-1)/n);
      ctx.textAlign=j===0?'left':j===n?'right':'center';
      ctx.fillText(rows[i][0].slice(0,7),X(i),h-9);
    }
    const selected=index??(rows.length-1);
    if(index!==null) {
      ctx.beginPath();ctx.moveTo(X(index),top);ctx.lineTo(X(index),bottom);ctx.strokeStyle='#8898a2';ctx.stroke();
    }
    for(const col of [2,1]){
      ctx.beginPath();ctx.lineWidth=col===1?2:1.65;
      ctx.strokeStyle=ctx.fillStyle=col===1?'#f2c274':'#6ed5b8';
      rows.forEach((r,i)=>ctx.lineTo(X(i),Y(r[col])));
      ctx.stroke();ctx.beginPath();ctx.arc(X(selected),Y(rows[selected][col]),4,0,Math.PI*2);ctx.fill();
    }
    const r=rows[selected];
    readout.innerHTML='<span>'+r[0]+'</span><span class="accent">'+labels[0]+' '+money(r[1])+'</span><span class="pos">'+labels[1]+' '+money(r[2])+'</span>';
  }
  canvas.onpointermove=e=>{
    const x=e.clientX-canvas.getBoundingClientRect().left;
    index=Math.round(Math.max(0,Math.min(1,(x-58)/(root.clientWidth-67)))*(rows.length-1));draw();
  };
  canvas.onpointerleave=()=>{index=null;draw();};
  root._observer?.disconnect();
  root._observer=new ResizeObserver(draw);
  root._observer.observe(root);draw();
}
