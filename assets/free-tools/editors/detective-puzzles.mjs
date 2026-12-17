import {contour, ellipse, scaled, shape, softRect, stroke, twinkle} from './detective-art.mjs';

export const SCENE = Object.freeze({width:184, height:92});
export const MAZE_PASSAGE_MM = 10.4;
const room = (g,p) => softRect(g,0,0,184,92,5,p.cream,null);

function patch(g,x,y,w,p){
  const d=scaled(g,x,y,w/30);
  contour(d,[[0,1],[27,0],[30,4],[25,7],[29,11],[24,14],[27,17],[0,19]],p.rose,p.outline,1.3);
  for(const a of [5,12,19])d.line(a,2,a+1.5,16,p.ink,1.55);
  d.circle(2.4,15,1.05,p.ink);
}

function evidence(g,{choices,correct},p){
  room(g,p);
  // One continuous room: painted hallway detail, a lit floor, and three everyday objects.
  softRect(g,1,1,182,89.8,5,p.lilac,null);
  g.atmosphere(2.5,2.5,179,87);
  g.line(3,62,181,62,p.outline,.42);
  // The loose strip is magnified, and its twin is tied to one object in the room.
  g.line(25,41,38,53,p.outline,4.8);g.line(25,41,38,53,p.coral,3.1);
  ellipse(g,17.7,30,13.4,13.4,p.paper,p.outline,1.25);
  patch(g,9.3,25.5,17,p);
  // The tag is fastened to exactly one physical object, never an isolated answer column.
  for(const [i,[x,y,size]] of [[46,48,39],[92,47,39],[137,44,43]].entries()){
    g.object(choices[i],x,y,size);
    if(i===correct){
      const px=x+size*.66, py=y+size*.55;
      stroke(g,[[x+size*.63,y+size*.57],[px+.8,py+1]],p.ink,.75);
      patch(g,px,py,15,p);
    }
  }
}

function torch(g,p){
  const o=p.outline;
  shape(g,[9,38],[[12,33],[29,26],[34,24],[42,27],[47,34],[45,39],[36,42],[30,42],[15,47],[10,45],[9,38]],p.teal,o,1.1);
  contour(g,[[28,26],[37,22],[49,23],[53,37],[45,41],[36,42]],p.coral,o,1.1);
  ellipse(g,50,30,3.2,7.3,p.sand,o,1.05);
  g.line(49,25,51,34,p.paper,.8);
  softRect(g,19,35,9,3.6,1.2,p.cream,o,.55);
  g.line(13,40,16,44,p.pine,.65);
  g.line(16,39,19,43,p.pine,.65);
}

function shadow(g,{choices,target},p){
  softRect(g,0,0,184,92,5,p.night,null);
  contour(g,[[49,23],[174,6],[181,59],[52,37]],p.sand,null);
  contour(g,[[53,24],[171,9],[176,54],[55,35]],p.cream,null);
  g.line(10,79,174,79,p.outline,.85);
  softRect(g,7,82,170,7,2.4,p.dusk,null);
  for(const x of [19,164])g.line(x,82,x-1,90,p.outline,1);
  g.object(target,117,6,45,true);
  torch(g,p);
  for(const [i,x] of [47,99,145].entries())g.object(choices[i],x,48,38);
}

export const MAZE_TRUNK = Object.freeze([[0,2],[1,2],[2,2]]);
export const MAZE_BRANCHES = Object.freeze([
  [[2,2],[2,1],[3,1],[3,0],[4,0],[5,0],[5,1],[6,1],[7,1],[7,0],[8,0]],
  [[2,2],[3,2],[4,2],[4,3],[5,3],[6,3],[6,2],[7,2],[8,2]],
  [[2,2],[2,3],[2,4],[3,4],[4,4],[5,4],[6,4],[7,4],[7,3],[8,3],[8,4]],
]);
const mazePosition=([a,b])=>[30+13*a,16+15*b];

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
  const entry=[[21,46],...MAZE_TRUNK.map(mazePosition)];
  const forks=MAZE_BRANCHES.map((branch,i)=>{
    const line=branch.map(mazePosition);
    if(i===correct)line.push([152,line.at(-1)[1]]);
    return line;
  });
  return {entry,forks,exit:forks[correct].at(-1)};
}

function maze(g,card,p){
  room(g,p);
  softRect(g,23,4,126,84,5,p.mint,null);
  for(const [a,b,r] of [[10,17,3],[161,14,2],[169,71,2.7],[10,75,2]])twinkle(g,a,b,r,p);
  const {entry,forks,exit}=mazePaths(card.correct);
  // Draw all walls, then all paths. The only overlap is the real junction.
  for(const points of [entry,...forks])stroke(g,points,p.outline,MAZE_PASSAGE_MM+1.8);
  for(const points of [entry,...forks])stroke(g,points,p.paper,MAZE_PASSAGE_MM);
  guideMouse(g,3,36,p);
  stroke(g,[[23,46],[31,46]],p.outline,.75);
  stroke(g,[[27.5,43.5],[31,46],[27.5,48.5]],p.outline,.75);
  g.object(card.target,151,exit[1]-18,31);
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

function stamp(g,x,y,r,id,p){
  const base=[p.coral,p.plum,p.teal][id];
  const a=Array.from({length:16},(_,i)=>[x+r*(i%2?.94:1.04)*Math.cos(i*Math.PI/8),y+r*(i%2?.94:1.04)*Math.sin(i*Math.PI/8)]);
  contour(g,a,base,p.outline,.62);
  g.circle(x,y,r*.79,p.cream);
  if(id===0)paw(g,x-r*.62,y-r*.64,r*1.25,p);
  else if(id===1){
    const pts=Array.from({length:10},(_,i)=>[x+(i%2?.24:.58)*r*Math.cos(i*Math.PI/5-Math.PI/2),y+(i%2?.24:.58)*r*Math.sin(i*Math.PI/5-Math.PI/2)]);
    contour(g,pts,p.ink,null);
  }else{
    g.circle(x,y,r*.54,p.ink);g.circle(x+r*.16,y-r*.13,r*.47,p.cream);
  }
}

function envelope(g,x,y,w,r,i,id,p){
  const color=[p.rose,p.mint,p.lilac][i], h=27;
  softRect(g,x,y,w,h,2.5,color,p.outline,.62);
  stroke(g,[[x+1,y+2],[x+w/2,y+15],[x+w-1,y+2]],p.outline,.66);
  stamp(g,x+w/2,y+15,r,i,p);
  g.object(id,x+w-24,y+3,23);
  g.line(x+3,y+22,x+13,y+22,p.outline,.42);
}

function seal(g,card,p){
  room(g,p);
  softRect(g,2,3,179,84,5,p.rose,null);
  g.rect(3,76,177,6,p.cream);
  for(const [a,b,r] of [[13,17,1.4],[139,11,1.7],[171,26,1.2],[88,73,1.5]])twinkle(g,a,b,r,p);
  // Close-up impression from the torn envelope. Only one delivered envelope matches.
  contour(g,[[9,34],[42,28],[49,35],[46,41],[52,47],[49,56],[8,62]],p.paper,p.outline,.67);
  stamp(g,28,44,13,card.correct,p);
  for(const [i,[x,y]] of [[60,13],[121,34],[64,56]].entries()){
    envelope(g,x,y,54,6.65,i,card.choices[i],p);
  }
  stroke(g,[[117,23],[126,20],[129,21]],p.berry,.65);
  stroke(g,[[112,77],[124,74],[131,77]],p.berry,.65);
}

const mechanics={evidence,shadow,maze,coloring,key,seal};

/** Same illustrated surface in the playable PDF and the spoiler-free demo. */
export function drawClue(native,card,p,x=0,y=0,s=1){
  const draw=mechanics[card.kind];
  if(!draw)throw new RangeError('clue_kind');
  const g=scaled(native,x,y,s);
  g.object=(id,a,b,side,shadow=false)=>native.object(id,x+a*s,y+b*s,side*s,shadow);
  g.atmosphere=(a,b,w,h)=>native.atmosphere(x+a*s,y+b*s,w*s,h*s);
  draw(g,card,p);
}
