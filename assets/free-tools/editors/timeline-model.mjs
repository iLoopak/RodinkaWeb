export const DEFAULT_TITLE = 'Jak vznikla naše rodinka';
export const MAX_MILESTONES = 10;
export const MAX_PEOPLE = 6;
export const PALETTE = Object.freeze(['#87946f', '#ca8c7c', '#839ba6', '#bc9b61', '#a697b5', '#73998e']);
export const MILESTONE_TYPES = Object.freeze([
  ['key', 'Klíče'], ['rings', 'Prstýnky'], ['baby', 'Miminko'], ['heart', 'Srdce'],
  ['home', 'Domov'], ['star', 'Hvězda'], ['paw', 'Tlapka'], ['leaf', 'Lístek'], ['travel', 'Výlet'],
].map(([id,label]) => Object.freeze({id,label})));

export function sampleTimeline() {
  const milestone = (id,date,label,type) => ({id,date,label,type});
  const person = (id,name,color,joinsAt=null) => ({id,name,color,joinsAt});
  return {
    title: DEFAULT_TITLE,
    subtitle: 'Rodina Novákových',
    milestones: [
      milestone('m1','2015','První společné klíče','key'),
      milestone('m2','2018','Řekli jsme si ano','rings'),
      milestone('m3','2020','Přibyla Ema','baby'),
      milestone('m4','2023','Přibyl Matěj','baby'),
      milestone('m5','2025','Doma je nás pět','paw'),
    ],
    people: [
      person('p1','Klára',PALETTE[0]), person('p2','Adam',PALETTE[1]),
      person('p3','Ema',PALETTE[2],'m3'), person('p4','Matěj',PALETTE[3],'m4'),
      person('p5','Fík',PALETTE[4],'m5'),
    ],
  };
}

const leap = (y) => y%4===0 && (y%100!==0 || y%400===0);
const pad = (part) => String(part).padStart(2,'0');

export function parseDate(value) {
  const raw = typeof value==='string' ? value.trim() : '';
  let year,month,day;
  const onlyYear=/^(\d{4})$/.exec(raw);
  if (onlyYear) {
    year=Number(onlyYear[1]);
    return year>=1000 ? {year,month:null,day:null,key:year*10000,label:String(year),iso:String(year)} : null;
  }
  const iso = /^(\d{4})-(\d{2})-(\d{2})$/.exec(raw);
  const czech = /^(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})$/.exec(raw);
  if (iso) [,year,month,day]=iso.map(Number);
  else if (czech) [,day,month,year]=czech.map(Number);
  else return null;
  const days = [0,31,leap(year)?29:28,31,30,31,30,31,31,30,31,30,31];
  if (year<1000 || month<1 || month>12 || day<1 || day>days[month]) return null;
  return {year,month,day,key:year*10000+month*100+day,label:`${day}. ${month}. ${year}`,iso:`${year}-${pad(month)}-${pad(day)}`};
}

const GEOMETRY = Object.freeze({
  portrait: Object.freeze({width:210,height:297,main:'y',cross:'x',middle:105,crossMin:76,crossMax:134,
    first:75,last:251,min:59,max:263,gap:12,start:51,end:272,sides:Object.freeze(['left','right'])}),
  landscape: Object.freeze({width:297,height:210,main:'x',cross:'y',middle:107,crossMin:75,crossMax:134,
    first:36,last:261,min:22,max:275,gap:14,start:15,end:282,sides:Object.freeze(['top','bottom'])}),
});
const clamp = (v,lo,hi) => Math.min(hi,Math.max(lo,v));
const finiteOr = (v,fallback) => Number.isFinite(v) ? v : fallback;
const coordinates = (g,main,cross) => g.main==='x' ? {x:main,y:cross} : {x:cross,y:main};
const normalColor = (value,index) => typeof value==='string' && /^#[0-9a-f]{6}$/i.test(value)
  ? value.toLowerCase() : PALETTE[index%PALETTE.length];

function connect(g,a,b) {
  const start=a[g.main], end=b[g.main];
  const d=(end-start)*.42;
  const c=coordinates(g,start+d,a[g.cross]), e=coordinates(g,end-d,b[g.cross]);
  return ['C',c.x,c.y,e.x,e.y,b.x,b.y];
}

function makeThreads(model,nodes,g) {
  const byId=new Map(nodes.map((n,i)=>[n.id,i]));
  const participants=(Array.isArray(model.people)?model.people:[]).slice(0,MAX_PEOPLE)
    .map((person,index)=>({person,index,joined:person.joinsAt==null ? -1 : byId.get(person.joinsAt)}))
    .filter(({joined})=>joined!==undefined)
    .sort((a,b)=>a.joined-b.joined || a.index-b.index);
  function offset(rank,i) {
    const active=participants.filter(({joined})=>joined<=i).length;
    // Keep every lane within the 4.52 mm marker, including the sixth participant.
    const spacing=Math.min(1.95,7.2/Math.max(1,active-1));
    return (rank-(active-1)/2)*spacing;
  }
  return participants.map(({person,index,joined},rank)=>{
    const points=[];
    if (joined<0) points.push(coordinates(g,g.start,(nodes[0]?.[g.cross]??g.middle)+offset(rank,-1)));
    for(let i=Math.max(0,joined);i<nodes.length;i++){
      const n=nodes[i];
      points.push(coordinates(g,n[g.main],n[g.cross]+(i===joined?0:offset(rank,i))));
    }
    const last=nodes.at(-1);
    points.push(coordinates(g,g.end,(last?.[g.cross]??g.middle)+offset(rank,nodes.length)));
    const [start,...rest]=points;
    return {id:person.id,color:normalColor(person.color,index),segs:[['M',start.x,start.y],
      ...rest.map((p,i)=>connect(g,points[i],p))]};
  });
}

/** Coordinates are canonical A4 millimetres. Neither dates nor manual positions are mutated. */
export function layoutTimeline(model,orientation='portrait',manual={}) {
  const mode=orientation==='landscape'?'landscape':'portrait';
  const g=GEOMETRY[mode];
  const milestones=(Array.isArray(model.milestones)?model.milestones:[]).slice(0,MAX_MILESTONES)
    .map((milestone,index)=>({milestone,index,date:parseDate(milestone.date)}))
    .sort((a,b)=>(a.date?.key??Infinity)-(b.date?.key??Infinity)||a.index-b.index);
  const auto=Object.fromEntries(milestones.map(({milestone},i)=>[milestone.id,
    coordinates(g,milestones.length===1 ? (g.first+g.last)/2 : g.first+(g.last-g.first)*i/(milestones.length-1),g.middle)]));
  const result={width:g.width,height:g.height,orientation:mode,nodes:[],threads:[],auto};
  const manualFor=(id)=>Object.hasOwn(manual??{},id)?manual[id]:null;
  // Preserve valid manual anchors even when a neighbouring event is reset or edited.
  const pinned=new Map();
  let anchorIndex=-1, anchorMain=g.min-g.gap;
  milestones.forEach(({milestone},i)=>{
    const main=manualFor(milestone.id)?.[g.main];
    if(!Number.isFinite(main))return;
    anchorMain=clamp(main,anchorMain+(i-anchorIndex)*g.gap,g.max-g.gap*(milestones.length-1-i));
    anchorIndex=i;
    pinned.set(i,anchorMain);
  });
  const upcoming=Array.from(pinned);
  let nearest=0;
  let previous=g.min-g.gap;
  result.nodes=milestones.map(({milestone,date},i)=>{
    const automatic=auto[milestone.id];
    const moved=manualFor(milestone.id);
    while(upcoming[nearest]?.[0]<=i)nearest++;
    const next=upcoming[nearest];
    const upper=next?next[1]-(next[0]-i)*g.gap:g.max-g.gap*(milestones.length-1-i);
    const main=pinned.has(i)?pinned.get(i):clamp(automatic[g.main],previous+g.gap,upper);
    const cross=clamp(finiteOr(moved?.[g.cross],automatic[g.cross]),g.crossMin,g.crossMax);
    previous=main;
    return {id:milestone.id,...coordinates(g,main,cross),side:g.sides[i%2],milestone,date};
  });
  result.threads=makeThreads(model,result.nodes,g);
  return result;
}

/** Clamp a drag against its existing immediate neighbours. Other drags are untouched. */
export function clampTimelineNode(layout,id,x,y) {
  const g=GEOMETRY[layout.orientation]??(layout.width>layout.height?GEOMETRY.landscape:GEOMETRY.portrait);
  const i=layout.nodes.findIndex((n)=>n.id===id);
  if(i<0)return null;
  const node=layout.nodes[i], previous=layout.nodes[i-1], next=layout.nodes[i+1];
  const draft={x,y};
  const main=clamp(finiteOr(draft[g.main],node[g.main]),previous?previous[g.main]+g.gap:g.min,next?next[g.main]-g.gap:g.max);
  const cross=clamp(finiteOr(draft[g.cross],node[g.cross]),g.crossMin,g.crossMax);
  return coordinates(g,main,cross);
}
