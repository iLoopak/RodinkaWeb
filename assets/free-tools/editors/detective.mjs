import {DEFAULT_ROUTE, HIDING_SPOTS, LIMITS, MARK_NAMES, prepareDetectiveCase} from './detective-data.mjs';
import {detectivePages} from './detective-layout.mjs';
import {exportPdf} from '../document.mjs';

const $=(id)=>document.getElementById(id);
const form=$('case-form');
const count=$('child-count');
const children=$('children');
const adult=$('adult');
const locationField=$('location');
const route=DEFAULT_ROUTE.map((_,i)=>$(`hide-${i+1}`));
const mode=$('puzzle-mode');
const print=$('print-mode');
const error=$('case-error');
const status=$('export-status');
const prepare=$('prepare-pdf');
const download=$('download-pdf');

const initialStatus=status.textContent;
let outputUrl;
let job;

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
  field.append(label,input,hint); children.append(field);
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
  }
}
function updateRoute(){
  const values=route.map((select)=>select.value);
  for(const [i,select] of route.entries()){
    for(const option of select.options)option.disabled=values.some((id,j)=>i!==j && id===option.value);
  }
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
  prepare.disabled=false;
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
    route:'Vyberte tři různé schovky.',
    unsupported_text:'Některý znak neumíme vytisknout. Zkuste jméno nebo označení zapsat bez obrázkových či neobvyklých znaků.',
    layout_overflow:'Některý text se nevejde na list. Zkuste prosím kratší jméno nebo označení.',
    export_failed:'PDF se nepodařilo připravit. Zkuste to ještě jednou.',
  };
  return messages[code]||messages.export_failed;
}

form.addEventListener('input',reset);
count.addEventListener('change',updateChildren);
for(const select of route)select.addEventListener('change',updateRoute);

// The iframe deliberately has no allow-forms capability. Do not rely on submit events.
form.addEventListener('submit',(event)=>event.preventDefault());
form.addEventListener('keydown',(event)=>{
  if(event.key==='Enter' && !event.isComposing && event.target instanceof HTMLInputElement){
    event.preventDefault();
    if(!prepare.hidden)prepare.click();
  }
});
prepare.addEventListener('click',async()=>{
  if(job)return;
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
  status.textContent='Připravuji detektivní spis…';
  try {
    const blob=await exportPdf(detectivePages(story),{
      signal:controller.signal,
      onProgress:(done,total)=>{if(job===controller)status.textContent=`Připravuji listy: ${done} / ${total}`;},
    });
    if(job!==controller || controller.signal.aborted)return;
    outputUrl=URL.createObjectURL(blob);
    download.href=outputUrl;
    download.hidden=false;
    prepare.hidden=true;
    status.textContent='Hotovo: 5 listů A4. Vytiskněte je jednostranně v měřítku 100 %. První list je jen pro dospělého.';
    download.focus();
  } catch(e) {
    if(job!==controller || controller.signal.aborted)return;
    status.textContent=initialStatus;
    showError(fieldError(e.message));
  } finally{
    if(job===controller){job=undefined;prepare.disabled=false;}
  }
});
window.addEventListener('pagehide',(event)=>{
  if(!event.persisted){job?.abort();discardOutput();}
});

updateChildren();
updateRoute();
form.hidden=false;
if(window.parent!==window){
  const report=()=>{
    window.parent.postMessage({type:'rodinka-detective-height',height:Math.ceil(form.getBoundingClientRect().bottom+2)},'*');
  };
  new ResizeObserver(report).observe(form);
  document.fonts?.ready.then(report);
  report();
}
