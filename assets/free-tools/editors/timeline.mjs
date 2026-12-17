import {DEFAULT_TITLE, MAX_MILESTONES, MAX_PEOPLE, MILESTONE_TYPES, PALETTE, clampTimelineNode, layoutTimeline, parseDate, sampleTimeline} from './timeline-model.mjs';
import {escapeSvg, posterScene, renderPosterItems} from './timeline-poster.mjs';
import {exportTimelinePdf} from './timeline-pdf.mjs';

const $=(id)=>document.getElementById(id);
const app=$('timeline-app'), form=$('timeline-form'), svg=$('timeline-poster'), peopleList=$('timeline-people'), milestoneList=$('timeline-milestones');
const title=$('poster-title'), subtitle=$('poster-subtitle'), paper=$('paper-size'), orientationControl=$('poster-orientation');
const resetNode=$('reset-node'), resetLayout=$('reset-layout'), status=$('layout-status');
const prepare=$('prepare-timeline-pdf'), download=$('download-timeline-pdf'), exportStatus=$('timeline-export-status'), alert=$('timeline-alert');
const model=sampleTimeline(), manual={portrait:Object.create(null),landscape:Object.create(null)};
const dateDrafts=new Map(), hexDrafts=new Map();
const measuring=document.createElement('canvas').getContext('2d');
const measure=(text,size,font)=>{
  measuring.font=(font==='sacramento'?'400 ':'500 ')+size+'px '+(font==='sacramento'?'Sacramento':'TimelineBody');
  return measuring.measureText(text).width;
};
const validity={date:'Zadejte rok (např. 2015) nebo platné datum (např. 20. 6. 2015).',
  color:'Vlastní odstín zadejte jako šest číslic a písmen po #, např. #87946f.'};
let orientation='portrait', layout, scene, selected=null, drag=null, outputUrl=null, epoch=0, busy=false, sequence=20;

function tidy(value){return value.normalize('NFC').replace(/[\u0000-\u001f\u007f]+/g,' ').replace(/\s+/gu,' ').trim();}
function setAlert(value=''){alert.textContent=value;alert.hidden=!value;}
function statusText(value){status.textContent=value;}
function discard(){
  ++epoch;
  if(outputUrl)URL.revokeObjectURL(outputUrl);
  outputUrl=null; download.hidden=true; download.removeAttribute('href');
  prepare.hidden=false; exportStatus.textContent='';
}
function invalidate(){discard();setAlert();}

function syncControls(){
  resetNode.disabled=!selected||!Object.hasOwn(manual[orientation],selected);
  resetLayout.disabled=Object.keys(manual[orientation]).length===0;
  for(const node of svg.querySelectorAll('[data-node-id]'))node.setAttribute('aria-pressed',String(node.dataset.nodeId===selected));
}
function renderPoster(focusId){
  layout=layoutTimeline(model,orientation,manual[orientation]);
  scene=posterScene(model,layout,measure);
  svg.setAttribute('viewBox','0 0 '+scene.width+' '+scene.height);
  svg.dataset.orientation=orientation;
  svg.innerHTML=renderPosterItems(scene.base)+scene.controls.map((node)=>{
    const x=Number(node.x.toFixed(3)), y=Number(node.y.toFixed(3)), id=escapeSvg(node.id);
    return '<g tabindex="0" role="button" class="tl-poster-node" data-node-id="'+id+'" data-x="'+x+'" data-y="'+y+'" aria-label="'+escapeSvg(node.ariaLabel)+'" aria-pressed="'+(selected===node.id)+'"><title>'+escapeSvg(node.ariaLabel)+'</title>'+
      renderPosterItems(node.items)+'<circle class="tl-selection-ring" cx="'+x+'" cy="'+y+'" r="5.55" fill="none" stroke="#586c4c" stroke-width=".34" stroke-dasharray="1 1"/>'+
      '<ellipse class="tl-node-target" cx="'+x+'" cy="'+y+'" rx="'+(orientation==='portrait'?11:8.6)+'" ry="'+(orientation==='portrait'?7.8:12)+'" fill="transparent"/></g>';
  }).join('');
  syncControls();
  if(focusId)svg.querySelector('[data-node-id="'+focusId+'"]')?.focus({preventScroll:true});
}
function selectNode(id,{open=false}={}){
  if(!model.milestones.some((event)=>event.id===id))return;
  selected=id;
  for(const detail of milestoneList.querySelectorAll('details')){
    detail.dataset.active=String(detail.dataset.id===id);
    if(open&&detail.dataset.id===id)detail.open=true;
  }
  syncControls();
}
function moveNode(id,x,y,keyboard=false){
  const before=layout.nodes.find(n=>n.id===id), position=clampTimelineNode(layout,id,x,y);
  if(!before||!position||Math.hypot(before.x-position.x,before.y-position.y)<.035)return false;
  manual[orientation][id]=position;
  invalidate();renderPoster(keyboard?id:undefined);
  return true;
}
function eventPoint(event){
  const matrix=svg.getScreenCTM();
  if(!matrix)return null;
  return new DOMPoint(event.clientX,event.clientY).matrixTransform(matrix.inverse());
}
svg.addEventListener('pointerdown',(event)=>{
  const handle=event.target.closest('[data-node-id]');
  if(!handle||event.button!==0||!event.isPrimary)return;
  const point=eventPoint(event), node=layout.nodes.find(n=>n.id===handle.dataset.nodeId);
  if(!point||!node)return;
  event.preventDefault();
  selectNode(node.id,{open:true});
  drag={id:node.id,pointer:event.pointerId,dx:node.x-point.x,dy:node.y-point.y,changed:false};
  svg.setPointerCapture(event.pointerId);
});
svg.addEventListener('pointermove',(event)=>{
  if(drag?.pointer!==event.pointerId)return;
  const point=eventPoint(event);
  if(point&&moveNode(drag.id,point.x+drag.dx,point.y+drag.dy))drag.changed=true;
});
function finishMove(event){
  if(drag?.pointer!==event.pointerId)return;
  if(drag.changed)statusText('Poloha uzlu upravena. Datum zůstalo stejné.');
  drag=null;
}
for(const type of ['pointerup','pointercancel','lostpointercapture'])svg.addEventListener(type,finishMove);
svg.addEventListener('keydown',(event)=>{
  const handle=event.target.closest('[data-node-id]');
  if(!handle)return;
  const id=handle.dataset.nodeId, node=layout.nodes.find(n=>n.id===id);
  if(event.key==='Enter'||event.key===' '){event.preventDefault();selectNode(id,{open:true});return;}
  const arrows={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]};
  if(!Object.hasOwn(arrows,event.key)||!node)return;
  event.preventDefault();selectNode(id,{open:true});
  const [dx,dy]=arrows[event.key], step=event.shiftKey?5:1.25;
  if(moveNode(id,node.x+dx*step,node.y+dy*step,true))statusText('Poloha uzlu upravena klávesnicí.');
});
resetNode.addEventListener('click',()=>{
  if(!selected)return;
  delete manual[orientation][selected];invalidate();renderPoster(selected);
  statusText('Vybraný uzel je zpět v automatickém rozložení.');
});
resetLayout.addEventListener('click',()=>{
  manual[orientation]=Object.create(null);invalidate();renderPoster();
  statusText('Automatické rozložení je obnovené pro tuto orientaci.');
});
orientationControl.addEventListener('change',()=>{
  drag=null; orientation=orientationControl.value==='landscape'?'landscape':'portrait';
  invalidate();renderPoster();
  statusText(orientation==='portrait'?'Na výšku. Vlastní polohy jsou oddělené od tisku na šířku.':'Na šířku. Vlastní polohy jsou oddělené od tisku na výšku.');
});
paper.addEventListener('change',invalidate);

function make(tag,attrs={},text){
  const element=document.createElement(tag);
  for(const [key,value] of Object.entries(attrs)){
    if(key==='class')element.className=value;
    else if(key==='value')element.value=value;
    else element.setAttribute(key,value);
  }
  if(text!==undefined)element.textContent=text;
  return element;
}
function option(value,text){return make('option',{value},text);}
function field(label,input){
  const node=make('label',{},label);
  node.append(input);return node;
}
function button(text,classes,titleText=''){
  return make('button',{type:'button',class:classes,...(titleText?{'aria-label':titleText}:{})},text);
}
function input(attrs={}){return make('input',{type:'text',autocomplete:'off',spellcheck:'false',...attrs});}
function recordEdit(){invalidate();renderPoster();}
function formatJoinOptions(select,person){
  select.replaceChildren(option('','Od začátku'),...layoutTimeline(model).nodes.map(n=>option(n.id,`${n.date?.label||'Milník'} · ${tidy(n.milestone.label)||'Nový milník'}`)));
  select.value=person.joinsAt||'';
}
function syncJoinOptions(){
  for(const control of peopleList.querySelectorAll('select[data-person-id]')){
    const person=model.people.find(p=>p.id===control.dataset.personId);
    if(person)formatJoinOptions(control,person);
  }
}
function drawPeople(){
  peopleList.replaceChildren();
  for(const [i,p] of model.people.entries()){
    const k=i+1, card=make('div',{class:'tl-person','data-person-id':p.id});
    const name=input({value:p.name,maxlength:'24','aria-label':'Jméno člena '+k});
    const color=make('input',{type:'color',value:p.color,'aria-label':'Vybrat vlastní barvu člena '+k});
    const hex=input({value:hexDrafts.get(p.id)??p.color,maxlength:'7','aria-label':'HEX barvy člena '+k});
    const swatches=make('div',{class:'tl-swatch-line','aria-label':'Připravené odstíny člena '+k});
    const checkboxByColor=new Map();
    const updateColor=(value)=>{
      p.color=value.toLowerCase(); color.value=p.color;hex.value=p.color;hexDrafts.delete(p.id);
      hex.setAttribute('aria-invalid','false');hex.setCustomValidity('');
      for(const [s,b] of checkboxByColor)b.setAttribute('aria-pressed',String(s===p.color));
      recordEdit();
    };
    for(const s of PALETTE){
      const b=button('','tl-swatch',`Použít odstín ${s} pro člena ${k}`);
      b.style.setProperty('--swatch',s); b.setAttribute('aria-pressed',String(s===p.color));
      b.addEventListener('click',()=>updateColor(s));
      swatches.append(b);checkboxByColor.set(s,b);
    }
    const row=make('div',{class:'tl-person-row'}), colors=make('div',{class:'tl-color-fields'});
    const hexLabel=field('HEX',hex);hexLabel.className='tl-hex';
    const pickerLabel=field('Barva',color);pickerLabel.className='tl-picker';
    colors.append(pickerLabel,hexLabel);row.append(field('Jméno',name),colors);
    const footer=make('div',{class:'tl-person-footer'});
    const join=make('select',{'aria-label':'Člen '+k+' je na ose od','data-person-id':p.id});
    formatJoinOptions(join,p);
    const remove=button('Odebrat','tl-remove','Odebrat člena '+k);
    remove.disabled=model.people.length===1;
    footer.append(field('Na ose od',join),remove);card.append(row,swatches,footer);peopleList.append(card);
    name.addEventListener('input',()=>{p.name=name.value;recordEdit();});
    color.addEventListener('input',()=>updateColor(color.value));
    hex.addEventListener('input',()=>{
      const v=hex.value.trim();
      if(/^#?[0-9a-f]{6}$/i.test(v))updateColor(v.startsWith('#')?v:'#'+v);
      else{hexDrafts.set(p.id,hex.value);hex.setAttribute('aria-invalid','true');hex.setCustomValidity(validity.color);invalidate();}
    });
    if(hexDrafts.has(p.id)){hex.setAttribute('aria-invalid','true');hex.setCustomValidity(validity.color);}
    join.addEventListener('change',()=>{
      if(join.value&&!p.joinsAt&&model.people.filter(q=>!q.joinsAt).length===1){
        join.value='';setAlert('Aspoň jeden člen musí být na ose od začátku.');return;
      }
      p.joinsAt=join.value||null;recordEdit();
    });
    remove.addEventListener('click',()=>{
      if(!p.joinsAt&&model.people.filter(q=>!q.joinsAt).length===1){
        setAlert('Než tohoto člena odeberete, nastavte někoho jiného od začátku.');return;
      }
      model.people=model.people.filter(q=>q.id!==p.id);hexDrafts.delete(p.id);drawPeople();recordEdit();
    });
  }
  $('add-person').disabled=model.people.length>=MAX_PEOPLE;
}
function drawMilestones({initial=false,openId}={}){
  const open=new Set([...milestoneList.querySelectorAll('details[open]')].map(d=>d.dataset.id));
  milestoneList.replaceChildren();
  for(const [i,m] of model.milestones.entries()){
    const k=i+1, details=make('details',{class:'tl-event','data-id':m.id,'data-active':String(selected===m.id)});
    details.open=open.has(m.id)||m.id===openId||(initial&&i===0);
    const summary=make('summary'), dateChip=make('span',{class:'tl-event-date'}), caption=make('span',{class:'tl-event-caption'});
    const titleSync=()=>{dateChip.textContent=parseDate(m.date)?.label||'Datum';caption.textContent=tidy(m.label)||'Nový milník';};
    titleSync(); summary.append(dateChip,caption);
    summary.addEventListener('click',()=>selectNode(m.id));
    const controls=make('div',{class:'tl-event-fields'});
    const date=input({value:dateDrafts.get(m.id)??m.date,maxlength:'16',placeholder:'2015 nebo 20. 6. 2015','aria-label':'Datum milníku '+k});
    const captionInput=input({value:m.label,maxlength:'45','aria-label':'Název milníku '+k});
    const type=make('select',{'aria-label':'Ikona milníku '+k});
    for(const t of MILESTONE_TYPES)type.append(option(t.id,t.label));
    type.value=m.type; const row=make('div',{class:'tl-event-grid'});
    row.append(field('Datum nebo rok',date),field('Ikona v uzlu',type));
    const remove=button('Odebrat milník','tl-remove','Odebrat milník '+k);remove.disabled=model.milestones.length===1;
    controls.append(row,field('Krátký popis',captionInput),remove);details.append(summary,controls);milestoneList.append(details);
    date.addEventListener('input',()=>{
      if(parseDate(date.value)){
        dateDrafts.delete(m.id);date.setCustomValidity('');date.setAttribute('aria-invalid','false');
        m.date=date.value; titleSync(); syncJoinOptions();recordEdit();
      }else{
        dateDrafts.set(m.id,date.value);date.setCustomValidity(validity.date);date.setAttribute('aria-invalid','true');invalidate();
      }
    });
    if(dateDrafts.has(m.id)){date.setCustomValidity(validity.date);date.setAttribute('aria-invalid','true');}
    captionInput.addEventListener('input',()=>{m.label=captionInput.value;titleSync();syncJoinOptions();recordEdit();});
    type.addEventListener('change',()=>{m.type=type.value;recordEdit();});
    remove.addEventListener('click',()=>{
      if(model.people.some(p=>p.joinsAt===m.id)){
        setAlert('K tomuto milníku je připojený člen rodiny. Nejdřív mu vyberte jiný začátek.');return;
      }
      model.milestones=model.milestones.filter(event=>event.id!==m.id);dateDrafts.delete(m.id);
      delete manual.portrait[m.id];delete manual.landscape[m.id];
      if(selected===m.id)selected=null;
      drawMilestones();syncJoinOptions();recordEdit();
    });
  }
  $('add-milestone').disabled=model.milestones.length>=MAX_MILESTONES;
}
$('add-person').addEventListener('click',()=>{
  if(model.people.length>=MAX_PEOPLE)return;
  const used=new Set(model.people.map(p=>p.color));
  model.people.push({id:'p'+(++sequence), name:'',color:PALETTE.find(c=>!used.has(c))||PALETTE.at(-1),joinsAt:null});
  drawPeople();recordEdit();peopleList.querySelector('.tl-person:last-child input')?.focus();
});
$('add-milestone').addEventListener('click',()=>{
  if(model.milestones.length>=MAX_MILESTONES)return;
  const ym=String(new Date().getFullYear()),id='m'+(++sequence);
  model.milestones.push({id,date:ym,label:'',type:'heart'});
  selected=id;drawMilestones({openId:id});syncJoinOptions();recordEdit();
  milestoneList.querySelector('details:last-child input')?.focus();
});
title.value=model.title;subtitle.value=model.subtitle;
title.addEventListener('input',()=>{model.title=title.value;recordEdit();});
subtitle.addEventListener('input',()=>{model.subtitle=subtitle.value;recordEdit();});
form.addEventListener('submit',event=>event.preventDefault());

prepare.addEventListener('click',async()=>{
  if(busy)return;
  setAlert();
  if(dateDrafts.size){setAlert(validity.date);return;}
  if(hexDrafts.size){setAlert(validity.color);return;}
  if(model.people.some(p=>!tidy(p.name))){setAlert('Doplňte jméno nebo přezdívku každého člena.');return;}
  if(model.milestones.some(m=>!tidy(m.label))){setAlert('Doplňte krátký popis každého milníku.');return;}
  invalidate();busy=true;prepare.disabled=true;
  const current=epoch, format=paper.value, mode=orientation;
  exportStatus.textContent='Připravuji tiskové PDF…';
  try {
    const blob=await exportTimelinePdf(scene,format);
    if(current!==epoch)return;
    outputUrl=URL.createObjectURL(blob);
    download.href=outputUrl;download.hidden=false;prepare.hidden=true;
    exportStatus.textContent=`PDF je připravené. ${format.toUpperCase()}, ${mode==='portrait'?'na výšku':'na šířku'}. Při tisku nastavte skutečnou velikost.`;
    download.focus();
  } catch(e) {
    if(current!==epoch)return;
    exportStatus.textContent='';
    setAlert(e.message==='unsupported_text'?'Některý znak nelze vytisknout. Zkuste běžná písmena a čísla bez emoji.':'PDF se nepodařilo vytvořit. Zkuste to znovu.');
  }finally{busy=false;prepare.disabled=false;}
});
window.addEventListener('pagehide',(event)=>{if(!event.persisted)discard();});

const report=()=>window.parent!==window&&window.parent.postMessage({type:'rodinka-timeline-height',height:Math.ceil(app.offsetTop+app.offsetHeight+3)},'*');
new ResizeObserver(report).observe(app);
drawPeople();drawMilestones({initial:true});renderPoster();
const fonts=document.fonts;
if(fonts)await Promise.allSettled([fonts.load('400 24px Sacramento','Příběh Řů'),fonts.load('500 16px TimelineBody','Ě Č Ž')]);
renderPoster();form.hidden=false;$('timeline-loading').hidden=true;report();
