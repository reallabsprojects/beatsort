'use strict';
function mountWorkflow(){
 const area=document.getElementById('bs-workflow');if(!area)return;
 const $in=(s)=>area.querySelector(s), source=$in('#wf-source'),dest=$in('#wf-dest'),genre=$in('#wf-genre'),tempo=$in('#wf-tempo'),band=$in('#wf-band'),out=$in('#wf-result');
 const start=$in('#wf-start'),copy=$in('#wf-copy'),stop=$in('#wf-cancel'),reset=$in('#wf-reset'),progress=$in('#wf-progress');
 const pathButtons=[['#wf-src-file','pick-file',source],['#wf-src-dir','pick',source],['#wf-dst-dir','pick',dest]];
 const audioGenre=$in('#wf-audio-genre');
 const name=$in('#wf-name'), playlist=!!name, jobKey=playlist?'bs-playlist-job':'bs-scan-sort-job';
 let id='', state=null,pending=false,edited=false, timer=0, seq=0, prefsQueue=Promise.resolve();
 let previous='';
 const filters=()=>({genre:genre.value,tempo:tempo.value,band:band.value});
 const cmd=(key,extra={})=>api('workflow/'+key,{id,...extra});
 function row(label,value){
  const box=document.createElement('div'), tag=document.createElement('span'),path=document.createElement('bdi');
  tag.textContent=label;path.dir='ltr';path.textContent=value;box.className='bs-path';box.append(tag,path);return box;
 }
 function msg(content){
  const x=document.createElement('p');x.className='bs-notice';x.textContent=content;return x;
 }
 function count(done,total){
  const x=document.createElement('bdi');x.dir='ltr';x.textContent=done+' / '+total;return x;
 }
 function paginate(items,label,make,limit=200){
  if(!items.length)return;
  const list=document.createElement('div');list.className='bs-preview';list.tabIndex=0;
  let from=0;
  const more=document.createElement('button');more.type='button';more.className='bs-action';
  function append(){
   const block=document.createDocumentFragment(), end=Math.min(from+limit,items.length);
   for(let i=from;i<end;i++)block.append(make(items[i]));
   list.append(block);from=end;more.hidden=from>=items.length;
   more.textContent=label+' ('+from+' / '+items.length+')';
  }
  more.onclick=append;out.append(list,more);append();
 }
 function show(){
  const phase=state?.phase||'idle';
  const working=phase==='scanning'||phase==='copying'||phase==='cancelling', active=working||phase==='preview';
  for(const field of [source,dest,genre,tempo,band,name,audioGenre].filter(Boolean))field.disabled=pending||active;
  for(const [selector] of pathButtons)$in(selector).disabled=pending||active;
  start.disabled=pending||active;
  copy.disabled=pending||phase!=='preview'||!state.preview?.items?.length;copy.hidden=phase!=='preview';
  stop.hidden=!(phase==='scanning'||phase==='preview');stop.disabled=pending;
  reset.hidden=phase==='idle'||active;reset.disabled=pending;
  progress.hidden=phase!=='scanning';progress.max=Math.max(1,state?.total||0);progress.value=state?.done||0;
  let content='';
  if(phase==='scanning')content=tr('Scanning the selected source. Your music is not changed.','در حال اسکن منبع انتخابی. فایل‌های موسیقی تغییر نمی‌کنند.');
  if(phase==='preview'&&playlist&&!state.preview?.items?.length)content=tr('No compatible groups found. Each playlist needs at least two tracks with an established style and BPM.','گروه سازگار پیدا نشد. هر پلی‌لیست حداقل دو ترک با سبک و تمپوی مشخص نیاز دارد.');
  else if(phase==='preview')content=state.preview?.items?.length?tr('Review the exact output before copying. No files have been copied.','قبل از کپی، مسیر خروجی را بررسی کن. هنوز هیچ فایلی کپی نشده.'):tr('Nothing to copy. No files matched, or matching files already exist.','چیزی برای کپی نیست. فایلی مطابق فیلترها نیست یا نسخهٔ یکسان از قبل وجود دارد.');
  if(phase==='copying')content=tr('Copying approved files.','در حال کپی فایل‌های تأییدشده.');
  if(phase==='complete')content=tr('Copied: ','کپی‌شده: ')+(state.result?.copied||0);
  if(phase==='cancelling')content=tr('Stopping the scan. No files have been copied.','در حال توقف اسکن. هیچ فایلی کپی نشده.');
  if(phase==='cancelled')content=tr('Cancelled. No files were copied.','لغو شد. فایلی کپی نشده است.');
  if(phase==='failed')content=state.error?BSLocale.error(state.error):tr('The workflow could not finish.','فرایند کامل نشد.');
  if(phase==='idle')content=tr('Choose a music file or folder and a separate output folder.','فایل یا پوشهٔ موسیقی و یک پوشهٔ جدا برای خروجی انتخاب کن.');
  const signature=JSON.stringify([phase,state,tr('en','fa')]);if(signature===previous)return;previous=signature;
  const summary=msg(content);
  if(phase==='scanning'){summary.append(' ',count(state.done,state.total));}
  out.replaceChildren(summary);
  if(state?.audio_genre_error)out.append(msg(tr('Local audio model did not start. Files were not given invented genres.','مدل صوتی محلی اجرا نشد؛ برای فایل‌ها ژانر حدسی ثبت نشد.')));
  if(state?.preview){
   const all=state.preview.items||[], skipped=state.preview.skipped||[];
   out.append(msg(tr('Ready: ','آمادهٔ کپی: ')+all.length+' · '+tr('Skipped: ','ردشده: ')+skipped.length+' · '+tr('Filtered out: ','خارج از فیلتر: ')+(state.excluded||0)));
   if(all.length>200)out.append(msg(tr('Use Show more to inspect additional paths. Confirming copies all ready files.','برای دیدن مسیرهای بیشتر، «نمایش موارد بیشتر» را بزن. تأیید، همهٔ فایل‌های آماده را کپی می‌کند.')));
   const groups=Object.entries(state.preview.groups||{});
   if(groups.length){
    const cards=document.createElement('div');cards.className='bs-band-chips';
    for(const [name,n] of groups){const box=document.createElement('bdi');box.dir='ltr';box.textContent=name+' ('+n+')';cards.append(box);}
    out.append(cards);
   }
   paginate(all,tr('Show more output paths','نمایش مسیرهای خروجی بیشتر'),item=>{
    const itembox=document.createElement('div');itembox.className='bs-notice';
    itembox.append(row(tr('Source: ','منبع: '),item.src),row(tr('Output: ','خروجی: '),item.dst));
    if(item.genre_source==='audio_model')itembox.append(row(tr('Model suggestion — review before naming: ','پیشنهاد مدل؛ پیش از نام‌گذاری بررسی شود: '),item.genre_hint||''));
    else if(item.audio_genre_options?.length)itembox.append(row(tr('Uncertain style candidates (not used): ','پیشنهادهای نامطمئن (به‌کار نرفتند): '),item.audio_genre_options.join(' / ')));
    if(item.tempo_conflict)itembox.append(row(tr('Conflicting tempo evidence: ','تمپوی متناقض: '),String(item.measured_bpm??'—')+' / '+String(item.tag_bpm??'—')));
    return itembox;
   });
   paginate(skipped,tr('Show more skipped files','نمایش فایل‌های ردشدهٔ بیشتر'),item=>row(skippedWhy(item.reason)+': ',item.src),50);
  }
  if(state?.result?.files?.length)paginate(state.result.files,tr('Show more copied files','نمایش فایل‌های کپی‌شدهٔ بیشتر'),path=>row(tr('Copied to: ','کپی شد به: '),path));
  for(const err of (state?.errors||[]).slice(-20))out.append(msg(BSLocale.error(err)));
  for(const err of (state?.result?.errors||[]).slice(-20))out.append(msg(BSLocale.error(err)));
 }
 async function see(round){
  if(round!==seq||!id)return;
  try{const x=await cmd('state');if(round!==seq)return;state=x;show();
    if(x.phase==='scanning'||x.phase==='copying'||x.phase==='cancelling')timer=setTimeout(()=>see(round),500);
  }catch(e){if(round===seq){state={phase:'failed',error:e.message};show();}}
 }
 for(const [selector,endpoint,field] of pathButtons){
  $in(selector).onclick=run(async()=>{if(pending)return;pending=true;show();try{const answer=await api(endpoint,{lang:lang()?'fa':'en'});if(answer.path)field.value=answer.path;}finally{pending=false;show();}});
 }
 function savePrefs(){
  edited=true;const options=filters();prefsQueue=prefsQueue.then(()=>api('workflow/prefs',{filters:options})).catch(()=>{});
 }
 genre.onchange=savePrefs;tempo.onchange=savePrefs;band.onchange=savePrefs;
 start.onclick=run(async()=>{
  if(pending)return;if(playlist&&!name.value.trim())throw Error(tr('Enter a new output folder name.','نام پوشهٔ تازهٔ خروجی را وارد کن.'));if(!source.value.trim()||!dest.value.trim())throw Error(tr('Select source and output paths.','مسیر منبع و خروجی را انتخاب کن.'));
  pending=true;show();
  try{const x=await api('workflow/start',{source:source.value.trim(),destination:dest.value.trim(),filters:playlist?{}:filters(),audio_genre:audioGenre?.checked===true,...(playlist?{mode:"playlist",name:name.value.trim()}:{})});id=x.id;sessionStorage.setItem(jobKey,id);state={phase:'scanning',done:0,total:0};}
  finally{pending=false;show();}
  clearTimeout(timer);await see(++seq);
 });
 stop.onclick=run(async()=>{if(pending)return;pending=true;const round=++seq;clearTimeout(timer);show();try{const result=await cmd('cancel');state={phase:result.phase||'cancelled'};}finally{pending=false;show();}if(state?.phase==='cancelling')await see(round);});
 copy.onclick=run(async()=>{
  if(pending||!state?.preview?.items?.length)return;
  const n=state.preview.items.length;
  if(!confirm(tr('Copy '+n+' files from this reviewed scan? Originals will not change.','تعداد '+n+' فایل از نتیجهٔ همین اسکن کپی شود؟ فایل‌های اصلی تغییر نمی‌کنند.')))return;
  pending=true;++seq;clearTimeout(timer);state={phase:'copying'};show();
  try{const result=await cmd('execute',{confirm:true});state={phase:'complete',result};}
  catch(e){state={phase:'failed',error:e.message};throw e;}
  finally{pending=false;show();}
 });
 reset.onclick=()=>{++seq;clearTimeout(timer);id='';sessionStorage.removeItem(jobKey);state=null;show();};
 new MutationObserver(show).observe(document.documentElement,{attributes:true,attributeFilter:['dir']});
 api('workflow/prefs',{}).then(opt=>{if(!edited){genre.value=opt.genre;tempo.value=opt.tempo;band.value=opt.band||'10';}}).catch(()=>{});
 api('bootstrap').then(data=>{if(data.audioGenreAvailable && audioGenre){audioGenre.closest('label').hidden=false;audioGenre.checked=true;}}).catch(()=>{});
 id=sessionStorage.getItem(jobKey)||'';if(id)see(++seq);
 show();
}
