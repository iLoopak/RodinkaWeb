const SIDE=192;
const MAX_FILE=15*1024*1024;
const MAX_PIXELS=48_000_000;
const TYPES=new Set(['image/jpeg','image/png','image/webp']);

function square(){
  const canvas=document.createElement('canvas');
  canvas.width=canvas.height=SIDE;
  return canvas;
}

async function decode(file){
  // The blob URL is local to this frame, never enters the PDF and is revoked
  // immediately after the source has been drawn (including failure).
  const url=URL.createObjectURL(file);
  const image=new Image();
  image.src=url;
  try{
    await image.decode();
    return {image,release(){image.removeAttribute('src');URL.revokeObjectURL(url);}};
  }catch{
    image.removeAttribute('src');
    URL.revokeObjectURL(url);
    throw new Error('portrait_decode');
  }
}

export async function makePortrait(file){
  if(!TYPES.has(file.type))throw new Error('portrait_type');
  if(!file.size||file.size>MAX_FILE)throw new Error('portrait_size');
  const {image,release}=await decode(file);
  try{
    const w=image.naturalWidth,h=image.naturalHeight;
    if(!w||!h||w*h>MAX_PIXELS)throw new Error('portrait_dimensions');
    const side=Math.min(w,h),canvas=square();
    const ctx=canvas.getContext('2d',{alpha:false});
    ctx.fillStyle='#fff';
    ctx.fillRect(0,0,SIDE,SIDE);
    ctx.imageSmoothingQuality='high';
    ctx.drawImage(image,(w-side)/2,(h-side)/2,side,side,0,0,SIDE,SIDE);
    return canvas; // Encoded from these pixels only, never from the source file/metadata.
  }finally{release();}
}

export function printPortrait(source,ink){
  if(!source)return null;
  const canvas=square();
  const ctx=canvas.getContext('2d',{alpha:false,willReadFrequently:ink});
  ctx.drawImage(source,0,0);
  if(ink){
    const pixels=ctx.getImageData(0,0,SIDE,SIDE);
    const data=pixels.data;
    for(let i=0;i<data.length;i+=4){
      const gray=Math.round(32+.875*(.2126*data[i]+.7152*data[i+1]+.0722*data[i+2]));
      data[i]=data[i+1]=data[i+2]=gray;
    }
    ctx.putImageData(pixels,0,0);
  }
  return canvas;
}

export function releasePortrait(canvas){
  if(canvas)canvas.width=canvas.height=1;
}
