"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const fixtures = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const source = fs.readFileSync(process.argv[3], "utf8");
function runMark(path, startingConsent) {
  let consent = startingConsent;
  const calls = [], handlers = {};
  const window = {
    location: {pathname:path},
    localStorage: {getItem(){return consent === null ? null : JSON.stringify({v:consent});}},
    ym(...args){calls.push(JSON.parse(JSON.stringify(args)));}
  };
  const document = {addEventListener(name, callback){handlers[name]=callback;}};
  vm.runInNewContext(source,{window,document});
  return {window,calls,handlers,setConsent(v){consent=v;}};
}
function linkClick(handler, href) {
  handler({target:{closest(selector){assert.equal(selector,"[data-seo-online] a[href], a[data-seo-online][href]");
    return {getAttribute(name){assert.equal(name,"href");return href;}};}}});
}
const pilot=runMark("/blog-vpr-po-anglijskomu-4-klass","accept");
linkClick(pilot.handlers.click,"/onlajn-anglijskij-7-10-let");
linkClick(pilot.handlers.click,"/onlajn-anglijskij-7-10-let");
linkClick(pilot.handlers.click,"/onlajn-anglijskij-7-10-let?private=not-sent");
pilot.window.FXBOnlineFunnel.mark("form_open"); // outside online landings
assert.deepEqual(pilot.calls, [[109945462,"params",{fxb_online_funnel_v1:"program_click"}]]);
for(const initial of [null,"decline","accept"]){
  const online=runMark("/online-zanyatiya",initial);
  online.window.FXBOnlineFunnel.mark("form_open");
  online.window.FXBOnlineFunnel.mark("form_open");
  online.window.FXBOnlineFunnel.mark("arbitrary-data");
  assert.equal(online.calls.length,initial==="accept"?1:0);
  online.setConsent("decline");
  online.window.FXBOnlineFunnel.mark("lead_ok");
  assert.equal(online.calls.length,initial==="accept"?1:0);
  online.setConsent("accept");
  online.window.FXBOnlineFunnel.mark("lead_ok");
  online.window.FXBOnlineFunnel.mark("lead_ok");
  assert.equal(online.calls.length,initial==="accept"?2:1);
  assert.deepEqual(online.calls.at(-1),[109945462,"params",{fxb_online_funnel_v1:"lead_ok"}]);
}
for(const path of ["/blog-present-simple-dlya-roditelej","/blog-domashka-po-anglijskomu-roditel-bez-yazyka",
  "/blog-frazy-na-anglijskom-dlya-detej","/blog-transkripciya-dlya-detej","/test-uroven"]){
  const parent=runMark(path,"decline");
  assert.equal(typeof parent.handlers.click,"function");
  linkClick(parent.handlers.click,"/online-zanyatiya");
  assert.equal(parent.calls.length,0);
  parent.setConsent("accept");
  linkClick(parent.handlers.click,"/online-zanyatiya?private=never");
  linkClick(parent.handlers.click,"https://other.invalid/");
  assert.equal(parent.calls.length,0);
  linkClick(parent.handlers.click,"/online-zanyatiya");
  linkClick(parent.handlers.click,"/online-zanyatiya");
  parent.window.FXBOnlineFunnel.mark("form_open");
  parent.window.FXBOnlineFunnel.mark("lead_ok");
  assert.deepEqual(parent.calls, [[109945462,"params",{fxb_online_funnel_v1:"program_click"}]]);
}
const hub=runMark("/online-zanyatiya","decline");
linkClick(hub.handlers.click,"/onlajn-anglijskij-7-10-let");
assert.equal(hub.calls.length,0);
hub.setConsent("accept");
linkClick(hub.handlers.click,"/onlajn-anglijskij-dlya-detej-8-let");
linkClick(hub.handlers.click,"/onlajn-anglijskij-7-10-let");
assert.deepEqual(hub.calls,[[109945462,"params",{fxb_online_funnel_v1:"program_click"}]]);
for(const slug of ["moskva","sankt-peterburg","novosibirsk","ekaterinburg","kazan","nizhnij-novgorod","chelyabinsk","samara","omsk","rostov-na-donu"]){
  const geo=runMark("/geo/"+slug+"/","decline");
  linkClick(geo.handlers.click,"/online-zanyatiya");
  geo.window.FXBOnlineFunnel.mark("form_open");
  assert.equal(geo.calls.length,0);
  geo.setConsent("accept");
  geo.window.FXBOnlineFunnel.mark("form_open");
  linkClick(geo.handlers.click,"/online-zanyatiya");
  geo.window.FXBOnlineFunnel.mark("lead_ok");
  assert.deepEqual(geo.calls,["form_open","program_click","lead_ok"].map(v=>[109945462,"params",{fxb_online_funnel_v1:v}]));
}
assert.equal(runMark("/geo/himki","accept").window.FXBOnlineFunnel,undefined);
assert.equal(runMark("/not-online","accept").window.FXBOnlineFunnel,undefined);

function fakeNode(value=""){
  return {value,hidden:false,textContent:"",disabled:false,style:{},
    classList:{add(){},remove(){}},closest(){return this;}};
}
async function runForm(fixture, responseOk, compact) {
  const calls=[], marks=[], handlers={}, formHandlers={};
  let leads=0, response;
  const fq = {};
  for (const key of ["Name","ChildName","BirthDate","Phone","Course","Experience","Child","Age","Предмет","Раздел","Страница","formname"]) {
    fq['[name="'+key+'"]']=fakeNode("MOCK_"+key);
  }
  if(compact){delete fq['[name="ChildName"]'];delete fq['[name="BirthDate"]'];}
  else {delete fq['[name="Child"]'];delete fq['[name="Age"]'];}
  const button=fakeNode(), err=fakeNode(), view=fakeNode(), thanks=fakeNode(), title=fakeNode(), sub=fakeNode();
  thanks.hidden=true;
  const form = {
    querySelector(s){return fq[s] || (s===".fxb-zsubmit"?button:s===".js-errorbox-all .js-rule-error-all"?err:null);},
    addEventListener(name,callback){assert(!formHandlers[name]);formHandlers[name]=callback;},
    insertBefore(){throw Error("Unexpected injected fields on already populated fixture");}
  };
  const modal = {
    hidden:true,
    querySelector(s){return {
      ".fxb-zview--form":view,".fxb-zview--thanks":thanks,".fxb-ztitle":title,".fxb-zsub":sub,
    }[s] || fq[s] || null;}
  };
  const document = {
    title:"fixture",body:{style:{}},
    querySelector(s){return s==="#fxb-zayavka-modal"?modal:s==="#fxbZform"?form:null;},
    getElementById(id){return id==="fxb-zayavka-modal"?modal:null;},
    addEventListener(n,cb){(handlers[n]||(handlers[n]=[])).push(cb);}
  };
  const window={fxbTrackSiteLead(data){if(data.request_saved){leads++;return true;}return false;},FXBOnlineFunnel:{mark(n){marks.push(n);}}};
  const fetch=(url,req)=>{
    calls.push({url,body:JSON.parse(req.body)});
    return new Promise(resolve=>{response=()=>resolve({json:()=>Promise.resolve({ok:responseOk,request_saved:responseOk})});});
  };
  const context={window,document,location:{pathname:"/online-zanyatiya"},fetch};
  vm.runInNewContext(fixture,context);
  const z={getAttribute(key){return key==="data-fxb-subject"?"Первое бесплатное пробное занятие онлайн":key==="data-fxb-window"?"Стоимость":"mock";}};
  const e={target:{closest(s){return s==="[data-fxb-zayavka]"?z:null;}},preventDefault(){}};
  handlers.click[0](e);
  assert.deepEqual(marks,["form_open"]);
  assert.equal(modal.hidden,false);assert.equal(leads,0);
  formHandlers.submit({preventDefault(){}});
  formHandlers.submit({preventDefault(){}});
  assert.equal(calls.length,1,"double-submit must be blocked");
  assert.equal(leads,0,"must not count before response");
  assert.equal(calls[0].url,"https://bot.dymova-english.ru/api/lead");
  assert.equal(calls[0].body.fio_parent,"MOCK_Name");
  assert.equal(calls[0].body.course,"Первое бесплатное пробное занятие онлайн");
  assert(calls[0].body.comment.startsWith("Стоимость"),"Existing section must be delivered in CRM detail");
  assert(calls[0].body.source.includes("Первое бесплатное пробное занятие онлайн"));
  assert(!("price" in calls[0].body));
  if(compact)assert.equal(calls[0].body.age,"MOCK_Age");
  else assert.equal(calls[0].body.birthday,"MOCK_BirthDate");
  response();
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(leads,responseOk?1:0);
  assert.deepEqual(marks,responseOk?["form_open","lead_ok"]:["form_open"]);
  assert.equal(thanks.hidden,!responseOk);
  assert.equal(button.disabled,false);
}
(async()=>{
 for(const [name,script] of Object.entries(fixtures)){
  await runForm(script,true,name==="compact");
  await runForm(script,false,name==="compact");
 }
 console.log("Consent gate, fixed payload, actual modal open, single mocked request and true/false response tests passed");
})().catch(e=>{console.error(e);process.exitCode=1;});

// Modal display regression: all ten national city routes.
const src=fs.readFileSync(require("node:path").join(require("node:path").dirname(process.argv[3]),"foxi-lead-modal.js"),"utf8");
function titleFor(path,subject){
 const title={textContent:""},sub={textContent:""},route={value:subject},box={scrollTop:99};
 const modal={hidden:false,querySelector(s){return ({".fxb-zbox":box,".fxb-zview--form .fxb-ztitle":title,".fxb-zview--form .fxb-zsub":sub,'[name="Предмет"]':route})[s]||null}};
 const doc={querySelectorAll:()=>[modal],body:{classList:{toggle(){}}}};
 vm.runInNewContext(src,{document:doc,window:{location:{pathname:path}},MutationObserver:class{observe(){}}});
 assert.equal(route.value,subject);assert.equal(box.scrollTop,0);
 return {title:title.textContent,sub:sub.textContent};
}
for(const slug of ["moskva","sankt-peterburg","novosibirsk","ekaterinburg","kazan","nizhnij-novgorod","chelyabinsk","samara","omsk","rostov-na-donu"]){
 let diag=titleFor("/geo/"+slug+"/","Запись онлайн из Москва (geo-страница)");
 assert.equal(diag.title,"Бесплатная онлайн-диагностика");assert.match(diag.sub,/Администратор/);
 assert.equal(titleFor("/geo/"+slug,"Первое бесплатное пробное занятие онлайн").title,"Бесплатный пробный онлайн-урок");
}
assert.equal(titleFor("/geo/himki/","Запись онлайн из Москва (geo-страница)").title,"Запись на онлайн-занятия");
assert.equal(titleFor("/geo/moskva/","Запись на занятия").title,"Запись на занятия");
console.log("10 national routes: distinct diagnostic/trial headings, payload untouched; unrelated route unchanged");
