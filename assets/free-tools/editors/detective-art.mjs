/* Original illustrations, drawn in vector for the sample, preview and PDF. No pixels or fonts required for clues. */
export const PALETTES = Object.freeze({
  color: {ink:'#292333', muted:'#5b4f61', outline:'#443449', paper:'#ffffff',
    cream:'#fbf2df', sand:'#f4d18c', amber:'#eeb464', coral:'#e88870', rose:'#f4d2c8', berry:'#a45058',
    mint:'#c7e4d7', teal:'#77ad9b', pine:'#3e7669', sky:'#b8d2dc', blue:'#7091ae',
    lilac:'#d9cde8', plum:'#8273a4', night:'#332d4b', dusk:'#594969', stars:'#f8da9c'},
  ink: {ink:'#222222', muted:'#444444', outline:'#343434', paper:'#ffffff',
    cream:'#f7f7f7', sand:'#eeeeee', amber:'#dedede', coral:'#dadada', rose:'#efefef', berry:'#555555',
    mint:'#f1f1f1', teal:'#cecece', pine:'#555555', sky:'#eeeeee', blue:'#a8a8a8',
    lilac:'#e5e5e5', plum:'#999999', night:'#ededed', dusk:'#d0d0d0', stars:'#ffffff'},
});

export function scaled(g, x, y, s) {
  return {
    rect(a,b,w,h,c) { g.rect(x+a*s, y+b*s, w*s, h*s, c); },
    circle(a,b,r,c) { g.circle(x+a*s, y+b*s, r*s, c); },
    line(a,b,aa,bb,c,w=1) { g.line(x+a*s,y+b*s,x+aa*s,y+bb*s,c,w*s); },
    polygon(points,c) { g.polygon(points.map(([a,b]) => [x+a*s,y+b*s]),c); },
  };
}

function curve(start, commands) {
  const points = [start];
  for (const command of commands) {
    if (command.length === 2) {
      points.push(command);
      continue;
    }
    const [x0, y0] = points.at(-1), [x1,y1,x2,y2,x3,y3] = command;
    for (let i=1;i<=10;i++) {
      const t=i/10, u=1-t;
      points.push([u**3*x0+3*u*u*t*x1+3*u*t*t*x2+t**3*x3, u**3*y0+3*u*u*t*y1+3*u*t*t*y2+t**3*y3]);
    }
  }
  return points;
}

export function stroke(g, points, color, weight) {
  for (let i=1;i<points.length;i++) g.line(...points[i-1],...points[i],color,weight);
  for (const [x,y] of points) g.circle(x,y,weight/2,color);
}

function contour(g, points, color, outline, weight=2.2) {
  if (color) g.polygon(points, color);
  if (outline) stroke(g,[...points,points[0]],outline,weight);
}

function shape(g, start, commands, color, outline, weight) {
  contour(g,curve(start,commands),color,outline,weight);
}

function brush(g, start, commands, color, weight=2) {
  stroke(g,curve(start,commands),color,weight);
}

function ellipse(g, cx, cy, rx, ry, fill, outline, weight=2.2) {
  const points=Array.from({length:32},(_,i)=>[cx+rx*Math.cos(i*Math.PI/16), cy+ry*Math.sin(i*Math.PI/16)]);
  contour(g, points, fill, outline, weight);
}

export function softRect(g, x,y,w,h,r,fill,outline,strokeWidth=0.4) {
  const pts=[];
  for(const [cx,cy,a] of [[x+w-r,y+r,-Math.PI/2],[x+w-r,y+h-r,0],[x+r,y+h-r,Math.PI/2],[x+r,y+r,Math.PI]]) {
    for(let i=0;i<=7;i++){const t=a+i*Math.PI/14;pts.push([cx+r*Math.cos(t),cy+r*Math.sin(t)]);}
  }
  contour(g,pts,fill,outline,strokeWidth);
}

/** Uniform silhouette and restrained, illustrated color share exactly the same outside edges. */
export function objectIcon(native, id, x, y, size, p, shadow=false) {
  const g=scaled(native,x,y,size/100), o=shadow ? null:p.outline;
  const f=(c)=>shadow?p.ink:c;
  const sk=(start,d,fill,w)=>shape(g,start,d,f(fill),o,w);
  const poly=(a,c,w)=>contour(g,a,f(c),o,w);
  const orb=(x,y,r,f1,b)=>ellipse(g,x,y,r,b??r,f(f1),o);
  const detail=(a,c=p.outline,w=2)=>{if(!shadow)stroke(g,a,c,w);};
  const ink=c=>shadow?p.ink:c;
  if (!shadow) ellipse(g,50,87,38,5,p.cream,null);
  switch(id) {
    case 'sofa':
      for(const a of [23,72])poly([[a,67],[a+8,68],[a+6,84],[a-1,84]],p.berry);
      sk([19,60],[[19,52],[18,25,24,21,35,22],[68,21],[80,21,82,27,82,39],[81,62]],p.rose);
      sk([13,49],[[21,44,28,47,29,60],[71,60],[71,47,80,44,88,49],[93,56,89,61,86,65],[86,75],[15,75],[15,65],[10,62,7,55,13,49]],p.coral);
      detail([[17,67],[84,67]]);detail([[50,25],[50,55]]);
      break;
    case 'toy':
      orb(29,25,10,p.amber);orb(71,25,10,p.amber);
      orb(24,62,11,p.amber,10);orb(76,62,11,p.amber,10);
      orb(50,65,21,p.amber,17);orb(36,78,11,p.rose,9);orb(64,78,11,p.rose,9);
      orb(50,43,24,p.amber,20);
      if(!shadow){ellipse(g,50,51,13,8,p.cream,o,1.3);g.circle(42,40,2.4,p.ink);g.circle(58,40,2.4,p.ink);g.circle(50,49,2.6,p.ink);
        detail([[48,53],[50,55],[53,53]],p.ink,1.4);g.circle(50,68,4,p.rose);}
      break;
    case 'chair':
      poly([[28,48],[36,49],[34,85],[27,85]],p.berry);poly([[66,53],[73,54],[70,85],[64,85]],p.berry);
      poly([[25,19],[32,19],[36,61],[29,61]],p.amber);
      sk([25,22],[[22,17,25,14,30,14],[57,14],[61,14,62,17,62,22],[61,40],[29,40]],p.teal);
      poly([[29,55],[60,53],[80,63],[77,71],[34,71],[24,64]],p.teal);
      detail([[35,30],[54,30]],p.pine,2.5);
      break;
    case 'pillow':
      sk([19,27],[[28,31,34,22,47,24],[63,25,73,30,83,27],[80,37,87,49,84,60],
        [79,69,87,75,82,79],[75,78,65,82,49,80],[33,80,25,76,15,79],
        [20,65,10,57,15,45],[20,35,13,30,19,27]],p.lilac);
      detail([[24,42],[30,45],[31,51]]);detail([[67,66],[74,61],[74,53]]);
      if(!shadow){g.circle(43,54,2.3,p.plum);g.circle(52,54,2.3,p.plum);g.circle(61,54,2.3,p.plum);}
      break;
    case 'shoe':
      sk([17,35],[[25,31,33,36,39,45],[42,50,47,52,54,52],[61,54,65,64,76,64],
        [87,66,90,68,90,73],[89,80,82,81,75,80],[22,76],[15,75,11,72,12,65],
        [17,53,12,45,17,35]],p.sky);
      detail([[16,65],[40,70],[85,74]],p.outline,2.5);
      detail([[42,48],[40,57],[50,52],[49,61],[59,56],[57,65]],p.pine,2.3);
      if(!shadow)poly([[20,38],[31,38],[39,48],[28,50]],p.cream,1.3);
      break;
    case 'book':
      sk([12,25],[[33,25,44,23,50,34],[58,23,67,25,87,25],[89,71],[65,72,54,73,50,80],
        [44,73,35,70,12,72],[12,25]],p.mint);
      if(!shadow){
        sk([16,29],[[31,27,42,28,50,37],[59,28,73,27,83,29],[83,65],[65,64,55,66,50,73],
          [44,67,36,64,16,66],[16,29]],p.paper,1.3);
        detail([[50,38],[50,72]]);
        for(const y1 of [43,50,57]){detail([[23,y1-1],[36,y1],[42,y1+2]],p.pine,1.15);detail([[57,y1+2],[64,y1],[76,y1-1]],p.pine,1.15);}
      }
      break;
    case 'towel':
      poly([[17,43],[64,25],[84,38],[84,70],[33,83],[13,68],[13,51]],p.sand);
      if(!shadow){poly([[15,51],[66,34],[80,43],[32,61]],p.cream,1.7);
        detail([[33,62],[33,82]]);detail([[40,67],[78,56]],p.berry,2);detail([[40,73],[78,62]],p.berry,1.5);
        for(let i=0;i<5;i++) detail([[16+i*3,67+i*2],[15+i*3,72+i*2]],p.berry,1.2);}
      break;
    case 'bag':
      sk([37,21],[[37,10,62,9,65,22],[62,29],[40,29]],p.amber);
      sk([22,76],[[20,65],[23,35,30,23,49,24],[68,22,76,34,79,63],
        [81,73,80,83,72,84],[32,85],[24,85,22,82,22,76]],p.coral);
      if(!shadow){softRect(g,32,55,37,23,5,p.rose,p.outline,2);
        detail([[36,61],[66,61]]);detail([[38,35],[62,35]],p.berry,1.7);detail([[38,61],[38,66]],p.outline,2.6);}
      break;
    case 'hat':
      orb(51,19,8,p.berry);
      sk([22,59],[[22,36,35,24,51,25],[69,25,77,37,78,59],[78,61],[23,61]],p.plum);
      sk([16,59],[[36,58],[67,58],[83,59],[85,64],[81,76],[19,76],[15,65]],p.lilac);
      if(!shadow){for(const a of [27,38,50,62,73])detail([[a,63],[a,72]],p.outline,1.8);
        detail([[35,49],[39,44],[44,50],[49,44],[54,50],[59,44],[64,49]],p.paper,2);}
      break;
    case 'box':
      poly([[13,40],[33,30],[74,30],[89,41],[80,76],[26,80],[15,67]],p.amber);
      poly([[55,32],[56,20],[64,17],[72,21],[72,33]],p.sky);
      orb(41,31,9,p.teal);
      poly([[14,40],[45,50],[91,41],[85,74],[45,86],[23,77]],p.sand);
      if(!shadow){detail([[45,50],[45,84]]);softRect(g,56,58,18,8,2,p.cream,p.outline,1.4);
        detail([[19,53],[36,60]],p.berry,1.8);}
      break;
    default:
      throw new RangeError('object_icon');
  }
}

export function footprint(native, type, x,y,size,p) {
  const g=scaled(native,x,y,size/100), o=p.ink;
  if(type==='stripe'){
    shape(g,[34,80],[[23,74,25,61,33,53],[38,49,43,50,51,54],
      [56,58,58,73,51,82],[47,86,38,85,34,80]],p.cream,o,4.2);
    shape(g,[35,42],[[27,30,33,14,47,9],[65,1,77,13,75,27],[73,44,58,54,44,49],[39,47,36,45,35,42]],p.coral,o,4.2);
    for(const [a,b,x,y] of [[36,24,60,15],[36,32,69,21],[40,40,70,29],[45,46,65,39]])g.line(a,b,x,y,o,4);
    g.line(33,69,51,63,o,3.8);
  } else if(type==='paw'){
    for(const [a,b] of [[26,29],[43,18],[60,20],[75,32]])ellipse(g,a,b,7,11,p.cream,o,3.6);
    shape(g,[27,59],[[32,49,43,42,51,42],[64,46,76,57,74,69],[71,80,59,76,50,74],[38,76,26,82,25,71],[23,67,24,62,27,59]],p.lilac,o,4);
  } else if(type==='bird'){
    stroke(g,[[50,77],[46,39],[28,20]],o,6.5);stroke(g,[[46,39],[48,11]],o,6.5);
    stroke(g,[[46,40],[72,24]],o,6.5);stroke(g,[[47,61],[63,70]],o,5);
  }
}

export function teamMark(g,id,x,y,size,p) {
  const d=scaled(g,x,y,size/100), o=p.outline;
  d.circle(50,50,45,p.cream);
  if(id==='star'){
    const a=Array.from({length:10},(_,i)=>[50+(i%2?15:32)*Math.cos(i*Math.PI/5-Math.PI/2),
      50+(i%2?15:32)*Math.sin(i*Math.PI/5-Math.PI/2)]);
    contour(d,a,p.sand,o,4);
  }else if(id==='moon'){
    shape(d,[54,21],[[40,25,35,44,43,57],[52,70,70,67,78,53],[77,74,58,86,40,76],
      [22,68,17,50,24,35],[29,25,42,17,54,21]],p.sky,o,4);
  }else if(id==='diamond'){
    contour(d,[[50,17],[82,50],[50,82],[18,50]],p.coral,o,4);
    d.line(36,50,64,50,o,3);
  }else{
    shape(d,[50,19],[[59,34,75,48,75,62],[74,78,60,83,50,82],[34,82,23,73,25,61],
      [26,46,39,34,50,19]],p.mint,o,4);
  }
}

export function caseMark(g,id,x,y,size,p) {
  const d=scaled(g,x,y,size/100);
  if(id==='sole') footprint(d,'stripe',4,4,91,p);
  else if(id==='lamp'){
    contour(d,[[25,27],[75,27],[64,60],[36,60]],p.sand,p.outline,4);
    stroke(d,[[50,60],[50,76],[34,84],[66,84]],p.outline,4);
    d.line(44,40,56,40,p.berry,3.5);
  }else if(id==='thread'){
    contour(d,[[32,30],[68,36],[59,70],[24,64]],p.teal,p.outline,4);
    for(const [a,b,c,e] of [[29,40,66,46],[28,49,64,54],[26,57,62,62]])d.line(a,b,c,e,p.outline,3);
    brush(d,[62,62],[[80,54,88,62,74,78]],p.outline,3);
  }else{
    softRect(d,15,25,70,52,6,p.rose,p.outline,4);
    stroke(d,[[17,30],[50,56],[83,30]],p.outline,4);
    d.circle(50,56,5,p.coral);
  }
}

function twinkle(g,x,y,r,p) {
  contour(g,[[x,y-r],[x+r/4,y-r/4],[x+r,y],[x+r/4,y+r/4],
    [x,y+r],[x-r/4,y+r/4],[x-r,y],[x-r/4,y-r/4]],p.stars,null);
}

/** Bedding silhouette with no culprit; reused on the opening page only. */
export function runawayQuilt(g,x,y,width,p) {
  const d=scaled(g,x,y,width/190);
  for(const [px,py,r] of [[25,15,3],[163,10,3],[175,31,4],[33,40,2],[154,35,2],[52,11,2]])twinkle(d,px,py,r,p);
  const o=p.outline;
  softRect(d,85,6,40,29,4,p.cream,o,1.5);
  stroke(d,[[85,10],[104,23],[124,10]],o,1.3);
  d.circle(104,22,3.5,p.coral);
  for(const [i,px] of [41,58,76,100,122,142].entries()){
    const yy=63+(i%2)*5;
    ellipse(d,px,yy,12,5,i%2?p.coral:p.sand,o,1.3);
    d.line(px-4,yy-3,px-2,yy+3,o,1);
    d.line(px+1,yy-4,px+3,yy+3,o,1);
  }
  shape(d,[29,57],[[36,50,37,31,54,24],[65,19,78,19,91,23],[114,33,129,20,141,33],
    [149,41,151,51,161,56],[152,63,134,61,124,59],[107,60,102,64,87,60],
    [75,58,67,64,53,59],[42,58,34,62,29,57]],p.teal,o,1.6);
  brush(d,[42,52],[[52,45,52,29,67,26]],p.pine,1.2);
  brush(d,[58,59],[[72,51,83,50,91,29]],p.pine,1.15);
  brush(d,[87,60],[[100,52,109,47,113,36]],p.pine,1.15);
  brush(d,[119,58],[[126,54,135,49,138,39]],p.pine,1.15);
  for(const [i,[a,b]] of [[57,42],[74,34],[89,50],[108,45],[129,43],[142,50]].entries()) {
    if(i%2)twinkle(d,a,b,3.6,p);
    else d.circle(a,b,2,p.cream);
  }
}

function cord(g,x,y,style,p){
  const paths=[
    [[x+4,y+11,x+20,y+13,x+16,y+25],[x+10,y+35,x-18,y+28,x-11,y+42],
      [x-7,y+49,x-2,y+51,x,y+54]],
    [[x-12,y+13,x-21,y+17,x-11,y+26],[x+2,y+38,x+19,y+26,x+15,y+41],
      [x+14,y+48,x+5,y+49,x,y+54]],
    [[x+17,y+14,x+17,y+21,x+6,y+26],[x-8,y+30,x-17,y+29,x-15,y+42],
      [x-14,y+47,x-9,y+49,x,y+54]],
  ];
  brush(g,[x,y],paths[style],p.outline,1.35);
}

/** Art-only puzzle area: x = 0..180, y = 0..126. The reference is not a textual instruction. */
export function puzzleArt(native,index,card,p,x=0,y=0,scale=1) {
  const g=scaled(native,x,y,scale);
  const centers=[30,90,150];
  softRect(g,0,0,180,126,6,p.cream,null);
  const tones=[p.mint,p.lilac,p.rose];
  if(index===0){
    // Evidence tag clipped to a little pin, above three lanes.
    softRect(g,60,4,60,24,3,p.paper,p.outline,0.6);
    g.circle(67,9,1.25,p.berry);g.circle(113,9,1.25,p.berry);
    footprint(g,'stripe',78,5,24,p);
    const others=['bird','paw'];
    const tracks=card.choices.map((_,i)=>i===card.correct?'stripe':others.shift());
    for(const [i,c] of centers.entries()){
      softRect(g,c-22,36,44,74,5,tones[i],null);
      for(const [j,dy] of [43,58,73].entries())footprint(g,tracks[i],c-7.5+(j%2?2:-2),dy,15,p);
      objectIcon(g,card.choices[i],c-19,87,38,p);
    }
  } else if(index===1){
    // A soft shape depicts the torch beam, but the silhouette itself is solid dark.
    contour(g,[[64,4],[116,4],[132,69],[48,69]],p.sand,null);
    softRect(g,79,4,22,9,2,p.night,null);
    objectIcon(g,card.target,64,16,52,p,true);
    for(const [i,c] of centers.entries()){
      softRect(g,c-24,76,48,45,5,tones[i],null);
      objectIcon(g,card.choices[i],c-20,78,40,p);
    }
  } else if(index===2){
    for(const [i,c] of centers.entries()){
      softRect(g,c-23,4,46,116,5,tones[i],null);
      if(i===card.correct){
        shape(g,[c-16,14],[[c-5,10,c-7,4,c+2,8],[c+7,10,c+14,4,c+16,10],
          [c+17,19,c+9,21,c+1,28],[c-8,20,c-14,24,c-16,14]],p.teal,p.outline,0.8);
        g.circle(c,17,2,p.cream);
      }else if(i===(card.correct+1)%3){
        g.circle(c,16,7,p.sand);g.circle(c,16,6,p.amber);
        for(const [dx,dy] of [[-2,-2],[2,-2],[-2,2],[2,2]])g.circle(c+dx,16+dy,0.7,p.ink);
      } else {
        caseMark(g,'thread',c-10,6,20,p);
      }
      cord(g,c,29,i,p);
      objectIcon(g,card.choices[i],c-20,82,40,p);
    }
  } else {
    // Paper assembly diagram: the four marks are sufficient, never the colors.
    const positions=[[49,10],[93,10],[49,54],[93,54]];
    const order=['thread','sole','lamp','envelope'];
    for(const [i,[a,b]] of positions.entries()){
      softRect(g,a,b,39,39,3,p.paper,p.outline,0.75);
      const left = i % 2 === 0;
      const top = i < 2;
      g.circle(a + (left ? 7 : 32), b + (top ? 7 : 32), 5.5, p.cream);
      caseMark(g,order[i],a + (left ? 2 : 27),b + (top ? 2 : 27),10,p);
      // A faint alignment cross illustrates which sheet edges touch.
      g.line(a+15,b+19.5,a+24,b+19.5,p.plum,0.38);
      g.line(a+19.5,b+15,a+19.5,b+24,p.plum,0.38);
    }
    for(const [a,b,dir] of [[25,30,1],[142,30,-1],[25,74,1],[142,74,-1]]){
      const start=a+(dir===1?0:12), end=start+dir*11;
      stroke(g,[[start,b],[end,b]],p.outline,1.1);
      stroke(g,[[end-dir*4,b-4],[end,b],[end-dir*4,b+4]],p.outline,1.1);
    }
    const q=scaled(g,74,102,0.32);
    // Closed scissors, clearly serving as a reminder to ask an adult.
    ellipse(q,24,23,10,8,p.paper,p.outline,2.8);
    ellipse(q,24,45,10,8,p.paper,p.outline,2.8);
    stroke(q,[[32,29],[66,46]],p.outline,3.4);stroke(q,[[32,39],[66,21]],p.outline,3.4);
    q.circle(42,34,2.6,p.coral);
  }
}

/** Vector clipping for the cut-outs, so four printed square edges really meet. */
function tileGraphics(g,x,y,size,offsetX,offsetY) {
  function clipped(points, color) {
    for(const [axis,edge,dir] of [[0,offsetX,1],[0,offsetX+56,-1],[1,offsetY,1],[1,offsetY+56,-1]]){
      const inside=z=>dir*(z[axis]-edge)>=0;
      const out=[];
      for(let i=0;i<points.length;i++){
        const a=points.at(i-1),b=points[i], ia=inside(a),ib=inside(b);
        if(ia!==ib){
          const t=(edge-a[axis])/(b[axis]-a[axis]);
          const hit=[a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])];
          hit[axis]=edge;out.push(hit);
        }
        if(ib)out.push(b);
      }
      points=out;
      if(points.length<3)return;
    }
    const s=size/56;
    g.polygon(points.map(([a,b])=>[x+(a-offsetX)*s,y+(b-offsetY)*s]),color);
  }
  return {
    polygon: clipped,
    rect(a,b,w,h,c){clipped([[a,b],[a+w,b],[a+w,b+h],[a,b+h]],c);},
    circle(a,b,r,c){clipped(Array.from({length:24},(_,i)=>[a+r*Math.cos(i*Math.PI/12),b+r*Math.sin(i*Math.PI/12)]),c);},
    line(a,b,aa,bb,c,w){const l=Math.hypot(aa-a,bb-b);if(!l)return;const u=(bb-b)*w/(2*l),v=(a-aa)*w/(2*l);
      clipped([[a+u,b+v],[aa+u,bb+v],[aa-u,bb-v],[a-u,b-v]],c);},
  };
}

function mailMouse(g,x,y,p,j){
  const d=scaled(g,x,y,0.54), o=p.outline;
  const coats=[p.rose,p.sand,p.sky], sleeves=[p.plum,p.teal,p.coral];
  brush(d,[-15,45],[[-33,50,-39,31,-31,30],[-24,27,-26,34,-27,34]],p.berry,2);
  softRect(d,-19,10,38,33,10,sleeves[j],o,2);
  const twoSlippers=j===1?[-11,14]:[-15,9];
  for(const a of twoSlippers){
    ellipse(d,a,45,9,4.4,p.sand,o,1.8);
    d.line(a-3,42,a-1,48,o,1); d.line(a+2,41,a+4,48,o,1);
  }
  ellipse(d,-11,-13,9,10,coats[j],o,2);
  ellipse(d,11,-14,9,10,coats[j],o,2);
  ellipse(d,-11,-12,4,5,p.coral,null);
  ellipse(d,11,-13,4,5,p.coral,null);
  ellipse(d,0,1,16,14,coats[j],o,2);
  ellipse(d,0,7,9,5,p.cream,null);
  d.circle(-6,-1,1.8,p.ink); d.circle(6,-1,1.8,p.ink);
  d.circle(0,5,2.1,p.ink);
  stroke(d,[[-2,9],[0,11],[3,9]],o,1.0);
  for(const dir of [-1,1]){
    d.line(dir*8,6,dir*22,3,o,1);d.line(dir*8,8,dir*21,10,o,1);
  }
  d.circle(-13,19,3.8,coats[j]);d.circle(13,19,3.8,coats[j]);
}

function wholeWindow(g,p){
  g.rect(0,0,112,112,p.night);
  g.rect(0,81,112,31,p.cream);
  g.line(0,84,112,84,p.plum,1);
  softRect(g,15,12,82,72,8,p.dusk,p.outline,1.2);
  softRect(g,19,16,74,63,5,p.night,null);
  for(const [a,b,r] of [[31,27,2],[43,22,1],[75,26,2],[85,32,1.3],[87,20,1.4],[24,42,1.6],[61,18,1.2]])twinkle(g,a,b,r,p);
  for(const [a,b] of [[4,96],[26,101],[39,92],[64,100],[89,97],[104,91]]){
    g.line(a,b,a+11,b,p.amber,0.8);
  }
  shape(g,[16,59],[[22,53,24,32,37,35],[49,31,53,39,62,34],[73,31,85,27,96,39],
    [102,49,96,58,102,66],[88,60,78,70,62,62],[54,59,47,70,34,64],[26,61,21,65,16,59]],p.teal,p.outline,1.5);
  for(const [a,b,c,e] of [[36,37,29,59],[51,38,48,62],[69,35,67,61],[84,34,87,62]]){
    g.line(a,b,c,e,p.pine,0.8);
  }
  for(const [a,b] of [[31,45],[46,46],[60,43],[76,42],[90,45]])twinkle(g,a,b,2.3,p);
  mailMouse(g,33,54,p,0);mailMouse(g,56,62,p,1);mailMouse(g,80,54,p,2);
  const e=scaled(g,53,68,0.45);
  softRect(e,12,9,39,26,3,p.cream,p.outline,2);
  stroke(e,[[13,13],[32,26],[50,13]],p.outline,1.6);
  e.circle(32,26,3,p.coral);
  for(const [a,b,r] of [[16,71,2],[97,73,2],[24,88,2],[91,89,2],[52,94,2]])twinkle(g,a,b,r,p);
}

export function printTile(g,x,y,size,quadrant,marker,p){
  wholeWindow(tileGraphics(g,x,y,size,(quadrant%2)*56,Math.floor(quadrant/2)*56),p);
  // Puzzle identifiers sit within the cut square and never require color.
  const mx=x+size*(quadrant%2===0 ? 0.112 : 0.888);
  const my=y+size*(quadrant<2 ? 0.112 : 0.888);
  g.circle(mx,my,size*0.077,p.paper);
  caseMark(g,marker,mx-size*0.067,my-size*0.067,size*0.134,p);
}
