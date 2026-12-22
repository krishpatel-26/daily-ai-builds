import {segment} from './segment.js';

// Rotation-insensitive occupancy profile plus sixth harmonic of the outer radius.
// A nut has six flats. A washer has a larger open center. A screw has a recess.
export function describe(cell) {
  const {region,mask,area,issue,background,threshold}=segment(cell);
  const w=cell.width, stats={area,background,threshold};
  if(issue) return {issue,stats,vector:null};
  let cx=0,cy=0;
  for(const i of region) { cx+=i%w+.5; cy+=Math.floor(i/w)+.5; }
  cx/=region.length;
  cy/=region.length;
  const offset=Math.hypot(cx-w/2,cy-w/2)/w;
  stats.offset=offset;
  if(offset>.105) return {issue:'Part off center',stats,vector:null};
  const radii=new Float64Array(48);
  let clipped=0;
  for(const i of region) {
    const x=i%w+.5-cx, y=Math.floor(i/w)+.5-cy;
    const k=Math.floor((Math.atan2(y,x)+Math.PI)*24/Math.PI)%48;
    radii[k]=Math.max(radii[k],Math.hypot(x,y));
    if(Math.hypot(x+cx-w/2,y+cy-w/2)>.397*w) clipped++;
  }
  const radius=radii.reduce((s,x)=>s+x,0)/48;
  if(clipped>region.length*.012 || Math.min(...radii)<radius*.58) {
    return {issue:'Partial or irregular contour',stats,vector:null};
  }
  const counts=new Array(10).fill(0), hits=new Array(10).fill(0);
  const re=[0,0,0], im=[0,0,0];
  for(let i=0;i<48;i++) {
    for(let j=0;j<3;j++) {
      const phase=2*Math.PI*i*[2,4,6][j]/48;
      re[j]+=Math.cos(phase)*radii[i];
      im[j]+=Math.sin(phase)*radii[i];
    }
  }
  for(let i=0;i<mask.length;i++) {
    const d=Math.hypot(i%w+.5-cx,Math.floor(i/w)+.5-cy);
    const b=Math.floor(10*d/radius);
    if(b<10) {counts[b]++; hits[b]+=mask[i];}
  }
  const profile=hits.map((x,i)=>x/Math.max(1,counts[i]));
  const spectrum=re.map((x,j)=>Math.hypot(x,im[j])/(48*radius));
  stats.hex=spectrum[2];
  stats.center=profile.slice(0,4).reduce((s,x)=>s+x,0)/4;
  return {issue:'',stats,vector:[...profile,...spectrum.map(v=>v*24),area*3,radius/w*3]};
}
