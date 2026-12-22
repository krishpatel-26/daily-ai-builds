// A fixed dark fixture allows a local robust noise estimate at the cell rim.
export function segment({width:w,height:h,data}) {
  if (w<24 || h!==w || data.length!==4*w*h) throw Error('Use square RGBA cells of at least 24 pixels.');
  const values=new Float32Array(w*w), rim=[];
  for (let y=0;y<w;y++) for(let x=0;x<w;x++) {
    const i=y*w+x;
    values[i]=(data[4*i]*.299+data[4*i+1]*.587+data[4*i+2]*.114);
    const r=Math.hypot(x+.5-w/2,y+.5-w/2)/w;
    if(r>.409 && r<.46) rim.push(values[i]);
  }
  rim.sort((a,b)=>a-b);
  const mid = rim[Math.floor(rim.length*.5)];
  const q = rim[Math.floor(rim.length*.8)];
  const threshold = mid + Math.max(30, 3*(q-mid));
  const binary = new Uint8Array(w*w);
  let foreground=0;
  for (let y=1;y<w-1;y++) for(let x=1;x<w-1;x++) {
    const i=y*w+x;
    if(Math.hypot(x+.5-w/2,y+.5-w/2)>.407*w) continue;
    if ((4*values[i]+values[i+1]+values[i-1]+values[i+w]+values[i-w])/8 > threshold) {
      binary[i]=1;
      foreground++;
    }
  }
  // Keep the largest connected component. The rest is evidence of clutter.
  let region=[];
  for(let i=0;i<w*w;i++) if(binary[i]) {
    const queue=[i];
    binary[i]=0;
    for(let k=0;k<queue.length;k++) {
      const a=queue[k];
      for(const n of [a-1,a+1,a-w,a+w]) if(binary[n]) {
        binary[n]=0;
        queue.push(n);
      }
    }
    if(queue.length>region.length) region=queue;
  }
  const mask=new Uint8Array(w*w);
  for (const i of region) mask[i]=1;
  const area=region.length/w/w;
  let issue='';
  if (mid>125 || q-mid>30) issue='Uneven or bright background';
  else if (foreground/w/w<.018) issue='No foreground detected';
  else if (area<.07 || area>.44 || region.length<foreground*.83) issue='Unclear silhouette';
  return {mask,region,area,issue,background:Math.round(mid),threshold:Math.round(threshold)};
}
