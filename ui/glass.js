'use strict';
const BeatGlass=(()=>{
 const root=document.documentElement;
 if(root.classList.contains('bs-import-page'))root.classList.toggle('dark',localStorage.getItem('bs-theme')==='dark');
 const isFa=()=>root.dir==='rtl';
 const word=(en,fa)=>isFa()?fa:en;
 function node(tag,cls='',str=''){const e=document.createElement(tag);e.className=cls;e.textContent=String(str);return e;}
 function localnum(x){return new Intl.NumberFormat(isFa()?'fa-IR':'en-US',{maximumFractionDigits:1}).format(x);}
 function addTool(){
  const header=document.querySelector('header');if(!header)return;
  const form=node('div','beat-glass-tools');
  const label=node('label','','');label.htmlFor='bs-glass-range';
  const range=node('input');range.type='range';range.id='bs-glass-range';range.min='0';range.max='50';range.step='1';
  const out=node('output');out.htmlFor='bs-glass-range';out.setAttribute('aria-hidden','true');
  const reset=node('button','','');reset.type='button';
  const paint=()=>{root.style.setProperty('--bs-glass',String(1-Number(range.value)/100));out.value=localnum(Number(range.value))+'%';range.setAttribute('aria-valuetext',out.value);};
  const translate=()=>{label.textContent=word('Glass transparency','شفافیت شیشه'); reset.textContent=word('Reset','بازنشانی');paint();};
  let key='',timer=0, queue=Promise.resolve(),edited=false;
  async function save(){const transparency=Number(range.value);try{const r=await fetch('/api/glass',{method:'POST',headers:{'Content-Type':'application/json','X-BeatSort-Token':key},body:JSON.stringify({transparency}),keepalive:true});if(!r.ok)throw Error();}catch{}}
  function commit(){clearTimeout(timer);if(key)queue=queue.then(save);}
  range.value='26';range.addEventListener('input',()=>{edited=true;paint();clearTimeout(timer);timer=setTimeout(commit,110);});
  range.addEventListener('change',commit);
  reset.onclick=()=>{edited=true;range.value='26';paint();commit();};
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&timer&&edited)commit();});
  form.append(label,range,out,reset);
  const dock=document.querySelector('footer.fixed');
  if(dock){
   dock.classList.add('bs-player-dock');
   const reserve=()=>{
    const style=getComputedStyle(dock), bottom=parseFloat(style.bottom)||0;
    const lane=Math.ceil(dock.offsetHeight+bottom+12);
    root.style.setProperty('--bs-dock-lane',lane+'px');
   };
   reserve();
   if(typeof ResizeObserver==='function')new ResizeObserver(reserve).observe(dock);
   window.addEventListener('resize',reserve);
  }
  const sidebar=document.querySelector('aside nav')?.closest('aside');
  if(sidebar){sidebar.classList.add('beat-shell-nav');sidebar.parentElement.classList.add('bs-fixed-frame');sidebar.nextElementSibling?.classList.add('bs-workspace-frame');document.body.classList.add('bs-frame-page');}
  document.querySelector('header')?.classList.add('beat-shell-top');
  const drawer=node('details','beat-glass-drawer');
  const trigger=node('summary');
    const dashboard=['dashboard','light'].includes(document.body.dataset.page);
  const name=()=>{trigger.textContent=dashboard?word('Dashboard toolbar','نوار ابزار داشبورد'):word('Appearance','ظاهر');};
  if(dashboard){
   drawer.classList.add('beat-dashboard-drawer');
   const controls=node('div','beat-top-controls');
   for(const group of [...header.children])controls.append(group);
   form.prepend(controls);
  }
  name();drawer.append(trigger,form);header.append(drawer);
  drawer.addEventListener('keydown',e=>{if(e.key==='Escape'&&drawer.open){e.preventDefault();drawer.open=false;trigger.focus();}});
  document.addEventListener('pointerdown',e=>{if(drawer.open&&!drawer.contains(e.target))drawer.open=false;});
  new MutationObserver(name).observe(root,{attributes:true,attributeFilter:['dir','lang']});
  translate();
  new MutationObserver(translate).observe(root,{attributes:true,attributeFilter:['dir','lang']});
  fetch('/api/bootstrap',{cache:'no-store'}).then(r=>r.json()).then(data=>{key=data.token;if(edited)commit();else{range.value=String(data.transparency??26);paint();}}).catch(()=>{});
 }
 const makeLink=(label,path,hot=false)=>{const a=node('a','beat-cta'+(hot?' beat-cta-primary':''),label);a.href=path;return a;};
 let compact=false, touched=false, key='', queue=Promise.resolve();
 function syncCompact(){
  const toggle=document.getElementById('beat-dash-toggle'),details=document.getElementById('beat-dash-details');
  if(!toggle||!details)return;
  details.hidden=compact;toggle.setAttribute('aria-expanded',String(!compact));
  toggle.textContent=compact?word('Expand dashboard','\u0628\u0627\u0632 \u06a9\u0631\u062f\u0646 \u062f\u0627\u0634\u0628\u0648\u0631\u062f'):word('Collapse dashboard','\u062c\u0645\u0639 \u06a9\u0631\u062f\u0646 \u062f\u0627\u0634\u0628\u0648\u0631\u062f');
 }
 function persist(v){
  if(!key)return;
  queue=queue.then(()=>fetch('/api/dashboard',{method:'POST',headers:{'Content-Type':'application/json','X-BeatSort-Token':key},body:JSON.stringify({collapsed:v}),keepalive:true})).catch(()=>{});
 }
 function bootstrap(data){key=data.token;if(touched)persist(compact);else if(typeof data.dashboardCollapsed==='boolean'){compact=data.dashboardCollapsed;syncCompact();}}
 function render(rows,state){
  const m=document.querySelector('main');
  if(!m)return;
  m.classList.add('beat-dash');m.dataset.live='1';
  const panel=(name='')=>node('section','beat-glass-panel '+name);
  const hero=panel('beat-hero'), intro=node('div');
  intro.append(node('span','beat-kicker',word('BEATSORT  /  LOCAL STUDIO','بیت‌سورت  /  استودیوی آفلاین')),node('h1','',word('Music dashboard','داشبورد موسیقی')),node('p','',rows.length?word('Your library, scan status and next action in one place.','وضعیت کتابخانه، اسکن و قدم بعدی در یک نگاه.'):word('Choose a local folder to start building your library.','برای ساخت کتابخانهٔ موسیقی، یک پوشهٔ محلی انتخاب کن.')));
  const actions=node('div','beat-actions');
  const rev=rows.filter(t=>!t.genre||['Unknown Genre','Review'].includes(t.genre)||['unknown','conflict','audio','audio_model'].includes(t.genre_source)).length;
  actions.append(makeLink(state?.running?word('See scan','مشاهدهٔ اسکن'):rows.length?word('Smart sorting','دسته‌بندی هوشمند'):word('Scan a folder','اسکن پوشه'),state?.running||!rows.length?'/scanner.html':'/organizer.html',true));
  if(rows.length)actions.append(makeLink(word('Library','کتابخانه'),'/library.html'),makeLink(word('Export','خروجی'),'/export.html'));
  const toggle=node('button','beat-cta');
  toggle.type='button';toggle.id='beat-dash-toggle';toggle.setAttribute('aria-controls','beat-dash-details');
  toggle.onclick=()=>{compact=!compact;touched=true;syncCompact();persist(compact);};
  actions.append(toggle);hero.append(intro,actions);
  const metrics=node('div','beat-metrics'), bpms=rows.filter(t=>Number.isFinite(t.bpm)), dup=rows.filter(t=>t.hash).map(t=>t.hash);
  for(const [label,x,sub] of [[word('Tracks','قطعه‌ها'),rows.length,word('Indexed locally','نمایه‌شده در دستگاه')],[word('Tempo identified','تمپوی شناسایی‌شده'),bpms.length,word('Estimated BPM','برآورد BPM')],[word('Genre to review','ژانر نیازمند بررسی'),rev,word('Uncertain or missing evidence','شواهد ناکافی یا نامطمئن')],[word('Exact duplicates','کپی‌های یکسان'),dup.length-new Set(dup).size,word('File hash comparison','بر اساس محتوای فایل')]]){
   const b=panel('beat-metric');b.append(node('span','beat-glass-muted',label),node('strong','',localnum(x)),node('span','beat-glass-muted',sub));metrics.append(b);
  }
  const pace=panel(),scan=panel();pace.append(node('h2','',word('Tempo distribution','توزیع تمپو')));
  if(!bpms.length)pace.append(node('p','',word('Track tempo appears here after analysis.','پس از تحلیل، تمپوی قطعه‌ها اینجا نمایش داده می‌شود.')));
  else{
   const bins=[[0,99],[100,119],[120,129],[130,139],[140,149],[150,Infinity]], labelset=['< 100','100–119','120–129','130–139','140–149','150+'];
   const counts=bins.map(([lo,hi])=>bpms.filter(t=>t.bpm>=lo&&t.bpm<hi+1).length);
   counts.forEach((v,i)=>{const row=node('div','beat-meter'), band=node('span','',labelset[i]), line=node('i'), bar=node('b');band.dir='ltr';line.setAttribute('aria-hidden','true');bar.style.width=(100*v/Math.max(1,...counts))+'%';line.append(bar);row.append(band,line,node('span','',localnum(v)));pace.append(row);});
  }
  scan.id='beat-scan-panel';
  const refocus=document.activeElement?.id==='beat-dash-toggle';
  const details=node('div','beat-dash-details');details.id='beat-dash-details';details.append(metrics,pace,scan);
  m.replaceChildren(hero,details);syncCompact();if(refocus)toggle.focus();updateScan(state);
 }
 function updateScan(state){
  const s=document.getElementById('beat-scan-panel');if(!s)return;
  const title=node('h2','',word('Scan status','وضعیت اسکن'));
  const detail=node('p','beat-scan-note',!state?word('Scan status unavailable','وضعیت اسکن در دسترس نیست'):state.running?(state.paused?word('Scan paused','اسکن موقتاً متوقف شده'):word('Scanning files','در حال اسکن فایل‌ها')):state.root?(state.scope==='file'?word('Last scanned audio file','آخرین فایل صوتی اسکن‌شده'):word('Last scanned folder','آخرین پوشهٔ اسکن‌شده')):word('No scan in this session','در این نوبت هنوز اسکن انجام نشده'));
  s.replaceChildren(title,detail);
  if(state?.root){const folder=String(state.root).split(/[\\/]/).filter(Boolean).at(-1)||String(state.root);const rootpath=node('bdi','beat-scan-note',folder);rootpath.title=state.root;rootpath.dir='auto';s.append(rootpath);}
  if(state?.running){const p=node('progress');p.max=Math.max(1,state.total||0);p.value=state.done||0;p.setAttribute('aria-label',word('Scan progress','پیشرفت اسکن'));s.append(p,node('p','',localnum(state.done||0)+' / '+localnum(state.total||0)));}
  if(state?.errors?.length)s.append(node('p','',word('Files with errors: ','فایل‌های دارای خطا: ')+localnum(state.errors.length)));
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',addTool,{once:true});else addTool();
 return {render,updateScan,bootstrap};
})();

