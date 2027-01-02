'use strict';
const fs=require('fs'),assert=require('node:assert/strict'),vm=require('vm');
const source=fs.readFileSync(process.argv[2],'utf8');
function runtime(consent) {
 const ym=[],ga=[],window={ym(...args){ym.push(args)},gtag(...args){ga.push(args)}};
 const node={parentNode:{insertBefore(){}}},document={scripts:[node],createElement(){return {}},head:{appendChild(){}},addEventListener(){},referrer:''};
 const location={href:'https://example.invalid'};
 vm.runInNewContext(source,{window,document,location,localStorage:{getItem(){return JSON.stringify({v:consent})}},ym:window.ym});
 return {track:window.fxbTrackSiteLead,ym,ga};
}
for(const [data, expected] of [
 [{ok:false},[]],
 [{ok:true},['form_submitted']],
 [{ok:true,request_saved:true},['form_submitted','lead_submit']],
 [{ok:true,crm_accepted:true},['form_submitted','lead_submit','lead_crm_accepted']],
 [{ok:true,max_notified:true},['form_submitted','lead_notification_only']],
 [{ok:true,email_notified:true},['form_submitted','lead_notification_only']],
 [{ok:true,request_saved:true,max_notified:true},['form_submitted','lead_submit']],
 [{ok:true,request_saved:'true'},['form_submitted']]
]) {
 const r=runtime('reject');
 r.track({...data,phone:'PRIVATE',source:'PRIVATE'});
 assert.deepEqual(r.ym.filter(x=>x[1]==='reachGoal').map(x=>x[2]),expected);
 assert.equal(JSON.stringify(r.ym).includes('PRIVATE'),false);
 assert.equal(r.ga.length,0);
}
console.log('8 synthetic acknowledgement / legacy / privacy cases passed');
