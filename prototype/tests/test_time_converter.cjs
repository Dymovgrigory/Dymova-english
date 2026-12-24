const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const html=fs.readFileSync(process.argv[2],"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
function el(value=""){const events={};return {value,hidden:true,textContent:"",addEventListener(n,f){events[n]=f;},change(){events.change();}};}
const nodes={"[data-time-controls]":el(),"[data-time-fallback]":el(),"[data-time-zone]":el("0"),"[data-time-mode]":el("local"),"[data-time-clock]":el("18:00"),"[data-time-value]":el(),"[data-time-day]":el()};
const root={querySelector:s=>nodes[s]},doc={querySelector:s=>{assert.equal(s,"[data-fxb-time-tool]");return root}};
vm.runInNewContext(script,{document:doc,fetch(){throw Error("Unexpected request")},localStorage:{setItem(){throw Error("Unexpected storage")}}});
assert.equal(nodes["[data-time-controls]"].hidden,false);
assert.equal(nodes["[data-time-fallback]"].hidden,true);
const zone=nodes["[data-time-zone]"],mode=nodes["[data-time-mode]"],clock=nodes["[data-time-clock]"],value=nodes["[data-time-value]"],note=nodes["[data-time-day]"];
function expect(offset,dir,time,out,day){zone.value=String(offset);mode.value=dir;clock.value=time;clock.change();assert.equal(value.textContent,out);assert.equal(note.textContent,day);}
for(let z=-1;z<=9;z++){const format=x=>String(x).padStart(2,"0")+":00";expect(z,"local","18:00",format(18-z)+" по Москве","В тот же день");expect(z,"moscow","10:00",format(10+z)+" по местному времени","В тот же день");}
expect(9,"moscow","23:15","08:15 по местному времени","На следующий день");
expect(9,"local","00:30","15:30 по Москве","В предыдущий день");
expect(-1,"moscow","00:05","23:05 по местному времени","В предыдущий день");
expect(-1,"local","23:55","00:55 по Москве","На следующий день");
expect(0,"local","","Укажите время","");
expect(16,"local","18:00","Укажите время","");
expect(0,"invalid","18:00","Укажите время","");
assert.equal((html.match(/<option value="-?[0-9]+"/g)||[]).length,11);
assert(!/\b(name|action)=/.test(html),"No form payload");
console.log("11 zones × both directions, four rollover boundaries, invalid inputs, no network/storage PASS");
