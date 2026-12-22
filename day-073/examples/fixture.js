// Procedural overhead product render. Only RGBA pixels are passed to the detector.
export function randomSequence(seed) {
  let state=seed>>>0;
  return ()=>((state=(Math.imul(1664525,state)+1013904223)>>>0)/4294967296);
}
const clamp=(v,lo=0,hi=1)=>Math.max(lo,Math.min(hi,v));
const smooth=(x)=>{const v=clamp(x);return v*v*(3-2*v);};
const TAU=Math.PI*2;
export function fixture(kind,seed=1,w=160,difficulty=0) {
  const rand=randomSequence(seed*7919+104729);
  const data=new Uint8ClampedArray(w*w*4);
  const angle=rand()*TAU, light=rand()*.9-2.6;
  const spin=Math.cos(angle), tilt=Math.sin(angle);
  const scale=.96+rand()*.075+difficulty*(rand()-.5)*.17;
  const dx=(rand()-.5)*(.058+difficulty*.1), dy=(rand()-.5)*(.058+difficulty*.1);
  const gain=.90+rand()*.20+difficulty*(rand()-.5)*.64;
  const isNut=kind==='Hex nut', isScrew=kind==='Screw', isWasher=kind==='Washer';
  for(let i=0;i<w*w;i++) {
    const u=(i%w+.5)/w-.5, v=(Math.floor(i/w)+.5)/w-.5;
    const border=Math.hypot(u,v);
    const x=((u-dx)*spin+(v-dy)*tilt)/scale, y=((v-dy)*spin-(u-dx)*tilt)/scale;
    const r=Math.hypot(x,y), a=Math.atan2(y,x), p=a+angle-light;
    const noise=rand()+rand()+rand()-1.5;
    const sector=Math.floor((a+Math.PI/6)/(Math.PI/3));
    const flat=r*Math.cos(a-sector*Math.PI/3);
    const face=Math.cos(sector*Math.PI/3+angle-light);
    const wave=Math.cos(p);
    const line=Math.sin(1600*r+3*noise)+.4*Math.sin(2230*r+noise);
    const grain=3.4*noise+3*line;
    const cut=isNut?.277-flat:isScrew?.284-r:isWasher?.306-r:
      kind==='Block'?.225-Math.max(Math.abs(x),Math.abs(y)):-1;
    const hole=isNut?.124:isWasher?.167:0;
    let l=23-7*v+3*noise;
    if(border>.38) l+=(-10+28*smooth((border-.411)*60))*smooth((border-.38)*35);
    if(cut>-.09) l*=1-.72*smooth((cut+.09)*13)*(.72+.28*wave);
    let metal=false;
    if(cut>0) {
      metal=true;
      const stripe=Math.sin(3*p+Math.sin(2*p)+.53);
      l=171+43*stripe+19*Math.cos(p*5)+15*wave+grain;
      if(isNut) {
        const bevel=Math.max(.012, .023+.87*Math.max(0,r-.266));
        const facet=137+96*face+38*Math.cos(6*a)+grain;
        const edge=Math.min(cut,.265-r);
        l=l*(.88-.20*y)+20;
        if(edge<.007) l=facet+28*Math.cos(16*r+3.5*face);
        if(edge>.002 && edge<.007) l=241+grain;
        if(cut<bevel*.36) l=94+55*face+grain;
        if(cut<.005) l=198+44*wave;
        if(r>.199&&r<.205) l-=26;
      } else if(isScrew) {
        const dome=1-r/.284;
        l=157+56*wave+35*stripe+17*Math.cos(p*5)+grain;
        l+=42*dome;
        if(dome<.18) l=123+87*wave+26*Math.sin(64*dome)+grain;
        if(dome<.027) l=198-36*wave;
        const s=Math.min(Math.abs(x),Math.abs(y)), t=Math.max(Math.abs(x),Math.abs(y));
        const recess=Math.max(s-(.055-.106*t),t-.171);
        if(recess<.009) l=216-66*wave+grain;
        if(recess<0) l=18+Math.pow(t/.17,2)*42+Math.max(0,-wave)*32+noise*7;
        if(recess<-.02) l*=.41;
      } else if (cut<.012) l=141+88*wave+grain;
      if(hole>0) {
        if(r<hole+.024) l=146-82*wave+grain;
        if(r<hole+.006) l=68-29*wave+grain;
        if(r<hole) {
          metal=false;
          l=15+noise*3;
          const depth=isNut?.079:.018;
          const inside=Math.hypot(x+depth*Math.sin(angle),y+depth*Math.cos(angle));
          if(inside>hole) l=38-15*wave+13*Math.cos(inside*310+wave*2)+noise*5;
        }
        if(Math.abs(r-hole-.024)<.002) l=227;
      }
    }
    const level=l*gain+difficulty*(noise*25+32*u);
    data[4*i]=level*(metal?.98:.75);
    data[4*i+1]=level*(metal?1:.92);
    data[4*i+2]=level*(metal?1.03:1.12);
    data[4*i+3]=255;
  }
  return {data,width:w,height:w};
}
