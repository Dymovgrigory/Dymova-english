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
 const html=fs.readFileSync(root+'page_test_'+file+'.html','utf8');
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
 if(kind!=='format'){assert.equal(out[0][1].length,total);assert.equal(ids['fxb-qz-result'].children.length,1);assert.ok(ids['fxb-qz-result'].children[0].children[2].children.length>0);}
 ids['fxb-qz-result'].diagnostic.click();
 assert.deepEqual(events,[]);
 ids['fxb-qz-again'].click();assert.deepEqual(events,[]);
}
console.log('Three quiz scripts: double-click lock, completion, local feedback, CTA, restart and zero new tracking PASS');
