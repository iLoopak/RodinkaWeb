const frame=document.querySelector('[data-detective-builder]');
if(frame){
  window.addEventListener('message',(event)=>{
    if(event.source!==frame.contentWindow || event.origin!=='null')return;
    if(event.data?.type!=='rodinka-detective-height')return;
    const px=event.data.height;
    if(!Number.isInteger(px) || px<300 || px>3600)return;
    frame.height=String(px);
  });
}
