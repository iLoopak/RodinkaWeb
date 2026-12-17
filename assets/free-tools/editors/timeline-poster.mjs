import {DEFAULT_TITLE, PALETTE} from './timeline-model.mjs';

const P={paper:'#faf6ed', ink:'#32382b', olive:'#727957', muted:'#6a6c58'};
// Original small line drawings; every symbol lives inside its own milestone circle.
const marks={
  key:[[['M',-0.1,-.4],['C',-.2,-1.7,.8,-2.65,2,-2.5],['C',3.3,-2.25,3.55,-.7,2.4,.15],['C',1.8,.55,1.15,.42,.7,.15],['L',-1.6,2.45],['L',-2.38,1.67],['L',-1.9,1.2],['L',-2.38,.73],['L',-1.8,.15],['L',-1.32,.62],['L',-.1,-.4],['Z']]],
  rings:[[['M',.35,-1.25],['C',-.55,-2.1,-2.38,-1.65,-2.85,-.37],['C',-3.49,1.37,-1.47,2.55,-.12,1.77],['C',.96,1.14,1.18,-.34,.35,-1.25],['Z']],
    [['M',-.45,1.22],['C',.3,2.13,2.02,2.09,2.71,1.07],['C',3.62,-.28,2.69,-1.98,1.25,-2.01],['C',.16,-2.04,-.76,-1.2,-.81,-.19]]],
  baby:[[['M',-.8,-2.7],['L',2.24,-2.7],['L',2.14,-.6],['C',2.09,.36,1.47,.73,.77,1.24],['L',-.64,2.31],['C',-1.63,3.07,-2.9,2.59,-2.9,1.75],['C',-2.92,1.23,-2.54,.87,-2.07,.54],['L',-1.2,-.17],['L',-.8,-2.7],['Z'],['M',-.98,-1.44],['L',2.12,-1.44],['M',-.02,-2.65],['L',-.12,-1.5],['M',.76,-2.65],['L',.65,-1.5],['M',1.56,-2.65],['L',1.45,-1.5]]],
  heart:[[['M',0,2.7],['C',-.55,2.25,-3.0,.38,-3,-1],['C',-3,-2.48,-1.19,-3.03,0,-1.65],['C',1.17,-3.03,3,-2.48,3,-1],['C',3,.37,.55,2.25,0,2.7],['Z']]],
  home:[[['M',-3.05,-.28],['L',0,-2.84],['L',3.05,-.28],['M',-2.19,-.81],['L',-2.19,2.4],['L',2.18,2.4],['L',2.18,-.81],['M',-.68,2.4],['L',-.68,.29],['L',.68,.29],['L',.68,2.4]]],
  star:[[['M',0,-2.87],['L',.82,-.89],['L',2.99,-.75],['L',1.33,.63],['L',1.83,2.68],['L',0,1.53],['L',-1.83,2.68],['L',-1.33,.63],['L',-2.99,-.75],['L',-.82,-.89],['Z']]],
  paw:[[['M',-1.95,1.34],['C',-1.87,.48,-.87,-.57,0,-.55],['C',.92,-.57,1.88,.5,1.95,1.34],['C',2.03,2.13,1.3,2.42,.65,2.22],['C',.28,2.11,-.28,2.11,-.65,2.22],['C',-1.3,2.42,-2.03,2.13,-1.95,1.34],['Z']]],
  leaf:[[['M',-2.49,2.35],['C',-.9,.53,.55,-.12,2.18,-1.85],['M',-1.82,1.55],['C',-2.9,.37,-2.12,-1.36,-.65,-1.86],['C',.48,-2.25,1.47,-2.06,2.57,-2.64],['C',2.77,-1.11,2.27,.14,1.45,.82],['C',.37,1.73,-.84,1.32,-1.82,1.55]]],
  travel:[[['M',-3,1.65],['L',-.96,-1.53],['L',.36,.1],['L',1.38,-1.38],['L',3.04,1.65],['L',-3,1.65],['Z'],['M',-1.56,-.52],['L',-.96,-.08],['L',-.48,-.62]]],
};

const circle=(cx,cy,r,fill,stroke,sw)=>({kind:'circle',cx,cy,r,fill,stroke,sw});
const line=(segs,stroke,sw)=>({kind:'path',segs,stroke,sw});
const label=(text,x,y,size,fill=P.ink,align='left',font='body')=>({kind:'text',text,x,y,size,fill,align,font});
const clean=(value)=>String(value??'').normalize('NFC').replace(/[\u0000-\u001f\u007f]+/g,' ').replace(/\s+/gu,' ').trim();
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));

function glyph(type,x,y,ink){
  const shift=(row)=>[row[0],...row.slice(1).map((v,i)=>v+(i%2?y:x))];
  const items=(marks[type]||marks.star).map((segs)=>line(segs.map(shift),ink,.38));
  if(type==='paw'){
    for(const [a,b,r] of [[-2.25,-.65,.53],[-.89,-1.91,.54],[.89,-1.91,.54],[2.25,-.65,.53]])
      items.push(circle(x+a,y+b,r,'none',ink,.37));
  }else if(type==='travel')items.push(circle(x-1.56,y-2.45,.36,ink));
  return items;
}

const approximate=(text,size,font)=>Array.from(text).length*size*(font==='sacramento'?.48:.53);
function sizeToFit(text,target,max,measure,font){
  const natural=measure(text,max,font);
  return natural>target?max*target/natural:max;
}
function wrap(text,size,width,measure){
  const lines=[];let current='';
  for(const word of text.split(' ')){
    const candidate=current?current+' '+word:word;
    if(measure(candidate,size,'body')<=width){current=candidate;continue;}
    if(current)lines.push(current);
    current='';
    for(const c of word){
      if(current&&measure(current+c,size,'body')>width){lines.push(current);current='';}
      current+=c;
    }
  }
  if(current)lines.push(current);
  return lines;
}
function fitLines(text,size,width,measure){
  let lines=wrap(text,size,width,measure);
  while(lines.length>2 && size>2.65){
    size-=.16;
    lines=wrap(text,size,width,measure);
  }
  if(lines.length>2){lines=[text];size=sizeToFit(text,width,size,measure,'body');}
  return {size,lines};
}
function dotted(items,x,y,ex,ey){
  const distance=Math.hypot(ex-x,ey-y), n=Math.floor(distance/1.65);
  if(!n)return;
  for(let i=0;i<=n;i++)items.push(circle(x+(ex-x)*i/n,y+(ey-y)*i/n,.215,P.muted));
}
function caption(items,n,index,nodes,portrait,measure){
  const text=clean(n.milestone.label)||'Nový milník', date=n.date?.label||'';
  if(portrait){
    const sign=n.side==='left'?-1:1, x=n.x+sign*10.6, align=sign<0?'right':'left';
    const width=sign<0?x-13:197-x;
    const {size,lines}=fitLines(text,nodes.length>7?4.65:5.72,width,measure);
    const length=Math.max(...lines.map((l)=>measure(l,size,'body')));
    dotted(items,n.x+sign*5.7,n.y,n.x+sign*9.3,n.y);
    items.push(label(date,x+sign*length/2,n.y-(lines.length===2?5.8:5.7),3.72,P.muted,'center'));
    for(const [i,t] of lines.entries())items.push(label(t,x,n.y+(lines.length===2?0.25:1.9)+i*size*1.04,size,P.ink,align));
  }else{
    const previous=nodes[index-2],next=nodes[index+2];
    const left=previous?(previous.x+n.x)/2+3.1:13, right=next?(next.x+n.x)/2-3.1:284;
    const width=Math.min(64,right-left);
    const x=clamp(n.x,left+width/2,right-width/2);
    const {size,lines}=fitLines(text,nodes.length>7?4.2:5.45,width,measure);
    const sign=n.side==='top'?-1:1;
    dotted(items,n.x,n.y+sign*5.7,n.x,n.y+sign*9.7);
    const first=n.y+(sign<0?-11.6-(lines.length-1)*size*1.03:20.3);
    items.push(label(date,x,first-6.1,3.57,P.muted,'center'));
    for(const [i,t] of lines.entries())items.push(label(t,x,first+i*size*1.03,size,P.ink,'center'));
  }
}
function legend(items,people,scene,measure){
  const active=new Set(scene.layout.threads.map((t)=>t.id));
  const rows=[[]];
  let total=0;
  for(const [index,person] of people.entries()){
    if(!active.has(person.id))continue;
    const value=clean(person.name)||'Člen rodiny';
    const length=measure(value,2.88,'body')+8;
    if(rows.at(-1).length&&total+length>scene.width-30){rows.push([]);total=0;}
    rows.at(-1).push({text:value,length,color:/^#[0-9a-f]{6}$/i.test(person.color)?person.color:PALETTE[index%PALETTE.length]});
    total+=length;
  }
  for(const [i,row] of rows.entries()){
    let x=(scene.width-row.reduce((n,r)=>n+r.length,0))/2;
    const y=(scene.layout.orientation==='portrait'?280:183)+i*5.1;
    for(const item of row){
      items.push(line([['M',x,y-.85],['L',x+3.1,y-.85]],item.color,.67));
      items.push(label(item.text,x+4.4,y,2.88,P.muted));x+=item.length;
    }
  }
}
export function posterScene(model,layout,measure=approximate){
  const {width,height,nodes,threads}=layout, portrait=layout.orientation==='portrait';
  const base=[{kind:'rect',x:8,y:8,w:width-16,h:height-16,fill:P.paper}];
  const title=clean(model.title)||DEFAULT_TITLE, subtitle=clean(model.subtitle);
  const titleSize=sizeToFit(title,width-36,portrait?19:22,measure,'sacramento');
  base.push(label(title,width/2,portrait?32:34,titleSize,P.ink,'center','sacramento'));
  if(subtitle)base.push(label(subtitle.toLocaleUpperCase('cs-CZ'),width/2,portrait?42:45,
    sizeToFit(subtitle.toLocaleUpperCase('cs-CZ'),width-38,3.35,measure,'body'),P.muted,'center'));
  for(const thread of threads)base.push(line(thread.segs,thread.color,.7));
  for(const [i,n] of nodes.entries()){
    const last=nodes[i-1];
    if(last&&Math.hypot(n.x-last.x,n.y-last.y)>25)
      base.push(circle((n.x+last.x)/2,(n.y+last.y)/2,.81,P.muted,P.paper,.36));
    caption(base,n,i,nodes,portrait,measure);
  }
  const scene={width,height,layout,base,controls:[]};
  legend(base,model.people,scene,measure);
  for(const [i,n] of nodes.entries()){
    const olive=i%2===0;
    scene.controls.push({id:n.id,x:n.x,y:n.y,ariaLabel:[n.date?.label,clean(n.milestone.label)].filter(Boolean).join(', '),
      items:[circle(n.x,n.y,4.52,olive?P.olive:P.paper,olive?P.paper:P.ink,olive?.46:.34),
        ...glyph(n.milestone.type,n.x,n.y,olive?P.paper:P.ink)]});
  }
  scene.items=[...base,...scene.controls.flatMap((c)=>c.items)];
  return scene;
}

export const escapeSvg=(v)=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const n=(x)=>Number(Number(x).toFixed(3));
export function renderPosterItems(items){
  return items.map((i)=>{
    const paint=' fill="'+(i.fill||'none')+'"'+(i.stroke?' stroke="'+i.stroke+'" stroke-width="'+n(i.sw??.3)+'" stroke-linecap="round" stroke-linejoin="round"':'');
    if(i.kind==='path')return '<path d="'+i.segs.map(([op,...coords])=>op+coords.map(n).join(' ')).join(' ')+'"'+paint+'/>';
    if(i.kind==='circle')return '<circle cx="'+n(i.cx)+'" cy="'+n(i.cy)+'" r="'+n(i.r)+'"'+paint+'/>';
    if(i.kind==='rect')return '<rect x="'+n(i.x)+'" y="'+n(i.y)+'" width="'+n(i.w)+'" height="'+n(i.h)+'"'+(i.rx?' rx="'+n(i.rx)+'"':'')+paint+'/>';
    const anchor=i.align==='center'?'middle':i.align==='right'?'end':'start';
    return '<text x="'+n(i.x)+'" y="'+n(i.y)+'" text-anchor="'+anchor+'" font-family="'+(i.font==='sacramento'?'Sacramento':'TimelineBody')+'" font-size="'+n(i.size)+'"'+paint+'>'+escapeSvg(i.text)+'</text>';
  }).join('');
}
