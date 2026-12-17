/* Vector components shared by the printable artwork and layout. */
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

export function contour(g, points, color, outline, weight=2.2) {
  if (color) g.polygon(points, color);
  if (outline) stroke(g,[...points,points[0]],outline,weight);
}

export function shape(g, start, commands, color, outline, weight) {
  contour(g,curve(start,commands),color,outline,weight);
}

export function brush(g, start, commands, color, weight=2) {
  stroke(g,curve(start,commands),color,weight);
}

export function ellipse(g, cx, cy, rx, ry, fill, outline, weight=2.2) {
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

export function envelopeMark(g,x,y,size,p) {
  const d=scaled(g,x,y,size/100);
  softRect(d,15,25,70,52,6,p.rose,p.outline,4);
  stroke(d,[[17,30],[50,56],[83,30]],p.outline,4);
  d.circle(50,56,5,p.coral);
}

export function twinkle(g,x,y,r,p) {
  contour(g,[[x,y-r],[x+r/4,y-r/4],[x+r,y],[x+r/4,y+r/4],
    [x,y+r],[x-r/4,y+r/4],[x-r,y],[x-r/4,y-r/4]],p.stars,null);
}
