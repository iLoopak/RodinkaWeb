const assert = require('node:assert/strict');
const path = require('node:path');
const {spawn,spawnSync} = require('node:child_process');
const {once} = require('node:events');
const {readFile,mkdir} = require('node:fs/promises');
const {chromium,devices} = require('playwright');

const repo = process.env.RODINKA_TIMELINE_PROJECT_DIR || path.resolve(__dirname,'..');
const output = process.env.RODINKA_TIMELINE_REVIEW;
const title = 'Příběh Řůž';
const person = 'Žofie Černá';
const eventLabel = 'Příjezd k řece';
const close = (actual,expected,tol=.08) => assert.ok(Math.abs(actual-expected)<tol,`${actual} ≠ ${expected}`);
const same = (actual,expected) => {close(actual.x,expected.x);close(actual.y,expected.y);};

async function visit(context,url) {
  await context.addInitScript(()=>{ document.addEventListener('DOMContentLoaded',()=>{document.documentElement.style.setProperty('scroll-behavior','auto','important');}); });
  const page=await context.newPage(), requests=[], errors=[];
  page.on('request',req=>requests.push([req.method(),req.url(),req.postData()]));
  page.on('pageerror',error=>errors.push(error.message));
  await page.goto(url+'/nastroje/rodinna-casova-osa/');
  await page.getByRole('link',{name:'Vytvořit časovou osu'}).click();
  const ui=page.frameLocator('[data-timeline-editor]');
  await ui.locator('#poster-title').waitFor();
  const frame=page.frames().find(f=>f.url().includes('/editors/timeline/cs/'));
  assert.ok(frame);
  return {page,ui,frame,requests,errors};
}

const node = (ui,id) => ui.locator('[data-node-id="'+id+'"]');
const target = (ui,id) => node(ui,id).locator('.tl-node-target');
const position = (ui,id) => node(ui,id).evaluate(el=>({x:Number(el.dataset.x),y:Number(el.dataset.y)}));
const order = (ui) => ui.locator('[data-node-id]').evaluateAll(nodes=>nodes.map(el=>el.dataset.nodeId));

async function screen(ui,id) {
  const hit=target(ui,id);
  await hit.scrollIntoViewIfNeeded();
  const box=await hit.boundingBox();
  assert.ok(box);
  const scale=await hit.evaluate(el=>({x:el.getScreenCTM().a,y:el.getScreenCTM().d}));
  return {x:box.x+box.width/2,y:box.y+box.height/2,sx:scale.x,sy:scale.y};
}

async function verifyPrivacy({page,frame,requests,errors},origin) {
  assert.deepEqual(errors,[]);
  assert.ok(requests.every(([method,url,body])=>method==='GET'&&!body&&(url.startsWith(origin+'/')||url.startsWith('blob:'))));
  assert.ok(requests.every(([,url])=>![title,person,eventLabel,'#112233','2024'].some(v=>decodeURIComponent(url).includes(v))));
  assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);
  assert.deepEqual(await frame.evaluate(()=>{
    let blocked=0;
    for(const key of ['localStorage','sessionStorage','cookie','indexedDB']){
      try {const value=key==='cookie'?document.cookie:window[key];if(key==='indexedDB')value.open('forbidden');}
      catch {blocked++;}
    }
    return [blocked,document.documentElement.scrollWidth<=innerWidth];
  }),[4,true]);
}

async function checkPdf(page,ui,paper,orientation) {
  await ui.locator('#paper-size').selectOption(paper);
  await ui.locator('#poster-orientation').selectOption(orientation);
  await ui.locator('#prepare-timeline-pdf').click();
  const link=ui.locator('#download-timeline-pdf');
  await link.waitFor({timeout:20000});
  const [delivery]=await Promise.all([page.waitForEvent('download'),link.press('Enter')]);
  assert.equal(delivery.suggestedFilename(),'rodinna-casova-osa.pdf');
  const bytes=await readFile(await delivery.path()), pdf=bytes.toString('latin1');
  assert.match(pdf,/^%PDF-1\./);
  assert.match(pdf,/\/Count 1\b/);
  assert.match(pdf,/Sacramento/);
  assert.doesNotMatch(pdf,/\/Subtype\s*\/Image\b/);
  const media=pdf.match(/\/MediaBox \[0 0 ([\d.]+) ([\d.]+)\]/);
  assert.ok(media);
  const expected=paper==='a3'?[297,420]:[210,297];
  if(orientation==='landscape')expected.reverse();
  assert.deepEqual(media.slice(1).map(pt=>Math.round(Number(pt)*25.4/72)),expected);
  // Searchable Czech characters through the embedded font's Unicode map (Poppler is optional in CI).
  const read=spawnSync('pdftotext',['-','-'],{input:bytes,encoding:'utf8'});
  if(read.error?.code!=='ENOENT'){
    assert.equal(read.status,0,read.stderr);
    const extracted=read.stdout.normalize('NFC').replace(/\s+/gu,' ');
    for(const text of [title,person,eventLabel,'29. 2. 2024'])assert.ok(extracted.includes(text),extracted);
  } else assert.match(pdf,/\/ToUnicode\b/);
  const fonts=spawnSync('pdffonts',['-'],{input:bytes,encoding:'utf8'});
  if(fonts.error?.code!=='ENOENT'){
    assert.equal(fonts.status,0,fonts.stderr);
    assert.match(fonts.stdout,/Sacramento.*yes.*yes/);
  }
  if(output){
    await mkdir(output,{recursive:true});
    await delivery.saveAs(path.join(output,`timeline-regression-${paper}-${orientation}.pdf`));
  }
}

async function desktop(browser,origin) {
  const context=await browser.newContext({viewport:{width:1366,height:900},acceptDownloads:true});
  const state=await visit(context,origin), {page,ui,frame}=state;
  await frame.evaluate(async()=>document.fonts.load('400 24px Sacramento','Příběh Řů'));
  assert.equal(await frame.evaluate(()=>[...document.fonts].some(f=>f.family==='Sacramento'&&f.status==='loaded')),true);
  const initial1=await position(ui,'m1'),initial2=await position(ui,'m2');
  const p=await screen(ui,'m1');
  await page.mouse.move(p.x,p.y);await page.mouse.down();
  await page.mouse.move(p.x+14*p.sx,p.y+8*p.sy,{steps:6});await page.mouse.up();
  const moved1=await position(ui,'m1');
  same(moved1,{x:initial1.x+14,y:initial1.y+8});
  assert.equal(await ui.getByLabel('Datum milníku 1',{exact:true}).inputValue(),'2015');
  assert.deepEqual(await order(ui),['m1','m2','m3','m4','m5']);
  await node(ui,'m2').press('Shift+ArrowLeft');
  await node(ui,'m2').press('Shift+ArrowDown');
  const moved2=await position(ui,'m2');
  same(moved2,{x:initial2.x-5,y:initial2.y+5});
  await node(ui,'m1').press('Enter');
  await ui.locator('#reset-node').click();
  same(await position(ui,'m1'),initial1);
  same(await position(ui,'m2'),moved2);
  assert.equal(await ui.locator('#reset-node').isDisabled(),true);
  await ui.locator('#poster-orientation').selectOption('landscape');
  const landscape=await position(ui,'m2');
  await node(ui,'m2').press('Shift+ArrowUp');
  same(await position(ui,'m2'),{...landscape,y:landscape.y-5});
  await ui.locator('#poster-orientation').selectOption('portrait');
  same(await position(ui,'m2'),moved2);
  await ui.locator('#reset-layout').click();
  same(await position(ui,'m2'),initial2);
  await ui.locator('#poster-orientation').selectOption('landscape');
  same(await position(ui,'m2'),{...landscape,y:landscape.y-5});
  await ui.locator('#reset-layout').click();
  same(await position(ui,'m2'),landscape);
  await ui.locator('#poster-orientation').selectOption('portrait');

  await ui.locator('#poster-title').fill(title);
  await ui.getByLabel('Jméno člena 1',{exact:true}).fill(person);
  await ui.getByLabel('HEX barvy člena 1',{exact:true}).fill('#442266');
  assert.equal(await ui.getByLabel('Vybrat vlastní barvu člena 1').inputValue(),'#442266');
  await ui.locator('#add-person').click();
  await ui.getByLabel('Jméno člena 6',{exact:true}).fill('Míša');
  const color6=ui.getByLabel('Vybrat vlastní barvu člena 6');
  await color6.fill('#112233');
  assert.equal(await ui.getByLabel('HEX barvy člena 6').inputValue(),'#112233');
  await ui.getByLabel('Člen 6 je na ose od').selectOption('m2');
  const paths=ui.locator('#timeline-poster > path[stroke-width="0.7"]');
  assert.equal(await paths.count(),6);
  function closure(){return ui.locator('#timeline-poster > path[stroke="#112233"][stroke-width="0.7"]').getAttribute('d');}
  const join=await position(ui,'m2');
  let first=(await closure()).match(/^M\s*([-\d.]+)[,\s]+([-\d.]+)/);
  assert.ok(first);same({x:+first[1],y:+first[2]},join);
  await node(ui,'m2').press('Shift+ArrowRight');
  const joinMoved=await position(ui,'m2');
  first=(await closure()).match(/^M\s*([-\d.]+)[,\s]+([-\d.]+)/);
  same({x:+first[1],y:+first[2]},joinMoved);

  const date=ui.getByLabel('Datum milníku 1',{exact:true});
  await date.fill('31. 4. 2024');
  assert.equal(await date.getAttribute('aria-invalid'),'true');
  await ui.locator('#prepare-timeline-pdf').click();
  assert.match(await ui.locator('#timeline-alert').innerText(),/platné datum/);
  await date.fill('29. 2. 2024');
  assert.deepEqual(await order(ui),['m2','m3','m4','m1','m5']);
  await ui.getByLabel('Název milníku 1',{exact:true}).fill(eventLabel);
  const iconBefore=await node(ui,'m1').locator('path').first().getAttribute('d');
  await ui.getByLabel('Ikona milníku 1',{exact:true}).selectOption('travel');
  assert.notEqual(await node(ui,'m1').locator('path').first().getAttribute('d'),iconBefore);
  assert.equal(await paths.count(),6);
  for(const paper of ['a4','a3'])for(const orientation of ['portrait','landscape'])await checkPdf(page,ui,paper,orientation);
  await verifyPrivacy(state,origin);
  await page.reload();
  await ui.locator('#poster-title').waitFor();
  assert.equal(await ui.locator('#poster-title').inputValue(),'Jak vznikla naše rodinka');
  await context.close();
}

async function mobile(browser,origin) {
  const context=await browser.newContext({...devices['iPhone 13']});
  const state=await visit(context,origin),{page,ui}=state;
  const before=await position(ui,'m2'),p=await screen(ui,'m2');
  const cdp=await context.newCDPSession(page);
  const touch=async(type,x,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y,id:1}]});
  await touch('touchStart',p.x,p.y);
  for(let i=1;i<=5;i++)await touch('touchMove',p.x+5*i,p.y-4*i);
  await touch('touchEnd',0,0);
  const moved=await position(ui,'m2');
  assert.ok(moved.x>before.x+7&&moved.y<before.y-5,`touch: ${JSON.stringify({before,moved})}`);
  assert.equal(await ui.getByLabel('Datum milníku 2',{exact:true}).inputValue(),'2018');
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  await verifyPrivacy(state,origin);
  await context.close();
}

(async()=>{
  const server=spawn(process.env.RODINKA_PYTHON||'python3',['tools/serve_site.py','--port','0'],{cwd:repo,stdio:['ignore','pipe','inherit']});
  const readline=require('node:readline').createInterface({input:server.stdout});
  let browser;
  try {
    const [line]=await once(readline,'line');
    const origin=line.match(/http:\/\/127\.0\.0\.1:\d+/)[0];
    browser=await chromium.launch({executablePath:process.env.RODINKA_BROWSER||undefined,args:['--no-sandbox']});
    await desktop(browser,origin);await mobile(browser,origin);
    console.log('Timeline: desktop drag/keyboard, orientation resets, real touch, Czech dates, joining and color, four vector PDF formats and local-only data passed.');
  }finally{readline.close();await browser?.close();server.kill();}
})().catch(error=>{console.error(error);process.exitCode=1;});
