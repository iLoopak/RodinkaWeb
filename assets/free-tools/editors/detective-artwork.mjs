import {PALETTES} from './detective-art.mjs';
import {drawClue, SCENE} from './detective-puzzles.mjs';

export const ATLAS_SPOTS=Object.freeze(['sofa','toy','chair','pillow','shoe','book','towel','bag','armchair','box']);
const ASSET_ROOT=new URL('../detective-art/',import.meta.url);
const pixelPerMm=10; // 254 DPI for the raster artwork; PDF text and cut lines stay vector.
const sourceCache=new Map();

function canvas(w,h){
  const element=document.createElement('canvas');
  element.width=w;element.height=h;
  return element;
}

function source(name){
  if(sourceCache.has(name))return sourceCache.get(name);
  const loaded=new Promise((resolve,reject)=>{
    const image=new Image();
    image.crossOrigin='anonymous';
    image.onload=()=>resolve(image);
    image.onerror=()=>{sourceCache.delete(name);reject(new Error('export_failed'));};
    image.src=new URL(name+'.webp',ASSET_ROOT).href;
  });
  sourceCache.set(name,loaded);
  return loaded;
}

function copy(source,{ink=false,silhouette=false,paper=false}={}){
  const c=canvas(source.width,source.height);
  const ctx=c.getContext('2d',{willReadFrequently:ink||silhouette});
  ctx.drawImage(source,0,0);
  if(!ink&&!silhouette)return c;
  const pixels=ctx.getImageData(0,0,c.width,c.height);
  for(let i=0;i<pixels.data.length;i+=4){
    const rgba=pixels.data;
    const luminance=.2126*rgba[i]+.7152*rgba[i+1]+.0722*rgba[i+2];
    let level;
    if(silhouette)level=34;
    else if(paper)level=147+(luminance/255)*107;
    else level=luminance<85?36+luminance*1.03:124+(luminance-85)*.77;
    rgba[i]=rgba[i+1]=rgba[i+2]=Math.min(255,Math.round(level));
  }
  ctx.putImageData(pixels,0,0);
  return c;
}

export async function makeArtwork(print, {sample=false}={}){
  const ink=print==='ink';
  const [spritesOriginal,roomOriginal,heroOriginal,mosaicOriginal,flashlightOriginal]=await Promise.all([
    source('objects'),source('room'),sample?null:source('hero'),sample?null:source('mosaic'),sample?null:source('flashlight'),
  ]);
  if(spritesOriginal.width!==1800||spritesOriginal.height!==720)throw new Error('export_failed');
  const sprites=copy(spritesOriginal,{ink});
  const black=copy(spritesOriginal,{silhouette:true});
  const atmosphere=copy(roomOriginal,{ink,paper:true});
  const cover=heroOriginal?copy(heroOriginal,{ink,paper:true}):null;
  const assembled=mosaicOriginal?copy(mosaicOriginal,{ink}):null;
  const flashlight=flashlightOriginal?copy(flashlightOriginal,{ink}):null;
  if(assembled&&(assembled.width!==assembled.height||assembled.width%2))throw new Error('export_failed');

  function scene(card){
    const c=canvas(SCENE.width*pixelPerMm,SCENE.height*pixelPerMm);
    const ctx=c.getContext('2d',{alpha:false});
    ctx.scale(pixelPerMm,pixelPerMm);ctx.fillStyle='#ffffff';ctx.fillRect(0,0,SCENE.width,SCENE.height);
    ctx.lineJoin='round';ctx.lineCap='round';
    const graphics={
      rect(x,y,w,h,fill){ctx.fillStyle=fill;ctx.fillRect(x,y,w,h);},
      polygon(points,fill){ctx.fillStyle=fill;ctx.beginPath();
        ctx.moveTo(...points[0]);for(const pt of points.slice(1))ctx.lineTo(...pt);ctx.closePath();ctx.fill();},
      circle(x,y,r,fill){ctx.fillStyle=fill;ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fill();},
      line(x,y,xx,yy,color,w=.25){ctx.strokeStyle=color;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(xx,yy);ctx.stroke();},
      object(id,x,y,side,shadow){
        const index=ATLAS_SPOTS.indexOf(id);
        if(index<0)throw new Error('export_failed');
        ctx.drawImage(shadow?black:sprites,index%5*360,Math.floor(index/5)*360,360,360,x,y,side,side);
      },
      objectPart(id,x,y,side,half){
        const index=ATLAS_SPOTS.indexOf(id);
        if(index<0||![0,1].includes(half))throw new Error('export_failed');
        ctx.drawImage(sprites,index%5*360,Math.floor(index/5)*360+half*180,360,180,x,y,side,side/2);
      },
      flashlight(x,y,w,h){if(flashlight)ctx.drawImage(flashlight,x,y,w,h);},
      atmosphere(x,y,w,h){ctx.drawImage(atmosphere,x,y,w,h);},
    };
    drawClue(graphics,card,PALETTES[print]);
    return c;
  }
  function tile(index){
    if(!assembled)throw new Error('export_failed');
    const side=assembled.width/2,c=canvas(side,side),ctx=c.getContext('2d',{alpha:false});
    ctx.drawImage(assembled,side*(index%2),side*Math.floor(index/2),side,side,0,0,side,side);
    return c;
  }
  return {scene,tile,cover,dispose(){
    for(const c of [sprites,black,atmosphere,cover,assembled,flashlight].filter(Boolean))c.width=c.height=1;
  }};
}
