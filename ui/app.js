'use strict';
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)], page=document.body.dataset.page, main=$('main'), footer=$('footer');
let token='',tracks=[],selected=null,plan=null; const audio=new Audio();
const lang=()=>BSLocale.isFa();const tr=BSLocale.t;
function text(el,v){if(el)el.textContent=String(v??'');}
function el(tag,cls='',content=''){let e=document.createElement(tag);e.className=cls;text(e,content);return e;}
function notice(message){let e=$('.bs-message');if(!e){e=el('div','bs-message');e.setAttribute('role','status');document.body.append(e);}text(e,message);clearTimeout(notice.timer);notice.timer=setTimeout(()=>e.remove(),6500);}
async function api(path,data){let res=await fetch('/api/'+path,data===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-BeatSort-Token':token},body:JSON.stringify(data)});let j=await res.json();if(!res.ok)throw Error(BSLocale.error(j.error||res.status));return j;}
function run(fn){return async e=>{try{await fn(e);}catch(e){notice(e.message);}};}
function btn(label,fn){let b=el('button','bs-action',label);b.type='button';b.onclick=run(fn);return b;}
function sym(e,name){if(!e)return;e.dataset.symbol=name;const i=$('.bs-generic-icon',e);if(i)i.textContent=({pause:'Ⅱ',play_arrow:'▶',skip_next:'▶',skip_previous:'◀'})[name]||'▪';}
function theme(){let d=document.documentElement.classList.contains('dark');text($('#theme-label'),d?tr('Light Theme','پوستهٔ روشن'):tr('Dark Theme','پوستهٔ تیره'));}
function language(){const rtl=document.documentElement.dir!=='ltr';BSLocale.set(rtl?'rtl':'ltr');text($('#lang-label'),rtl?'English':'فارسی');$$('[data-i18n-en]').forEach(e=>{let v=e.getAttribute(rtl?'data-i18n-fa':'data-i18n-en');if(v && !e.dataset.live)text(e,v);});BSLocale.visible();theme();}
let savedTheme=localStorage.getItem('bs-theme');document.documentElement.classList.toggle('dark',savedTheme==='dark');if(localStorage.getItem('bs-lang'))document.documentElement.dir=localStorage.getItem('bs-lang');theme();language();
$('#theme-toggle')?.addEventListener('click',()=>{document.documentElement.classList.toggle('dark');localStorage.setItem('bs-theme',document.documentElement.classList.contains('dark')?'dark':'light');theme();});
$('#lang-toggle')?.addEventListener('click',()=>{document.documentElement.dir=lang()?'ltr':'rtl';localStorage.setItem('bs-lang',document.documentElement.dir);language();prototype();refresh();});
function time(n){n=Math.floor(n||0);return `${String(Math.floor(n/60)).padStart(2,'0')}:${String(n%60).padStart(2,'0')}`;}
function label(t){return [t.artist,t.title].filter(Boolean).join(' — ');}
function bpm(t){return t.bpm==null?'—':t.bpm.toFixed(1);}
function exportTracks(type){if(type==='m3u')type='m3u8';let a=el('a');a.href='/api/export/'+type;a.download='BeatSort.'+type;document.body.append(a);a.click();a.remove();}
function markLive(e){if(e)e.dataset.live='1';}
// Transport controller: one media source, cancellable play intent and deferred seek.
class Transport {
 constructor(audio,notify=()=>{},changed=()=>{}) {
  this.audio=audio;this.notify=notify;this.changed=changed;this.id=null;this.pending=null;this.seq=0;this.wanted=false;
  audio.addEventListener('loadedmetadata',()=>this.flushSeek());
  audio.addEventListener('durationchange',()=>this.flushSeek());
 }
 load(id,position=0) {
  if(id==null)return false;
  if(this.id===id)return false;
  ++this.seq;this.wanted=false;this.audio.pause();this.id=id;
  this.pending=position>0?{seconds:position}:null;
  this.audio.src='/api/audio/'+encodeURIComponent(id);this.audio.load();this.changed();return true;
 }
 get duration(){return Number.isFinite(this.audio.duration)&&this.audio.duration>0?this.audio.duration:0;}
 get position(){if(this.pending?.seconds!=null)return this.pending.seconds;if(this.pending?.fraction!=null&&this.duration)return this.pending.fraction*this.duration;return Number.isFinite(this.audio.currentTime)?this.audio.currentTime:0;}
 get playing(){return this.wanted||(!this.audio.paused&&!this.audio.ended);}
 async play(){if(this.id==null)return;const seq=++this.seq;this.wanted=true;this.changed();try{await this.audio.play();if(seq===this.seq)this.changed();}catch(e){if(seq===this.seq){this.wanted=false;this.changed();if(e.name!=='AbortError')this.notify(e);}}}
 pause(){++this.seq;this.wanted=false;this.audio.pause();this.changed();}
 stop(){this.pause();this.seekSeconds(0);}
 seekSeconds(value){if(this.id==null||!Number.isFinite(value))return;this.pending={seconds:Math.max(0,value)};this.flushSeek();this.changed();}
 seekFraction(value){if(this.id==null||!Number.isFinite(value))return;this.pending={fraction:Math.max(0,Math.min(1,value))};this.flushSeek();this.changed();}
 flushSeek(){if(this.pending===null||this.audio.readyState<1||!this.duration)return;const p=this.pending;const n=p.seconds??p.fraction*this.duration;try{this.audio.currentTime=Math.max(0,Math.min(this.duration,n));this.pending=null;}catch(e){/* Keep request until metadata/duration is ready. */}}
 ended(){this.wanted=false;this.changed();}
 failed(){++this.seq;this.wanted=false;this.pending=null;this.changed();}
}
const player=new Transport(audio,e=>notice(tr('Playback unavailable: ','پخش فایل ممکن نیست: ')+e.message),()=>setFooter());
const wave=footer?.querySelector('div.relative.flex-1');let drag=null;
function positionFraction(e){const r=wave.getBoundingClientRect();let f=(e.clientX-r.left)/Math.max(1,r.width);if(getComputedStyle(wave).direction==='rtl')f=1-f;return Math.max(0,Math.min(1,f));}
function setFooter(){
 if(!footer)return;
 let meta=$('div.flex.flex-col',footer);if(meta){let s=$$('span',meta);markLive(meta);text(s[0],selected?label(selected):tr('No track loaded','آهنگی انتخاب نشده'));text(s[1],selected?tempoText(selected)+' · '+keyDisplay(selected.key)+' · '+selected.format:'—');}
 let b=$('button [data-symbol="pause"],button [data-symbol="play_arrow"]',footer);sym(b,player.playing?'pause':'play_arrow');if(b){let button=b.closest('button');button.setAttribute('aria-label',player.playing?tr('Pause','مکث'):tr('Play','پخش'));button.title=player.playing?tr('Pause','مکث'):tr('Play','پخش');}
 let stop=$('[data-transport="stop"]',footer);if(stop){stop.disabled=!selected;stop.setAttribute('aria-label',tr('Stop','توقف'));stop.title=tr('Stop and reset','توقف و برگشت به ابتدا');}if(wave)wave.setAttribute('aria-label',tr('Playback position','موقعیت پخش'));
 if(wave){let bars=$$('span',wave).filter(x=>!x.classList.contains('absolute'));bars.forEach((v,i)=>{v.style.height=selected?`${Math.max(4,(selected.wave?.[Math.floor(i*64/Math.max(1,bars.length))]||0)*100)}%`:'2px';});
 let duration=player.duration||(selected?.duration||0),position=drag!==null?drag.fraction*duration:(player.pending?.fraction!=null?player.pending.fraction*duration:player.position),fraction=duration?position/duration:0;let marker=$('.absolute',wave);if(marker){marker.style.insetInlineStart=`${Math.max(0,Math.min(1,fraction))*100}%`;marker.style.background='#FF5722';marker.hidden=!selected;}
 wave.setAttribute('aria-disabled',String(!selected));wave.setAttribute('aria-valuemin','0');wave.setAttribute('aria-valuemax',String(Math.round(duration)));wave.setAttribute('aria-valuenow',String(Math.round(Math.min(position,duration))));wave.setAttribute('aria-valuetext',`${time(position)} / ${time(duration)}`);let times=$$('span.tabular-nums',wave.parentElement);text(times[0],time(position));text(times[1],time(duration));}
}
function selectTrack(t,position=0){if(!t)return;selected=t;player.load(t.id,position);sessionStorage.setItem('bs-selected',String(t.id));}
function playTrack(t){if(!t)return;selectTrack(t);if(audio.ended)player.seekSeconds(0);player.play();inspector();}
function transport(d){if(!tracks.length)return;let i=tracks.findIndex(t=>t.id===selected?.id);playTrack(tracks[(i<0?(d>0?0:tracks.length-1):(i+d+tracks.length)%tracks.length)]);}
function togglePlayback(){if(player.playing)player.pause();else playTrack(selected||tracks[0]);}
if(footer){
 let next=$('button [data-symbol="skip_next"]',footer)?.closest('button');let previous=$('button [data-symbol="skip_previous"]',footer)?.closest('button');let play=$('button [data-symbol="pause"],button [data-symbol="play_arrow"]',footer)?.closest('button');
 if(next)next.onclick=()=>transport(1);if(previous)previous.onclick=()=>{if(player.position>3)player.seekSeconds(0);else transport(-1);};if(play)play.onclick=togglePlayback;
 if(play){let stop=el('button',previous?.className||play.className);stop.type='button';stop.dataset.transport='stop';stop.setAttribute('aria-label',tr('Stop','توقف'));stop.title=tr('Stop and reset','توقف و بازگشت به ابتدا');let square=el('span','bs-stop-symbol');square.setAttribute('aria-hidden','true');stop.append(square);stop.onclick=()=>player.stop();play.after(stop);}
}
if(wave){
 wave.classList.add('bs-wave');wave.setAttribute('role','slider');wave.tabIndex=0;wave.setAttribute('aria-label',tr('Playback position','موقعیت پخش'));wave.style.touchAction='none';
 wave.addEventListener('pointerdown',e=>{if(!selected||e.button!==0)return;e.preventDefault();drag={id:e.pointerId,fraction:positionFraction(e)};wave.focus();wave.setPointerCapture(e.pointerId);setFooter();});
 wave.addEventListener('pointermove',e=>{if(drag?.id!==e.pointerId)return;drag.fraction=positionFraction(e);setFooter();});
 wave.addEventListener('pointerup',e=>{if(drag?.id!==e.pointerId)return;let f=positionFraction(e);drag=null;player.seekFraction(f);});
 for(let name of ['pointercancel','lostpointercapture'])wave.addEventListener(name,()=>{if(drag){drag=null;setFooter();}});
 wave.addEventListener('keydown',e=>{if(!selected||!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();let rtl=getComputedStyle(wave).direction==='rtl';if(e.key==='Home')player.seekSeconds(0);else if(e.key==='End')player.seekFraction(1);else player.seekSeconds(player.position+((e.key==='ArrowRight')!==rtl?5:-5));});
}
for(let event of ['timeupdate','play','playing','pause','loadedmetadata','durationchange','seeked','seeking','waiting','emptied'])audio.addEventListener(event,setFooter);
audio.addEventListener('ended',()=>{player.ended();let i=tracks.findIndex(t=>t.id===selected?.id);if(i>=0&&i<tracks.length-1)transport(1);else setFooter();});
audio.addEventListener('error',()=>{player.failed();if(audio.getAttribute('src'))notice(tr('Audio could not be played. Try rescanning the file.','پخش فایل ممکن نیست. فایل را دوباره اسکن کنید.'));});
window.addEventListener('pagehide',()=>{if(selected)sessionStorage.setItem('bs-playback-position',JSON.stringify({id:selected.id,position:player.position}));player.pause();});
function genreEvidence(t){const k=t.genre_source||(t.genre?'tag':'unknown');return ({tag:tr('Embedded tag','تگ فایل'),path:tr('Filename / folder','نام یا پوشه'),audio:tr('Acoustic estimate · review','الگوی صوتی · نیازمند بررسی'),audio_model:tr('Model suggestion · review','پیشنهاد مدل · نیازمند بررسی'),conflict:tr('Conflicting evidence','شواهد متناقض'),unknown:tr('Unknown','نامشخص')})[k]||k;}
function inspector(){if(!['library','rtl'].includes(page))return;let a=$$('aside')[1];if(!a)return;markLive(a);a.replaceChildren(el('h2','font-title text-title-lg',tr('Track Inspector','اطلاعات آهنگ')));if(!selected){a.append(el('div','bs-empty',tr('Select a track','یک آهنگ انتخاب کنید')));return;}a.append(el('div','font-title text-headline-md',label(selected)));for(let [k,v] of [[tr('Estimated BPM','تمپوی تخمینی (BPM)'),bpm(selected)],[tr('Confidence','اطمینان'),selected.confidence??'—'],[tr('Musical key','گام موسیقی')+' · '+keySource(selected.key_source),keyDisplay(selected.key)],[tr('Camelot','کاملوت'),selected.camelot||'—'],[tr('Key score margin','فاصلهٔ امتیاز گام'),selected.key_confidence??'—'],[tr('Genre','ژانر'),genreDisplay(selected.genre)],[tr('Genre evidence','منبع ژانر'),genreEvidence(selected)],[tr('Suggestion · review','پیشنهاد · نیازمند بررسی'),genreHint(selected.genre_hint)||'—'],[tr('Format','قالب'),selected.format],[tr('Duration','مدت'),time(selected.duration)],[tr('Original path','مسیر فایل اصلی'),selected.path]]){let box=el('div','bs-notice bs-path');box.append(el('div','bs-muted',k),el('div','font-mono',v));a.append(box);}if(tempoAlternate(selected))a.append(el('div','bs-notice',tempoAlternate(selected)));}
let sortAsc=true;function library(){let body=$('tbody');if(!body)return;let q=($('#lib-search')?.value||'').trim().toLowerCase();let rows=tracks.filter(t=>[label(t),t.genre,genreDisplay(t.genre),t.key,t.bpm,t.format,t.path].join(' ').toLowerCase().includes(q)).sort((a,b)=>a.bpm==null?(b.bpm==null?0:1):b.bpm==null?-1:(a.bpm-b.bpm)*(sortAsc?1:-1));let heading=$('main [data-design-text-token="title-lg"]');let badges=$$('main > div:first-child > div:first-child > span').slice(1);[tr('BPM: all','BPM: همه'),tr('Key: all','گام: همه'),tr('Energy: not analyzed','انرژی: تحلیل نشده')].forEach((v,i)=>text(badges[i],v));if(heading){markLive(heading);text(heading,`${tr('Music Library','کتابخانه موسیقی')} (${rows.length})`);}body.replaceChildren();if(!rows.length){let r=el('tr');let td=el('td','bs-empty',tr('No tracks. Scan a folder to begin.','برای شروع یک پوشه اسکن کنید.'));td.colSpan=8;r.append(td);body.append(r);}for(let t of rows){let r=el('tr','bs-row');let p=el('td','px-gutter-md py-gutter-sm');p.append(btn(tr('Play','پخش'),e=>{e.stopPropagation();playTrack(t);}));r.append(p);for(let v of [label(t),genreDisplay(t.genre),bpm(t),[t.key?keyDisplay(t.key):'',t.camelot].filter(Boolean).join(' · ')||'—','—',t.format,time(t.duration)])r.append(el('td','px-gutter-md py-gutter-sm font-mono text-mono-sm',v));r.ondblclick=()=>playTrack(t);r.addEventListener('click',()=>{if(player.id!==t.id)selectTrack(t);setFooter();inspector();});body.append(r);}inspector();}
function chooseFolder(file=false){return new Promise(resolve=>{let d=el('dialog','bs-dialog');d.append(el('h2','font-title text-title-lg',file?tr('Select audio file','انتخاب فایل صوتی'):tr('Select music folder','انتخاب پوشه موسیقی')));let input=el('input');input.dir='ltr';input.placeholder=file?tr('Absolute file path','مسیر کامل فایل'):tr('Absolute folder path','مسیر کامل پوشه');d.append(input);let bar=el('div','bs-toolbar');bar.append(btn(tr('Browse…','انتخاب پوشه…'),async()=>{let r=await api(file?'pick-file':'pick',{lang:lang()?'fa':'en'});if(r.path)input.value=r.path;}),btn(tr('Start scan','شروع اسکن'),()=>{let v=input.value.trim();if(v){resolve(v);d.close();}}),btn(tr('Cancel','لغو'),()=>d.close()));d.append(bar);d.onclose=()=>{d.remove();resolve('');};document.body.append(d);d.showModal();});}
let scannerTimer;async function scanner(){let cards=$$('main article');if(!cards.length)return;let state=await api('state');let top=$('main > div');markLive(top);text($('p',top),tr('Offline subfolder scan: estimated BPM and key; exact file hashes','اسکن آفلاین زیرپوشه‌ها: تمپو و گام تخمینی، هش دقیق فایل‌ها'));text($('span',top),tr('1 analysis worker','یک پردازشگر تحلیل'));let c=cards[0];markLive(c);text($('h2',c),state.running?tr('Scanning…','در حال اسکن…'):tr('Scanner ready','اسکنر آماده'));text($('p',c),state.current==='Complete'&&state.total===0&&state.errors.length===0?tr('No supported audio found. Try WAV, MP3, FLAC, M4A, AIFF, AAC, OGG or Opus.','فایل صوتی پشتیبانی‌شده پیدا نشد. WAV، MP3، FLAC، M4A، AIFF، AAC، OGG یا Opus را امتحان کن.'):state.current==='Complete'?tr('Complete','اسکن کامل شد'):state.current||tr('Choose a local music folder','یک پوشهٔ موسیقی انتخاب کن'));let percent=state.total?Math.round(state.done/state.total*100):0;text($('.text-headline-lg',c),percent+'%');let pg=$('[role=progressbar]',c);if(pg){pg.setAttribute('aria-valuenow',percent);pg.firstElementChild.style.width=percent+'%';}let small=$$('span[data-design-text-token="mono-sm"]',c);if(small[0]){const count=el('bdi','',state.done+' / '+state.total);count.dir='ltr';small[0].replaceChildren(count,document.createTextNode(' '+tr('files','فایل')));}text(small[1],tr('Errors: ','خطاها: ')+state.errors.length);text(small[2],tr('Indexed: ','فهرست‌شده: ')+tracks.length);text(small[3],state.paused?tr('Paused','متوقف موقت'):'');let b=$('button',c);text(b,state.paused?tr('Resume Scan','ادامهٔ اسکن'):tr('Pause Scan','مکث اسکن'));b.disabled=!state.running;b.onclick=run(async()=>{await api('pause',{});await scanner();});let roots=cards[1];if(roots){markLive(roots);let h=$('h2',roots);text(h,tr('Last scanned root','آخرین پوشهٔ اسکن‌شده'));roots.replaceChildren(h,el('div','bs-path font-mono',state.root||tr('No root folder selected','پوشه‌ای انتخاب نشده')));state.errors.slice(-8).forEach(e=>roots.append(el('div','bs-notice bs-path',BSLocale.error(e))));}let checks=$$('input[type=checkbox]',cards[2]);checks.forEach((e,i)=>{e.checked=i<3;e.disabled=true;});let hd=$('#bs-scan-folder');const file=$('#bs-scan-file');for(const [trigger,single] of [[hd,false],[file,true]])if(trigger){trigger.disabled=Boolean(state.running);trigger.onclick=run(async()=>{let root=await chooseFolder(single);if(root){await api('scan',{root});await scanner();}});}if(!scannerTimer)scannerTimer=setInterval(()=>refresh(),1200);}
let beatScanState=null,beatScanPoll=false;
function dashboardWorkflowLink(){
 const link=$('main .beat-cta-primary');if(!link)return;
 link.href=beatScanState?.running?'/scanner.html':'/organizer.html';
 text(link,beatScanState?.running?tr('View scan','مشاهدهٔ اسکن'):tr('Scan & organize','اسکن و دسته‌بندی'));
}
async function dashboard(){
 try{beatScanState=await api('state');}catch{beatScanState=null;}
 BeatGlass.render(tracks,beatScanState);dashboardWorkflowLink();main.setAttribute('aria-busy','false');
 if(!beatScanPoll){
  beatScanPoll=true;
  const timer=setInterval(async()=>{
   if(document.hidden)return;
   try{const before=beatScanState;beatScanState=await api('state');if(before?.running&&!beatScanState.running){await refresh();}else{BeatGlass.updateScan(beatScanState);dashboardWorkflowLink();}}catch{}
  },2500);
  window.addEventListener('pagehide',()=>clearInterval(timer),{once:true});
 }
}
function explorer(){let top=$('main > div');text($('p',top),tr('Tempo is estimated. Half or double-time values are possible.','تمپو تخمینی است و ممکن است نصف یا دوبرابر ضرب اصلی ثبت شود.'));let c=$('main article');if(c){markLive(c);text($('h2',c),tr('Tempo Distribution ('+tracks.length+' tracks)','توزیع تمپو ('+tracks.length+' آهنگ)'));let bins=[[90,104],[105,119],[120,128],[129,136],[137,148],[149,200]];let cols=$$('div.grid > div',c);cols.forEach((e,i)=>{if(!bins[i])return;let count=tracks.filter(t=>t.bpm>=bins[i][0]&&t.bpm<=bins[i][1]).length;let bar=$('div',e);bar.style.height=`${Math.max(2,100*count/Math.max(1,tracks.length))}%`;text($('span',e),`${bins[i][0]}–${bins[i][1]} · ${count}`);});text($('div > span',c),tr('Estimated BPM','تمپوی تخمینی'));}let body=$('main tbody');if(body){body.replaceChildren();for(let t of tracks.filter(t=>t.bpm!=null).sort((a,b)=>a.bpm-b.bpm)){let r=el('tr','bs-row');for(let v of [label(t),bpm(t),'—',keyDisplay(t.key),'—'])r.append(el('td','px-gutter-md py-gutter-sm',v));r.onclick=()=>playTrack(t);body.append(r);}}}

function tempoAlternate(t){return Number.isFinite(t?.tempo_alternate_bpm)?tr('Alternate tempo: ','\u062a\u0645\u067e\u0648\u06cc \u062f\u06cc\u06af\u0631: ')+t.tempo_alternate_bpm.toFixed(1)+' BPM · '+tr('Relative evidence: ','\u0634\u0648\u0627\u0647\u062f \u0646\u0633\u0628\u06cc: ')+Math.round(t.tempo_alternate_support*100)+'%':'';}
function tempoText(t){return bpm(t)+' BPM';}
function keyDisplay(key){if(!key)return tr('Unknown','نامشخص');return lang()?String(key).replace(/\bmajor\b/i,'ماژور').replace(/\bminor\b/i,'مینور'):key;}
function keySource(k){return ({dsp:tr('Audio analysis','تحلیل صدا'),tag:tr('Embedded tag','برچسب فایل'),metadata:tr('File metadata','فرادادهٔ فایل'),unknown:tr('Unknown','نامشخص')})[k||'unknown']||tr('Estimated','تخمینی');}
function genreDisplay(g){if(!g)return tr('Unknown genre','ژانر نامشخص');if(!lang())return g;return ({'Tech House':'تک‌هاوس','House':'هاوس','Deep House':'دیپ‌هاوس','Organic House':'هاوس ارگانیک','Techno':'تکنو','Hard Techno':'هارد تکنو','Hardgroove':'هاردگروو','Melodic Techno':'ملودیک تکنو','Drum & Bass':'درام‌اندبیس','Ambient':'امبینت','Trance':'ترنس','Progressive House':'پراگرسیو هاوس','Afro House':'آفرو هاوس','Unknown Genre':'ژانر نامشخص','Review':'نیازمند بازبینی'})[g]||g;}
function genreHint(v){return ({'Fast club rhythm':tr('Fast club rhythm','ریتم کلاب تند'),'Fast four-on-the-floor':tr('Fast four-on-the-floor','ضرب چهارتایی تند'),'Mid-tempo club rhythm':tr('Mid-tempo club rhythm','ریتم کلاب با تمپوی میانه'),'Slow or ambient texture':tr('Slow or ambient texture','بافت آرام یا امبینت')})[v]||v;}
function skippedWhy(r){return ({
 duplicate:tr('Same file content already in this plan','محتوای فایل در همین برنامه تکراری است'),
 already_copied:tr('Identical copy already exists','نسخهٔ یکسان از قبل در مقصد هست'),
 missing_or_unsafe_source:tr('Source changed, missing, or inaccessible; rescan','مبدأ تغییر کرده، موجود نیست یا قابل‌خواندن نیست؛ دوباره اسکن کن'),
 unsafe_destination:tr('Destination is unsafe','مسیر مقصد امن نیست'),
 unreadable_destination:tr('Destination cannot be read','مقصد قابل‌خواندن نیست'),
 collision_limit:tr('Could not allocate a unique filename','امکان ساخت نام فایل یکتا نبود')
})[r]||tr('Skipped','رد شده');}
function welcome(){
 const cards=$$('main article');for(const c of cards){
  for(const e of $$('p,span',c)){
   if(e.children.length)continue;
   if(/^(?:14,820|[68],410)|^[DE]:\\/.test(e.textContent.trim())){
    if(/^[DE]:\\/.test(e.textContent.trim())){e.closest('.flex')?.setAttribute('hidden','');continue;}
    markLive(e);text(e,tr(tracks.length+' indexed tracks',tracks.length+' آهنگ فهرست‌شده'));
   }
  }
 }
}
function prototype(){
 if(!main)return;
 const ns={
  playlist:[tr('Playlist Builder','ساخت پلی‌لیست'),tr('Custom playlist rules are not available in this build. You can export the indexed library as M3U8.','ساخت پلی‌لیست با قواعد دلخواه در این نسخه فعال نیست. می‌توانی کتابخانه را با قالب M3U8 خروجی بگیری.')],
  metadata:[tr('Metadata Editor','ویرایش فراداده'),tr('Batch tag editing is not enabled. You can view the existing tags in Music Library.','ویرایش گروهی برچسب‌ها فعال نیست. برچسب‌های فعلی را در کتابخانهٔ موسیقی ببین.')],
  settings:[tr('Settings & History','تنظیمات و سابقه'),tr('Use the language and theme controls in the header. To undo the last copy, open Smart Organizer.','زبان و پوسته از نوار بالا تغییر می‌کنند. برای واگردانی آخرین کپی، به دسته‌بندی هوشمند برو.')]
 };
 if(!ns[page])return;
 markLive(main);const card=el('article','bs-notice');card.append(el('h1','font-title text-headline-lg',ns[page][0]),el('p','bs-muted',ns[page][1])); const a=el('a','bs-action',page==='playlist'?tr('Export Center','مرکز خروجی'):page==='metadata'?tr('Music Library','کتابخانهٔ موسیقی'):tr('Smart Organizer','دسته‌بندی هوشمند'));a.href=page==='playlist'?'/export.html':page==='metadata'?'/library.html':'/organizer.html';card.append(a);main.replaceChildren(card);
}
let orgResult=null, orgPending=false;
function organizer(){
 const cards=$$('main article');if(cards.length<2)return;
 const [target,pattern]=$$('input',cards[0]);if(!target||!pattern)return;
 let undo=$('#bs-undo'),execute=$('#bs-execute'),preview=$('#bs-make-preview'),browse=$('#bs-org-browse');
 if(!target.dataset.ready){
  target.dataset.ready='1';target.readOnly=false;target.value='';target.placeholder='D:\\Sorted_Music';target.dir='ltr';pattern.readOnly=true;pattern.dir='ltr';
  target.addEventListener('input',()=>{plan=null;renderPlan();});
  preview=btn('',async()=>{if(!target.value.trim())throw Error(tr('Choose an output folder.','پوشهٔ خروجی را انتخاب کن.')); const requested=target.value.trim();orgPending=true;orgResult=null;renderPlan();try{const result=await api('preview',{dest:requested});if(target.value.trim()===requested)plan=result;}finally{orgPending=false;renderPlan();}});preview.id='bs-make-preview';
  browse=btn('',async()=>{const r=await api('pick',{lang:lang()?'fa':'en'});if(r.path){target.value=r.path;plan=null;renderPlan();}});browse.id='bs-org-browse';cards[0].append(preview,browse);
  const own=$$('main button').filter(b=>!b.classList.contains('bs-action'));undo=own.find(b=>BSLocale.englishText(b).includes('Undo'));execute=own.find(b=>BSLocale.englishText(b).includes('Execute'));
  if(undo){undo.id='bs-undo';undo.onclick=run(async()=>{if(orgPending)return;if(confirm(tr('Undo last copy? Only unchanged copies with intact originals will be removed.','آخرین کپی واگردانی شود؟ فقط نسخه‌های کپی‌شدهٔ بدون تغییر، با فایل اصلی سالم، حذف می‌شوند.'))){const r=await api('undo',{});plan=null;orgResult={undo:r};renderPlan();}});}
  if(execute){execute.id='bs-execute';execute.onclick=run(async()=>{
   if(!plan?.items.length||orgPending)return;
   if(!confirm(tr('Copy '+plan.items.length+' tracks? Originals remain untouched.',plan.items.length+' آهنگ کپی شود؟ فایل‌های اصلی دست‌نخورده می‌مانند.')))return;
   const pending=plan;orgPending=true;renderPlan();try{orgResult=await api('execute',{token:pending.token});}finally{plan=null;orgPending=false;renderPlan();}
  });}
 }
 function renderPlan(){
  pattern.value=tr('Genre / BPM / Original filename','ژانر / BPM / نام اصلی فایل');
  text(preview,tr('Preview genre and BPM folders','پیش‌نمایش پوشه‌بندی ژانر و BPM'));text(browse,tr('Browse…','انتخاب پوشه…'));text(undo,tr('Undo last copy','واگردانی آخرین کپی'));
  if(preview)preview.disabled=orgPending;if(browse)browse.disabled=orgPending;if(undo)undo.disabled=orgPending;target.disabled=orgPending;
  markLive(cards[1]);const h=el('h2','font-title text-title-lg',tr('Copy plan and output','پیش‌نمایش دسته‌بندی و نتیجه'));cards[1].replaceChildren(h);
  const list=el('div','bs-preview'),add=(s,c='bs-notice')=>list.append(el('div',c,s)),path=(title,v)=>{const a=el('div','bs-path');a.append(el('span','bs-muted',title));const b=el('bdi','font-mono',v);b.dir='ltr';a.append(b);return a;};
  if(orgPending)add(tr('Checking files…','در حال بررسی فایل‌ها…'),'bs-notice');
  if(plan){
   const skipped=plan.skipped||[];
   add(tr(plan.items.length+' ready · '+skipped.length+' skipped',plan.items.length+' آمادهٔ کپی · '+skipped.length+' رد شده'));
   for(const t of plan.items){const box=el('div','bs-notice');box.append(path(tr('Source: ','مبدأ: '),t.src),path(tr('Destination: ','مقصد: '),t.dst),el('div','bs-muted',genreEvidence(t)+(t.genre_hint?' · '+genreHint(t.genre_hint):'')+(t.collision_renamed?tr(' · renamed to avoid conflict',' · نام کپی برای جلوگیری از تداخل تغییر کرد'):'')));list.append(box);}
   for(const s of skipped){const box=el('div','bs-notice');box.append(path(tr('Skipped: ','ردشده: '),s.src),el('div','bs-muted',skippedWhy(s.reason)));list.append(box);}
  }else if(orgResult?.undo){const r=orgResult.undo;add(tr('Removed: '+r.removed+' · Kept: '+r.kept,'نسخه‌های کپی حذف‌شده: '+r.removed+' · باقی‌مانده: '+r.kept));}
  else if(orgResult){
   add(tr('Copied: '+orgResult.copied+' · Errors: '+(orgResult.errors?.length||0),'کپی شد: '+orgResult.copied+' · خطا: '+(orgResult.errors?.length||0)));
   for(const item of orgResult.files||[])list.append(path(tr('Created: ','خروجی: '),typeof item==='string'?item:(item.dst||item.path||'')));
   for(const err of orgResult.errors||[])add(tr('Error: ','خطا: ')+(typeof err==='string'?err:JSON.stringify(err)));
  }else if(!orgPending)add(tr('Choose a destination and preview. No files are changed during preview.','مقصد را انتخاب کن و پیش‌نمایش بگیر؛ پیش‌نمایش چیزی را تغییر نمی‌دهد.'),'bs-empty');
  cards[1].append(list);if(execute){text(execute,tr('Copy '+(plan?.items.length||0)+' tracks','کپی '+(plan?.items.length||0)+' آهنگ'));execute.disabled=orgPending||!plan?.items.length;}
 }
 renderPlan();
}

function duplicates(){let groups={};tracks.forEach(t=>(groups[t.hash]??=[]).push(t));let cards=$$('main article');if(!cards.length)return;let top=$('main > div');text($('p',top),tr('Read-only exact SHA-256 comparison','مقایسهٔ فقط‌خواندنی هش SHA-256'));$$('button',top).forEach(b=>b.disabled=true);for(let c of cards){c.hidden=true;}let live=$('#bs-dupes');if(!live){live=el('article','bs-notice');live.id='bs-dupes';main.append(live);}live.hidden=false;live.replaceChildren(el('h2','font-title text-title-lg',tr('Exact file duplicates (SHA-256)','فایل‌های کاملاً تکراری (SHA-256)')));let n=0;markLive(live);for(let g of Object.values(groups).filter(g=>g.length>1)){n++;let box=el('div','bs-notice');for(let t of g)box.append(el('div','bs-path',t.path));live.append(box);}if(!n)live.append(el('div','bs-empty',tr('No exact duplicates found.','فایل کاملاً تکراری پیدا نشد.')));}
const active=['dashboard','light','library','rtl','scanner','bpm','organizer','duplicates','welcome','similar','camelot','analysis','export'];
function controls(){let h=$('header');if(h&&['library','rtl'].includes(page)){let search=$('#lib-search');search?.addEventListener('input',library);let th=$$('thead th')[3];if(th)th.onclick=()=>{sortAsc=!sortAsc;library();};$$('header button').forEach(b=>{if(BSLocale.englishText(b).includes('M3U'))b.onclick=()=>exportTracks('m3u');if(BSLocale.englishText(b).includes('CSV'))b.onclick=()=>exportTracks('csv');});}if(['dashboard','light'].includes(page)){let b=$$('header button').find(b=>/scan/i.test(BSLocale.englishText(b)));if(b)b.onclick=()=>location.href='/scanner.html';let search=$('header input[type=search]');if(search)search.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();location.href='/library.html?q='+encodeURIComponent(search.value.trim().slice(0,200));}});}if(['library','rtl'].includes(page)){const s=$('#lib-search');if(s){const q=new URLSearchParams(location.search).get('q');if(q)s.value=q.slice(0,200);}}if(!active.includes(page)&&page!=='playlist')prototype();if(page==='bpm'){let s=$('header input[type=search]');if(s)s.addEventListener('input',()=>{let q=s.value.trim();$$('main tbody tr').forEach(r=>r.hidden=q&&!r.textContent.includes(q));});} }
async function refresh(){tracks=await api('tracks');if(!selected){selected=tracks.find(t=>t.id===Number(sessionStorage.getItem('bs-selected')))||null;if(selected){let saved;try{saved=JSON.parse(sessionStorage.getItem('bs-playback-position')||'null');}catch{}selectTrack(selected,saved?.id===selected.id&&Number.isFinite(saved.position)?saved.position:0);}}if(['library','rtl'].includes(page))library();if(['dashboard','light'].includes(page))await dashboard();if(page==='scanner')await scanner();if(page==='bpm')explorer();if(page==='organizer')organizer();if(page==='duplicates')duplicates();if(page==='similar')await similarPage();if(page==='camelot')camelotPage();if(page==='analysis')analysisPage();if(page==='export')exportPage();if(page==='welcome')welcome();setFooter();BSLocale.visible();}
(async()=>{try{const boot=await api('bootstrap');token=boot.token;BeatGlass.bootstrap(boot);controls();if(page==="organizer"||page==="playlist")mountWorkflow();await refresh();}catch(e){notice(e.message);}})();

{const nav=document.querySelector('aside nav');if(nav){const link=document.createElement('a');link.href='/authorized-import.html';link.className='bs-action bs-nav-import';link.dataset.i18nEn='Import / MP3';link.dataset.i18nFa='ورود فایل / MP3';link.textContent=tr('Import / MP3','ورود فایل / MP3');nav.append(link);}}
