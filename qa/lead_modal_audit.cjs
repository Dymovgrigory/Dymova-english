"use strict";
// Exercise the actual local site, with every external request intercepted.
// No real lead, CRM, analytics, or bot request is sent.
const { chromium } = require("playwright");
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const origin = "http://127.0.0.1:8765";
const out = process.argv[2] || "lead-modal-audit";
const subject = "Первое бесплатное пробное занятие онлайн";
const sizes = [[360,640],[390,640],[768,900],[1440,900]];
fs.mkdirSync(out,{recursive:true});
(async () => {
  const browser = await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN});
  try {
    for (const [width,height] of sizes) {
      const context = await browser.newContext({viewport:{width,height},deviceScaleFactor:1,
        isMobile:width<500,hasTouch:width<500,reducedMotion:"reduce"});
      let posts=[];
      await context.route("**/*", r => {
        const req=r.request();
        if(req.method()==="OPTIONS" && new URL(req.url()).pathname==="/api/lead") {
          return r.fulfill({status:204,headers:{"Access-Control-Allow-Origin":"*","Access-Control-Allow-Methods":"POST, OPTIONS","Access-Control-Allow-Headers":"Content-Type"}});
        }
        if(req.method()==="POST" && new URL(req.url()).pathname==="/api/lead") {
          posts.push(req.postDataJSON());
          return r.fulfill({status:200,contentType:"application/json",headers:{"Access-Control-Allow-Origin":"*"},body:'{"ok":true}'});
        }
        if(req.method()==="GET" && req.url().startsWith(origin+"/")) return r.continue();
        return r.abort();
      });
      await context.addInitScript(()=>localStorage.setItem("fxb_cookie_consent_v1",JSON.stringify({v:"decline",t:Date.now()})));
      const page=await context.newPage();
      await page.goto(origin+"/online-zanyatiya/",{waitUntil:"domcontentloaded"});
      await page.evaluate(async()=>{await document.fonts.ready;});
      await page.evaluate(()=>{
        const d=document.createElement("div");d.className="fxb-foxi-root";
        d.style.cssText="position:fixed;bottom:12px;right:12px;width:60px;height:60px;background:purple;z-index:2147483647";
        document.body.appendChild(d);
      });
      const diagnostic=page.locator('[data-fxb-subject="Онлайн-школа: диагностика (хаб)"]').first();
      await diagnostic.click();
      const diagModal=page.locator("#fxb-zayavka-modal");
      assert.equal(await diagModal.locator(".fxb-zview--form .fxb-ztitle").innerText(),"Бесплатная онлайн-диагностика");
      assert.equal(await diagModal.locator('[name="Предмет"]').inputValue(),"Онлайн-школа: диагностика (хаб)");
      await diagModal.locator(".fxb-modal__x").click();
      assert.equal(await diagModal.isVisible(),false);
      const heroOpener=page.locator('#fh-hero [data-fxb-subject="'+subject+'"]');
      const opener=page.locator('#fh-price [data-fxb-subject="'+subject+'"]');
      assert.equal(await opener.count(),1);
      assert.equal(await opener.innerText(),"Записаться на бесплатный онлайн-урок");
      await opener.click();
      const modal=page.locator("#fxb-zayavka-modal");
      const box=modal.locator(".fxb-zbox");
      const title=modal.locator(".fxb-zview--form .fxb-ztitle");
      await title.waitFor({state:"visible"});
      assert.equal(await title.innerText(),"Бесплатный пробный онлайн-урок");
      assert.equal(await modal.locator('[name="Предмет"]').inputValue(),subject);
      assert.equal(await modal.locator('[name="Раздел"]').inputValue(),"Стоимость");
      assert.equal(await page.locator(".fxb-foxi-root").isVisible(),false);
      assert.equal(await modal.locator(".fxb-zview--thanks").isVisible(),false);
      const initial=await box.evaluate(el=>{
        const r=el.getBoundingClientRect(), h=el.querySelector(".fxb-zhead").getBoundingClientRect();
        const children=[...el.querySelectorAll(".fxb-zfield input,.fxb-zfield select")].map(x=>x.getBoundingClientRect());
        return {top:r.top,bottom:r.bottom,left:r.left,right:r.right,height:r.height,scroll:el.scrollHeight,
          headTop:h.top,headHeight:h.height,viewport:visualViewport.height,
          overflow:children.some(c=>c.left<r.left+6||c.right>r.right-6),
          documentOverflow:document.documentElement.scrollWidth>innerWidth+1};
      });
      assert(initial.top>=0 && initial.bottom<=initial.viewport+2,"Dialog outside viewport "+JSON.stringify(initial));
      assert(!initial.overflow && !initial.documentOverflow,"Horizontal clipping "+JSON.stringify(initial));
      if(width<500) assert(initial.headHeight<155, "Mobile header too tall "+JSON.stringify(initial));
      await page.screenshot({path:path.join(out,width+"-open.png")});
      const date=modal.locator('[name="BirthDate"]');
      await date.fill("2016-02-03");
      const child=modal.locator('[name="ChildName"]');
      await child.fill("Synthetic QA");
      const exp=modal.locator('[name="Experience"]');
      await exp.selectOption({index:1});
      const name=modal.locator('[name="Name"]');
      await name.fill("Synthetic QA");
      const phone=modal.locator('[name="Phone"]');
      await phone.fill("+70000000000");
      const button=modal.locator(".fxb-zsubmit");
      await button.scrollIntoViewIfNeeded();
      const bottom=await box.evaluate(el=>{
        const r=el.getBoundingClientRect(), h=el.querySelector(".fxb-zhead").getBoundingClientRect();
        const b=el.querySelector(".fxb-zsubmit").getBoundingClientRect();
        return {scroll:el.scrollTop,top:r.top,bottom:r.bottom,headTop:h.top,buttonTop:b.top,buttonBottom:b.bottom};
      });
      assert(bottom.buttonTop>=bottom.top && bottom.buttonBottom<=bottom.bottom+1,"Submit occluded");
      if(width<500) assert(bottom.scroll>100 && bottom.headTop<initial.headTop-100,"Heading didn't scroll");
      await page.screenshot({path:path.join(out,width+"-submit.png")});
      await button.click();
      await modal.locator(".fxb-zview--thanks").waitFor({state:"visible"});
      assert.equal(posts.length,1);
      assert.equal(posts[0].course,subject);
      assert.equal(posts[0].birthday,"2016-02-03");
      assert(posts[0].comment.startsWith("Стоимость;"),"Price CTA section must reach existing CRM payload");
      assert.equal(await box.evaluate(el=>el.scrollTop),0);
      await page.screenshot({path:path.join(out,width+"-success.png")});
      await modal.locator(".fxb-modal__x").click();
      assert.equal(await modal.isVisible(),false);
      assert.equal(await page.locator(".fxb-foxi-root").isVisible(),true);
      await heroOpener.click();
      await title.waitFor();
      assert.equal(await modal.locator('[name="Раздел"]').inputValue(),"Первый экран");
      assert.equal(await box.evaluate(el=>el.scrollTop),0,"Reopened form at old scroll offset");
      await page.keyboard.press("Escape");
      assert.equal(await modal.isVisible(),false);
      console.log(width+"x"+height+": compact header, scroll, fields, mock submit, close/reopen PASS",initial,bottom);
      // National city route: preserve the hidden source, show the actual
      // diagnostic name, then verify the separate free-trial option.
      const city=width===360?"moskva":width===390?"novosibirsk":width===768?"kazan":"rostov-na-donu";
      await page.goto(origin+"/geo/"+city+"/",{waitUntil:"domcontentloaded"});
      const cityModal=page.locator("#fxb-zayavka-modal");
      assert.equal(await cityModal.count(),1);
      const cityDiag=page.locator('[data-fxb-subject^="Запись онлайн из"]').first();
      const citySubject=await cityDiag.getAttribute("data-fxb-subject");
      assert.equal(await cityDiag.innerText(),"Бесплатная диагностика");
      await cityDiag.click();
      const ct=cityModal.locator(".fxb-zview--form .fxb-ztitle");
      await ct.waitFor();
      assert.equal(await ct.innerText(),"Бесплатная онлайн-диагностика");
      assert.equal(await cityModal.locator('[name="Предмет"]').inputValue(),citySubject);
      for(const name of ["ChildName","BirthDate","Experience","Name","Phone","Course"])
        assert.equal(await cityModal.locator('[name="'+name+'"]').count(),1);
      assert.equal(await cityModal.locator('[name="BirthDate"]').getAttribute("required"),"");
      await cityModal.locator(".fxb-modal__x").click();
      await page.locator('[data-fxb-subject="'+subject+'"]').first().click();
      await ct.waitFor();
      assert.equal(await ct.innerText(),"Бесплатный пробный онлайн-урок");
      assert.equal(await cityModal.locator('[name="Предмет"]').inputValue(),subject);
      await cityModal.locator(".fxb-modal__x").click();
      assert.equal(await cityModal.isVisible(),false);
      assert.equal(await page.locator('[data-seo-online="geo-program"]').count(),1);
      assert.equal(posts.length,1,"No extra request from city page");
      console.log("City "+city+": distinct diagnostic/trial labels and original fields PASS");
      // Mixed trial page: the online actions use the existing full modal;
      // the paid in-person option must still route separately.
      await page.goto(origin+"/probnoe-zanyatie/",{waitUntil:"domcontentloaded"});
      const trialModal=page.locator("#fxb-zayavka-modal");
      const onlineActions=page.locator('[data-fxb-subject="'+subject+'"]');
      assert.equal(await onlineActions.count(),3);
      for(const section of ["Первый экран","Стоимость первого занятия","Финальный блок"]){
        const a=page.locator('[data-fxb-subject="'+subject+'"][data-fxb-window="'+section+'"]');
        assert.equal(await a.count(),1);
        assert.equal(await a.innerText(),"Попробовать онлайн-урок бесплатно");
        await a.click();
        const t=trialModal.locator(".fxb-zview--form .fxb-ztitle");
        await t.waitFor();
        assert.equal(await t.innerText(),"Бесплатный пробный онлайн-урок");
        assert.equal(await trialModal.locator('[name="Предмет"]').inputValue(),subject);
        assert.equal(await trialModal.locator('[name="Раздел"]').inputValue(),section);
        for(const name of ["ChildName","BirthDate","Course","Experience","Name","Phone"])
          assert.equal(await trialModal.locator('[name="'+name+'"]').count(),1);
        if(width===390 && section==="Стоимость первого занятия"){
          await trialModal.locator('[name="BirthDate"]').fill("2016-02-03");
          await trialModal.locator('[name="ChildName"]').fill("Synthetic QA");
          await trialModal.locator('[name="Experience"]').selectOption({index:1});
          await trialModal.locator('[name="Name"]').fill("Synthetic QA");
          await trialModal.locator('[name="Phone"]').fill("+70000000000");
          await trialModal.locator(".fxb-zsubmit").click();
          await trialModal.locator(".fxb-zview--thanks").waitFor({state:"visible"});
          assert.equal(posts.length,2);
          assert.equal(posts[1].course,subject);
          assert.equal(posts[1].birthday,"2016-02-03");
          assert(posts[1].comment.startsWith("Стоимость первого занятия;"));
        }
        await trialModal.locator(".fxb-modal__x").click();
      }
      assert.equal(await page.locator('[data-fxb-subject="Запись на пробное занятие"]').count(),3);
      await page.locator('[data-fxb-subject="Запись на пробное занятие"]').first().click();
      assert.equal(await trialModal.locator('[name="Предмет"]').inputValue(),"Запись на пробное занятие");
      await trialModal.locator(".fxb-modal__x").click();
      assert.equal(posts.length,width===390?2:1);
      console.log("Mixed trial page: separate online/paid actions, full fields and mocked price submission PASS");
      await context.close();
    }
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
