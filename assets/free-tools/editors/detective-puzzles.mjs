import {contour, ellipse, scaled, shape, softRect, stroke, twinkle} from './detective-art.mjs';

export const SCENE = Object.freeze({width:184, height:92});
export const MAZE_PASSAGE_MM = 9.2;
const room = (g,p) => softRect(g,0,0,184,92,5,p.cream,null);
const EVIDENCE_SLOTS=Object.freeze([[45,43,39],[90,41,40],[136,40,41]]);

// Wet slipper marks. The paired prints stay together and curve into a single hiding spot.
export function nightTrail(correct){
  const [x,,side]=EVIDENCE_SLOTS[correct], end=[x+side*.42,75];
  const a=[13,77], b=[end[0]*.37,90], c=[end[0]-15,93];
  const count=Math.ceil((end[0]-a[0])/7.8)+2;
  const point=(t)=>a.map((v,i)=>(1-t)**3*v+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t*t*t*end[i]);
  return Array.from({length:count},(_,i)=>{
    const t=i/(count-1), [u,v]=point(t);
    const [left,below]=point(Math.max(0,t-.005));
    const [right,above]=point(Math.min(1,t+.005));
    const angle=Math.atan2(above-below,right-left);
    const shift=i%2?2:-2;
    return [u-shift*Math.sin(angle),v+shift*Math.cos(angle),angle];
  });
}
function bootPrint(g,x,y,angle,p){
  const c=Math.cos(angle),s=Math.sin(angle), at=(u,v)=>[x+u*c-v*s,y+u*s+v*c];
  contour(g,[[-3.4,-1.7],[-2.4,-2.05],[-.8,-1.8],[-.8,1.77],[-2.6,1.8],[-3.4,1.25]].map(q=>at(...q)),p.ink,null);
  contour(g,[[.02,-1.8],[1.55,-2.12],[3.26,-1.62],[3.82,-.6],[3.66,1.1],[2.46,2],[0.44,1.73]].map(q=>at(...q)),p.ink,null);
  g.line(...at(1.3,-1.5),...at(1.65,1.48),p.paper,.44);
  g.line(...at(2.42,-1.4),...at(2.78,1.23),p.paper,.44);
}

function evidence(g,{choices,correct},p){
  room(g,p);
  softRect(g,1,1,182,89.8,5,p.lilac,null);
  g.atmosphere(2.5,2.5,179,87);
  for(const [x,y,angle] of nightTrail(correct))bootPrint(g,x,y,angle,p);
  for(const [i,[x,y,size]] of EVIDENCE_SLOTS.entries())g.object(choices[i],x,y,size);
}

export const FLASHLIGHT_POSE=Object.freeze({x:4,y:34,w:49,h:22,lens:[51.5,42.4]});
function shadow(g,{choices,target},p){
  softRect(g,0,0,184,92,5,p.night,null);
  // A wall starts beyond the paw. The cone has its point exactly at the glass;
  // the silhouette and the soft bright pool are on the vertical surface.
  softRect(g,54,4.5,125,55,2.8,p.dusk,p.outline,.63);
  g.line(59,55,175,55,p.outline,.6);
  g.line(61,56.6,171,56.6,p.muted,.55);
  const lens=FLASHLIGHT_POSE.lens;
  contour(g,[lens,[120,11],[153,6.6],[172,12],[176,42],[156,54],[114,50]],p.sand,null);
  ellipse(g,147,30.5,27.8,21.5,p.cream,null);
  g.object(target,123,7.5,45,true);
  g.flashlight(FLASHLIGHT_POSE.x,FLASHLIGHT_POSE.y,FLASHLIGHT_POSE.w,FLASHLIGHT_POSE.h);
  for(const [i,x] of [48,97,145].entries())g.object(choices[i],x,51,36);
  g.line(11,83,175,83,p.outline,.85);
  softRect(g,8,84,169,5,1.9,p.dusk,null);
}

export const MAZE_TRUNK = Object.freeze([[0,2],[1,2],[2,2]]);
export const MAZE_BRANCHES = Object.freeze([
  [[2,2],[2,1],[3,1],[3,0],[4,0],[5,0],[5,1],[6,1],[6,2],[7,2],[7,1],[8,1],[8,0],[9,0]],
  [[2,2],[3,2],[3,3],[4,3],[4,2],[5,2],[5,3],[6,3],[7,3],[8,3],[8,2],[9,2]],
  [[2,2],[2,3],[2,4],[1,4],[1,5],[2,5],[3,5],[3,4],[4,4],[4,5],[5,5],[6,5],[6,4],[7,4],[7,5],[8,5],[9,5]],
]);
export const MAZE_SPURS = Object.freeze([
  [[1,2],[1,1],[1,0],[2,0]],
  [[6,1],[6,0],[7,0]],
  [[8,3],[8,4],[9,4]],
  [[1,4],[0,4],[0,3]],
]);
const mazePosition=([a,b])=>[25+13*a,13+13*b];

function guideMouse(g,x,y,p){
  const d=scaled(g,x,y,.26), o=p.outline;
  ellipse(d,22,22,15,18,p.sand,o,2.6);
  ellipse(d,52,22,14,18,p.sand,o,2.6);
  ellipse(d,36,46,26,23,p.rose,o,2.6);
  ellipse(d,50,51,15,9,p.cream,null);
  d.circle(45,42,3.2,p.ink); d.circle(62,50,3.6,p.ink);
  d.line(51,57,58,56,p.ink,1.6);
  d.line(50,49,72,45,p.outline,1.25);d.line(51,53,70,57,p.outline,1.25);
  contour(d,[[16,24],[21,11],[47,13],[53,24],[58,30],[11,29]],p.plum,o,2.5);
  d.line(35,68,29,79,o,4.4);d.line(46,68,58,75,o,4.4);
  ellipse(d,66,70,10,10,p.sky,o,3);
  d.line(61,76,53,85,o,3.4);
}

export function mazePaths(correct){
  const entry=[[16.2,39],...MAZE_TRUNK.map(mazePosition)];
  const forks=MAZE_BRANCHES.map((branch,i)=>{
    const line=branch.map(mazePosition);
    if(i===correct)line.push([152,line.at(-1)[1]]);
    return line;
  });
  const spurs=MAZE_SPURS.map((branch)=>branch.map(mazePosition));
  return {entry,forks,spurs,exit:forks[correct].at(-1)};
}

function maze(g,card,p){
  room(g,p);
  softRect(g,16,4,135,84,5,p.mint,null);
  for(const [a,b,r] of [[8,15,2.5],[163,14,2],[171,68,2.6],[8,74,2]])twinkle(g,a,b,r,p);
  const {entry,forks,spurs,exit}=mazePaths(card.correct);
  // Render one maze. Adjacent walls are separated by an intentional >2 mm gutter.
  for(const points of [entry,...forks,...spurs])stroke(g,points,p.outline,MAZE_PASSAGE_MM+1.6);
  for(const points of [entry,...forks,...spurs])stroke(g,points,p.paper,MAZE_PASSAGE_MM);
  guideMouse(g,2,29,p);
  stroke(g,[[20,39],[26,39]],p.outline,.66);
  stroke(g,[[23,36.8],[26,39],[23,41.2]],p.outline,.66);
  g.object(card.target,151,exit[1]-14.5,29.5);
}

// Nine squares across and down. Light guidance dots are not part of the silhouette.
export const COLOR_MASKS = Object.freeze({
  sofa:['.........','..#####..','..#####..','.#######.','#########','#########','.#######.','..#...#..','.........'],
  toy:['.#.....#.','###...###','.#######.','..#####..','..#####..','...###...','..#####..','.##...##.','.........'],
  chair:['.........','..##.....','..##.....','..##.....','..#####..','..######.','..##..##.','..#....#.','.........'],
  pillow:['.........','.#.....#.','.#######.','..#####..','..#####..','..#####..','.#######.','.#.....#.','.........'],
  shoe:['.........','.##......','.###.....','.####....','.#####...','.########','..#######','...#####.','.........'],
  book:['.........','.........','.###.###.','####.####','####.####','#########','#########','.#..#..#.','.........'],
  towel:['.........','#########','..#####..','..#####..','..#####..','..#.#.#..','..#####..','..#.#.#..','.........'],
  bag:['...###...','..##.##..','..#####..','.#######.','.#######.','.#######.','.#######.','..#####..','.........'],
  armchair:['.........','...###...','..#####..','..#####..','.#######.','.#######.','.#######.','..#...#..','.........'],
  box:['.........','.##...##.','#########','##.###.##','..#####..','..#####..','..#####..','...###...','.........'],
});

function paw(g,x,y,w,p){
  const d=scaled(g,x,y,w/10);
  for(const [a,b,r] of [[2.3,3.8,1],[4.0,2.3,1],[6.0,2.3,1],[7.8,3.8,1]])d.circle(a,b,r,p.ink);
  ellipse(d,5.05,6.6,2.2,1.8,p.ink,null);
}

function pencil(g,x,y,scale,p){
  const d=scaled(g,x,y,scale);
  contour(d,[[0,32],[32,0],[41,9],[10,40],[0,43]],p.sand,p.outline,.85);
  contour(d,[[29,3],[33,-1],[42,8],[38,12]],p.coral,p.outline,.8);
  contour(d,[[0,37],[5,41],[0,43]],p.ink,null);
  d.line(8,33,34,7,p.berry,.8);
}

function coloring(g,card,p){
  room(g,p);
  softRect(g,5,9,79,74,4,p.lilac,null);
  // A worked example, purely pictorial: paw on the left, shaded square on the right.
  softRect(g,12,44,23,23,2.5,p.paper,p.outline,.6);
  paw(g,17,49,13,p);
  stroke(g,[[38,55.5],[52,55.5]],p.outline,1.1);
  stroke(g,[[48,52],[52,55.5],[48,59]],p.outline,1.1);
  softRect(g,55,44,23,23,2.5,p.paper,p.outline,.6);
  for(let n=0;n<12;n++){
    const a=55.8+1.8*n;
    g.line(a,65.8,Math.min(76.8,a+10),Math.max(46.1,65.8-1.6*(76.8-a)),p.ink,.65);
  }
  pencil(g,40,14,.62,p);
  g.circle(67,72,1.25,p.berry);g.circle(22,74,1,p.berry);
  const ox=96,oy=7.6,cell=8.5;
  g.rect(ox,oy,9*cell,9*cell,p.paper);
  for(let i=0;i<=9;i++){
    const w=i===0||i===9?.58:.25;
    g.line(ox+i*cell,oy,ox+i*cell,oy+9*cell,p.outline,w);
    g.line(ox,oy+i*cell,ox+9*cell,oy+i*cell,p.outline,w);
  }
  for(const [row,line] of COLOR_MASKS[card.target].entries()){
    for(const [col,mark] of [...line].entries()){
      if(mark==='#')paw(g,ox+col*cell+1.65,oy+row*cell+1.65,5.2,p);
      else g.circle(ox+(col+.5)*cell,oy+(row+.5)*cell,.28,p.plum);
    }
  }
}

export const KEYS = Object.freeze([
  [[0,1],[11,1],[11,8],[35,8],[35,23],[28,23],[28,16],[22,16],[22,24],[16,24],[16,14],[11,14],[11,21],[0,21]],
  [[0,1],[11,1],[11,8],[35,8],[35,16],[29,16],[29,25],[21,25],[21,18],[15,18],[15,14],[11,14],[11,21],[0,21]],
  [[0,1],[11,1],[11,8],[35,8],[35,24],[27,17],[19,24],[16,17],[11,14],[11,21],[0,21]],
]);

function keyOutline(g,x,y,i,color,outline,w=.7){
  contour(g,KEYS[i].map(([a,b])=>[x+a,y+b]),color,outline,w);
}

function scissors(g,x,y,p){
  const d=scaled(g,x,y,.42);
  ellipse(d,10,6.3,7,5.5,p.paper,p.outline,2);
  ellipse(d,10,23.2,7,5.5,p.paper,p.outline,2);
  stroke(d,[[15,10],[40,24]],p.outline,2.8);
  stroke(d,[[15,20],[40,6]],p.outline,2.8);
  d.circle(24,15,2.1,p.coral);
}

function key(g,card,p){
  room(g,p);
  softRect(g,4,9,50,73,4,p.mint,null);
  g.line(56,12,56,80,p.pine,.35);
  keyOutline(g,12,43,card.correct,p.coral,p.ink,.85);
  g.circle(17.6,50.9,1.7,p.paper);
  g.line(27,54,44,54,p.berry,.6);
  scissors(g,9,28,p);
  // The three silhouettes are the exact size of the loose cut-out.
  for(const [i,x] of [61,101,141].entries()){
    const top=[29,24,31][i];
    softRect(g,x+10,top-12,16,17,7,p.sand,p.outline,.65);
    softRect(g,x-1,top+1,37.5,46,3.7,[p.rose,p.sky,p.lilac][i],p.outline,.65);
    keyOutline(g,x+0.25,top+19,i,p.paper,p.ink,.8);
    g.object(card.choices[i],x+4,top-7,28);
  }
}

export const ADDRESS_FOLD=Object.freeze({top:32.5,crease:47.5,bottom:62.5,spriteX:110,spriteSide:57});
function arrow(g,x,y,ex,ey,p,w=.9){
  const a=Math.atan2(ey-y,ex-x), h=3, c=Math.cos(a), s=Math.sin(a);
  stroke(g,[[x,y],[ex,ey]],p.outline,w);
  stroke(g,[[ex-h*c+2*s,ey-h*s-2*c],[ex,ey],[ex-h*c-2*s,ey-h*s+2*c]],p.outline,w);
}

function foldedExample(g,p){
  softRect(g,5,13,72,65,4,p.paper,p.outline,.48);
  const cx=25, top=30, bottom=57, radius=8;
  const half=(c,y,sign)=>Array.from({length:15},(_,j)=>[c+radius*Math.cos(j*Math.PI/14),y+sign*radius*Math.sin(j*Math.PI/14)]);
  contour(g,half(cx,top,-1),p.coral,p.outline,.57);
  contour(g,half(cx,bottom,1),p.coral,p.outline,.57);
  for(const y of [top,bottom])g.line(12,y,36,y,p.outline,.55);
  arrow(g,39,33,39,41,p);
  arrow(g,39,54,39,46,p);
  arrow(g,46,43.5,54,43.5,p);
  g.circle(65,43.5,radius,p.outline);
  g.circle(65,43.5,radius-.6,p.coral);
  g.line(61.5,43.5,68.5,43.5,p.paper,.7);
}

function fold(g,card,p){
  const {top,crease,bottom,spriteX,spriteSide}=ADDRESS_FOLD;
  room(g,p);
  softRect(g,2.5,2.5,179,87,5,p.sky,null);
  foldedExample(g,p);

  // The actual address is the same painted object split at its horizontal midpoint.
  // Hide this 30 mm paper belt with a 15 mm reverse pleat to reunite the picture.
  softRect(g,86,3.8,93,85,3.5,p.paper,p.outline,.65);
  for(const [x,y] of [[91,8],[96,8],[167,84],[172,84]])g.circle(x,y,.8,p.berry);
  g.rect(87,top,91,bottom-top,p.lilac);
  for(let x=91;x<177;x+=5.8)g.line(x,top+.5,Math.min(x+10.5,177),bottom-.5,p.plum,.36);
  for(let x=85;x<180;x+=3.2)g.line(x,crease,Math.min(180,x+1.05),crease,p.outline,.65);
  for(const y of [top,bottom]){
    g.line(85,y,180.5,y,p.outline,.56);
    g.line(3.5,y,7.2,y,p.outline,.56);
    for(const x of [88.9,175.6])g.rect(x-1.6,y-1.35,3.2,2.7,p.outline);
  }
  g.objectPart(card.target,spriteX,top-spriteSide/2,spriteSide,0);
  g.objectPart(card.target,spriteX,bottom,spriteSide,1);
  arrow(g,102.8,top+3,102.8,crease-3,p);
  arrow(g,102.8,bottom-3,102.8,crease+3,p);
  arrow(g,164,top+3,164,crease-3,p);
  arrow(g,164,bottom-3,164,crease+3,p);
}

const mechanics={evidence,shadow,maze,coloring,key,fold};

/** Same illustrated surface in the playable PDF and the spoiler-free demo. */
export function drawClue(native,card,p,x=0,y=0,s=1){
  const draw=mechanics[card.kind];
  if(!draw)throw new RangeError('clue_kind');
  const g=scaled(native,x,y,s);
  g.object=(id,a,b,side,shadow=false)=>native.object(id,x+a*s,y+b*s,side*s,shadow);
  g.atmosphere=(a,b,w,h)=>native.atmosphere(x+a*s,y+b*s,w*s,h*s);
  g.flashlight=(a,b,w,h)=>native.flashlight(x+a*s,y+b*s,w*s,h*s);
  g.objectPart=(id,a,b,side,half)=>native.objectPart(id,x+a*s,y+b*s,side*s,half);
  draw(g,card,p);
}
