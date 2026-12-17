import {paperSize, translatedGraphics, wrapText} from '../document.mjs';
import {HIDING_SPOTS, SCRIPT, TEAM_MARKS, TILE_ORDER, TILE_SIZE} from './detective-data.mjs';
import {envelopeMark, contour, PALETTES, softRect, stroke, teamMark, twinkle} from './detective-art.mjs';
import {SCENE} from './detective-puzzles.mjs';

const headings = ['Noční šlápoty', 'Baterka na chodbě', 'Bludiště za zdí', 'Stopy pod tužkou', 'Klíč k tajné schránce', 'Pomačkaná adresa'];
const instructions = [
  'Z bačkor ukápl inkoust. Kde končí šlápoty?',
  'Baterka svítí na zeď. Který předmět má přesně takový stín?',
  'Pomozte myšímu detektivovi ven. Mezi zdmi veďte prst až ke schovce.',
  'Vybarvěte jen políčka s tlapkou. Jaký předmět se z nich objevil?',
  'Dospělý vystřihne klíč. Přiložte ho k zámkům. Ke kterému pasuje?',
  'Přiložte dvě plné čáry k sobě, proužek ohněte dozadu. Obrázek se spojí.',
];

export const SHEET_COUNT = 5;
export const CHILD_FRAME = Object.freeze({x:61.5, y:150, size:TILE_SIZE*2});
export const TILE_ROW = Object.freeze({x:13, y:212, gap:3.3, size:TILE_SIZE});
export const TILE_TAB = Object.freeze({width:17, height:13, bevel:2.5});
export const CARD_CUT = 148.5;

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
  text(g,`${n} / ${SHEET_COUNT}`,197,291,p,2.6,p.muted,'right');
}

async function namesGrid(g,story,p,portraits){
  const y=100, width=(184-3)/2;
  for(const [i,name] of story.children.entries()){
    const x=13+(i%2)*(width+3),yy=y+Math.floor(i/2)*12.4;
    softRect(g,x,yy,width,11.3,2.4,p.cream,null);
    const photo=portraits[i];
    if(photo){
      await g.image(photo,x+1.15,yy+1,9.3,9.3);
      teamMark(g,TEAM_MARKS[i],x+12,yy+2.25,6.8,p);
    }else{
      teamMark(g,TEAM_MARKS[i],x+1.4,yy+2.05,7.2,p);
    }
    const labelX=photo?21:11;
    fit(g,name,x+labelX,yy+7.25,width-labelX-3,p,3.8,2.7);
  }
}

function blankTile(g,x,y,w,rotation,p,{tab=false}={}){
  const c=Math.cos(rotation),s=Math.sin(rotation);
  const trans=(a,b)=>[x+(a*c-b*s)*w/2,y+(a*s+b*c)*w/2];
  contour(g,[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>trans(a,b)),p.paper,p.outline,.63);
  if(tab){
    contour(g,[[-.38,-1],[-.38,-1.47],[-.26,-1.57],[.26,-1.57],[.38,-1.47],[.38,-1]].map(([a,b])=>trans(a,b)),p.sand,p.outline,.48);
    g.line(...trans(-.14,-1.44),...trans(-.14,-1.15),p.ink,.46);
    g.line(...trans(.15,-1.44),...trans(.15,-1.15),p.ink,.46);
  }
  g.line(x-1,y,x+1,y,p.outline,.45);
  g.line(x,y-1,x,y+1,p.outline,.45);
}

function tileOutline(g,x,y,p){
  const {width:w,height:h,bevel:b}=TILE_TAB;
  const left=x+(TILE_SIZE-w)/2, right=left+w, top=y-h;
  const tab=[[left,y],[left,top+b],[left+b,top],[right-b,top],[right,top+b],[right,y]];
  contour(g,tab,p.sand,null);
  for(const a of [-4,0,4])g.line(left+w/2+a-1.6,top+8,left+w/2+a+.8,top+4.3,p.ink,1.08);
  const corner=x+TILE_SIZE, down=y+TILE_SIZE;
  stroke(g,[[x,y],...tab,[corner,y],[corner,down],[x,down],[x,y]],p.outline,.36);
  dash(g,left,y-.11,right,y-.11,p.outline,.4);
}

function foldTabPicture(g,x,y,p,s=1){
  const q=(a,b)=>[x+a*s,y+b*s];
  const a=(list)=>list.map(([u,v])=>q(u,v));
  // The cover conceals the picture. The striped tongue sticks out.
  contour(g,a([[0,1],[9,1],[9,3],[13,3],[13,7],[9,7],[9,9],[0,9]]),p.sand,p.outline,.52);
  contour(g,a([[0,0],[9,0],[9,10],[0,10]]),p.paper,p.outline,.57);
  g.line(...q(10.2,3.9),...q(10.2,6.1),p.ink,.43);
  g.line(...q(11.5,3.9),...q(11.5,6.1),p.ink,.43);
  stroke(g,a([[15,5],[21,5],[19.4,3.5]]),p.outline,.61);
  g.line(...q(21,5),...q(19.4,6.5),p.outline,.61);
  // A return arrow shows the paper tongue folds behind rather than being snipped off.
  contour(g,a([[26,2],[32,2],[32,9],[26,9]]),p.paper,p.outline,.62);
  stroke(g,a([[29,9],[31,8],[32,5],[31.9,1.9],[30.4,0.6],[28.6,.8],[27.7,2.3]]),p.ink,.64);
  stroke(g,a([[27.3,.5],[27.7,2.3],[29.6,2.2]]),p.ink,.64);
}

async function startSheet(g,story,p,art,portraits){
  const dark=story.print==='ink'?p.ink:p.paper;
  softRect(g,13,12,184,59,5,p.night,null);
  text(g,'PŘÍPAD 01 / START PRO DETEKTIVY',19,21,p,3.2,story.print==='ink'?p.ink:p.stars);
  text(g,'Peřina v šesti',19,37,p,10.4,dark);
  text(g,'bačkorách',19,49,p,10.4,dark);
  await g.image(art.cover,117,14,78,56);
  block(g,`Případ zadává: ${story.investigator}`,19,56,p,{width:87,size:3.3,leading:3.7,cap:2,color:dark});
  if(story.location)block(g,`Okrsek: ${story.location}`,19,65,p,{width:90,size:3.18,leading:3.7,cap:2,color:dark});
  softRect(g,13,75,184,23,3.5,p.mint,null);
  block(g,SCRIPT.intro,18,81,p,{width:174,size:3.6,leading:4.7,cap:3,min:3.2});
  await namesGrid(g,story,p,portraits);

  text(g,'Poskládejte okno',105,132,p,7.1,p.ink,'center');
  text(g,'Sem patří čtyři nalezené dílky.',105,140,p,3.8,p.muted,'center');

  const {x,y,size}=CHILD_FRAME;
  softRect(g,x-4,y-4,size+8,size+8,4,p.sand,p.outline,.78);
  g.rect(x,y,size,size,p.paper);
  for(const args of [[x,y,x+size,y],[x+size,y,x+size,y+size],[x+size,y+size,x,y+size],[x,y+size,x,y]])g.line(...args,p.outline,.77);
  dash(g,x+size/2,y,x+size/2,y+size,p.muted,.43);
  dash(g,x,y+size/2,x+size,y+size/2,p.muted,.43);
  softRect(g,x-6,y+size+2,size+12,4,1.8,p.amber,p.outline,.6);
  for(const [a,b,r] of [[22,160,2.5],[185,160,2],[20,215,2],[184,216,2.5],[42,239,2]])twinkle(g,a,b,r,p);
  for(const [a,b,r] of [[31,175,-.34],[30,193,.21],[176,174,.36],[176,193,-.16]])blankTile(g,a,b,12,r,p,{tab:true});
  for(const [a,b,d] of [[39,184,1],[170,184,-1]]){
    const e=a+d*12;
    stroke(g,[[a,b],[e,b]],p.outline,1);
    stroke(g,[[e-d*3,b-3],[e,b],[e-d*3,b+3]],p.outline,1);
  }
  foldTabPicture(g,138,242,p,.7);
  text(g,'Ouška ohněte za obrázek.',131,249,p,3.0,p.muted,'right');
  softRect(g,13,256,184,16,3,p.rose,null);
  text(g,'Nechte tento list na stole. Až najdete všechny dílky, vraťte se k oknu.',105,264.5,p,3.9,p.ink,'center');
  footer(g,p,1);
}

function miniFinish(g,p){
  // A pictorial reminder on the final card: found square → original four-pane window.
  blankTile(g,157,137,8,-.25,p,{tab:true});
  stroke(g,[[163,137],[174,137]],p.outline,.65);
  stroke(g,[[171.8,135],[174,137],[171.8,139]],p.outline,.65);
  softRect(g,177,131.5,11,11,1,p.paper,p.outline,.64);
  g.line(182.5,132,182.5,142,p.outline,.42);g.line(177.5,137,187.5,137,p.outline,.42);
}

async function activityCard(g,story,p,index,art){
  const card=story.cards[index], fill=[p.rose,p.sand,p.mint,p.lilac,p.sky,p.rose][index];
  softRect(g,13,8,184,18,3.2,fill,null);
  text(g,`PEŘINA V ŠESTI BAČKORÁCH / STOPA ${index+1}`,17,13.8,p,2.76,p.muted);
  fit(g,headings[index],17,22,126,p,6.1,3.9);
  teamMark(g,TEAM_MARKS[card.lead],145,11.4,10.6,p);
  block(g,story.children[card.lead],158,16.9,p,{width:35,size:3.25,leading:4.2,cap:2,min:2.55});
  fit(g,instructions[index],13,32,184,p,3.6,3.15);
  const scene=art.scene(card);
  try { await g.image(scene,13,37,SCENE.width,SCENE.height); }
  finally { scene.width=scene.height=1; }
  if(story.mode==='reader'){
    const w=index===5?137:182;
    fit(g,`Navíc pro čtenáře: ${HIDING_SPOTS[card.target].riddle}`,14,137,w,p,3.42,2.9,p.muted);
  }
  if(index===5)miniFinish(g,p);
}

async function middle(g,story,p,pair,art){
  await activityCard(g,story,p,pair*2,art);
  dash(g,13,CARD_CUT,197,CARD_CUT,p.muted);
  await activityCard(translatedGraphics(g,0,CARD_CUT),story,p,pair*2+1,art);
}

async function parentSheet(g,story,p,art){
  softRect(g,13,12,184,31,5,p.lilac,null);
  text(g,'Neukazovat dětem / list pro dospělého',19,20,p,3.4,p.muted);
  text(g,'Kam schovat důkazy',19,31,p,6.8);
  text(g,'Dětem dejte úvod s oknem. Až schováte zbytek, předejte stopu číslo jedna.',19,38,p,3.25);
  block(g,'Rozstřihněte tři archy na šest karet. U páté stopy vystřihne klíč dospělý. U šesté případně pomozte se záhybem: plné čáry k sobě, proužek pod papír. Vše schovejte v dosahu, bez lezení a otevírání spotřebičů.',13,50,p,{width:184,size:3.38,leading:4.65,cap:3,min:3.1});
  text(g,'Takhle vede vaše trasa',13,68,p,5.25);
  for(const [i,entry] of story.placements.entries()){
    const y=72+14.2*i, spot=HIDING_SPOTS[entry.spot];
    softRect(g,13,y,184,12,2.5,i%2?p.cream:p.mint,null);
    text(g,`${i+1}. ${spot.label}`,18,y+4.4,p,3.62);
    const found=entry.next?`Stopa ${entry.next}${entry.piece?` + dílek ${entry.piece}`:''}`:`Jen dílek ${entry.piece} / konec trasy`;
    fit(g,found,193,y+4.4,88,p,3.4,2.9,p.ink,'right');
    fit(g,spot.setup,18,y+9.3,174,p,3.11,2.82,p.muted);
  }
  text(g,'Až děti složí okno',13,164,p,4.7);
  block(g,SCRIPT.ending,13,170,p,{width:184,size:3.35,leading:4.55,cap:2,min:3.1});
  text(g,'VYSTŘIHNĚTE ČTYŘI DÍLKY',13,184.8,p,4);
  text(g,'Stříhejte po plné čáře, ouška nechte. Přikryjte dílek, ať vykukuje jen ouško.',13,190.4,p,3.18,p.muted);
  text(g,'Než děti složí obrázek, ohnou ouška dozadu po tečkách.',13,195.5,p,3.18,p.muted);
  foldTabPicture(g,159,185,p,1);
  for(const [i,quadrant] of TILE_ORDER.entries()){
    const x=TILE_ROW.x+i*(TILE_SIZE+TILE_ROW.gap), y=TILE_ROW.y;
    text(g,'ABCD'[i],x+4.7,y-3.1,p,3.4,p.ink);
    const tile=art.tile(quadrant);
    try { await g.image(tile,x,y,TILE_SIZE,TILE_SIZE); }
    finally { tile.width=tile.height=1; }
    tileOutline(g,x,y,p);
  }
  cutOutline(g,13,260,184,23.5,p);
  softRect(g,14.4,261.3,181.2,21,3,p.cream,null);
  envelopeMark(g,17,263,8,p);
  text(g,'PEŘINOVÁ POŠTA',27,267.2,p,3.8);
  text(g,'Zásilka: společné zachumlání. Dobírka: jedno obří zívnutí.',69,267.2,p,3.13);
  for(const [i,name] of story.children.entries()){
    const x=18+(i%2)*89,y=270+Math.floor(i/2)*6.2;
    teamMark(g,TEAM_MARKS[i],x,y-0.2,5.25,p);
    fit(g,name,x+7,y+3.85,78,p,3.15,2.7);
  }
  footer(g,p,5);
}

export function detectivePages(story,art,{portraits=[]}={}){
  const p=PALETTES[story.print],format=paperSize('a4');
  return [
    {...format,label:'Start a okno pro tým',draw:(g)=>startSheet(g,story,p,art,portraits)},
    ...[0,1,2].map((pair)=>({...format,label:`Stopy ${pair*2+1} a ${pair*2+2}`,draw:(g)=>middle(g,story,p,pair,art)})),
    {...format,label:'Tajný plán, dílky a doručenka',draw:(g)=>parentSheet(g,story,p,art)},
  ];
}
