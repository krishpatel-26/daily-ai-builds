export const $=id=>document.getElementById(id);
export function save(name,content,mime) {
  const url=URL.createObjectURL(content instanceof Blob?content:new Blob([content],{type:mime}));
  const a=document.createElement('a');
  a.download=name;a.href=url;
  document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);
}
export function drawFrame(canvas,frame) {
  canvas.width=frame.width;canvas.height=frame.height;
  canvas.getContext('2d').putImageData(new ImageData(frame.data,frame.width,frame.height),0,0);
  return canvas;
}
let toastTimer;
export function notify(message) {
  $('message').textContent=message;
  $('message').hidden=false;
  clearTimeout(toastTimer);
  toastTimer=setTimeout(()=>$('message').hidden=true,5500);
}
