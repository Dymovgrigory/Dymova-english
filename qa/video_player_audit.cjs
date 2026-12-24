"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const origin="http://127.0.0.1:8765";
const output=process.argv[2] || "/tmp/video-audit";
fs.mkdirSync(output,{recursive:true});
const cases=[
 ["home","/","#fxb-lesson-videos .fx-video-preview", "#fxb-vreviews .fx-video-frame"],
 ["hub","/video/",".fxv-card .fx-video-preview",null],
 ["portrait","/video/malyshka-pokazyvaet-svoyu-rabotu-4c10e/",".fxv-main .fx-video-frame",null],
 ["landscape","/video/onlajn-urok-kitajskogo-otvechaem-pedagogu-po-kartochke-845b8/",".fxv-main .fx-video-frame",null],
 ["online","/online-zanyatiya/",".fh-video-main .fx-video-frame",".fh-video-list .fx-video-preview"],
 ["article","/mne-12-let-na-anglijskom/",".fxb-lm-v .fx-video-frame",null],
 ["land-article","/mne-18-let-na-anglijskom/",".fxb-lm-v.is-land .fx-video-frame",null],
 ["course","/zhizn-shkoly/",".fxb-video .fx-video-frame",null],
 ["age","/onlajn-anglijskij-15-17-let/",".fh-age-videos .fx-video-preview",null],
 ["school","/kursy-anglijskogo-dlya-detej/",".fxo-vid .fx-video-preview",null],
];
async function measure(p, selector){
 const el=p.locator(selector).first(); await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(100);
 const m=await el.evaluate(e=>{
   const r=e.getBoundingClientRect(),b=e.querySelector(".fx-video-play,.fx-video-preview-play");
   const br=b.getBoundingClientRect(),s=getComputedStyle(e),bs=getComputedStyle(b);
   const v=e.querySelector("video,img"),vs=getComputedStyle(v);
   return {w:r.width,h:r.height,x:r.x,right:r.right,round:parseFloat(s.borderTopLeftRadius),border:s.borderTopWidth,background:bs.backgroundColor,color:bs.color,bw:br.width,bh:br.height,dx:Math.abs((br.x+br.width/2)-(r.x+r.width/2)),dy:Math.abs((br.y+br.height/2)-(r.y+r.height/2)),fit:vs.objectFit,hidden:b.hidden,image:v.tagName};
 });
 assert(m.w>50 && m.h>25,JSON.stringify(m));
 assert(m.round>=10 && parseFloat(m.border)>=1,JSON.stringify(m));
 assert.equal(m.color,"rgb(255, 255, 255)");
 assert(m.background.startsWith("rgba(47, 44, 40,")||m.background.startsWith("rgba(40, 36, 36,"),JSON.stringify(m));
 assert(Math.abs(m.bw-m.bh)<2 && m.dx<2 && m.dy<2 && !m.hidden,JSON.stringify(m));
 assert(m.fit==="contain",JSON.stringify(m));
 const vw=await p.evaluate(()=>window.innerWidth);
 assert(m.x>=-2&&m.right<=vw+2,JSON.stringify(m));
 return el;
}
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||"/usr/bin/chromium",args:["--no-sandbox","--autoplay-policy=user-gesture-required"]});
 let tested=0;
 for(const w of [360,390,768,1440]){
  const context=await browser.newContext({viewport:{width:w,height:w<500?820:960},reducedMotion:"reduce"});
  await context.route("**/*",route=>{let u=route.request().url();return u.startsWith(origin+"/")||u.startsWith("data:")?route.continue():route.abort();});
  const page=await context.newPage();
  for(const [name,url,sel,second] of cases){
    const response=await page.goto(origin+url,{waitUntil:"domcontentloaded",timeout:30000});
    assert.equal(response.status(),200);
    await page.waitForSelector(sel,{state:"visible",timeout:12000});
    const el=await measure(page,sel);
    if(second)await measure(page,second);
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
    assert(overflow<=2,name+" "+w+" overflow "+overflow);
    if(name==="home"){assert.equal(await page.locator("#fxb-lesson-videos .lv-img i").first().evaluate(e=>getComputedStyle(e).display),"none");}
    if(w===390||w===1440) await el.screenshot({path:path.join(output,name+"-"+w+".png"),animations:"disabled"});
    ++tested;
  }
  // On a real local school video, verify keyboard activation, actual playback
  // (muted for testing), normal native controls, pause and the overlay return.
  await page.goto(origin+"/video/igra-spell-and-guess-deti-diktuyut-slovo-22bb6/",{waitUntil:"domcontentloaded"});
  const frame=page.locator(".fxv-main .fx-video-frame").first();
  const video=frame.locator("video"), play=frame.locator("button");
  await video.evaluate(v=>{v.muted=true;});
  await play.focus(); await page.keyboard.press("Enter");
  await page.waitForFunction(()=>{let v=document.querySelector(".fxv-main .fx-video-frame video");return v&&v.currentTime>.15&&!v.paused&&v.controls;},{},{timeout:18000});
  assert(await play.isHidden());
  await video.evaluate(v=>v.pause()); await play.waitFor({state:"visible"});
  // Verify a poster remains a real link to its existing standalone page.
  await page.goto(origin+"/",{waitUntil:"domcontentloaded"});
  const link=page.locator("#fxb-lesson-videos .lv-card").first();
  const href=await link.getAttribute("href");
  await link.locator(".fx-video-preview").click();
  await page.waitForURL(u=>u.pathname.replace(/\/$/,"")===href.replace(/\/$/,""));
  assert(await page.locator(".fxv-main .fx-video-frame").first().isVisible());
  await context.close();
 }
 const fallback=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:820}});
 await fallback.route("**/*",route=>route.request().url().startsWith(origin+"/")?route.continue():route.abort());
 const p=await fallback.newPage();
 await p.goto(origin+"/video/igra-spell-and-guess-deti-diktuyut-slovo-22bb6/");
 assert(await p.locator(".fxv-main video[controls]").isVisible());
 assert(await p.locator(".fx-video-play").isHidden());
 await fallback.close();await browser.close();
 console.log("Video real browser viewport checks:",tested,"; playback, pause, keyboard, no-JS and original links OK.");
})().catch(e=>{console.error(e);process.exit(1);});
