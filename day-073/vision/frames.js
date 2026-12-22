// Preserve a row-major mapping between raw frame pixels and the inspection plan.
export function splitTray({width,height,data}) {
  const side=width/4;
  if(side!==height/3 || !Number.isInteger(side) || side<24 || data.length!==width*height*4)
    throw Error('A rectified tray must contain 4 × 3 square cells.');
  return Array.from({length:12},(_,i)=>{
    const out=new Uint8ClampedArray(4*side*side);
    for(let y=0;y<side;y++) {
      const start=((Math.floor(i/4)*side+y)*width+i%4*side)*4;
      out.set(data.subarray(start,start+4*side),4*y*side);
    }
    return {width:side,height:side,data:out};
  });
}

export function assembleTray(cells) {
  if(cells.length!==12 || cells.some(c=>c.width!==cells[0].width || c.width!==c.height))
    throw Error('Need twelve equal square images.');
  const side=cells[0].width,width=4*side,height=3*side,data=new Uint8ClampedArray(width*height*4);
  cells.forEach((cell,i)=>{
    for(let y=0;y<side;y++) {
      const k=((Math.floor(i/4)*side+y)*width+i%4*side)*4;
      data.set(cell.data.subarray(4*y*side,4*(y+1)*side),k);
    }
  });
  return {width,height,data};
}
