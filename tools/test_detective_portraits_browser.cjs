const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const {once}=require('node:events');
const {mkdir,readFile,writeFile}=require('node:fs/promises');
const path=require('node:path');
const readline=require('node:readline');
const {chromium,devices}=require('playwright');

const root=path.join(__dirname,'..');
const output=process.env.RODINKA_DETECTIVE_REVIEW;
const names=['Ema Žofie','Šimon','Václav','Alžběta'];
const colors=[[232,36,72],[28,190,66],[39,70,224],[225,130,25]];
const filename='never-sent-exif-fixture';

async function run(browser,base){
  const context=await browser.newContext({...devices['iPhone 13'],acceptDownloads:true});
  await context.addInitScript(()=>{
    if(!location.pathname.endsWith('/editors/detective/cs/'))return;
    window.testPortraits=[];
    window.testOutstandingFiles=new Set();
    const encode=HTMLCanvasElement.prototype.toDataURL;
    HTMLCanvasElement.prototype.toDataURL=function(type,quality){
      if(type==='image/jpeg'&&this.width===192&&this.height===192){
        window.testPortraits.push([...this.getContext('2d').getImageData(96,96,1,1).data.slice(0,3)]);
      }
      return encode.call(this,type,quality);
    };
    const create=URL.createObjectURL, revoke=URL.revokeObjectURL;
    URL.createObjectURL=function(value){
      const result=create.call(this,value);
      if(value instanceof File)window.testOutstandingFiles.add(result);
      return result;
    };
    URL.revokeObjectURL=function(value){
      window.testOutstandingFiles.delete(value);
      revoke.call(this,value);
    };
  });
  const page=await context.newPage();
  const requests=[],errors=[];
  page.on('request',(request)=>requests.push([request.url(),request.method(),request.postData()]));
  page.on('pageerror',(error)=>errors.push(error.message));
  await page.goto(base+'/nastroje/detska-detektivka/');
  await page.getByRole('link',{name:'Vytvořit detektivku'}).click();
  const editor=page.frameLocator('[data-detective-builder]');
  const frame=page.frames().find((frame)=>frame.url().endsWith('/editors/detective/cs/'));
  const ready=editor.getByRole('button',{name:'Připravit PDF'});
  await ready.waitFor();
  await editor.getByText('Jména, fotky a schovky se nikam neodesílají. PDF vzniká přímo v tomto prohlížeči.',{exact:true}).waitFor();
  await editor.getByLabel('Počet dětí').selectOption('4');
  const picker=(i)=>editor.locator(`#child-portrait-${i+1}`);
  const info=(i)=>editor.locator(`#child-portrait-status-${i+1}`);
  async function fixture(i,mime='image/png',rgb=colors[i]){
    const data=await frame.evaluate(({mime,rgb})=>{
      const c=document.createElement('canvas');
      c.width=120;c.height=80;
      const ctx=c.getContext('2d');
      ctx.fillStyle='#ff00ff';
      ctx.fillRect(0,0,120,80);
      ctx.fillStyle=`rgb(${rgb.join(',')})`;
      ctx.fillRect(20,0,80,80);
      return c.toDataURL(mime,.96).split(',')[1];
    },{mime,rgb});
    return {name:`${filename}-${i}.${mime.split('/')[1]}`,mimeType:mime,buffer:Buffer.from(data,'base64')};
  }
  for(const [i,name] of names.entries()){
    await editor.getByLabel(`Jméno dítěte ${i+1}`,{exact:true}).fill(name);
  }
  await picker(0).setInputFiles({name:`${filename}.heic`,mimeType:'image/heic',buffer:Buffer.from('not sent')});
  await info(0).getByText(/HEIC/).waitFor();
  for(const [i,mime] of ['image/png','image/jpeg','image/webp','image/png'].entries()){
    await picker(i).setInputFiles(await fixture(i,mime));
    await info(i).getByText('Fotka připravena.').waitFor();
    assert.equal(await picker(i).inputValue(),'');
  }
  assert.equal(await editor.getByRole('button',{name:/Odebrat fotku dítěte/}).count(),4);
  const localExpected=await frame.evaluate(()=>Array.from(
    document.querySelectorAll('.det-portrait canvas'),
    canvas=>[...canvas.getContext('2d').getImageData(96,96,1,1).data.slice(0,3)]
  ));
  localExpected.forEach((value,i)=>value.forEach((channel,j)=>assert.ok(Math.abs(channel-colors[i][j])<12)));
  assert.equal(await frame.evaluate(()=>window.testOutstandingFiles.size),0);

  async function save(tone,expected){
    await frame.evaluate(()=>{window.testPortraits=[];});
    const link=editor.getByRole('link',{name:'Stáhnout PDF'});
    await ready.press('Enter');
    await link.waitFor({timeout:15000});
    const [download]=await Promise.all([page.waitForEvent('download'),link.press('Enter')]);
    const bytes=await readFile(await download.path());
    const pdf=bytes.toString('latin1');
    assert.match(pdf,/\/Count 5\b/);
    const images=[...pdf.matchAll(/\/Subtype \/Image\s+\/Width 192\s+\/Height 192\b/g)];
    assert.equal(images.length,expected.length);
    assert.deepEqual(await frame.evaluate(()=>window.testPortraits),expected);
    assert.ok(!pdf.includes(filename));
    if(output){await mkdir(output,{recursive:true});await writeFile(path.join(output,`detektivka-portraits-${tone}.pdf`),bytes);}
    return download;
  }

  await save('color',localExpected);
  await editor.getByRole('button',{name:'Odebrat fotku dítěte 2'}).press('Enter');
  await info(1).getByText('Fotka byla odebrána.').waitFor();
  assert.equal(await editor.getByRole('link',{name:'Stáhnout PDF'}).count(),0);
  const replacement=[65,188,183];
  await picker(2).setInputFiles(await fixture(2,'image/png',replacement));
  await info(2).getByText('Fotka připravena.').waitFor();
  await editor.getByLabel('Tisková verze').selectOption('ink');
  const expectedInk=[localExpected[0],replacement,localExpected[3]].map(([r,g,b])=>Array(3).fill(Math.round(32+.875*(.2126*r+.7152*g+.0722*b))));
  await save('ink',expectedInk);
  await editor.getByLabel('Počet dětí').selectOption('1');
  await editor.getByLabel('Počet dětí').selectOption('4');
  assert.equal(await editor.getByRole('button',{name:/Odebrat fotku dítěte/}).count(),1);
  assert.deepEqual(await frame.evaluate(()=>{
    let blocked=0;
    for(const key of ['localStorage','sessionStorage','cookie']){
      try{void(key==='cookie'?document.cookie:window[key]);}catch{blocked++;}
    }
    return [blocked,document.documentElement.scrollWidth<=innerWidth];
  }),[3,true]);
  await page.reload();
  await ready.waitFor();
  assert.equal(await editor.getByRole('button',{name:/Odebrat fotku dítěte/}).count(),0);
  assert.equal(await editor.getByLabel('Jméno dítěte 1').inputValue(),'');
  assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);
  assert.ok(requests.every(([url,method,body])=>method==='GET'&&!body&&(url.startsWith(base)||url.startsWith('blob:'))));
  assert.ok(requests.every(([url])=>![filename,...names].some(secret=>decodeURIComponent(url).includes(secret))));
  assert.deepEqual(errors,[]);
  console.log('Solver photos: mobile color and grayscale PDFs, child order, crop, remove/replace, blob cleanup and no transfer or storage passed.');
  await context.close();
}

(async()=>{
  const server=spawn(process.env.RODINKA_PYTHON||'python3',['tools/serve_site.py','--port','0'],{cwd:root,stdio:['ignore','pipe','inherit']});
  let browser;
  try{
    const [line]=await once(readline.createInterface({input:server.stdout}),'line');
    const base=line.match(/http:\/\/127\.0\.0\.1:[\d]+/)[0];
    browser=await chromium.launch({executablePath:process.env.RODINKA_BROWSER||undefined,args:['--no-sandbox']});
    await run(browser,base);
  }finally{await browser?.close();server.kill();}
})().catch((error)=>{console.error(error);process.exitCode=1;});
