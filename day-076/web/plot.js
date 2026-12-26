const {W,H}=require('./grid'),{raster}=require('./path');
const plot=document.getElementById('plot');
function color(t){
 const stops=[[0,33,51,81],[.6,57,134,229],[.9,53,201,186],[1.1,96,239,190],[1.25,255,198,91],[1.55,250,93,82]];
 for(let i=1;i<stops.length;i++){
  const a=stops[i-1],b=stops[i];
  if(t<=b[0]){
   const u=(t-a[0])/(b[0]-a[0]);
   return 'rgb('+[1,2,3].map(j=>Math.round(a[j]*(1-u)+b[j]*u)).join(',')+')';
  }
 }
 return '#fa5d52';
}
function draw(field,s,progress,overlay){
 const w=plot.clientWidth,h=plot.clientHeight;
 plot.width=w*2;plot.height=h*2;
 const c=plot.getContext('2d');c.scale(2,2);
 const dx=w/W,dy=h/H;
 field.forEach((v,i)=>{
   const x=i%W,y=Math.floor(i/W);
   c.fillStyle=color(v);c.fillRect(x*dx,y*dy,dx+.2,dy+.2);
   c.strokeStyle='#0f213524';c.lineWidth=.55;c.strokeRect(x*dx,y*dy,dx,dy);
 });
 if(!overlay)return;
 const lanes=raster(s.passes);
 lanes.forEach(({x,from,to,lane})=>{
  c.beginPath();c.setLineDash([4,5]);c.strokeStyle='#122f48aa';c.lineWidth=1.5;
  c.moveTo(x*dx,0);c.lineTo(x*dx,h);c.stroke();
  const yy=from===0?15:h-15,d=from===0?1:-1;
  c.beginPath();c.setLineDash([]);c.moveTo(x*dx-4,yy-d*4);c.lineTo(x*dx,yy+d*2);c.lineTo(x*dx+4,yy-d*4);c.stroke();
  if(lane===Math.floor(progress*s.passes)){
   const y=(from+(to-from)*(progress*s.passes-lane))*dy;
   c.beginPath();c.ellipse(x*dx,y,dx*s.width/2,dy*1.1,0,0,Math.PI*2);
   c.fillStyle='#ffffff77';c.fill();c.strokeStyle='#fff';c.stroke();
   c.beginPath();c.arc(x*dx,y,6,0,7);c.fillStyle='#122437';c.fill();c.stroke();
  }
 });
}
