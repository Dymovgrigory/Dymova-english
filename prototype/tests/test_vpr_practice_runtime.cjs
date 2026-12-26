"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const cp = require("node:child_process");
const root = process.env.FOX_PROTOTYPE || path.resolve(__dirname, "..");
const route = "blog-vpr-po-anglijskomu-4-klass";
const html = process.env.FOX_BUILD
  ? fs.readFileSync(path.join(process.env.FOX_BUILD, route, "index.html"), "utf8")
  : cp.execFileSync("python", ["-B", "-c", [
      "from pathlib import Path",
      "import blog_check, seo_opportunities, seo_online_links",
      "route = 'blog-vpr-po-anglijskomu-4-klass'",
      "raw = Path('page_blog_vpr_po_anglijskomu_4_klass.html').read_text()",
      "raw = seo_online_links.inject(route, seo_opportunities.inject(route, raw))",
      "out = blog_check.inject(route, raw)",
      "assert blog_check.inject(route, out) == out",
      "assert out[out.index('id=\"fxb-zayavka-modal\"'):] == raw[raw.index('id=\"fxb-zayavka-modal\"'):]",
      "print(out)"
    ].join("\n")], {cwd: root, encoding:"utf8", maxBuffer:2e6});

// Extract the real candidate data instead of constructing a synthetic question bank.
const script = html.match(/<script data-vpr-practice-script>([\s\S]*?)<\/script>/)[1];
const rendered = html.match(/<aside class="fxb-chk" id="vpr-practice"[\s\S]*?<\/aside>/)[0];
const decode = s => s.replace(/&#x27;/g,"'").replace(/&quot;/g,'"').replace(/&amp;/g,'&');
const parse = [...rendered.matchAll(/<fieldset data-vpr-step data-part="(grammar|reading)">([\s\S]*?)<\/fieldset>/g)]
 .map(([,part,body]) => ({
   part,
   options: [...body.matchAll(/<button type="button" lang="en" disabled data-correct="(true|false)">([^<]+)<\/button>/g)]
     .map(([,correct,text])=>({correct,text:decode(text)})),
   answer: decode(body.match(/<p data-vpr-answer>([^<]+)<\/p>/)[1])
 }));
assert.equal((html.match(/class="fxb-chk"/g)||[]).length,1);
assert.equal((html.match(/href="#vpr-practice"/g)||[]).length,1);
assert.equal(parse.length,8);
assert.deepEqual(parse.map(q=>q.part),["grammar","grammar","grammar","grammar","reading","reading","reading","reading"]);
assert.ok(parse.every(q=>q.options.length===3 && q.options.filter(a=>a.correct==="true").length===1));
assert.deepEqual(parse.map(q=>q.options.find(a=>a.correct==="true").text),
 ["are","does","swim","pencils","On Saturday.","By bus.","In his blue bag.","They make sandwiches."]);
assert.match(rendered,/data-vpr-reading><strong>Прочитай текст для заданий 5–8<\/strong><p lang="en">Tom is ten\./);
assert.match(rendered,/не официальный вариант ВПР/);
assert.match(rendered,/не определяет общий уровень английского/);
assert.match(rendered,/data-vpr-fallback>/);
assert.equal((rendered.match(/<details data-vpr-explanation>/g)||[]).length,8);
assert.match(rendered,/data-vpr-cta href="\/online-zanyatiya"/);
assert.match(rendered,/data-fxb-subject="Онлайн-диагностика" data-fxb-window="Проверка в статье: ВПР 4 класс"/);
assert.ok(html.includes('There ___ a big tree in our garden.'),"original printable examples removed");
assert.doesNotMatch(script,/\b(?:fetch|localStorage|sessionStorage|XMLHttpRequest|sendBeacon)\b|setAttribute\(['"]data-fxb-window/);

// Actual generated script, exact parsed questions/options, minimal DOM double-click simulation.
function scenario(consent) {
 const focus=[],events=[];
 function node(name) {
  const handlers={},classes=new Set();
  return {hidden:false,disabled:false,dataset:{},textContent:"",value:0,
   classList:{add:x=>classes.add(x),remove:(...xs)=>xs.forEach(x=>classes.delete(x)),contains:x=>classes.has(x)},
   addEventListener(type,callback){(handlers[type]??=[]).push(callback)},
   click(){for(const callback of handlers.click??[])callback()},
   focus(){focus.push(name)}};
 }
 const nodes={};
 const steps=parse.map((q,i)=>{
  const step=node("step"+i),legend=node("legend"+i),explain=node("explain"+i),answer=node("answer"+i);
  answer.textContent=q.answer; step.dataset.part=q.part;
  const opts=q.options.map(o=>Object.assign(node(o.text),{dataset:{correct:o.correct}}));
  step.querySelector=sel=>({"legend":legend,"[data-vpr-explanation]":explain,"[data-vpr-answer]":answer})[sel];
  step.querySelectorAll=()=>opts;
  return step;
 });
 const rootNode=node("root");
 rootNode.querySelector=sel=>nodes[sel]??=node(sel);
 rootNode.querySelectorAll=()=>steps;
 const document={querySelector:sel=>sel==="[data-vpr-practice]"?rootNode:null};
 const window={FXBConsent:{get:()=>({v:consent})},ym:(...args)=>events.push(args)};
 const context={window,document,fetch(){throw Error("unexpected outbound request")}};
 vm.runInNewContext(script,context);
 // Script should be idempotent even if it is evaluated twice.
 vm.runInNewContext(script,context);
 const at=key=>nodes["[data-vpr-"+key+"]"];
 assert.equal(rootNode.dataset.ready,"1");
 assert.equal(at("fallback").hidden,true);
 assert.ok(steps.every(s=>s.querySelector("[data-vpr-explanation]").hidden));
 assert.equal(at("reading").hidden,true);
 assert.equal(at("counter").textContent,"Задание 1 из 8");
 at("next").click(); // cannot skip unanswered question
 assert.equal(at("counter").textContent,"Задание 1 из 8");
 for(let i=0;i<8;i++){
  const step=steps[i];
  assert.equal(steps.filter(x=>!x.hidden).length,1);
  assert.equal(step.hidden,false);
  assert.equal(at("reading").hidden,i<4);
  assert.equal(at("part").textContent,i<4?"Грамматика и лексика":"Чтение");
  const options=step.querySelectorAll();
  const correct=options.find(x=>x.dataset.correct==="true");
  const wrong=options.find(x=>x.dataset.correct==="false");
  const chosen=i===1||i===7?wrong:correct;
  chosen.click(); chosen.click(); correct.click();
  assert.ok(options.every(x=>x.disabled));
  assert.ok(correct.classList.contains("vpr-correct"));
  assert.equal(wrong.classList.contains("vpr-incorrect"),chosen===wrong);
  assert.ok(at("feedback").textContent.startsWith(chosen===correct?"Верно!":"Пока не совсем."));
  assert.ok(at("feedback").textContent.endsWith(parse[i].answer));
  assert.equal(nodes.progress.value,i+1);
  assert.equal(focus.at(-1),"[data-vpr-next]");
  at("next").click(); at("next").click();
 }
 assert.equal(at("result").hidden,false);
 assert.equal(at("panel").hidden,true);
 assert.equal(at("score").textContent,"6 из 8 верных ответов");
 assert.equal(at("grammar").textContent,"Грамматика и лексика: 3 из 4");
 assert.equal(at("reading-score").textContent,"Чтение: 3 из 4");
 assert.equal(focus.at(-1),"[data-vpr-score]");
 at("cta").click(); at("diagnosis").click();
 at("restart").click();
 assert.equal(at("counter").textContent,"Задание 1 из 8");
 assert.equal(at("result").hidden,true);
 assert.equal(nodes.progress.value,0);
 assert.equal(at("reading").hidden,true);
 assert.equal(at("feedback").textContent,"");
 assert.ok(steps.flatMap(s=>s.querySelectorAll()).every(x=>!x.disabled&&!x.classList.contains("vpr-correct")&&!x.classList.contains("vpr-incorrect")));
 // Full correct repeat, repeat goals remain deduplicated within the visit.
 for(const step of steps){
  step.querySelectorAll().find(x=>x.dataset.correct==="true").click();
  at("next").click();
 }
 assert.equal(at("score").textContent,"8 из 8 верных ответов");
 assert.deepEqual(events.map(x=>Array.from(x)),consent==="accept"?[
  [109945462,"reachGoal","blog_check_start"],
  [109945462,"reachGoal","blog_check_done"],
  [109945462,"reachGoal","blog_check_cta"]
 ]:[]);
}
scenario("accept");
scenario("decline");
console.log("VPR route: 8 original tasks, correct keys, no-JS explanations, section switching, duplicate-click guard, score, focus, reset, native CTA and no answer/score egress PASS");
