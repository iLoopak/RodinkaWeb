import {paperSize, wrapText} from '../document.mjs';
import {CARD_MARKS, HIDING_SPOTS, SCRIPT, TEAM_MARKS, TILE_ORDER} from './detective-data.mjs';
import {caseMark, objectIcon, PALETTES, printTile, puzzleArt, runawayQuilt, softRect, teamMark} from './detective-art.mjs';

const headings = ['Podezřelé šlápoty', 'Co svítí ve tmě?', 'Nit, která utekla', 'Poskládejte okno'];
const instructions = [
  'Porovnejte podrážky. Která cestička patří bačkoře z obrázku?',
  'Podívejte se do světla baterky. Který předmět vrhá takový stín?',
  'Sledujte prstem nit, která vede z peřiny. U čeho končí?',
  'Poproste dospělého o vystřižení čtyř dílků. Položte je k sobě podle obrázku.',
];
const basicCallouts = [
  'Stejné stopy patří k sobě. Najděte doma předmět pod nimi.',
  'Najděte doma předmět, který má stejný tvar jako stín.',
  'Sledujte nit až k předmětu. U stejného hledejte další kartu.',
  'Až se ukáže, co peřina schovává, požádejte o doručenku.',
];
const pageNotes = [
  'Dílek si schovejte. Je ze stejného okna jako ostatní.',
  'Nezahazujte ani první kartu. Dílky budete potřebovat.',
  'Už zbývá jen jedna stopa. Všechny dílky držte pohromadě.',
  'Značky v rozích ukážou, jak k sobě dílky patří.',
];

function text(g,value,x,y,p,size=3.45,color=p.ink,align='left'){
  g.text(value,x,y,{size,color,align});
}

function fit(g,value,x,y,width,p,start=5.1,minimum=2.8,color=p.ink,align='left'){
  let size=start;
  while(g.measure(value,size)>width && size>minimum)size=Math.max(minimum,size-0.18);
  if(g.measure(value,size)>width+0.05)throw new Error('layout_overflow');
  text(g,value,x,y,p,size,color,align);
}

function block(g,value,x,y,p,{width=165,size=3.55,leading=4.8,cap=4,min=3.1,color=p.ink}={}){
  let lines=wrapText(g,value,size,width);
  while(lines.length>cap && size>min){
    size=Math.max(min,size-0.12);
    lines=wrapText(g,value,size,width);
  }
  if(lines.length>cap)throw new Error('layout_overflow');
  for(const [i,line] of lines.entries())text(g,line,x,y+leading*i,p,size,color);
}

function dash(g,x,y,xx,yy,color,size=.34){
  const length=Math.hypot(xx-x,yy-y), dx=(xx-x)/length,dy=(yy-y)/length;
  for(let n=0;n<length-.1;n+=2.1){
    const t=Math.min(length,n+1.05);
    g.line(x+dx*n,y+dy*n,x+dx*t,y+dy*t,color,size);
  }
}

function cutOutline(g,x,y,w,h,p){
  for(const args of [[x,y,x+w,y],[x+w,y,x+w,y+h],[x+w,y+h,x,y+h],[x,y+h,x,y]])dash(g,...args,p.muted);
}

function footer(g,p,n){
  g.line(13,286,197,286,p.outline,0.3);
  text(g,'Rodinka / Dětská detektivka na doma',13,291,p,2.6,p.muted);
  text(g,`${n} / 5`,197,291,p,2.6,p.muted,'right');
}

function introPage(g,story,p){
  const paperInk=story.print==='ink'?p.ink:p.paper;
  softRect(g,13,12,184,70,5,p.night,null);
  text(g,'TAJNÝ LIST PRO DOSPĚLÉHO',19,21,p,3.3,story.print==='ink'?p.ink:p.stars);
  text(g,'Peřina v šesti',19,37,p,10.4,paperInk);
  text(g,'bačkorách',19,49,p,10.4,paperInk);
  runawayQuilt(g,102,30,95,p);
  block(g,`Případ zadává: ${story.investigator}`,19,58,p,{width:90,size:3.4,leading:4.15,cap:2,color:paperInk});
  if(story.location)block(g,`Okrsek: ${story.location}`,19,67,p,{width:90,size:3.4,leading:4.15,cap:2,color:paperInk});
  text(g,'Tento list dětem zatím neukazujte.',19,78,p,3.15,paperInk);
  text(g,'Detektivní tým',13,91,p,5.25);
  for(const [i,name] of story.children.entries()){
    const x=13+(i%2)*93,y=94+Math.floor(i/2)*10;
    softRect(g,x,y,90,8.5,2.5,p.cream,null);
    teamMark(g,TEAM_MARKS[i],x+1,y+0.6,7.3,p);
    fit(g,name,x+11,y+5.9,75,p,3.65,2.7);
  }
  softRect(g,13,117,184,31,4,p.mint,null);
  text(g,'Přečtěte dětem nahlas',18,124,p,4.05);
  block(g,SCRIPT.intro,18,131,p,{width:173,size:3.52,leading:4.7,cap:3,min:3.15});
  text(g,'Dětem dejte první kartu. Připravte tři schovky:',13,156,p,4.45);
  for(const [i,id] of story.route.entries()){
    const y=160+14*i, spot=HIDING_SPOTS[id];
    softRect(g,13,y,184,12,2.3,i%2?p.cream:p.rose,null);
    objectIcon(g,id,14,y+0.1,12,p);
    text(g,`Karta ${i+2}: ${spot.label}`,29,y+4.4,p,3.65);
    fit(g,spot.setup,29,y+9.4,164,p,3.15,2.8,p.muted);
  }
  block(g,'Samostatně, obrázkem dolů, ale viditelně a v dosahu. Bez lezení nebo otevírání spotřebičů. Děti se střídají podle jmen na listech, poslední hádanku řeší všechny.',13,207,p,{width:184,size:3.2,leading:4.3,cap:2,min:3.03});
  text(g,'Až děti složí okno',13,221,p,4.22);
  block(g,SCRIPT.ending,13,227,p,{width:184,size:3.3,leading:4.4,cap:2,min:3.05});
  text(g,'Doručenku níže oddělte a nechte si ji až na konec.',13,239,p,3.0,p.muted);
  cutOutline(g,13,243,184,39,p);
  softRect(g,14.4,244.4,181.2,36.2,2.5,p.cream,null);
  caseMark(g,'envelope',18,248,14,p);
  text(g,'PEŘINOVÁ POŠTA',34,253,p,4.65);
  text(g,'Zásilka: společné zachumlání. Dobírka: jedno obří zívnutí.',34,259,p,3.1);
  for(const [i,name] of story.children.entries()){
    const x=20+(i%2)*89,y=263+Math.floor(i/2)*8.2;
    teamMark(g,TEAM_MARKS[i],x,y-0.2,6.65,p);
    fit(g,name,x+9,y+4.75,77,p,3.6,2.75);
  }
  footer(g,p,1);
}

function activityPage(g,story,p,index){
  const card=story.cards[index], fill=[p.rose,p.sand,p.mint,p.lilac][index];
  softRect(g,13,12,184,44,4,p.cream,null);
  softRect(g,17,17,25,31,4,fill,null);
  caseMark(g,card.mark,19,20,21,p);
  text(g,`PEŘINA V ŠESTI BAČKORÁCH / STOPA ${index+1}`,49,22,p,3.0,p.muted);
  fit(g,headings[index],49,34,140,p,7.1,4.2);
  teamMark(g,TEAM_MARKS[card.lead],49,38,9,p);
  fit(g,story.children[card.lead],61,44.5,65,p,4.15,2.85);
  if(index===3)text(g,'Potom společně!',189,44.5,p,3.35,p.muted,'right');
  fit(g,instructions[index],14,63,183,p,3.45,2.9);
  puzzleArt(g,index,card,p,15,69);
  const wordRiddle=story.mode==='reader'
    ? (index<3 ? HIDING_SPOTS[card.target].riddle : 'Čtyři stopy, jedno okno. Kdo nám poslal obálku?') : null;
  softRect(g,13,201,184,15,3.5,fill,null);
  text(g,wordRiddle ? 'Záhada pro čtenáře' : 'Co teď?',17,206,p,3.15,p.muted);
  fit(g,wordRiddle || basicCallouts[index],17,212,176,p,3.7,2.9);
  const tileSize=54, tx=14, ty=224;
  printTile(g,tx,ty,tileSize,TILE_ORDER.indexOf(index),CARD_MARKS[index],p);
  cutOutline(g,tx-0.55,ty-0.55,tileSize+1.1,tileSize+1.1,p);
  text(g,'DÍLEK DO OKNA',75,235,p,4.15);
  block(g,pageNotes[index],75,243,p,{width:116,size:3.5,leading:4.8,cap:2});
  if(index<3){
    block(g,'Dílek vystřihne dospělý až po čtvrté stopě.',75,256,p,{width:116,size:3.2,leading:4.4,cap:2,color:p.muted});
  }else{
    block(g,'Zvládli jste to! Dospělý má pro váš tým poslední obálku.',75,256,p,{width:116,size:3.2,leading:4.4,cap:2,color:p.muted});
  }
  footer(g,p,index+2);
}

export function detectivePages(story){
  const p=PALETTES[story.print], format=paperSize('a4');
  return [
    {...format,label:'Tajný list pro dospělého',draw:(g)=>introPage(g,story,p)},
    ...story.cards.map((_,i)=>({...format,label:`Stopa ${i+1}`,draw:(g)=>activityPage(g,story,p,i)})),
  ];
}
