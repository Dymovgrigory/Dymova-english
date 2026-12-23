"use strict";
// Execute the actual campaign client in a minimal mocked DOM; no real network.
const assert=require("node:assert/strict");
const fs=require("node:fs"),vm=require("node:vm"),path=require("node:path");
const source=process.argv[2]||path.join(__dirname,"../assets/christmas/campaign.js");
let now=Date.parse("2026-12-23T18:00:00+03:00"),requests=[];
class FakeDate extends Date{constructor(...args){super(...(args.length?args:[now]))}static now(){return now}}
function element(dataset={}){
 return {dataset,disabled:false,hidden:false,textContent:"",attrs:{},events:{},
  setAttribute(k,v){this.attrs[k]=v},addEventListener(k,v){this.events[k]=v},focus(){}};
}
function slot(start,subject,price="3000"){
 const el=element({sessionStart:start,partySlot:subject,sessionTitle:"Synthetic event",sessionDate:start,sessionPrice:price});el.action=element();
 el.querySelector=()=>el.action;return el;
}
const past=slot("2026-12-19T18:30:00+03:00","past");
const future=slot("2026-12-25T18:30:00+03:00","SANTA vs GRINCH · 25.12.2026 · 18:30 · 6–8 лет");
const malformed=slot("bad-date","invalid");
const cards=[element({partyEnd:past.dataset.sessionStart}),element({partyEnd:future.dataset.sessionStart})];
cards.forEach(c=>{c.link=element();c.link.textContent="Записаться";c.querySelector=()=>c.link;});
const note=element();const form=element(),submit=element(),status=element(),success=element(),selection=element(),sessionDate=element(),sessionPrice=element(),close=element();
form.elements={birth:{},parent:{focus(){}}};form.querySelector=()=>submit;form.reportValidity=()=>true;form.reset=()=>{};
const dlg=element();dlg.open=false;dlg.showModal=()=>{dlg.open=true};dlg.close=()=>{dlg.open=false};
dlg.querySelector=s=>({"[data-party-form]":form,"[data-party-status]":status,"[data-party-success]":success,"[data-party-selection]":selection,"[data-party-session-date]":sessionDate,"[data-party-session-price]":sessionPrice,"[data-party-close]":close})[s];
let interval;const data={parent:"Синтетический тест",child:"Тест",birth:"2017-01-01",phone:"+70000000000",consent:"on"};
const sandbox={
 Date:FakeDate,Intl,Number,Math,matchMedia:()=>({matches:true}),
 document:{querySelector:s=>({"[data-party-dialog]":dlg,"[data-party-booking-note]":note})[s]||null,querySelectorAll:s=>s==="[data-party-slot]"?[past,future,malformed]:s==="[data-party-program][data-party-end]"?cards:[]},
 window:{},setInterval:f=>{interval=f},addEventListener:()=>{},AbortSignal:{timeout:()=>({})},
 FormData:class{get(k){return data[k]}has(k){return k in data}},
 fetch:async(url,opts)=>{requests.push({url,body:JSON.parse(opts.body)});return {ok:true,json:async()=>({ok:true})}}
};
(async()=>{
 vm.runInNewContext(fs.readFileSync(source,"utf8"),sandbox);
 assert.equal(past.disabled,true);assert.equal(malformed.disabled,true);assert.equal(future.disabled,false);
 assert.equal(past.action.textContent,"Запись завершена");
 assert.equal(cards[0].link.textContent,"Расписание");assert.equal(cards[1].link.textContent,"Записаться");
 past.events.click();assert.equal(dlg.open,false);
 future.events.click();assert.equal(dlg.open,true);
 await form.events.submit({preventDefault(){}});
 assert.equal(requests.length,1);assert.equal(requests[0].body.course,future.dataset.partySlot);
 assert.equal(requests[0].body.source,"Сайт dymova-english.ru · "+future.dataset.partySlot);
 future.events.click();now=Date.parse(future.dataset.sessionStart);
 await form.events.submit({preventDefault(){}});
 assert.equal(requests.length,1);assert.match(status.textContent,/завершена/);
 assert.equal(future.disabled,true);
 interval();assert.match(note.textContent,/Запись на эти даты завершена/);
 console.log("Campaign client: past, future, invalid and exact-boundary guard; one mocked payload only; no network");
})().catch(e=>{console.error(e);process.exitCode=1});
