"use strict";
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const {chromium,webkit}=require(process.env.PLAYWRIGHT_PACKAGE||'playwright');
const FIX=process.argv[2], ROOT=path.resolve(__dirname,'..');
const widths=process.env.SXO_WIDTHS?process.env.SXO_WIDTHS.split(',').map(Number):[320,390,1440], aliases=process.env.SXO_ALIASES?process.env.SXO_ALIASES.split(','):JSON.parse(fs.readFileSync(path.join(FIX,'fixture-manifest.json')));
const mime={'.js':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml'};
function realFile(url){let s=new URL(url),p=path.resolve(ROOT,'.'+s.pathname);return p.startsWith(ROOT+path.sep)&&fs.existsSync(p)&&fs.statSync(p).isFile()?p:null}
async function mockPage(browser,engine,width,mode,alias){
 const context=await browser.newContext({viewport:{width,height:width===1440?900:844},hasTouch:width<600,isMobile:width<600,reducedMotion:mode==='keyboard-reduced'?'reduce':'no-preference',serviceWorkers:'block'});
 let seen=[],external=0,post=0;
 await context.addInitScript(()=>{localStorage.setItem('fxb_cookie_consent_v1',JSON.stringify({v:'decline',t:Date.now()}));window.__testDOMContentLoaded=0;document.addEventListener('DOMContentLoaded',()=>{window.__testDOMContentLoaded=performance.now()},{once:true});});
 await context.route('**/*',async route=>{
  const req=route.request(),u=new URL(req.url());
  if(req.method()!=='GET'){post++;return route.abort();}
  if(u.hostname!=='sxo.invalid'){external++;return route.abort();}
  seen.push(u.pathname);
  if(req.resourceType()==='document')return route.fulfill({contentType:'text/html; charset=utf-8',body:fs.readFileSync(path.join(FIX,alias+'.html'),'utf8')});
  if(u.pathname==='/mascot/foxi-splash.glb'){
    // keep original startup dependency pending, demonstrate the user can still interact.
    await new Promise(r=>setTimeout(r,1600));return route.abort();
  }
  // Real CSS/JS source is served where available. 3D modules/GLB are intentionally
  // unavailable in this regression; startup must be fully usable even then.
  if(u.pathname.startsWith('/mascot/vendor/')||u.pathname.endsWith('.glb'))return route.abort();
  const f=realFile(u.href),ext=f&&path.extname(f);
  if(f&&mime[ext])return route.fulfill({contentType:mime[ext],path:f});
  if(req.resourceType()==='script')return route.fulfill({contentType:'text/javascript',body:''});
  if(req.resourceType()==='stylesheet')return route.fulfill({contentType:'text/css',body:''});
  return route.abort();
 });
 const page=await context.newPage();
 try {
  await page.goto('https://sxo.invalid/'+(alias==='index'?'':alias),{waitUntil:'domcontentloaded',timeout:15000});
  // Real CTA from actual markup; no fake lead submission. For index the
  // compact mobile header may not show its register button, use first visible actual CTA.
  let cta=page.locator('[data-fxb-zayavka]').filter({visible:true}).first();
  await cta.waitFor({state:'visible',timeout:2000});await cta.scrollIntoViewIfNeeded({timeout:2000});
  const pre=await cta.evaluate(e=>{let r=e.getBoundingClientRect(),at=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {elapsed:Math.round(performance.now()-window.__testDOMContentLoaded),clickable:!!at&&(at===e||e.contains(at)),blockedBy:at?.closest('#fxb-splash')?.id||at?.tagName,overlay:!!document.querySelector('#fxb-splash'),box:[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]}});
  const initialRequests=seen.slice();
  // Pointer test is raw at the same observed coordinate (no waiting for blockers to disappear).
  // Keyboard test focuses the original actionable element and uses Enter.
  if(mode==='keyboard-reduced'){await cta.focus();await cta.press('Enter');}
  else {await page.mouse.click(pre.box[0]+pre.box[2]/2,pre.box[1]+pre.box[3]/2);}
  await page.waitForTimeout(150);
  const modal=await page.locator('#fxb-zayavka-modal').isVisible();
  const result={engine,width,alias,mode,...pre,modal,post,earlySplashRequests:initialRequests.filter(x=>x==='/mascot/foxi-splash.glb'||x.startsWith('/mascot/vendor/'))};
  assert.equal(post,0,'No POST allowed in mock');
  console.log(JSON.stringify(result));
  assert.equal(pre.overlay,false,'no startup overlay on conversion');
  assert.equal(pre.clickable,true,'CTA must be the hit target immediately after DOM ready');
  assert.equal(modal,true,'real existing CTA should open existing modal');
  assert.equal(result.earlySplashRequests.some(x=>x.endsWith('foxi-splash.glb')),false,'must not request startup model');
  return result;
 }finally{await context.close()}
}
(async()=>{let fail=0,total=0;for(const [name,bt] of [['chromium',chromium],['webkit',webkit]].filter(x=>!process.env.SXO_ENGINES||process.env.SXO_ENGINES.split(',').includes(x[0]))){let browser=await bt.launch(name==='chromium'?{headless:true,executablePath:process.env.CHROME_PATH||undefined,args:['--no-sandbox','--disable-gpu']}:{headless:true});try{for(const width of widths){for(const alias of aliases){for(const mode of (process.env.SXO_MODES?process.env.SXO_MODES.split(','):['pointer','keyboard-reduced'])){total++;try{await mockPage(browser,name,width,mode,alias)}catch(e){fail++;console.error(JSON.stringify({engine:name,width,alias,mode,error:String(e)}))}}}}}finally{await browser.close()}}console.log(JSON.stringify({total,fail}));if(fail)process.exitCode=1})().catch(e=>{console.error(e);process.exitCode=1});
