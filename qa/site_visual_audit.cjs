"use strict";
// Build QA only. The browser is isolated from all live analytics, forms and third parties.
const { chromium } = require("playwright");
const fs = require("node:fs");
const path = require("node:path");
const origin="http://127.0.0.1:8765";
const out=process.argv[2] || "visual-audit";
const pages=[
  ["online-hub","/online-zanyatiya/"],
  ["online-age","/onlajn-anglijskij-7-10-let/"],
  ["online-age-5-6","/onlajn-anglijskij-5-6-let/"],
  ["online-age-11-14","/onlajn-anglijskij-11-14-let/"],
  ["online-age-15-17","/onlajn-anglijskij-15-17-let/"],
  ["online-single-age","/onlajn-anglijskij-dlya-detej-9-let/"],
  ["online-single-5","/onlajn-anglijskij-dlya-detej-5-let/"],
  ["online-single-6","/onlajn-anglijskij-dlya-detej-6-let/"],
  ["online-single-7","/onlajn-anglijskij-dlya-detej-7-let/"],
  ["online-single-8","/onlajn-anglijskij-dlya-detej-8-let/"],
  ["online-single-10","/onlajn-anglijskij-dlya-detej-10-let/"],
  ["online-single-11","/onlajn-anglijskij-dlya-detej-11-let/"],
  ["online-single-12","/onlajn-anglijskij-dlya-detej-12-let/"],
  ["online-city","/geo/moskva/"],
  ["online-city-sankt-peterburg","/geo/sankt-peterburg/"],
  ["online-city-novosibirsk","/geo/novosibirsk/"],
  ["online-city-ekaterinburg","/geo/ekaterinburg/"],
  ["online-city-kazan","/geo/kazan/"],
  ["online-city-nizhnij-novgorod","/geo/nizhnij-novgorod/"],
  ["online-city-chelyabinsk","/geo/chelyabinsk/"],
  ["online-city-samara","/geo/samara/"],
  ["online-city-omsk","/geo/omsk/"],
  ["online-city-rostov-na-donu","/geo/rostov-na-donu/"],
  ["trial","/probnoe-zanyatie/"],
  ["pricing","/tseny/"],
  ["article","/blog-kak-vybrat-onlajn-shkolu-anglijskogo/"],
  ["article-kak-prohodit-urok-onlajn","/blog-kak-prohodit-urok-onlajn/"],
  ["article-onlajn-podgotovka-k-oge-anglijskij","/blog-onlajn-podgotovka-k-oge-anglijskij/"],
  ["article-skolko-stoyat-onlajn-zanyatiya-anglijskim","/blog-skolko-stoyat-onlajn-zanyatiya-anglijskim/"],
  ["article-onlajn-anglijskij-chasovye-poyasa","/blog-onlajn-anglijskij-chasovye-poyasa/"],
  ["article-vpr-po-anglijskomu-4-klass","/blog-vpr-po-anglijskomu-4-klass/"],
  ["article-present-simple-detyam","/blog-present-simple-detyam/"],
  ["article-vremena-dlya-shkolnikov","/blog-vremena-dlya-shkolnikov/"],
  ["article-transkripciya-dlya-detej","/blog-transkripciya-dlya-detej/"],
  ["article-present-simple-dlya-roditelej","/blog-present-simple-dlya-roditelej/"],
  ["article-frazy-na-anglijskom-dlya-detej","/blog-frazy-na-anglijskom-dlya-detej/"],
  ["article-skolko-slov-shkolniku","/blog-skolko-slov-shkolniku/"],
  ["spotlight5-baseline","/spotlight-5-klass/"],
  ["summer-online-baseline","/podderzhivayushchie-online/"],
  ["diagnostic-baseline","/diagnostika/"]
];
const widths=[360,390,768,1440];
fs.mkdirSync(out,{recursive:true});
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN});
  const rows=[];
  try {
    for (const width of widths) {
      for (const [key,route] of pages) {
        const context=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1,
                                              isMobile:width<500,hasTouch:width<500,reducedMotion:"reduce"});
        await context.route("**/*",r=>{
          const req=r.request();
          if(req.url().startsWith(origin+"/")) return r.continue();
          if(key==="diagnostic-baseline"&&req.method()==="GET"&&req.url()==="https://bot.dymova-english.ru/api/platform/diagnostics/slots"){
            return r.fulfill({status:200,contentType:"application/json",headers:{"Access-Control-Allow-Origin":"*"},body:JSON.stringify({filials:[{id:101,caption:"Тестовый филиал"}],data:[{label:"09:30",filial:"Тестовый филиал"},{label:"16:00",filial:"Тестовый филиал"}]})});
          }
          return r.abort();
        });
        await context.addInitScript(()=>localStorage.setItem("fxb_cookie_consent_v1",JSON.stringify({v:"decline",t:Date.now()})));
        const page=await context.newPage();
        const response=await page.goto(origin+route,{waitUntil:"domcontentloaded",timeout:30000});
        if (!response || response.status()!==200) throw new Error(key+" HTTP "+response?.status());
        await page.evaluate(async()=>{await document.fonts.ready;});
        await page.waitForTimeout(300);
        if(key==="diagnostic-baseline"){
          const field=page.locator("#fxd-form input[name=parent_name]");
          await field.fill("Synthetic QA");
          await page.locator("#fxd-form [data-slot='1']").click();
          if(await field.inputValue()!=="Synthetic QA") throw new Error("Diagnostic slot erased typed field");
          if(await page.locator("#fxd-form [data-slot='1']").getAttribute("aria-pressed")!=="true") throw new Error("Diagnostic slot state not accessible");
          await field.fill("");
          await page.evaluate(()=>scrollTo(0,0));
        }
        const stats=await page.evaluate(()=>{
          const root=document.querySelector("#fxb-diagnostics-page.foxi-diagnostics-v2") || document.querySelector("#fxb-page.foxi-hub-v2") || document.querySelector(".fxo") || document.querySelector("#fxb-page") || document.body;
          const visible=[...root.querySelectorAll("a,button,h1,h2,h3,p,article,section")].filter(e=>{
            const r=e.getBoundingClientRect(),s=getComputedStyle(e);
            return r.width>0&&r.height>0&&s.visibility!=="hidden"&&s.display!=="none";
          });
          const describe=e=>({tag:e.tagName,cls:String(e.className).slice(0,90),text:(e.textContent||"").trim().slice(0,95),right:Math.round(e.getBoundingClientRect().right),left:Math.round(e.getBoundingClientRect().left)});
          const diagnostic=root.classList.contains("foxi-diagnostics-v2");
          const heroTitle=root.querySelector(".fh-hero h1")||(diagnostic?root.querySelector(".fxb-head h1"):null);
          const diagForm=diagnostic?root.querySelector(".fxd-form-shell"):null;
          const lineHeight=heroTitle?parseFloat(getComputedStyle(heroTitle).lineHeight):0;
          const final=root.querySelector(".fh-final-layout");
          const finalTitle=final?.querySelector("h2");
          const finalActions=final?.querySelector(".fh-actions");
          let finalLayout=null;
          if(finalTitle&&finalActions){
            const text=finalTitle.parentElement, box=text.getBoundingClientRect(), actions=finalActions.getBoundingClientRect();
            const range=document.createRange();range.selectNodeContents(finalTitle);
            const lines=[...range.getClientRects()].filter(r=>r.width>0&&r.height>0);
            const overlaps=lines.some(r=>r.left<actions.right&&r.right>actions.left&&r.top<actions.bottom&&r.bottom>actions.top);
            finalLayout={titleLines:Math.round(finalTitle.getBoundingClientRect().height/parseFloat(getComputedStyle(finalTitle).lineHeight)),titleWidth:Math.round(box.width),overlaps,clipped:lines.some(r=>r.right>box.right+2||r.left<box.left-2)};
          }
          const firstTrial=visible.find(e=>e.getAttribute("data-fxb-subject")==="Первое бесплатное пробное занятие онлайн");
          return {viewport:innerWidth,scrollWidth:document.documentElement.scrollWidth,
            diagnostic,diagnosticFormTop:diagForm?Math.round(diagForm.getBoundingClientRect().top):null,finalLayout,heroTitleLines:heroTitle&&lineHeight?Math.round(heroTitle.getBoundingClientRect().height/lineHeight):null,
            firstTrialBottom:firstTrial?Math.round(firstTrial.getBoundingClientRect().bottom):null,
            singleAge:root.classList.contains("foxi-single-age-v2"),
            pageHeight:document.documentElement.scrollHeight, contentHeight:Math.round(root.getBoundingClientRect().height),
            redesigned:root.classList.contains("foxi-hub-v2")||root.classList.contains("foxi-diagnostics-v2"),
            sections:root.querySelectorAll("section").length,
            h1:root.querySelectorAll("h1").length,
            longParagraphs:visible.filter(e=>e.tagName==="P"&&e.textContent.trim().length>280).map(describe).slice(0,12),
            overflowing:visible.filter(e=>{const r=e.getBoundingClientRect();return r.right>innerWidth+4||r.left< -4}).map(describe).slice(0,20),
            trialButtons:visible.filter(e=>e.getAttribute("data-fxb-subject")==="Первое бесплатное пробное занятие онлайн").map(e=>({width:Math.round(e.getBoundingClientRect().width),height:Math.round(e.getBoundingClientRect().height),...describe(e)}))
          };
        });
        // Capture actual top area, then scroll through the complete layout to trigger local lazy content.
        await page.screenshot({path:path.join(out,`${key}-${width}-hero.png`),animations:"disabled"});
        for (let y=800;y<stats.pageHeight;y+=800) {
          await page.evaluate(y=>scrollTo(0,y),y);
          await page.waitForTimeout(70);
        }
        await page.evaluate(()=>scrollTo(0,0));
        await page.waitForTimeout(150);
        await page.screenshot({path:path.join(out,`${key}-${width}-full.png`),fullPage:true,animations:"disabled"});
        if(key==="article-present-simple-detyam"){
          const practice=page.locator("[data-ps-practice]");
          if(!await practice.isVisible()||await page.locator("[data-ps-fallback]").isVisible()) throw new Error("Practice failed to initialise");
          await practice.screenshot({path:path.join(out,`practice-${width}-start.png`),animations:"disabled"});
          const selections=[1,1,2,0,2,1]; // one deliberate mistake, score 5/6
          for(let i=0;i<selections.length;i++){
            const step=practice.locator("[data-ps-step]").nth(i);
            if(!await step.isVisible()) throw new Error("Wrong practice step");
            const buttons=step.locator("button");
            if(await buttons.count()!==3) throw new Error("Wrong number of answer options");
            const selected=buttons.nth(selections[i]);
            if(width>=768&&i===0){await selected.focus();await selected.press("Enter");}else{await selected.click();}
            if(await step.locator("button:disabled").count()!==3) throw new Error("Practice accepted repeat answers");
            if(!(await practice.locator("[data-ps-feedback]").innerText()).trim()) throw new Error("Missing answer feedback");
            if(i===1){
              await practice.screenshot({path:path.join(out,`practice-${width}-feedback.png`),animations:"disabled"});
            }
            await practice.locator("[data-ps-next]").click();
          }
          if(await practice.locator("[data-ps-score]").innerText()!=="5 из 6 верных ответов") throw new Error("Incorrect practice score");
          if(await practice.locator(".ps-link").getAttribute("href")!=="/online-zanyatiya") throw new Error("Wrong practice CTA");
          await practice.screenshot({path:path.join(out,`practice-${width}-result.png`),animations:"disabled"});
          const geometry=await practice.evaluate(el=>{
            const r=el.getBoundingClientRect();
            return {left:r.left,right:r.right,width:innerWidth,scroll:document.documentElement.scrollWidth};
          });
          if(geometry.left<-2||geometry.right>geometry.width+2||geometry.scroll>geometry.width+4) throw new Error("Practice overflow");
          await practice.locator("[data-ps-restart]").click();
          if(await practice.locator("[data-ps-counter]").innerText()!=="Задание 1 из 6") throw new Error("Practice did not reset");
          if(await practice.locator("[data-ps-step]").nth(0).locator("button:enabled").count()!==3) throw new Error("Practice remained locked");
          if(width===390){
            const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width,height:900}});
            await nojs.route("**/*",r=>r.request().url().startsWith(origin+"/")?r.continue():r.abort());
            const nojsPage=await nojs.newPage();
            await nojsPage.goto(origin+route,{waitUntil:"domcontentloaded"});
            if(!await nojsPage.locator("[data-ps-fallback]").isVisible()||await nojsPage.locator("[data-ps-practice]").isVisible()) throw new Error("No-JS exercise fallback missing");
            await nojs.close();
          }
        }
        rows.push({key,route,width,...stats});
        console.log(key,width,"overflow",stats.scrollWidth-stats.viewport,"height",stats.pageHeight,"sections",stats.sections);
        await context.close();
      }
    }
  } finally { await browser.close(); }
  fs.writeFileSync(path.join(out,"layout-report.json"),JSON.stringify(rows,null,2));
  // Baseline reports deficiencies instead of pretending the old site is accepted.
  // Set SITE_VISUAL_STRICT=1 on subsequent release candidates.
  if (rows.some(r=>(r.redesigned||process.env.SITE_VISUAL_STRICT==="1") && (r.scrollWidth>r.viewport+4||r.h1!==1||r.trialButtons.some(x=>x.height<44)))) {
    throw new Error("Visual geometric checks failed; inspect screenshots before release.");
  }
  if(rows.some(r=>r.redesigned&&r.finalLayout&&(r.finalLayout.overlaps||r.finalLayout.clipped||(r.width>=1200&&(r.finalLayout.titleWidth<280||r.finalLayout.titleLines>4))))){
    throw new Error("Final call-to-action overlaps, clips or squeezes its heading.");
  }
  if(rows.some(r=>r.diagnostic&&(r.heroTitleLines===null||r.heroTitleLines>3||r.diagnosticFormTop===null||(r.width<=660&&r.diagnosticFormTop>850)))){
    throw new Error("Diagnostic title or form extends beyond first-screen budget.");
  }
  if (rows.some(r=>r.singleAge && (r.heroTitleLines===null||r.heroTitleLines>4||r.firstTrialBottom===null||r.firstTrialBottom>900))) {
    throw new Error("Single-age hero title or primary action extends beyond the editorial first-screen budget.");
  }
})().catch(e=>{console.error(e);process.exitCode=1});
