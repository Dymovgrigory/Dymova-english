"use strict";
// Exercise the actual candidate quizzes in a mobile browser. No request leaves
// the local origin, no lead form is submitted, and no score is transmitted.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const origin="http://127.0.0.1:8765";
const cases=[
 {route:"test-uroven",count:15,answer:(i,q)=>q[i].answer,config:"FXB_TEST_QUESTIONS",result:"Ориентир: B1+",subject:"Тест уровня английского"},
 {route:"test-gotov-k-shkole",count:12,answer:()=>0,config:"FXB_GOTOV_QUESTIONS",result:"Большинство ответов положительные",subject:"Диагностика готовности к школе"},
 {route:"test-format",count:7,answer:()=>0,config:"FXB_FORMAT_QUESTIONS",result:"Мини-группа очно в Долгопрудном",subject:"Подбор формата занятий"},
];
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN});
 let attemptedPosts=0;
 const context=await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true,reducedMotion:"reduce"});
 try{
  await context.route("**/*",r=>{
   if(r.request().url().startsWith(origin+"/"))return r.continue();
   if(r.request().method()==="POST")attemptedPosts++;
   return r.abort();
  });
  await context.addInitScript(()=>localStorage.setItem("fxb_cookie_consent_v1",JSON.stringify({v:"decline",t:Date.now()})));
  for(const c of cases){
   const p=await context.newPage();await p.goto(origin+"/"+c.route+"/",{waitUntil:"domcontentloaded"});
   const config=await p.evaluate(k=>window[k],c.config);
   assert.equal(config.length,c.count);
   await p.locator("#fxb-qz-begin").click();
   for(let i=0;i<c.count;i++){
    await p.waitForFunction(({i,n})=>document.getElementById("fxb-qz-counter").textContent.trim()===`Вопрос ${i+1} из ${n}`,{i,n:c.count});
    const options=p.locator("#fxb-qz-options button");assert.ok(await options.count()>1);
    await options.nth(c.answer(i,config)).click();
   }
   const result=p.locator("#fxb-qz-result");
   await result.waitFor({state:"visible"});
   assert.ok((await result.innerText()).includes(c.result),c.route+" missing revised result");
   assert.equal(await result.locator('[data-fxb-subject]').getAttribute("data-fxb-subject"),c.subject);
   assert.ok((await result.evaluate(e=>{
    const b=e.getBoundingClientRect();return b.left>=-4&&b.right<=innerWidth+4;
   })),c.route+" result extends outside viewport");
   if(c.route==="test-uroven"){
    const link=result.locator('[data-seo-online="test-result-online"]');
    assert.equal(await link.count(),1);
    assert.equal(await link.getAttribute("href"),"/online-zanyatiya");
    assert.ok(await link.isVisible());
    assert.ok((await link.innerText()).includes("Родителям: первый онлайн-урок бесплатно"));
    assert.equal(await p.locator('[data-seo-online="test-article-online"]').count(),1);
    const events=await p.evaluate(()=>{
      const link=document.querySelector('[data-seo-online="test-result-online"]');
      const calls=[],old=window.ym,key="fxb_cookie_consent_v1",saved=localStorage.getItem(key);
      const prevent=e=>e.preventDefault();
      link.addEventListener("click",prevent);
      try {
        window.ym=(...args)=>calls.push(args);
        localStorage.setItem(key,JSON.stringify({v:"decline"})); link.click();
        const declined=calls.length;
        localStorage.setItem(key,JSON.stringify({v:"accept"})); link.click();link.click();
        return {declined,calls};
      }finally{
        window.ym=old; if(saved===null)localStorage.removeItem(key);else localStorage.setItem(key,saved);
        link.removeEventListener("click",prevent);
      }
    });
    assert.deepEqual(events,{declined:0,calls:[[109945462,"params",{fxb_online_funnel_v1:"program_click"}]]});
   }
   await p.locator("#fxb-qz-again").click();
   assert.equal(await p.locator("#fxb-qz-quiz").isVisible(),true);
   assert.equal((await p.locator("#fxb-qz-counter").innerText()).trim(),`Вопрос 1 из ${c.count}`);
   await p.close();
  }
  // Original fourth-grade VPR practice is local and uses the actual article entry.
  const vpr=await context.newPage();
  await vpr.goto(origin+"/blog-vpr-po-anglijskomu-4-klass/",{waitUntil:"domcontentloaded"});
  await vpr.locator('a[href="#vpr-practice"]').click();
  const practice=vpr.locator('[data-vpr-practice]');
  await practice.waitFor({state:"visible"});
  const correct=[2,0,1,2,1,0,2,1];
  for(let i=0;i<8;i++){
   const step=practice.locator('[data-vpr-step]:not([hidden])');
   assert.equal(await step.count(),1);
   assert.equal(await practice.locator('[data-vpr-counter]').innerText(),`Задание ${i+1} из 8`);
   assert.equal(await practice.locator('[data-vpr-reading]').isVisible(),i>=4);
   assert.equal(await step.locator("button").count(),3);
   assert.ok(await practice.evaluate(e=>{const r=e.getBoundingClientRect();return r.left>=-4&&r.right<=innerWidth+4;}));
   const wrong=i===1||i===7;
   await step.locator("button").nth(wrong?(correct[i]+1)%3:correct[i]).click();
   const feedback=await practice.locator('[data-vpr-feedback]').innerText();
   assert.ok(feedback.startsWith(wrong?"Пока не совсем.":"Верно!"));
   assert.equal(await step.locator("button:disabled").count(),3);
   await practice.locator('[data-vpr-next]').click();
  }
  assert.equal(await practice.locator('[data-vpr-score]').innerText(),"6 из 8 верных ответов");
  assert.equal(await practice.locator('[data-vpr-grammar]').innerText(),"Грамматика и лексика: 3 из 4");
  assert.equal(await practice.locator('[data-vpr-reading-score]').innerText(),"Чтение: 3 из 4");
  assert.equal(await practice.locator('[data-vpr-cta]').getAttribute("href"),"/online-zanyatiya");
  // Verify the native navigation reaches the actual online free-trial entry, without sending a lead.
  await practice.locator('[data-vpr-cta]').click();
  await vpr.waitForURL(origin+"/online-zanyatiya**");
  assert.ok(await vpr.locator('[data-fxb-subject="Первое бесплатное пробное занятие онлайн"]').count()>0);
  // Re-enter and exercise reset and keyboard focus before navigating away.
  await vpr.goto(origin+"/blog-vpr-po-anglijskomu-4-klass/",{waitUntil:"domcontentloaded"});
  for(let i=0;i<8;i++){
   await practice.locator('[data-vpr-step]:not([hidden]) button').nth(correct[i]).click();
   await practice.locator('[data-vpr-next]').click();
  }
  await practice.locator('[data-vpr-restart]').click();
  assert.equal(await practice.locator('[data-vpr-counter]').innerText(),"Задание 1 из 8");
  assert.equal(await practice.locator('[data-vpr-feedback]').innerText(),"");
  assert.ok(await practice.locator('[data-vpr-step]:not([hidden]) legend').evaluate(e=>document.activeElement===e));
  await vpr.close();
 }finally{await context.close();}
 const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});
 try{
  await nojs.route("**/*",r=>r.request().url().startsWith(origin+"/")?r.continue():r.abort());
  for(const c of cases){
   const p=await nojs.newPage();await p.goto(origin+"/"+c.route+"/",{waitUntil:"domcontentloaded"});
   const fallback=p.locator("noscript p").filter({hasText:"Если тест не открывается"});
   assert.equal(await fallback.isVisible(),true,c.route+" missing readable no-JS fallback");
   await p.close();
  }
  const vpr=await nojs.newPage();
  await vpr.goto(origin+"/blog-vpr-po-anglijskomu-4-klass/",{waitUntil:"domcontentloaded"});
  const practice=vpr.locator('[data-vpr-practice]');
  assert.equal(await practice.locator('[data-vpr-fallback]').isVisible(),true);
  assert.equal(await practice.locator('[data-vpr-step]').count(),8);
  await practice.locator('[data-vpr-step]').first().locator("summary").click();
  assert.equal(await practice.locator('[data-vpr-answer]').first().isVisible(),true);
  assert.equal(await practice.locator('[data-vpr-cta]').isVisible(),true);
  await vpr.close();
 }finally{await nojs.close();await browser.close();}
 assert.equal(attemptedPosts,0);
 console.log("Four mobile quizzes completed, result/CTA/restart and no-JS text verified; no outbound POST");
})().catch(e=>{console.error(e);process.exitCode=1});
