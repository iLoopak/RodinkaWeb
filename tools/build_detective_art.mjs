/** Render spoiler-free vector marketing assets from the printable case palette. */
import {readFile, writeFile} from 'node:fs/promises';
import {PALETTES, puzzleArt, runawayQuilt, softRect} from '../assets/free-tools/editors/detective-art.mjs';

const p=PALETTES.color;
const num=(n)=>Number(n.toFixed(2));
function svg(width,height,viewWidth,viewHeight,paint){
  const paths=[];
  const g={
    rect:(x,y,w,h,c)=>paths.push(`<rect x="${num(x)}" y="${num(y)}" width="${num(w)}" height="${num(h)}" fill="${c}"/>`),
    circle:(x,y,r,c)=>paths.push(`<circle cx="${num(x)}" cy="${num(y)}" r="${num(r)}" fill="${c}"/>`),
    line:(x,y,xx,yy,c,w)=>paths.push(`<path d="M${num(x)} ${num(y)}L${num(xx)} ${num(yy)}" stroke="${c}" stroke-width="${num(w)}"/>`),
    polygon:(points,c)=>paths.push(`<polygon points="${points.map(([x,y])=>`${num(x)},${num(y)}`).join(' ')}" fill="${c}"/>`),
  };
  paint(g);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${viewWidth} ${viewHeight}">${paths.join('')}</svg>\n`;
}

function sparkle(g,x,y,w,c=p.stars){
  g.polygon([[x,y-w],[x+w/4,y-w/4],[x+w,y],[x+w/4,y+w/4],
    [x,y+w],[x-w/4,y+w/4],[x-w,y],[x-w/4,y-w/4]],c);
}
const hero=svg(620,500,200,500/3.1,(g)=>{
  g.rect(0,0,200,162,'#302942');
  g.rect(0,0,200,12,'#392f4b');
  g.polygon([[0,15],[139,6],[162,18],[162,118],[0,134]],'#50405c');
  for(const x of [6,17,75,92,109,126,143]){
    g.line(x,19-x/22,x,125-x/25,'#63516d',0.38);
    g.line(x+0.6,19-x/22,x+0.6,125-x/25,'#493951',0.33);
  }
  g.polygon([[0,123],[164,114],[200,103],[200,162],[0,162]],'#ae796d');
  g.polygon([[0,134],[166,123],[200,116],[200,162],[0,162]],'#bd8875');
  for(const [a,b,c] of [[0,134,173],[0,146,193],[0,159,200]]){
    g.line(a,b,c,b-22,'#774e55',0.65);
  }
  for(const [x,y,xx,yy] of [[27,162,100,124],[67,162,133,123],[114,162,157,120],[162,162,182,117]]){
    g.line(x,y,xx,yy,'#774e55',0.57);
  }
  g.polygon([[160,21],[195,28],[195,107],[160,119]],'#24223a');
  g.polygon([[166,29],[188,34],[188,106],[166,114]],'#392f4f');
  g.polygon([[175,39],[184,40],[184,100],[175,104]],'#57516f');
  g.polygon([[176,107],[189,105],[200,127],[173,131],[140,127]],'#ecd09a');
  g.line(158,22,157,117,'#cb9c86',1.25);
  g.line(159,22,195,28,'#ba8b83',1.05);
  softRect(g,23,22,48,54,10,'#b67f78','#2e243e',1.1);
  softRect(g,27,25,40,47,8,'#3c405d',null);
  g.circle(45,40,8.3,'#f9d992');g.circle(48,38,7.1,'#3c405d');
  for(const [x,y,w] of [[35,48,2],[57,39,2],[57,56,1.3],[38,58,1],[59,32,1.1]])sparkle(g,x,y,w);
  g.polygon([[27,65],[37,62],[44,64],[49,59],[59,64],[67,62],[67,71],[27,71]],'#555777');
  g.line(46.5,26,46.5,71,'#a78081',0.8);
  g.line(27.5,53,66,53,'#a78081',0.9);
  softRect(g,20.5,71.5,53,4.7,1,'#d9aa8b','#754e66',0.65);
  softRect(g,7,97,25,25,3,'#9b6167','#503448',0.9);
  softRect(g,9,92,22,6,2,'#dca987','#503448',0.8);
  g.rect(10,113,19,1,'#513346');g.circle(22,108,1.7,'#f3d288');
  g.polygon([[35,132],[80,118],[132,117],[171,124],[147,140],[75,147],[46,143]],'#98646a');
  for(const [x,y,w] of [[87,44,2.1],[119,53,1.75],[15,49,1.9],[153,39,2.6],[132,22,1],[85,28,1.1],[169,75,1.8]])sparkle(g,x,y,w);
  for (let i=0;i<60;i++){
    const x=(i*41.11)%193+3,y=(i*27.3)%145+6;
    if((x>18&&x<74&&y>20&&y<76)||(x>159&&y>29&&y<116))continue;
    g.circle(x,y,.19+(i%3)*.10,i%4?'#a0737f':'#e0ab86');
  }
  runawayQuilt(g,18,59,162,p);
  for(const [x,y] of [[20,136],[28,143],[39,145]]){
    g.line(x,y,x+7,y-3,'#ffd9a1',0.77);
  }
});
const sample=svg(720,504,180,126,(g)=>{
  puzzleArt(g,0,{choices:['shoe','sofa','hat'],correct:1},p);
});

const assets=new URL('../assets/free-tools/',import.meta.url);
for(const [file,value] of [['detective-hero.svg',hero],['detective-sample.svg',sample]]){
  const target=new URL(file,assets);
  if(process.argv.includes('--check')){
    if(await readFile(target,'utf8')!==value)throw new Error(`Aktualizujte ${file} pomocí node tools/build_detective_art.mjs`);
  }else await writeFile(target,value);
}
