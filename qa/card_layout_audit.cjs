"use strict";
const {chromium}=require("playwright");
const fs=require("node:fs");
const path=require("node:path");
const assert=require("node:assert/strict");
const root=process.env.FOX_BUILD;
const out=process.argv[2]||"/tmp/card-layout";
const origin="http://127.0.0.1:8765";
fs.mkdirSync(out,{recursive:true});
const xml=fs.readFileSync(path.join(root,"sitemap.xml"),"utf8");
const urls=[...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m=>{const p=new URL(m[1]).pathname;return p.endsWith("/")?p:p+"/";});
assert.equal(new Set(urls).size,urls.length);
assert(urls.length>=584);
const strictPadding=".fxb-where > div,.fxb-rev,.fxb-answer,.fxb-letter,.fxb-price-card,.fxb-price-mini,.fxb-fact,.fxb-fw-i,.fxb-related-list > a";
const cardBounds=strictPadding+", .fxb-card,.fxb-book,.fxb-step,.fxb-news-card,.fh-card,.fh-city-card,.fx-video-frame,.fx-video-preview";
const captionSelectors="#fxb-lesson-videos .lv-t,.fxv-card > :is(span,small):not(.fx-video-preview),.fxo-vid > span:not(.fx-video-preview),.fh-age-videos a > span:not(.fx-video-preview),.fh-video-list a > span:not(.fx-video-preview)";
async function audit(page,w,url){
 return await page.evaluate(({strictPadding,cardBounds,captionSelectors,w,url})=>{
  const errors=[], rows={cards:0,padded:0,where:0,captions:0};
  const visible=e=>{let r=e.getBoundingClientRect();return r.width>5&&r.height>5&&getComputedStyle(e).display!=="none";};
  const viewport=window.innerWidth;
  function horizontalScroll(e){
   for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){
     const s=getComputedStyle(p);
     if((s.overflowX==="auto"||s.overflowX==="scroll")&&p.scrollWidth>p.clientWidth+3)return true;
   }
   return false;
  }
  for(const e of document.querySelectorAll(cardBounds)){
    if(!visible(e)||horizontalScroll(e)||e.closest('[hidden],.fxb-tvmod,.fxb-modal,.fxb-zmodal,.fxb-lb'))continue;
    const s=getComputedStyle(e),r=e.getBoundingClientRect();
    const label=e.className?.toString().slice(0,100)||e.parentElement.className||e.tagName;
    ++rows.cards;
    // ScrollWidth misses clipped elements in an overflow-x:clip document.
    if(r.left < -2 || r.right > viewport+2)errors.push({reason:"frame-outside-viewport",label,left:r.left,right:r.right,viewport});
    if(!e.matches(strictPadding))continue;
    // The frame itself must have real insets, not just border radius.
    ++rows.padded;
    const l=parseFloat(s.paddingLeft),right=parseFloat(s.paddingRight);
    const isWhere=e.parentElement.classList.contains("fxb-where");
    if(isWhere)++rows.where;
    const min=isWhere?16:10;
    if(l<min||right<min)errors.push({reason:"card-padding",label,l,right,min});
    // A text child must not touch or extend through the side of its card.
    for(const child of e.querySelectorAll(":scope > :is(h2,h3,h4,p)")){
     if(!visible(child))continue;
     const range=document.createRange();range.selectNodeContents(child);
     for(const t of range.getClientRects())if(t.width>0&&(t.left<r.left+l-3||t.right>r.right-right+3)){
      errors.push({reason:"text-past-inset",label,text:child.textContent.trim().slice(0,50),left:t.left,right:t.right,frame:[r.left,r.right],l,pr:right});break;
     }
    }
    if(isWhere){
     const h=e.querySelector(":scope > h3"); if(!h||parseFloat(getComputedStyle(h).marginTop)>2) errors.push({reason:"heading-gap",label});
    }
  }
  for(const e of document.querySelectorAll(captionSelectors)){
   ++rows.captions;const r=e.getBoundingClientRect(),s=getComputedStyle(e);
   if(r.width>2||r.height>2||s.position!=="absolute")errors.push({reason:"visible-video-caption",label:e.className,text:e.textContent.trim().slice(0,50)});
  }
  return {url,w,...rows,errors};
 },{strictPadding,cardBounds,captionSelectors,w,url});
}
(async()=>{
 const b=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN,args:["--no-sandbox"]});
 const rows=[]; const failures=[];
 try{
  // Full sitemap: real browser rendering of the exact HTML and CSS at both
  // phone widths. Images, third parties, scripts and video bytes are skipped
  // here only to keep the sweep focused on text/card geometry. Existing visual
  // QA and the full representative screenshots below load the actual media.
  const c=await b.newContext({javaScriptEnabled:false,viewport:{width:390,height:900},reducedMotion:"reduce"});
  await c.route("**/*",r=>{
   const q=r.request();return q.url().startsWith(origin+"/")&&["document","stylesheet","font"].includes(q.resourceType())?r.continue():r.abort();
  });
  let idx=0;
  async function worker(){
   const p=await c.newPage();
   while(true){
    const i=idx++;if(i>=urls.length)break;
    const u=urls[i];await p.setViewportSize({width:390,height:900});
    const r=await p.goto(origin+u,{waitUntil:"domcontentloaded",timeout:30000});assert.equal(r.status(),200,u);
    // Audit after all allowed stylesheets and fonts have settled; never drop a failing card.
    await p.waitForLoadState("load");
    await p.evaluate(()=>document.fonts.ready);
    for(const w of [390,360]){
     await p.setViewportSize({width:w,height:900});
     const row=await audit(p,w,u);rows.push(row);
     if(row.errors.length)failures.push(row);
    }
    if((i+1)%100===0)console.log("Card sweep:",i+1,"/",urls.length);
   }
   await p.close();
  }
  await Promise.all(Array.from({length:4},worker));await c.close();
  // Full rendered media and real representative desktop screenshots.
  const live=await b.newContext({viewport:{width:390,height:900},reducedMotion:"reduce"});
  await live.route("**/*",r=>{const q=r.request();return q.url().startsWith(origin+"/")&&q.method()==="GET"?r.continue():r.abort();});
  const p=await live.newPage();
  for(const w of [390,768,1440]){
   await p.setViewportSize({width:w,height:900});
   for(const [name,u,sel] of [
    ["branches","/doshkolniki/",".fxb-where"],
    ["branches-adults","/anglijskij-dlya-vzroslyh/",".fxb-where"],
    ["home-videos","/","#fxb-lesson-videos .lv-grid"],
    ["catalog","/video/",".fxv-grid"],
    ["online","/online-zanyatiya/",".fh-video-list"],
    ["article","/blog-probely-po-anglijskomu-4-klass/",".fxb-article-body"]
   ]){
    await p.goto(origin+u,{waitUntil:"domcontentloaded"});
    const reject=p.getByText("Только необходимое",{exact:true});if(await reject.count()&&await reject.first().isVisible())await reject.first().click();
    const el=p.locator(sel).first();await el.scrollIntoViewIfNeeded();await p.waitForTimeout(100);
    const row=await audit(p,w,u);rows.push(row);if(row.errors.length)failures.push(row);
    if(w!==768&&name!=="article")await el.screenshot({path:path.join(out,name+"-"+w+".png"),animations:"disabled",timeout:15000});
   }
  }
  await live.close();
 }finally{await b.close();fs.writeFileSync(path.join(out,"card-report.json"),JSON.stringify(rows,null,2));}
 const counts=rows.reduce((a,r)=>[a[0]+r.cards,a[1]+r.padded,a[2]+r.where,a[3]+r.captions],[0,0,0,0]);
 console.log("Card geometry page/viewports:",rows.length,"cards/padded/branch/captions:",counts);
 if(failures.length){console.error(JSON.stringify(failures.slice(0,12),null,2));console.error("Failing page/viewports:",failures.length);process.exit(1);}
})().catch(e=>{console.error(e);process.exit(1);});
