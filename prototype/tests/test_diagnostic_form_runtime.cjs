'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync(process.argv[2],'utf8');
const js=source.match(/<script>([\s\S]*?)<\/script>/)[1];
function el(){return {listeners:{},attrs:{},classes:new Set(),disabled:false,textContent:'',addEventListener(t,f){this.listeners[t]=f},getAttribute(k){return this.attrs[k]},setAttribute(k,v){this.attrs[k]=v},classList:null}}
function makeEl(){const e=el();e.classList={toggle:(c,v)=>v?e.classes.add(c):e.classes.delete(c)};return e;}
let renderCount=0,form,slots=[],html='',requests=[],alerts=[],goals=0,fail=true;
const root={
 get innerHTML(){return html},
 set innerHTML(value){
  html=value;renderCount++;
  if(!value.includes('id="fxd-form"'))return;
  form=makeEl();form.elements={};['parent_name','phone','child_name','child_age','filial_id'].forEach(n=>form.elements[n]={value:''});
  form.submitBtn=makeEl();form.submitBtn.textContent='Записаться на диагностику';
  form.fields={parent_name:makeEl(),phone:makeEl()};
  form.querySelector=(sel)=>sel.includes('submit')?form.submitBtn:form.fields[sel.match(/data-f="([^"]+)/)?.[1]];
  slots=[0,1].map(i=>{const b=makeEl();b.attrs['data-slot']=String(i);b.attrs['aria-pressed']='false';return b});
 },
 querySelector(sel){assert.equal(sel,'#fxd-form');return form},
 querySelectorAll(sel){assert.equal(sel,'[data-slot]');return slots}
};
const slotsFixture={data:[{label:'test-slot-0',filial:'test-branch'},{label:'test-slot-1',filial:'test-branch'}],filials:[{id:101,caption:'test-branch'}]};
const fakeFetch=async(url,opt)=>{
 requests.push({url,opt});
 if(!opt){assert.ok(url.endsWith('/diagnostics/slots'));return {json:async()=>slotsFixture}}
 assert.ok(url.endsWith('/diagnostics'));assert.equal(opt.method,'POST');
 return {ok:!fail,json:async()=>({ok:!fail,message:fail?'mock failure':undefined})};
};
const context={document:{getElementById:(id)=>{assert.equal(id,'fxb-diag');return root}},window:{fxbTrackLead:()=>goals++},fetch:fakeFetch,alert:m=>alerts.push(m),crypto:{randomUUID:()=> 'mock-idempotency'},console};
vm.runInNewContext(js,context);
(async()=>{
 await new Promise(r=>setImmediate(r));
 const initialForm=form, f=form.elements;
 f.parent_name.value='Test Parent';f.phone.value='+7 900 000 00 00';f.child_name.value='Test Child';f.child_age.value='8';f.filial_id.value='101';
 slots[1].listeners.click();
 assert.equal(form,initialForm,'slot click must not replace the existing form');
 assert.equal(renderCount,1);
 assert.equal(f.parent_name.value,'Test Parent');assert.equal(slots[1].attrs['aria-pressed'],'true');assert.equal(slots[0].attrs['aria-pressed'],'false');
 const submit=()=>form.listeners.submit({preventDefault(){},target:form});
 await submit();
 assert.equal(form,initialForm,'failed submission must preserve typed values');
 assert.equal(form.submitBtn.disabled,false);
 assert.equal(f.child_name.value,'Test Child');assert.equal(alerts.length,1);assert.equal(goals,0);
 const payload=JSON.parse(requests[1].opt.body);assert.equal(payload.slot,'test-branch · test-slot-1');assert.equal(payload.parent_name,'Test Parent');assert.equal(payload.filial_id,101);
 fail=false;await submit();assert.ok(html.includes('Заявка отправлена!'));assert.equal(goals,1);assert.equal(requests.length,3);
 console.log('diagnostic runtime: mock slots, typed values, retry, exact payload and success passed; no network called');
})().catch(e=>{console.error(e);process.exitCode=1});
