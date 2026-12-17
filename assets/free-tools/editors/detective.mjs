import {DEFAULT_ROUTE, HIDING_SPOTS, LIMITS, MARK_NAMES, prepareDetectiveCase} from './detective-data.mjs';
import {detectivePages} from './detective-layout.mjs';
import {makeArtwork} from './detective-artwork.mjs';
import {makePortrait, printPortrait, releasePortrait} from './detective-portraits.mjs';
import {exportPdf} from '../document.mjs';

const $=(id)=>document.getElementById(id);
const form=$('case-form');
const count=$('child-count');
const children=$('children');
const adult=$('adult');
const locationField=$('location');
const route=DEFAULT_ROUTE.map((_,i)=>$(`hide-${i+1}`));
const routeStatus=$('route-status');
let previousRoute=[...DEFAULT_ROUTE];
const mode=$('puzzle-mode');
const print=$('print-mode');
const error=$('case-error');
const status=$('export-status');
const prepare=$('prepare-pdf');
const download=$('download-pdf');

const initialStatus=status.textContent;
let outputUrl;
let job;

const portraitControls=[];
let pendingPortraits=0;

function makePortraitControl(i){
  const block=document.createElement('div');
  block.className='det-portrait';
  const actions=document.createElement('div');
  actions.className='det-portrait-actions';
  const picker=document.createElement('input');
  picker.type='file';
  picker.accept='image/jpeg,image/png,image/webp';
  picker.id=`child-portrait-${i+1}`;
  picker.hidden=true;
  const choose=document.createElement('button');
  const remove=document.createElement('button');
  for(const button of [choose,remove])button.type='button';
  remove.hidden=true;
  remove.textContent='Odebrat';
  remove.setAttribute('aria-label',`Odebrat fotku dítěte ${i+1}`);
  const info=document.createElement('span');
  info.className='det-portrait-info';
  info.setAttribute('role','status');
  info.id=`child-portrait-status-${i+1}`;
  choose.setAttribute('aria-describedby',info.id);
  const state={block,picker,choose,remove,info,canvas:null,version:0};
  const labelChoose=()=>{
    choose.textContent=state.canvas?'Vyměnit fotku':state.loading?'Načítám fotku…':'Přidat fotku';
    choose.setAttribute('aria-label',`${choose.textContent} dítěte ${i+1}`);
  };
  state.clear=()=>{
    state.version++;
    state.loading=false;
    state.canvas?.remove();
    releasePortrait(state.canvas);
    state.canvas=null;
    picker.value='';
    remove.hidden=true;
    info.textContent='';
    labelChoose();
  };
  choose.addEventListener('click',()=>picker.click());
  remove.addEventListener('click',()=>{
    state.clear();
    reset();
    info.textContent='Fotka byla odebrána.';
    choose.focus();
  });
  picker.addEventListener('change',async()=>{
    const file=picker.files?.[0];
    picker.value='';
    if(!file)return;
    const version=++state.version;
    pendingPortraits++;
    state.loading=true;
    info.textContent='Načítám fotku…';
    labelChoose();
    reset();
    try{
      const canvas=await makePortrait(file);
      if(version!==state.version){releasePortrait(canvas);return;}
      state.canvas?.remove();
      releasePortrait(state.canvas);
      state.canvas=canvas;
      canvas.setAttribute('aria-hidden','true');
      block.prepend(canvas);
      remove.hidden=false;
      info.textContent='Fotka připravena.';
    }catch(error){
      if(version!==state.version)return;
      const messages={
        portrait_type:'Vyberte fotku JPG, PNG nebo WebP. HEIC nejdřív převeďte na JPG.',
        portrait_size:'Fotka musí mít nejvýš 15 MB a nesmí být prázdná.',
        portrait_dimensions:'Fotka je příliš velká. Zkuste ji zmenšit a přidat znovu.',
        portrait_decode:'Fotku se nepodařilo otevřít. Zkuste jiný soubor.',
      };
      info.textContent=(messages[error.message]||messages.portrait_decode)+(state.canvas?' Původní fotka zůstala.':'');
    }finally{
      pendingPortraits--;
      if(version===state.version){
        state.loading=false;
        labelChoose();
      }
      prepare.disabled=Boolean(job||pendingPortraits);
    }
  });
  labelChoose();
  actions.append(picker,choose,remove,info);
  block.append(actions);
  return state;
}

const nameInputs=Array.from({length:LIMITS.children},(_,i)=>{
  const field=document.createElement('div');
  const label=document.createElement('label');
  const input=document.createElement('input');
  const hint=document.createElement('span');
  field.className='det-field';
  input.id=`child-${i+1}`;
  input.type='text';
  input.maxLength=LIMITS.name;
  input.autocapitalize='words';
  input.spellcheck=false;
  input.autocomplete='off';
  input.placeholder=['např. Ema','např. Šimon','např. Žofie','např. Matěj'][i];
  input.setAttribute('aria-describedby',`child-mark-${i+1}`);
  label.htmlFor=input.id;
  label.textContent=`Jméno dítěte ${i+1}`;
  hint.id=`child-mark-${i+1}`;
  hint.className='det-help';
  hint.textContent=`Značka: ${MARK_NAMES[i]}`;
  const portrait=makePortraitControl(i);
  portraitControls.push(portrait);
  field.append(label,input,hint,portrait.block); children.append(field);
  return input;
});

for (const [i,select] of route.entries()){
  for(const [id,{label}] of Object.entries(HIDING_SPOTS))select.add(new Option(label,id));
  select.value=DEFAULT_ROUTE[i];
}

function updateChildren(){
  children.dataset.count=count.value;
  for(const [i,input] of nameInputs.entries()){
    input.disabled=i>=Number(count.value);
    input.parentElement.hidden=input.disabled;
    input.required=!input.disabled;
    if(input.disabled)portraitControls[i].clear();
  }
}
function updateRoute(index){
  const wanted=route[index].value;
  const other=previousRoute.findIndex((value,i)=>value===wanted && i!==index);
  if(other!==-1){
    route[other].value=previousRoute[index];
    routeStatus.textContent='Tyto dvě schovky se prohodily. Všech šest míst zůstalo různých.';
  }else{
    routeStatus.textContent='';
  }
  previousRoute=route.map((select)=>select.value);
}
function discardOutput(){
  if(outputUrl)URL.revokeObjectURL(outputUrl);
  outputUrl=undefined;
  download.hidden=true;
  download.removeAttribute('href');
  prepare.hidden=false;
}
function reset(){
  job?.abort();
  job=undefined;
  discardOutput();
  prepare.disabled=Boolean(pendingPortraits);
  error.hidden=true;
  error.textContent='';
  for(const input of [...nameInputs,adult,locationField,...route])input.removeAttribute('aria-invalid');
  status.textContent=initialStatus;
}
function showError(message,field){
  error.textContent=message;
  error.hidden=false;
  if(field){field.setAttribute('aria-invalid','true');field.focus();}
}
function fieldError(code){
  const messages={
    child_name:'Vyplňte jméno každého dítěte. Fungují písmena s diakritikou, mezery a běžné oddělovače.',
    adult_name:'Označení dospělého napište jen písmeny a běžnými oddělovači, bez obrázkových znaků.',
    location:'Zadejte kratší název města nebo čtvrti bez obrázkových znaků.',
    route:'Vyberte šest různých schovek.',
    unsupported_text:'Některý znak neumíme vytisknout. Zkuste jméno nebo označení zapsat bez obrázkových či neobvyklých znaků.',
    layout_overflow:'Některý text se nevejde na list. Zkuste prosím kratší jméno nebo označení.',
    export_failed:'PDF se nepodařilo připravit. Zkuste to ještě jednou.',
  };
  return messages[code]||messages.export_failed;
}

form.addEventListener('input',reset);
count.addEventListener('change',updateChildren);
for(const [i,select] of route.entries())select.addEventListener('change',()=>updateRoute(i));

// The iframe deliberately has no allow-forms capability. Do not rely on submit events.
form.addEventListener('submit',(event)=>event.preventDefault());
form.addEventListener('keydown',(event)=>{
  if(event.key==='Enter' && !event.isComposing && event.target instanceof HTMLInputElement && event.target.type==='text'){
    event.preventDefault();
    if(!prepare.hidden)prepare.click();
  }
});
prepare.addEventListener('click',async()=>{
  if(job||pendingPortraits)return;
  reset();
  const active=nameInputs.slice(0,Number(count.value));
  const empty=active.find((input)=>!input.value.trim());
  if(empty){showError('Doplňte jméno nebo přezdívku dítěte.',empty);return;}
  let story;
  try{
    story=prepareDetectiveCase({
      children:active.map((input)=>input.value),
      adult:adult.value,location:locationField.value,route:route.map((select)=>select.value),
      mode:mode.value,print:print.value,
    });
  }catch(e){
    showError(fieldError(e.message),{adult_name:adult,location:locationField,child_name:active[0],route:route[0]}[e.message]);
    return;
  }
  const controller=new AbortController();
  job=controller;
  prepare.disabled=true;
  status.textContent='Připravuji obrázky a detektivní spis…';
  let art;
  const portraits=[];
  try {
    for(const state of portraitControls.slice(0,active.length))portraits.push(printPortrait(state.canvas,story.print==='ink'));
    art=await makeArtwork(story.print);
    controller.signal.throwIfAborted();
    const blob=await exportPdf(detectivePages(story,art,{portraits}),{
      signal:controller.signal,eagerImages:true,
      onProgress:(done,total)=>{if(job===controller)status.textContent=`Připravuji listy: ${done} / ${total}`;},
    });
    if(job!==controller || controller.signal.aborted)return;
    outputUrl=URL.createObjectURL(blob);
    download.href=outputUrl;
    download.hidden=false;
    prepare.hidden=true;
    status.textContent='Hotovo: 5 listů A4. Tiskněte jednostranně na 100 %. První list patří dětem, poslední jen dospělému.';
    download.focus();
  } catch(e) {
    if(job!==controller || controller.signal.aborted)return;
    status.textContent=initialStatus;
    showError(fieldError(e.message));
  } finally{
    art?.dispose();
    portraits.forEach(releasePortrait);
    if(job===controller){job=undefined;prepare.disabled=Boolean(pendingPortraits);}
  }
});
window.addEventListener('pagehide',(event)=>{
  if(!event.persisted){job?.abort();discardOutput();portraitControls.forEach((state)=>state.clear());}
});

updateChildren();
form.hidden=false;
if(window.parent!==window){
  const report=()=>{
    window.parent.postMessage({type:'rodinka-detective-height',height:Math.ceil(form.offsetTop+form.offsetHeight+2)},'*');
  };
  new ResizeObserver(report).observe(form);
  document.fonts?.ready.then(report);
  report();
}
