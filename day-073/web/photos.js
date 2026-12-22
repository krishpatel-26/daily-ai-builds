import {$,drawFrame} from './io.js';
import {rectify,projector} from '../vision/geometry.js';
import {splitTray} from '../vision/frames.js';
import {train} from '../vision/model.js';

export function setupPhotos(onReady) {
  let frame,corners,reference,samples,generation=0;
  const canvas=$('guide'),dialog=$('align');
  function reset() {
    generation++;
    frame=null;corners=[];canvas.hidden=true;
    $('step').textContent=reference?'2 / 2   Inspection photo':'1 / 2   Reference photo';
    $('photo').value='';$('warning').textContent='';
    paint();
  }
  function paint() {
    $('apply').disabled=corners.length!==4;
    $('clear').disabled=!corners.length;
    $('full').disabled=!frame;
    $('instructions').textContent=!frame?'Choose a PNG, JPG or WebP file.':
      corners.length===4?'Check the grid before continuing.':'Click the '+['top left','top right','bottom right','bottom left'][corners.length]+' corner of the grid.';
    if(!frame) return;
    drawFrame(canvas,frame);
    canvas.hidden=false;
    const ctx=canvas.getContext('2d');
    ctx.lineWidth=Math.max(1.5,frame.width/380);
    ctx.strokeStyle=ctx.fillStyle='#c1ff69';
    for(const [x,y] of corners) {
      ctx.beginPath();ctx.arc(x,y,ctx.lineWidth*2.5,0,2*Math.PI);ctx.fill();
    }
    if(corners.length===4) {
      try {
        const point=projector(corners);
        const line=(a,b)=>{ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.stroke();};
        for(let i=0;i<=4;i++) line(point(i/4,0),point(i/4,1));
        for(let i=0;i<=3;i++) line(point(0,i/3),point(1,i/3));
      } catch(e) {$('warning').textContent=e.message;$('apply').disabled=true;}
    }
  }
  $('photos').onclick=()=>{reference=null;samples=null;reset();dialog.showModal();};
  $('cancel').onclick=()=>dialog.close();
  dialog.onclose=()=>{generation++;reference=null;samples=null;frame=null;canvas.width=0;$('photo').value='';};
  $('photo').onchange=async()=>{
    const file=$('photo').files[0];
    if(!file) return;
    const ticket=++generation;
    frame=null;canvas.hidden=true;corners=[];paint();
    $('warning').textContent='';
    try {
      if(file.size>16000000 || !['image/jpeg','image/png','image/webp'].includes(file.type)) throw Error('Use a PNG, JPG or WebP under 16 MB.');
      const bitmap=await createImageBitmap(file);
      if(ticket!==generation) {bitmap.close();return;}
      const scale=Math.min(1,1600/Math.max(bitmap.width,bitmap.height));
      canvas.width=Math.round(bitmap.width*scale);canvas.height=Math.round(bitmap.height*scale);
      const ctx=canvas.getContext('2d',{willReadFrequently:true});
      ctx.drawImage(bitmap,0,0,canvas.width,canvas.height);bitmap.close();
      if(canvas.width<240||canvas.height<180) throw Error('Use an image at least 240 × 180 pixels.');
      frame=ctx.getImageData(0,0,canvas.width,canvas.height);
      paint();
    } catch(e) {if(ticket===generation) $('warning').textContent=e.message;}
  };
  canvas.onclick=e=>{
    if(!frame||corners.length===4) return;
    const b=canvas.getBoundingClientRect();
    corners.push([Math.min(frame.width-1,(e.clientX-b.left)*frame.width/b.width),
      Math.min(frame.height-1,(e.clientY-b.top)*frame.height/b.height)]);
    $('warning').textContent='';paint();
  };
  $('clear').onclick=()=>{corners.pop();$('warning').textContent='';paint();};
  $('full').onclick=()=>{
    const w=frame.width-1,h=frame.height-1;
    corners=[[0,0],[w,0],[w,h],[0,h]];
    $('warning').textContent='';paint();
  };
  $('apply').onclick=()=>{
    try {
      const cells=splitTray(rectify(frame,corners));
      if(!reference) {
        const candidate=train(cells);
        samples=candidate;reference=cells;reset();
      } else {
        onReady({cells,reference,samples});
        dialog.close();
      }
    } catch(e) {$('warning').textContent=e.message;}
  };
}
