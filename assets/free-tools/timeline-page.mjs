const frame=document.querySelector('[data-timeline-editor]');
if(frame)window.addEventListener('message',({origin,source,data})=>{
  if(origin!=='null'||source!==frame.contentWindow||data?.type!=='rodinka-timeline-height')return;
  const h=data.height;
  if(Number.isInteger(h)&&h>=200&&h<=12000)frame.height=String(h);
});
