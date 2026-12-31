// Isolated real-browser regression. Requires Node, Playwright, Python 3 and Chromium.
// Never visits external URLs, never deploys, uses synthetic inputs only.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const http = require('node:http');
const {execFileSync} = require('node:child_process');
const {chromium} = require('playwright');
const root = path.resolve(__dirname, '..');
async function run(worker) {
  const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'mci-browser-'));
  const preview = path.join(temp, 'preview');
  let server, browser;
  const report = {mode:worker?'worker-contract':'pages',views:0, links:0, interactions:0, storageChecks:0, print:false, requests:0, localOnlyInteractions:0, responsePrivacyChecks:0, failures:[]};
  try {
    execFileSync('python3',[path.join(__dirname,worker?'build_worker_preview.py':'build_portal_preview.py'),'--output',preview]);
    const manifest = worker ? JSON.parse(await fs.readFile(path.join(preview,'routes.json'),'utf8')) : null;
    const assetRoot = worker ? path.join(preview,'assets') : preview;
    const headers = worker ? manifest.headers_required : {'Cache-Control':'no-store'};
    const routeFor = p => worker && p.endsWith('.html') ? p.slice(0,-5) : p;
    const pages = JSON.parse(execFileSync('python3',['-c',
      'import json;from build_portal_preview import PAGES;print(json.dumps(PAGES))'],{cwd:__dirname,encoding:'utf8'}));
    const routes = pages.map(p=>routeFor('/'+p.replace(/(^|\/)index\.html$/, '$1')));
    const allowed = new Set([...routes,'/portal.css','/recetas/recetario.js','/herramientas/calculadoras.js']);
    server = http.createServer(async(req,res)=>{
      const u = new URL(req.url,'http://localhost');
      if(req.method!=='GET'||!allowed.has(u.pathname)){res.writeHead(404);res.end();return;}
      const p = worker ? manifest.success[u.pathname] : (u.pathname.endsWith('/') ? u.pathname+'index.html' : u.pathname);
      const body = await fs.readFile(path.join(assetRoot,p));
      res.writeHead(200,{'Content-Type':p.endsWith('.html')?'text/html; charset=utf-8':p.endsWith('.css')?'text/css':'application/javascript',...headers});
      res.end(body);
    });
    await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
    const origin='http://127.0.0.1:'+server.address().port;
    browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox']});
    report.browser=browser.version();
    for(const width of [320,390,1440]){
      const ctx=await browser.newContext({viewport:{width,height:width===1440?900:844},isMobile:width!==1440,hasTouch:width!==1440,serviceWorkers:'block',locale:'es-ES'});
      const external=[],errors=[],unexpected=[],responses=[];
      let count=0;
      await ctx.route('**/*',r=>{
        const req=r.request(),u=new URL(req.url());
        count++;report.requests++;
        if(u.origin!==origin){external.push(u.origin);return r.abort();}
        const expectedType=routes.includes(u.pathname)?'document':u.pathname.endsWith('.css')?'stylesheet':'script';
        if(!allowed.has(u.pathname)||u.search||req.method()!=='GET'||req.postData()!==null||req.resourceType()!==expectedType){
          // Do not store query values or bodies, even in a synthetic test.
          unexpected.push({path:u.pathname,method:req.method(),type:req.resourceType(),query:!!u.search,body:req.postData()!==null});
          return r.abort();
        }
        return r.continue();
      });
      ctx.on('response',response=>responses.push(response.headerValues('set-cookie').then(values=>{
        assert.deepEqual(values,[],'unexpected Set-Cookie');report.responsePrivacyChecks++;
      }).catch(e=>{errors.push(e.message);})));
      const page=await ctx.newPage();
      page.on('pageerror',e=>errors.push(e.message));
      page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
      for(const route of routes){
        try {
          const response=await page.goto(origin+route,{waitUntil:'networkidle'});
          assert.equal(response.status(),200);
          if(worker)for(const [key,value] of Object.entries(headers))assert.equal(await response.headerValue(key),value,key);
          const data=await page.evaluate(()=>({
            w:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,
            viewport:innerWidth,lang:document.documentElement.lang,h1:document.querySelectorAll('h1').length,
            links:[...document.querySelectorAll('a[href]')].map(a=>({href:a.getAttribute('href'),label:a.textContent.trim()||a.getAttribute('aria-label')})),
            brokenAnchors:[...document.querySelectorAll('a[href^="#"]')].filter(a=>!document.getElementById(a.hash.slice(1))).map(a=>a.hash),
            local:localStorage.length,session:sessionStorage.length,cookies:document.cookie,
            title:document.title
          }));
          assert(data.scroll<=data.w+1 && data.viewport<=width+1, 'horizontal overflow '+JSON.stringify({w:data.w,scroll:data.scroll,v:data.viewport}));
          assert.equal(data.lang,'es');assert.equal(data.h1,1);assert(data.title);assert.deepEqual(data.brokenAnchors,[]);
          for(const a of data.links){assert(a.label,'empty link'); if(a.href.startsWith('/')){const target=new URL(a.href,origin);assert.equal(target.origin,origin);assert(allowed.has(target.pathname),a.href);}report.links++;}
          assert.equal(data.local,0);assert.equal(data.session,0);assert.equal(data.cookies,'');
          report.storageChecks++;report.views++;
        }catch(e){report.failures.push(width+' '+route+': '+e.message);}
      }
      try {
        await page.goto(origin+'/');
        await page.keyboard.press('Tab');assert.equal(await page.evaluate(()=>document.activeElement.getAttribute('href')),'#contenido');
        await page.keyboard.press('Enter');assert.equal(new URL(page.url()).hash,'#contenido');report.interactions+=2;
        await page.getByRole('link',{name:'Explorar recetas'}).click();await page.waitForURL(origin+'/recetas/');
        await page.waitForLoadState('networkidle');const filterStart=count;
        const cards=page.locator('.recipe-card:visible');assert.equal(await cards.count(),6);
        await page.locator('#recipe-search').fill('TREMPO');assert.equal(await cards.count(),1);
        await page.locator('#recipe-course').selectOption('principal');assert.equal(await cards.count(),0);assert(await page.locator('#recipe-empty').isVisible());
        await page.getByRole('button',{name:'Limpiar'}).click();await page.waitForFunction(()=>document.querySelectorAll('.recipe-card:not([hidden])').length===6);
        await page.locator('#recipe-search').fill('MCI_PRIVACY_TEST_8e42');
        await page.locator('#recipe-search').press('Enter');assert.equal(await cards.count(),0);
        await page.getByRole('button',{name:'Limpiar'}).click();await page.waitForFunction(()=>document.querySelectorAll('.recipe-card:not([hidden])').length===6);
        await page.waitForLoadState('networkidle');assert.equal(count,filterStart,'recipe inputs initiated a request');report.localOnlyInteractions++;
        await page.getByRole('link',{name:'Ver receta: Tumbet mallorquín'}).click();await page.waitForURL(origin+routeFor('/recetas/tumbet.html'));
        report.interactions+=6;
        await page.goto(origin+'/herramientas/',{waitUntil:'networkidle'});const calculatorStart=count;
        const fill=async pairs=>{for(const [id,value] of Object.entries(pairs))await page.locator('#'+id).fill(String(value));};
        await fill({total:7.2,raciones:4});await page.locator('#coste button').click();assert.match(await page.locator('#out-coste').innerText(),/1,80 € por ración/);
        await fill({raciones:0});await page.locator('#coste button').click();assert.equal(await page.locator('#out-coste').innerText(),'');assert.equal(await page.locator('#raciones').evaluate(e=>e.validity.valid),false);
        await fill({cantidad:300,original:4,nueva:6});await page.locator('#ajuste button').click();assert.match(await page.locator('#out-ajuste').innerText(),/450,000/);
        await fill({'precio-a':2,'peso-a':500,'precio-b':3,'peso-b':1000});await page.locator('#comparar button').click();assert.match(await page.locator('#out-comparar').innerText(),/Menor precio unitario: B/);
        await page.locator('#unidad').selectOption('l');await fill({'precio-a':1.5});await page.locator('#comparar button').click();assert.match(await page.locator('#out-comparar').innerText(),/Mismo precio unitario/);assert.match(await page.locator('#out-comparar').innerText(),/€\/l/);
        await page.locator('#precio-a').press('Enter');assert.match(await page.locator('#out-comparar').innerText(),/Mismo precio unitario/);
        await page.waitForLoadState('networkidle');assert.equal(count,calculatorStart,'calculator inputs initiated a request');report.localOnlyInteractions++;
        report.interactions+=5;
        await page.goto(origin+routeFor('/guias/coste-real-receta.html'));
        await page.locator('a[href="'+routeFor('/guias/tres-cenas.html')+'#lista-compra"]').click();
        await page.waitForURL(origin+routeFor('/guias/tres-cenas.html')+'#lista-compra');
        assert.equal(await page.locator('#lista-compra').count(),1);report.interactions++;
        await page.goto(origin+routeFor('/guias/tres-cenas.html'));
        const table=page.locator('.table-scroll');assert.equal(await table.count(),1);
        if(width<400){assert(await table.evaluate(e=>e.scrollWidth>e.clientWidth));await table.focus();await page.keyboard.press('ArrowRight');await page.waitForFunction(()=>document.querySelector('.table-scroll').scrollLeft>0);}
        assert.equal(await page.locator('.guide-table tbody tr').count(),10);report.interactions++;
        if(width===1440){await page.emulateMedia({media:'print'});assert.equal(await table.evaluate(e=>getComputedStyle(e).overflowX),'visible');assert.equal(await page.locator('.site-header').isVisible(),false);const pdf=await page.pdf({format:'A4'});assert(pdf.length>1000);report.print=true;}
        const state=await page.evaluate(async()=>({local:localStorage.length,session:sessionStorage.length,cookies:document.cookie,db:(await indexedDB.databases()).length,caches:(await caches.keys()).length,workers:(await navigator.serviceWorker.getRegistrations()).length}));
        assert.deepEqual(state,{local:0,session:0,cookies:'',db:0,caches:0,workers:0});assert.deepEqual(await ctx.cookies(),[]);report.storageChecks++;
      }catch(e){report.failures.push(width+' interaction: '+e.message);}
      await Promise.all(responses);
      if(external.length||errors.length||unexpected.length)report.failures.push(width+' network/console: '+JSON.stringify({external,errors,unexpected}));
      if(worker){
        try {
          const negative=await ctx.newPage();await negative.goto(origin+'/',{waitUntil:'networkidle'});const negativeStart=count;
          const result=await negative.evaluate(async()=>{
            const event=new Promise(resolve=>document.addEventListener('securitypolicyviolation',e=>resolve(e.effectiveDirective),{once:true}));
            let blocked=false;try{await fetch('/portal.css');}catch{blocked=true;}
            const directive=await Promise.race([event,new Promise(resolve=>setTimeout(()=>resolve('timeout'),2000))]);
            return {blocked,directive};
          });
          assert.deepEqual(result,{blocked:true,directive:'connect-src'});assert.equal(count,negativeStart,'CSP-blocked fetch reached routing layer');report.cspNegative=(report.cspNegative||0)+1;
          await negative.close();
        }catch(e){report.failures.push(width+' CSP enforcement: '+e.message);}
      }
      await ctx.close();
    }
    console.log(JSON.stringify(report,null,2));
    assert.deepEqual(report.failures,[]);
  }finally{if(browser)await browser.close();if(server)await new Promise(r=>server.close(r));await fs.rm(temp,{recursive:true,force:true});}
}
const args=process.argv.slice(2);
const modes=args.includes('--worker')?[true]:args.includes('--pages')?[false]:[false,true];
(async()=>{for(const mode of modes)await run(mode);})().catch(e=>{console.error(e);process.exitCode=1;});
