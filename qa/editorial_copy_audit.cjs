"use strict";
// Candidate-only browser smoke for the manually reviewed pages. All external
// requests, including analytics and actual lead submissions, are blocked.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const origin = "http://127.0.0.1:8765";
const pages = {
  "/": ["вместе с Фоксинбургом!", "Как начать обучение в Фоксинбурге", "Помогаем разобраться со школьными заданиями"],
  "/about/": ["Наши принципы обучения", "Связь с родителями"],
  "/diagnostika/": ["и рекомендации по обучению"],
  "/online-zanyatiya/": ["Частые вопросы родителей", "Приходите на бесплатный онлайн-урок"],
  "/probnoe-zanyatie/": ["Знакомство с уроком", "Стоимость первого занятия"],
  "/tseny/": ["Бесплатная диагностика", "Скидка при оплате за год"],
  "/kursy-anglijskogo-dlya-detej/": ["Программа на несколько лет"],
  "/doshkolniki/": ["Успехи ребёнка"],
  "/podrostki/": ["Чему учатся подростки"],
  "/anglijskij-dlya-vzroslyh/": ["Разговорная практика"],
  "/kitajskij-yazyk/": ["Изучаем произношение, тоны, иероглифы и разговорные фразы."],
  "/nemeckij-yazyk/": ["Грамматика и произношение"],
  "/kontakty/": ["Позвоните, напишите нам или посетите ближайший филиал."],
  "/russkij-kak-inostrannyj/": ["Как проходят индивидуальные занятия", "Русский как иностранный в Фоксинбурге", "Кому подойдут занятия"],
  "/blog-rki-s-chego-nachat/": ["Чем полезны индивидуальные занятия"],
  "/novosti-rki-russkij-kak-inostrannyj/": ["Мы открыли направление «Русский как иностранный» для тех, кому русский язык не родной. На занятиях можно учиться общаться в быту, на работе и в учёбе."],
  "/blog-onlajn-russkij-kak-inostrannyj/": ["Как проходят занятия для взрослых"],
  "/mladshie-shkolniki/": ["Программа обучения по годам", "Чтение и звуки букв"],
  "/preparation/": ["Два года подготовки к школе", "Самостоятельность и самоконтроль"],
  "/standartnye-offline/": ["Очные занятия в мини-группах", "Как проходят занятия в филиалах"],
  "/reading/": ["Звуки букв"],
  "/grammar/": ["Подготовьтесь к новому учебному году", "Понятные объяснения"],
  "/ispanskij-yazyk/": ["Изучаем произношение, слова, грамматику и учимся составлять фразы по-испански."],
  "/onlajn-anglijskij-5-6-let/": ["Первые слова в игре", "60 минут в небольшой группе с преподавателем."],
  "/onlajn-anglijskij-7-10-let/": ["60 минут в небольшой группе с преподавателем."],
  "/onlajn-anglijskij-11-14-let/": ["60 минут в небольшой группе с преподавателем."],
  "/onlajn-anglijskij-15-17-let/": ["Подготовка к уровню B2"],
  "/geo/moskva/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/sankt-peterburg/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/novosibirsk/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/ekaterinburg/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/kazan/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/nizhnij-novgorod/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/chelyabinsk/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/samara/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/omsk/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/geo/rostov-na-donu/": ["Как проходят занятия онлайн", "Стоимость онлайн-занятий"],
  "/repetitor/": ["Занятия по вашим целям", "Обучение в вашем темпе"],
  "/repetitor-nachalnaya-shkola/": ["Повторение школьной программы"],
  "/razgovornyj-anglijskij/": ["Учимся разговаривать по-английски"],
  "/nositel-yazyka/": ["Разговорные встречи"],
  "/kursy-v-dolgoprudnom/": ["Правила чтения, грамматика и разговорная практика с учётом школьной программы. Программа 1–4 классов — от 9 000 ₽/мес."],
  "/chisla/1/": ["I'm one year old.", "the first page"],
  "/chisla/21/": ["I'm twenty-one years old.", "the twenty-first page"],
  "/chisla/100/": ["the one hundredth page"]
};
(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME_BIN});
  const output = process.argv[2] || "editorial-audit";
  fs.mkdirSync(output,{recursive:true});
  const rows=[];
  try {
    for (const width of [360,390,768,1440]){
      const context=await browser.newContext({viewport:{width,height:900},deviceScaleFactor:1,isMobile:width<500,hasTouch:width<500,reducedMotion:"reduce"});
      await context.route("**/*",r=>r.request().url().startsWith(origin+"/")?r.continue():r.abort());
      await context.addInitScript(()=>localStorage.setItem("fxb_cookie_consent_v1",JSON.stringify({v:"decline",t:Date.now()})));
      for (const [route,expected] of Object.entries(pages)){
        const page=await context.newPage();
        const response=await page.goto(origin+route,{waitUntil:"domcontentloaded",timeout:30000});
        assert.equal(response.status(),200);
        await page.evaluate(async()=>{await document.fonts.ready;});
        await page.waitForTimeout(route==="/"?1000:400);
        // The September promotion is obsolete and deliberately left in the
        // source with its original end date. Check the actual rendered state.
        if(route==="/") assert.equal(await page.locator("#fxb-event").isVisible(),false);
        const found=await page.evaluate(expected=>{
          const normalize=s=>s.replace(/\s+/g," ").trim();
          return expected.map(text=>{
            const matches=[...document.querySelectorAll("h1,h2,h3,h4,p,span,a,button,b,strong")].filter(e=>{
              const r=e.getBoundingClientRect(),s=getComputedStyle(e);
              return normalize(e.innerText||"")===text && r.width>0&&r.height>0&&s.display!=="none"&&s.visibility!=="hidden";
            });
            const e=matches.find(el=>!matches.some(child=>child!==el&&el.contains(child)))||matches[0];
            if(!e)return {text,visible:false};
            const r=e.getBoundingClientRect();const range=document.createRange();range.selectNodeContents(e);
            const lines=[...range.getClientRects()].filter(r=>r.width>0&&r.height>0);
            return {text,visible:true,left:r.left,right:r.right,viewport:innerWidth,
              lineBounds:lines.map(l=>({left:l.left,right:l.right}))};
          });
        },expected);
        for (const item of found) {
          assert.ok(item.visible,route+" missing visible copy: "+item.text);
          assert.ok(item.lineBounds.every(l=>l.left>=-4&&l.right<=item.viewport+4),route+" editorial text exceeds viewport: "+item.text);
        }
        const key=route==="/"?"home":route.replaceAll("/","");
        await page.screenshot({path:path.join(output,key+"-"+width+".png"),animations:"disabled"});
        rows.push({route,width,found});
        await page.close();
      }
      await context.close();
    }
  }finally{await browser.close();}
  fs.writeFileSync(path.join(output,"report.json"),JSON.stringify(rows,null,2));
  console.log("Editorial browser page/viewports:",rows.length);
})().catch(e=>{console.error(e);process.exitCode=1});
