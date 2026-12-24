
'use strict';
const by=id=>document.getElementById(id),L=BSLocale.t;
let token='',timer=null,state=null,message=null;
function result(s){by('result').textContent=s;}
function render(){
 if(state){const x=state;if(x.error)result(BSLocale.error(x.error));else
 result(L(x.running?'Converting… ':'Finished. ',x.running?'در حال تبدیل… ':'پایان تبدیل. ')+L('Converted ','تبدیل‌شده ')+x.ok+' · '+L('Skipped ','ردشده ')+x.skipped+' · '+L('Failed ','ناموفق ')+x.failed);}
 else if(message)result(L(message[0],message[1]));
}
function apply(){
 const rtl=BSLocale.isFa();by('lang-toggle').textContent=rtl?'English':'فارسی';
 for(const e of document.querySelectorAll('[data-en]'))e.textContent=rtl?e.dataset.fa:e.dataset.en;
 for(const [id,en,fa] of [['mode','Conversion mode','حالت تبدیل'],['source','Input path','مسیر ورودی'],['dest','Output folder','پوشهٔ خروجی']])by(id).setAttribute('aria-label',L(en,fa));
 render();
}
by('lang-toggle').onclick=()=>{const d=BSLocale.isFa()?'ltr':'rtl';localStorage.setItem('bs-lang',d);BSLocale.set(d);apply();};
apply();
async function call(route,data){
 const r=await fetch('/api/'+route,data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-BeatSort-Token':token},body:JSON.stringify(data)});
 const j=await r.json();if(!r.ok)throw Error(BSLocale.error(j.error||r.status));return j;
}
function wrap(fn){return async ()=>{try{await fn();}catch(e){result(e.message);}};}
const ready=call('bootstrap').then(j=>{token=j.token;}).catch(e=>{result(e.message);});
const run=fn=>wrap(async()=>{await ready;if(!token)throw Error(L('BeatSort API unavailable','ارتباط با بخش پردازش بیت‌سورت برقرار نشد'));return fn();});
document.querySelectorAll('[data-guide]').forEach(x=>x.onclick=run(async()=>{let r=await call('import/guide',{provider:x.dataset.guide});if(!r.opened){state=null;message=['Could not open the official guide in the browser.','باز کردن راهنمای رسمی در مرورگر ممکن نشد.'];render();}}));
by('mode').onchange=()=>{by('pick-in').hidden=by('mode').value==='single';};
for(const [button,field] of [['pick-in','source'],['pick-out','dest']])by(button).onclick=run(async()=>{const r=await call('pick',{lang:BSLocale.isFa()?'fa':'en'});if(r.path)by(field).value=r.path;});
async function check(){
 try{
  state=await call('import/status',{});render();
  if(!state.running){clearInterval(timer);by('start').disabled=false;}
 }catch(e){clearInterval(timer);by('start').disabled=false;result(e.message);}
}
by('start').onclick=run(async()=>{
 if(!by('rights').checked)throw Error(L('Confirm permission to convert the files.','اجازهٔ تبدیل فایل‌ها را تأیید کن.'));
 await call('import/start',{source:by('source').value.trim(),dest:by('dest').value.trim(),mode:by('mode').value,authorized:true});
 state=null;message=['Converting…','در حال تبدیل…'];render();by('start').disabled=true;timer=setInterval(check,800);
});
window.addEventListener('pagehide',()=>clearInterval(timer));
