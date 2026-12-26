"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const aliases=["to-be","have-got","there-is-there-are","can-cant","artikli-anglijskij","mnozhestvennoe-chislo",
 "predlogi-mesta","voprositelnye-slova","nepravilnye-glagoly","mestoimeniya-anglijskij"].map(x=>"blog-"+x+"-detyam");
const base=process.env.FOX_LOCAL_URL || "http://127.0.0.1:8768";
const out=process.env.FOX_SCREENSHOTS;
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN, args:["--no-sandbox"]});
 const ctx=await browser.newContext({javaScriptEnabled:false, reducedMotion:"reduce"});
 await ctx.route("**/*",r=>r.request().url().startsWith(base+"/") ? r.continue() : r.abort());
 try{
  const page=await ctx.newPage(); let checks=0, cards=0;
  for(const w of [320,390,768,1440]){
   await page.setViewportSize({width:w,height:900});
   for(const alias of aliases){
    const response=await page.goto(base+"/"+alias+"/",{waitUntil:"domcontentloaded"});
    assert.equal(response.status(),200,alias);
    await page.locator("#fxb-page h1").waitFor();
    const info=await page.evaluate(()=>{
      const errors=[]; const viewport=innerWidth;
      const selectors=".fox-lesson-example,.fox-lesson-quick,.fox-lesson-practice details";
      const els=[...document.querySelectorAll(selectors)];
      const inside=e=>{
        const r=e.getBoundingClientRect(),s=getComputedStyle(e);
        const paddingLeft=parseFloat(s.paddingLeft),paddingRight=parseFloat(s.paddingRight);
        if(r.left<-2||r.right>viewport+2||paddingLeft<12||paddingRight<12) errors.push({class:e.className,text:e.textContent.slice(0,40),left:r.left,right:r.right,paddingLeft,paddingRight,viewport});
        for(const child of e.querySelectorAll(":scope > :is(strong,span,p,summary)")){
          if(child.getBoundingClientRect().height<1)continue;
          const range=document.createRange(); range.selectNodeContents(child);
          for(const rect of range.getClientRects()){if(rect.width>1&&(rect.left<r.left+paddingLeft-2||rect.right>r.right-paddingRight+2)) errors.push({class:e.className,kind:"text-outside",text:child.textContent.slice(0,50)});}
        }
      };
      els.forEach(inside);
      return {errors,cards:els.length,article:!!document.querySelector(".foxi-article-v2"),questions:document.querySelectorAll(".fox-lesson-practice details").length,bodyScroll:document.documentElement.scrollWidth};
    });
    assert.equal(info.article,true,alias);
    assert.equal(info.questions,4,alias);
    assert.equal(info.errors.length,0,JSON.stringify({w,alias,errors:info.errors}));
    assert(info.bodyScroll<=w+2,JSON.stringify({w,alias,bodyScroll:info.bodyScroll}));
    const q=page.locator(".fox-lesson-practice details").first();
    assert.equal(await q.getAttribute("open"),null);
    await q.locator("summary").focus(); await page.keyboard.press("Enter");
    assert.notEqual(await q.getAttribute("open"),null);
    assert(await q.locator("p").isVisible());
    if(out&&alias==="blog-to-be-detyam"&&(w===390||w===1440)){
      fs.mkdirSync(out,{recursive:true});await page.evaluate(()=>document.fonts.ready);
      await page.locator("#fxb-page h1").scrollIntoViewIfNeeded();
      await page.screenshot({path:path.join(out,"article-"+w+".png"),animations:"disabled"});
      await page.locator(".fox-lesson-examples").first().scrollIntoViewIfNeeded();
      await page.screenshot({path:path.join(out,"examples-"+w+".png"),animations:"disabled"});
      await q.scrollIntoViewIfNeeded();
      await page.screenshot({path:path.join(out,"practice-"+w+".png"),animations:"disabled"});
    }
    ++checks;cards+=info.cards;
   }
  }
  console.log(`Verified ${checks} responsive article renders and keyboard answer controls; ${cards} padded cards`);
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
