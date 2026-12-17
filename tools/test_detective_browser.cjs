const assert = require('node:assert/strict');
const {spawn}=require('node:child_process');
const {once}=require('node:events');
const {mkdir,readFile,writeFile}=require('node:fs/promises');
const {inflateSync}=require('node:zlib');
const path=require('node:path');
const readline=require('node:readline');
const {chromium,devices}=require('playwright');

const root=path.join(__dirname,'..');
const output=process.env.RODINKA_DETECTIVE_REVIEW;
const slug='/nastroje/detska-detektivka/';
const names=['Čeněk Čapek','Žofie Říhová','Ľubka Šťastná','Štěpán'];
const secretData=[...names,'teta Anežka','České Budějovice'];

function stream(pdf,id){
  const object=pdf.slice(pdf.indexOf(`\n${id} 0 obj\n`));
  assert.ok(object.startsWith(`\n${id} 0 obj\n`),`stream object ${id}`);
  const start=object.indexOf('stream\n')+'stream\n'.length;
  const length=Number(object.match(/\/Length (\d+)/)[1]);
  return inflateSync(Buffer.from(object.slice(start,start+length),'latin1')).toString('ascii');
}
function pdfFacts(bytes,expectColor){
  const pdf=bytes.toString('latin1');
  assert.match(pdf,/^%PDF-1\./);
  assert.match(pdf,/\/Count 5\b/);
  const sizes=[...pdf.matchAll(/\/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]/g)].map((match)=>{
    return match.slice(1).map((dimension)=>Math.round(Number(dimension)*25.4/72));
  });
  assert.deepEqual(sizes,Array(5).fill([210,297]));
  const cmap=stream(pdf,pdf.match(/\/ToUnicode (\d+) 0 R/)[1]);
  const glyphs=new Map([...cmap.matchAll(/^<([0-9a-f]{4})>[ \t]*<([0-9a-f]{4})>$/gim)].map(([,from,to])=>[
    from.toLowerCase(),String.fromCharCode(parseInt(to,16)),
  ]));
  const content=[...pdf.matchAll(/\/Contents (\d+) 0 R/g)].map(([,id])=>stream(pdf,id));
  const chromatic=content.some((data)=>[...data.matchAll(/([\d.]+) ([\d.]+) ([\d.]+) (?:rg|RG)\b/g)]
    .some(([,r,g,b])=>Number(r)!==Number(g)||Number(g)!==Number(b)));
  assert.equal(chromatic,expectColor);
  return content.map((data)=>[...data.matchAll(/<([0-9a-f]+)> Tj/gi)].map(([,hex])=>
    hex.toLowerCase().match(/.{4}/g).map((glyph)=>glyphs.get(glyph)||'').join('')).join(' '));
}

async function go(browser,base,name,contextOptions){
  const context=await browser.newContext({...contextOptions,acceptDownloads:true});
  if(name==='ink'){
    // Reproduce a throttled mobile frame where deferred JPEG encoding never completes.
    // The detective has small, bounded canvases and must not wait on those callbacks.
    await context.addInitScript(()=>{
      if(!location.pathname.endsWith('/editors/detective/cs/'))return;
      const toBlob=HTMLCanvasElement.prototype.toBlob;
      HTMLCanvasElement.prototype.toBlob=function(callback,type,quality){
        if(type==='image/jpeg')return;
        return toBlob.call(this,callback,type,quality);
      };
      window.__detectiveDeferredEncodingPaused=true;
    });
  }
  const page=await context.newPage();
  const requests=[],pageErrors=[];
  page.on('pageerror',(error)=>pageErrors.push(error.message));
  page.on('request',(request)=>requests.push([request.url(),request.method(),request.postData()]));
  await page.goto(base+slug);
  await page.getByRole('heading',{name:'Kdo prošel vaším bytem v šesti bačkorách?'}).waitFor();
  assert.equal(await page.locator('meta[name=robots]').getAttribute('content'),'noindex, nofollow');
  assert.match(await page.locator('main').innerText(),/PDF s pěti listy A4/);
  assert.match(await page.locator('main').innerText(),/šest karet/);
  assert.ok(requests.every(([url])=>!url.includes('mosaic.webp')));
  assert.doesNotMatch(await page.locator('main').innerText(),/myší pošťačky|dobírka/i);
  await page.getByRole('link',{name:'Zkusit jednu stopu'}).click();
  await page.getByText('Zkontrolovat odpověď').click();
  await page.getByText(/první schovka u pohovky/).waitFor();
  await page.getByText('Zkontrolovat odpověď').click();
  assert.ok(await page.locator('.det-sample img').evaluate((img)=>img.complete && img.naturalWidth===920));
  await page.getByRole('link',{name:'Vytvořit detektivku'}).click();
  assert.equal(new URL(page.url()).hash,'#pripravit');

  const editor=page.frameLocator('[data-detective-builder]');
  const frame=page.frames().find((frame)=>frame.url().includes('/editors/detective/cs/'));
  if(name==='ink')assert.equal(await frame.evaluate(()=>window.__detectiveDeferredEncodingPaused),true);
  const ready=editor.getByRole('button',{name:'Připravit PDF'});
  await ready.waitFor();
  if(name==='color'){
    await ready.click();
    assert.match(await editor.getByRole('alert').innerText(),/jméno nebo přezdívku/);
    assert.equal(await editor.getByLabel('Jméno dítěte 1').getAttribute('aria-invalid'),'true');
  }

  await editor.getByLabel('Počet dětí').selectOption(name==='color'?'4':'1');
  const party=name==='color'?names:[names[0]];
  for(const [idx,learner] of party.entries())
    await editor.getByLabel(`Jméno dítěte ${idx+1}`,{exact:true}).fill(learner);
  if(name==='color'){
    await editor.getByLabel('Kdo zadává případ? Volitelné').fill('teta Anežka');
    await editor.getByLabel('Město nebo čtvrť Volitelné').fill('České Budějovice');
    await editor.getByLabel('Typ hádanek').selectOption('reader');
  }
  const routeNames=['První schovka','Druhá schovka','Třetí schovka','Čtvrtá schovka','Pátá schovka','Poslední schovka'];
  const route=name==='color'?['sofa','chair','pillow','towel','shoe','book']:['book','toy','bag','armchair','box','pillow'];
  if(name==='ink'){
    // Reordering a used object automatically swaps it out of its former slot.
    await editor.getByLabel('První schovka').selectOption('book');
    assert.equal(await editor.getByLabel('Poslední schovka').inputValue(),'sofa');
    assert.match(await editor.locator('#route-status').innerText(),/prohodily/);
    for(const [idx,label] of routeNames.entries())await editor.getByLabel(label).selectOption(route[idx]);
  }
  for(const [idx,label] of routeNames.entries()){
    assert.equal(await editor.getByLabel(label).inputValue(),route[idx]);
    assert.equal(await editor.getByLabel(label).locator('option[value="hat"]').count(),0);
  }
  if(name==='ink')await editor.getByLabel('Tisková verze').selectOption('ink');

  assert.equal(await editor.getByLabel('Počet dětí').inputValue(),String(party.length));
  for (const [i,value] of party.entries())
    assert.equal(await editor.getByLabel(`Jméno dítěte ${i+1}`,{exact:true}).inputValue(),value);
  // Focus the button after the iframe changes height. Exercise both keyboard and touch.
  if(name==='color')await ready.press('Enter');
  else await ready.tap();
  const link=editor.getByRole('link',{name:'Stáhnout PDF'});
  const exportResult=await Promise.race([
    link.waitFor({timeout:15000}).then(()=>({ready:true})),
    editor.getByRole('alert').waitFor({timeout:15000}).then(async()=>({ready:false,error:await editor.getByRole('alert').innerText()})),
  ]).catch(async(e)=>({ready:false,error:await editor.locator('#export-status').innerText(),cause:e.message}));
  assert.equal(exportResult.ready,true,JSON.stringify(exportResult));
  const [delivery]=await Promise.all([page.waitForEvent('download'),link.press('Enter')]);
  assert.equal(delivery.suggestedFilename(),'detektivka-perina-v-sesti-backorach.pdf');
  const bytes=await readFile(await delivery.path());
  const textPages=pdfFacts(bytes,name==='color');
  for(const id of party)assert.ok(textPages[0].includes(id),id);
  const objectLabels=name==='color'?['Pohovka','Židle','Polštář','Ručník','Teniska','Kniha']:['Kniha','Plyšový medvídek','Batoh','Křeslo','Krabice na hračky','Polštář'];
  for(const [i,item] of objectLabels.entries()) assert.ok(textPages[4].includes(`${i+1}. ${item}`),item);
  assert.match(textPages[0],/Poskládejte okno/);
  assert.match(textPages[0],/Ouška ohněte za obrázek/);
  assert.match(textPages[3],/plné čáry k sobě/);
  assert.match(textPages[4],/vykukuje jen ouško/);
  assert.doesNotMatch(textPages[0],/Tři myší pošťačky|Kam schovat důkazy|Jen dílek D/);
  for(const [i,title] of ['Noční šlápoty','Baterka na chodbě','Bludiště za zdí','Stopy pod tužkou','Klíč k tajné schránce','Pomačkaná adresa'].entries()){
    assert.ok(textPages[1+Math.floor(i/2)].includes(title),title);
  }
  assert.match(textPages[4],/Stopa 2 \+ dílek A/);
  assert.match(textPages[4],/Stopa 4 \+ dílek B/);
  assert.match(textPages[4],/Stopa 6 \+ dílek C/);
  assert.match(textPages[4],/Jen dílek D/);
  if(name==='color'){
    for(const id of secretData)assert.ok(textPages[0].includes(id),id);
    assert.match(textPages[1],/Navíc pro čtenáře.*pohádku/);
  }else{
    assert.match(textPages[0],/Inspektorka Tlapka/);
    assert.doesNotMatch(textPages[1],/Navíc pro čtenáře/);
  }
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  await page.waitForFunction(()=>Number(document.querySelector('[data-detective-builder]').height)!==910);
  assert.deepEqual(await frame.evaluate(()=>{
    let blocked=0;
    for(const key of ['localStorage','sessionStorage','cookie']){
      try{void(key==='cookie'?document.cookie:window[key]);}catch{blocked++;}
    }
    return [blocked,document.documentElement.scrollWidth<=innerWidth,document.querySelector('form').scrollHeight<=innerHeight+2];
  }),[3,true,true]);
  assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);
  assert.ok(requests.every(([url,method,body])=>url.startsWith(base)||url.startsWith('blob:')));
  assert.ok(requests.every(([url,method,body])=>
    method==='GET' && !body && secretData.every((v)=>!decodeURIComponent(url).includes(v))));
  assert.deepEqual(pageErrors,[]);
  if(output){
    await mkdir(output,{recursive:true});
    await writeFile(path.join(output,`detektivka-${name}.pdf`),bytes);
    await writeFile(path.join(output,`text-${name}.txt`),textPages.join('\n\n'));
    await page.screenshot({path:path.join(output,`preview-${name}.png`),fullPage:true,animations:'disabled'});
  }
  // Old downloads are invalidated immediately on edit without persisting form state.
  await editor.getByLabel('Jméno dítěte 1').fill('Další jméno');
  assert.equal(await link.count(),0);
  await page.reload();
  await editor.getByLabel('Jméno dítěte 1').waitFor();
  assert.equal(await editor.getByLabel('Jméno dítěte 1').inputValue(),'');
  console.log(`PASS ${name}: real browser download, 5 A4, custom path and Czech text, isolated state, responsive sizing (${bytes.length} B)`);
  await context.close();
}

(async()=>{
  const server=spawn(process.env.RODINKA_PYTHON||'python3',['tools/serve_site.py','--port','0'],{cwd:root,stdio:['ignore','pipe','inherit']});
  let browser;
  try{
    const [line]=await once(readline.createInterface({input:server.stdout}),'line');
    const base=line.match(/http:\/\/127\.0\.0\.1:[\d]+/)[0];
    browser=await chromium.launch({executablePath:process.env.RODINKA_BROWSER||undefined,args:['--no-sandbox']});
    await go(browser,base,'color',{viewport:{width:1366,height:900}});
    await go(browser,base,'ink',{...devices['iPhone 13']});
  }finally{
    await browser?.close();
    server.kill();
  }
})().catch((error)=>{console.error(error);process.exitCode=1;});
