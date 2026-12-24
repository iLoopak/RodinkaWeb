/* Test the actual static site. Start at the homepage rather than a fixture. */
const assert = require('node:assert/strict');
const {spawn} = require('node:child_process');
const readline = require('node:readline');
const path = require('node:path');
const {chromium} = require('playwright');

(async () => {
  const root = path.join(__dirname, '..');
  const server = spawn(process.env.PYTHON || 'python3', ['-u','tools/serve_site.py','--port','0'], {cwd:root,stdio:['ignore','pipe','ignore']});
  let browser;
  try {
    const line = await new Promise((resolve,reject) => {
      server.once('error',reject); const out=readline.createInterface({input:server.stdout}); out.once('line',data=>{out.close();resolve(data);});
    });
    const origin=new URL(line.match(/https?:\/\/\S+/)[0]).origin;
    browser=await chromium.launch({executablePath:process.env.RODINKA_BROWSER || undefined,headless:true,args:['--no-sandbox']});
    const errors=[];
    const context=await browser.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'});
    await context.route('**/*',r=>new URL(r.request().url()).origin===origin ? r.continue() : r.abort());
    await context.addInitScript(()=>localStorage.setItem('rodinka_analytics_consent',JSON.stringify({version:1,analytics:'denied'})));
    const page=await context.newPage(); page.on('pageerror',err=>errors.push(err.message));
    await page.goto(origin+'/'); await page.locator('#family-blog-home + p + a').click();
    assert.equal(new URL(page.url()).pathname,'/blog/');
    for(const code of ['cs','sk','en','de','pl']){
      const prefix=code==='cs'?'/' : '/'+code+'/';
      await page.goto(origin+prefix+'blog/');
      assert.equal(await page.locator('html').getAttribute('lang'),code);
      assert.equal(await page.locator('.blog-grid .blog-card:visible').count(),12);
      for(const cat of ['school','care','home','time']){
        await page.locator('[data-show-category="'+cat+'"]').press('Enter');
        assert.equal(await page.locator('.blog-card:visible').count(),3);
        assert.equal(await page.locator('.blog-filter output span').textContent(),'3');
        assert.deepEqual(await page.locator('.blog-card:visible').evaluateAll(nodes=>[...new Set(nodes.map(n=>n.dataset.category))]),[cat]);
      }
      await page.locator('[data-show-category=""]').press('Enter');
      assert.equal(await page.locator('.blog-card:visible').count(),12);
      const urls=await page.locator('.blog-card h2 a').evaluateAll(els=>els.map(e=>e.href));
      for(const url of urls){
        assert.equal((await page.goto(url)).status(),200);
        const sections=await page.locator('.blog-body h2').count();
        assert.ok(sections >= 2);
        assert.equal(await page.locator('.blog-toc a').count(),sections);
        assert.equal(await page.locator('.blog-related article').count(),2);
        // Visible content, not just document scrollWidth (site clips outer overflow).
        const overflow=await page.locator('.blog-masthead h1,.blog-body,.blog-toc,.blog-card').evaluateAll(
          ns=>ns.filter(n=>n.getBoundingClientRect().right>innerWidth+1 || n.getBoundingClientRect().left< -1 || n.scrollWidth>n.clientWidth+1).length);
        assert.equal(overflow,0,'Mobile overflow at '+url);
      }
    }
    await page.setViewportSize({width:1280,height:850});
    await page.goto(origin+'/blog/');
    await page.locator('.blog-card').last().locator('a').click();
    const expected=await page.locator('link[hreflang="pl"]').getAttribute('href');
    await page.locator('details.language-switcher summary').click();
    await page.locator('details.language-switcher a[hreflang="pl"]').click();
    assert.equal(new URL(page.url()).pathname,new URL(expected).pathname);
    await page.locator('.blog-toc a').last().click();
    assert.ok(new URL(page.url()).hash.startsWith('#section-'));
    await page.locator('.blog-related .text-link').click();
    assert.equal(new URL(page.url()).pathname,'/pl/blog/');
    const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
    await nojs.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());
    const plain=await nojs.newPage(); await plain.goto(origin+'/de/blog/');
    assert.equal(await plain.locator('.blog-card:visible').count(),12);
    assert.equal(await plain.locator('.blog-filter:visible').count(),0);
    await plain.locator('.blog-card a').first().click(); assert.equal(await plain.locator('.blog-body h2').count(),3);
    assert.deepEqual(errors,[]);
    console.log('Blog browser PASS: homepage entry, 5 archives × 4 keyboard filters and reset, 60 mobile articles, same-story language switching, TOC, related/archive links and no-JS access.');
  } finally { if(browser) await browser.close(); server.kill(); }
})().catch(err=>{console.error(err);process.exitCode=1;});
