// Project the unit square into a convex quadrilateral. Coordinates are image pixels.
// Corners must be TL, TR, BR, BL, with y increasing down the image.
export function projector(points) {
  if (!Array.isArray(points) || points.length !== 4 ||
      points.some(p => p.length !== 2 || !p.every(Number.isFinite))) {
    throw Error('Supply four image corners.');
  }
  for (let i = 0; i < 4; ++i) {
    const [a,b] = points[i], [c,d] = points[(i+1)%4], [e,f] = points[(i+2)%4];
    if ((c-a)*(f-d) - (d-b)*(e-c) < 1e-6) throw Error('Select four distinct corners clockwise, starting at top left.');
  }
  const [[x0,y0],[x1,y1],[x2,y2],[x3,y3]] = points;
  const a = x1-x2, b = x3-x2, c = x0-x1+x2-x3;
  const d = y1-y2, e = y3-y2, f = y0-y1+y2-y3;
  const g = (c*e-f*b)/(a*e-b*d), h = (a*f-d*c)/(a*e-b*d);
  return (u,v) => {
    const z = 1+g*u+h*v;
    return [(x0+u*(x1*(1+g)-x0)+v*(x3*(1+h)-x0))/z,
            (y0+u*(y1*(1+g)-y0)+v*(y3*(1+h)-y0))/z];
  };
}

// Inverse sampling avoids holes in the corrected image.
export function rectify({width,height,data},points,side=160) {
  if (points.some(([x,y]) => x<0||y<0||x>=width||y>=height)) throw Error('Corner outside the photo.');
  const map = projector(points), w = 4*side, h = 3*side;
  const pixels = new Uint8ClampedArray(4*w*h);
  for (let j=0;j<h;j++) for (let i=0;i<w;i++) {
    const [x,y] = map((i+.5)/w,(j+.5)/h);
    const X = Math.max(0,Math.min(width-2,Math.floor(x)));
    const Y = Math.max(0,Math.min(height-2,Math.floor(y)));
    const k = (Y*width+X)*4, p = (j*w+i)*4;
    const dx=x-X, dy=y-Y, stride=width*4;
    for (let c=0;c<3;c++) {
      pixels[p+c]=(1-dy)*((1-dx)*data[k+c]+dx*data[k+c+4])+
                     dy*((1-dx)*data[k+c+stride]+dx*data[k+c+stride+4]);
    }
    pixels[p+3]=255;
  }
  return {data:pixels,width:w,height:h};
}
