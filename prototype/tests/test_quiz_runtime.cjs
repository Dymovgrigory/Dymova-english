const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
const root=(process.env.FOX_PROTOTYPE || '/tmp/fox-quiz-local-preview')+'/';
function mockNode(){
 const classes=new Set(), handlers={};
 const node={hidden:false,children:[],style:{},classList:{add:c=>classes.add(c),remove:c=>classes.delete(c),contains:c=>classes.has(c)},click(){(handlers.click||[]).forEach(f=>f());},
 appendChild(x){this.children.push(x)},setAttribute(){},focus(){},scrollIntoView(){},addEventListener(event,f){(handlers[event]||=[]).push(f)}};
 node.querySelector=(sel)=>sel==='button' ? node.children[0] : node.diagnostic;
 Object.defineProperty(node,'innerHTML',{get(){return this.html||''},set(v){this.html=v;this.children=[];this.diagnostic=mockNodePlain()}});
 return node;
}
function mockNodePlain(){let click;return{addEventListener(e,cb){click=cb},click(){if(click)click()}}}
for(const [file,kind,total] of [['uroven','english',15],['gotov_k_shkole','readiness',12],['format','format',7]]){
 const builtRoute={uroven:'test-uroven',gotov_k_shkole:'test-gotov-k-shkole',format:'test-format'}[file];
 const realPage=process.env.FOX_BUILD ? require('node:path').join(process.env.FOX_BUILD,builtRoute,'index.html') : root+'page_test_'+file+'.html';
 const html=fs.readFileSync(realPage,'utf8');
 const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]);
 const config=scripts.find(s=>s.startsWith('window.FXB_'));
 const runtime=scripts.find(s=>s.includes('var qs = window.FXB_'));
 assert.ok(config);assert.ok(runtime);
 const ids={},events=[],out=[],timers=[];
 const document={getElementById(id){return ids[id] ||= mockNode()},createElement(){return mockNode()}};
 const context={document,setTimeout(f){timers.push(f)},fxbTrackQuiz(...args){events.push(args)},fetch(){throw Error('unexpected fetch')},localStorage:{setItem(){throw Error('unexpected persistence')}}};
 context.window=context;
 const asset=fs.existsSync(root+'wow/foxi-quiz-feedback.js')?root+'wow/foxi-quiz-feedback.js':root+'foxi-quiz-feedback.js';
 vm.runInNewContext(fs.readFileSync(asset,'utf8'),context);
 const original=context.fxbQuizFeedback;context.fxbQuizFeedback=(...args)=>{out.push(args);original(...args)};
 vm.runInNewContext(config,context);vm.runInNewContext(runtime,context);
 ids['fxb-qz-begin'].click();
 assert.deepEqual(events,[]);
 for(let i=0;i<total;i++){
  const option=ids['fxb-qz-options'].children[0];
  option.click();option.click();assert.equal(timers.length,1);
  timers.shift()();
 }
 assert.equal(ids['fxb-qz-result'].hidden,false);
 assert.deepEqual(events,[]);
 if(kind==='english' && process.env.FOX_BUILD){
  assert.match(ids['fxb-qz-result'].innerHTML,/<a data-seo-online="test-result-online" href="\/online-zanyatiya">Родителям: первый онлайн-урок бесплатно<\/a>/);
  assert.equal((ids['fxb-qz-result'].innerHTML.match(/data-seo-online="test-result-online"/g)||[]).length,1);
 }
 if(kind!=='format'){assert.equal(out[0][1].length,total);assert.equal(ids['fxb-qz-result'].children.length,1);assert.ok(ids['fxb-qz-result'].children[0].children[2].children.length>0);}
 ids['fxb-qz-result'].diagnostic.click();
 assert.deepEqual(events,[]);
 ids['fxb-qz-again'].click();assert.deepEqual(events,[]);
}
console.log('Three quiz scripts: double-click lock, completion, local feedback, CTA, restart and zero new tracking PASS');

// The Present Simple article practice is separate from level diagnostics.
// Exercise the real generated script: six answers, duplicate clicks, reset,
// and consented aggregate goals only, with no per-answer or score payload.
{
 const cp=require('node:child_process');
 const html=cp.execFileSync('python',['-B','-c','from present_simple_practice import render; print(render())'],{cwd:root,encoding:'utf8'});
 const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
 function node() {
   const handlers={},classes=new Set();
   return {hidden:false,disabled:false,dataset:{},textContent:'',value:0,
     classList:{add:x=>classes.add(x),remove:x=>classes.delete(x),contains:x=>classes.has(x)},
     addEventListener(name,cb){(handlers[name]??=[]).push(cb)},
     click(){for(const cb of handlers.click??[])cb()},focus(){}};
 }
 for(const consent of ['accept','decline']){
   const nodes={},steps=[],events=[];
   const keys=[1,0,2,0,2,1];
   for(let i=0;i<6;i++){
     const step=node(), legend=node(),buttons=Array.from({length:3},(_,j)=>{
       const button=node();button.dataset.correct=String(j===keys[i]);return button;
     });
     step.dataset.explanation='explanation '+i;
     step.querySelector=()=>legend;step.querySelectorAll=()=>buttons;
     steps.push(step);
   }
   const rootNode=node(),fallback=node();
   rootNode.querySelector=sel=>nodes[sel]??=node();
   rootNode.querySelectorAll=()=>steps;
   const document={querySelector:sel=>sel==='[data-ps-practice]'?rootNode:fallback};
   const window={FXBConsent:{get:()=>({v:consent})},ym:(...args)=>events.push(args)};
   vm.runInNewContext(script,{document,window,Set});
   assert.equal(rootNode.hidden,false);assert.equal(fallback.hidden,true);
   for(let i=0;i<6;i++){
     assert.equal(steps.filter(x=>!x.hidden).length,1);
     assert.equal(steps[i].hidden,false);
     const buttons=steps[i].querySelectorAll();
     buttons[i===1?1:keys[i]].click();buttons[keys[i]].click();
     assert.ok(buttons.every(x=>x.disabled));
     assert.equal(nodes.progress.value,i+1);
     nodes['[data-ps-next]'].click();
   }
   assert.equal(nodes['[data-ps-result]'].hidden,false);
   assert.equal(nodes['[data-ps-score]'].textContent,'5 из 6 верных ответов');
   nodes['.ps-link'].click();
   nodes['[data-ps-restart]'].click();
   assert.equal(nodes['[data-ps-counter]'].textContent,'Задание 1 из 6');
   assert.equal(nodes.progress.value,0);
   assert.ok(steps[0].querySelectorAll().every(x=>!x.disabled));
   assert.deepEqual(events.map(x=>Array.from(x)),consent==='accept'?[
      [109945462,'reachGoal','blog_check_start'],
      [109945462,'reachGoal','blog_check_done'],
      [109945462,'reachGoal','blog_check_cta']]:[]);
 }
 console.log('Present Simple practice: six answer choices, double-click guard, score, restart, consent gate and no score egress PASS');
}
