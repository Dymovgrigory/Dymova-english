"use strict";
// Candidate only. Every outbound request is blocked or intercepted; no real leads.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const origin="http://127.0.0.1:8765";
const campaign="/novogodnie-vecherinki";
const now=new Date("2026-12-23T18:00:00+03:00");
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN});
 let requests=[];
 const context=await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:1,reducedMotion:"reduce"});
 try {
  await context.route("**/*",async r=>{
   if(r.request().url().startsWith(origin+"/"))return r.continue();
   if(r.request().url()==="https://bot.dymova-english.ru/api/lead"){
    if(r.request().method()==="POST")requests.push(r.request().postDataJSON());
    return r.fulfill({status:200,headers:{"Access-Control-Allow-Origin":"*","Access-Control-Allow-Headers":"content-type","Access-Control-Allow-Methods":"POST, OPTIONS"},"contentType":"application/json",body:JSON.stringify({ok:true})});
   }
   return r.abort();
  });
  const page=await context.newPage();
  await page.clock.setFixedTime(now);
  await page.goto(origin+campaign+"/santa-vs-grinch/",{waitUntil:"domcontentloaded"});
  assert.equal(await page.locator('[data-party-slot]').count(),6);
  assert.equal(await page.locator('[data-party-slot]:disabled').count(),3);
  assert.equal(await page.locator('[data-party-slot]:not(:disabled)').count(),3);
  const past=page.locator('[data-party-slot]:disabled').first();
  assert.match(await past.innerText(),/Запись завершена/);
  await past.evaluate(e=>e.click());
  assert.equal(await page.locator('[data-party-dialog]').evaluate(e=>e.open),false);
  const future=page.locator('[data-party-slot]:not(:disabled)').first();
  const start=await future.getAttribute('data-session-start');
  assert.equal(start,"2026-12-25T18:30:00+03:00");
  const subject=await future.getAttribute('data-party-slot');
  await future.click();
  const form=page.locator('[data-party-form]');
  assert.equal(await page.locator('[data-party-dialog]').evaluate(e=>e.open),true);
  async function fill(){
   await form.locator('[name=parent]').fill("Синтетический тест");
   await form.locator('[name=child]').fill("Тестовый ребёнок");
   await form.locator('[name=birth]').fill("2017-01-01");
   await form.locator('[name=phone]').fill("+70000000000");
   await form.locator('[name=consent]').check();
  }
  await fill();
  await form.locator('button[type=submit]').click();
  await page.locator('[data-party-success]').waitFor({state:"visible"});
  assert.equal(requests.length,1);
  assert.equal(requests[0].course,subject);
  assert.equal(requests[0].source,"Сайт dymova-english.ru · "+subject);
  await page.locator('[data-party-close]').click();
  await future.click();
  await fill();
  await page.clock.setFixedTime(new Date(start));
  await form.locator('button[type=submit]').click();
  assert.match(await page.locator('[data-party-status]').innerText(),/Запись на этот сеанс завершена/);
  assert.equal(requests.length,1);
  await page.clock.setFixedTime(now);
  for(const route of ["reindeer-party","posledniy-snegopad"]){
   await page.goto(origin+campaign+"/"+route+"/",{waitUntil:"domcontentloaded"});
   assert.equal(await page.locator('[data-party-slot]').count(),1);
   assert.equal(await page.locator('[data-party-slot]:disabled').count(),1);
   assert.match(await page.locator('[data-party-booking-note]').innerText(),/Запись на эти даты завершена/);
  }
  await page.goto(origin+campaign+"/",{waitUntil:"domcontentloaded"});
  for(const route of ["reindeer","snowfall"]) assert.equal(await page.locator('[data-party-program="'+route+'"] [data-party-booking-link]').innerText(),"Расписание");
  assert.equal(await page.locator('[data-party-program="santa"] [data-party-booking-link]').innerText(),"Записаться");
  assert.equal(requests.length,1);

  // After the final December 2026 event: no campaign promotion on public discovery pages,
  // but all historical programme routes still load and the booking guard remains closed.
  const archiveNow=new Date("2026-12-30T12:00:00+03:00");
  await page.clock.setFixedTime(archiveNow);
  const evidence=process.argv[2];
  if(evidence)require("node:fs").mkdirSync(evidence,{recursive:true});
  const expectedEvents=["Мастер-классы","Киновечеринки на английском","Осенняя и Весенняя Академии","Выпускной","Открытые занятия в парках"];
  for(const width of [320,390,1440]){
   await page.setViewportSize({width,height:900});
   let response=await page.goto(origin+"/",{waitUntil:"domcontentloaded"});
   assert.equal(response.status(),200);
   assert.equal(await page.locator('.ny-announcement,[data-party-poster],a[href^="/novogodnie-vecherinki"]').count(),0);
   assert.equal(await page.locator('link[href*="/assets/christmas/campaign.css"],script[src*="/assets/christmas/campaign.js"]').count(),0);
   await page.locator("h1").first().waitFor({state:"visible"});
   if(evidence)await page.screenshot({path:require("node:path").join(evidence,"home-"+width+".png"),animations:"disabled"});
   response=await page.goto(origin+"/meropriyatiya/",{waitUntil:"domcontentloaded"});
   assert.equal(response.status(),200);
   assert.deepEqual(await page.locator("#fxb-program h3").allTextContents(),expectedEvents);
   assert.equal(await page.locator('a[href^="/novogodnie-vecherinki"]').count(),0);
   if(evidence)await page.locator("#fxb-program").screenshot({path:require("node:path").join(evidence,"events-"+width+".png"),animations:"disabled"});
  }
  await page.setViewportSize({width:390,height:844});
  for(const [route,count] of [["santa-vs-grinch",6],["reindeer-party",1],["posledniy-snegopad",1]]){
   const response=await page.goto(origin+campaign+"/"+route+"/",{waitUntil:"domcontentloaded"});
   assert.equal(response.status(),200);
   assert.equal(await page.locator("[data-party-slot]").count(),count);
   assert.equal(await page.locator("[data-party-slot]:disabled").count(),count);
   assert.match(await page.locator("[data-party-booking-note]").innerText(),/Запись на эти даты завершена/);
   await page.locator("[data-party-slot]").first().evaluate(e=>e.click());
   assert.equal(await page.locator("[data-party-dialog]").evaluate(e=>e.open),false);
  }
  assert.equal((await page.goto(origin+campaign+"/",{waitUntil:"domcontentloaded"})).status(),200);
  assert.equal(await page.locator("[data-party-program]").count(),3);
  assert.deepEqual(await page.locator("[data-party-booking-link]").allTextContents(),["Расписание","Расписание","Расписание"]);
  assert.equal(requests.length,1);
 }finally{await context.close();await browser.close();}
 console.log("Christmas booking: past/active/boundary, Moscow timestamps, unchanged mocked payload; no external lead requests");
})().catch(e=>{console.error(e);process.exitCode=1});
