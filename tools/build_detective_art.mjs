/** Check packaged art or render the playable first evidence scene for marketing. */
import {readFile, writeFile} from 'node:fs/promises';
import {spawn} from 'node:child_process';
import {once} from 'node:events';
import readline from 'node:readline';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const folder=new URL('../assets/free-tools/detective-art/',import.meta.url);
const assets=['hero','mosaic','objects','room','sample','flashlight'];

if(process.argv.includes('--check')){
  for(const name of assets){
    const raster=await readFile(new URL(name+'.webp',folder));
    if(raster.length<6000||raster.length>500_000||raster.toString('ascii',0,4)!=='RIFF'||raster.toString('ascii',8,12)!=='WEBP'){
      throw new Error(`Invalid art asset: ${name}.webp`);
    }
  }
  console.log('Verified six local detective art assets.');
}else if(process.argv.includes('--write-sample')){
  const {chromium}=createRequire(import.meta.url)('playwright');
  const root=fileURLToPath(new URL('../',import.meta.url));
  const server=spawn(process.env.RODINKA_PYTHON||'python3',['tools/serve_site.py','--port','0'],{cwd:root,stdio:['ignore','pipe','inherit']});
  let browser;
  try{
    const [line]=await once(readline.createInterface({input:server.stdout}),'line');
    const base=line.match(/http:\/\/127\.0\.0\.1:[\d]+/)[0];
    browser=await chromium.launch({executablePath:process.env.RODINKA_BROWSER||undefined,args:['--no-sandbox']});
    const page=await browser.newPage();
    await page.goto(base+'/nastroje/detska-detektivka/');
    const sample=await page.evaluate(async()=>{
      const {makeArtwork}=await import('/assets/free-tools/editors/detective-artwork.mjs');
      const art=await makeArtwork('color',{sample:true});
      const scene=art.scene({kind:'evidence',choices:['shoe','sofa','book'],target:'sofa',correct:1});
      const reduced=document.createElement('canvas');
      reduced.width=920;reduced.height=460;
      reduced.getContext('2d').drawImage(scene,0,0,reduced.width,reduced.height);
      const encoded=reduced.toDataURL('image/webp',.86).split(',')[1];
      art.dispose();return encoded;
    });
    await writeFile(new URL('sample.webp',folder),Buffer.from(sample,'base64'));
  }finally{await browser?.close();server.kill();}
}else{
  throw new Error('Use --check or --write-sample.');
}
