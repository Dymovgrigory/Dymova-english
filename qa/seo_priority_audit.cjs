"use strict";
// Candidate-only QA. No customer submissions or outbound tracking.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const origin="http://127.0.0.1:8765";
const output=process.argv[2];
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN});
  let outboundPosts=0;
  try {
    for(const width of [320,390,1440]){
      const context=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1,reducedMotion:"reduce"});
      await context.route("**/*",r=>{
        if(r.request().method()==="POST"){outboundPosts++;return r.abort();}
        return r.request().url().startsWith(origin+"/")?r.continue():r.abort();
      });
      await context.addInitScript(()=>localStorage.setItem("fxb_cookie_consent_v1",JSON.stringify({v:"decline",t:Date.now()})));
      const p=await context.newPage();
      await p.goto(origin+"/blog-schot-na-anglijskom/",{waitUntil:"domcontentloaded"});
      const ref=p.locator(".fxb-number-reference");assert.equal(await ref.count(),1);
      const groups=ref.locator("details");assert.equal(await groups.count(),6);
      assert.equal(await ref.locator("tr[data-fxb-number]").count(),101);
      assert.equal(await ref.locator("details[open]").count(),1);
      assert.equal(await ref.locator('tr[data-fxb-number="0"] a').getAttribute("href"),"/chisla/0");
      const last=groups.last().locator("summary");
      await last.scrollIntoViewIfNeeded();await last.focus();await last.press("Enter");
      assert.equal(await groups.last().getAttribute("open"),"");
      assert.equal(await ref.locator('tr[data-fxb-number="99"] a').innerText(),"ninety-nine");
      assert.equal(await ref.locator('tr[data-fxb-number="100"] a').getAttribute("href"),"/chisla/100");
      assert.ok(await ref.locator('tr[data-fxb-number="100"]').isVisible());
      const layout=await ref.evaluate(el=>Array.from(el.querySelectorAll("summary,details[open] table,details[open] th,details[open] td")).every(node=>{
        const b=node.getBoundingClientRect();return b.left>=-2&&b.right<=innerWidth+2&&node.scrollWidth<=node.clientWidth+3;
      }));
      assert.ok(layout,"number reference overflows at width "+width);
      if(output){fs.mkdirSync(output,{recursive:true});await last.scrollIntoViewIfNeeded();await p.screenshot({path:path.join(output,"number-reference-"+width+".png")});}
      await p.goto(origin+"/online-zanyatiya/",{waitUntil:"domcontentloaded"});
      const heading=p.getByRole("heading",{name:"Онлайн-курсы английского для дошкольников и школьников"});
      assert.equal(await heading.count(),1);
      assert.ok(await heading.evaluate(e=>{const b=e.getBoundingClientRect();return b.left>=0&&b.right<=innerWidth+2&&e.scrollWidth<=e.clientWidth+2;}));
      assert.ok(await p.getByText("Младшие школьники: чтение, грамматика и разговорная практика.",{exact:true}).isVisible());
      await p.goto(origin+"/oge-anglijskij/",{waitUntil:"domcontentloaded"});
      const h=p.getByRole("heading",{level:1});assert.ok((await h.innerText()).includes("онлайн и очно"));
      const hero=p.locator(".fxb-hero").first();assert.ok((await hero.innerText()).includes("2 500 ₽ за 60 минут"));
      assert.ok(await hero.getByText("Записаться на бесплатную диагностику",{exact:true}).isVisible());
      assert.ok(!(await p.locator('meta[name="description"]').getAttribute("content")).includes("Группы"));
      if(output){await p.screenshot({path:path.join(output,"oge-hero-"+width+".png")});}
      await context.close();
    }
    const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
    try{
      await nojs.route("**/*",r=>r.request().url().startsWith(origin+"/")&&r.request().method()!=="POST"?r.continue():r.abort());
      const p=await nojs.newPage();await p.goto(origin+"/blog-schot-na-anglijskom/",{waitUntil:"domcontentloaded"});
      const last=p.locator(".fxb-number-reference details").last();await last.locator("summary").click();
      assert.ok(await last.locator('tr[data-fxb-number="100"]').isVisible());
    }finally{await nojs.close();}
    assert.equal(outboundPosts,0);
    console.log("SEO priority browser QA: 101 number rows, keyboard and no-JS details, 320/390/1440px containment, online courses and OGE price verified, no POST");
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
