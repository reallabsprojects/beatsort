
function liveSelect(parent,onChange,initial){
 const s=el('select','bs-action');s.setAttribute('aria-label',tr('Select track','انتخاب آهنگ'));
 const first=el('option','',tr('Select a track','یک آهنگ انتخاب کن'));first.value='';s.append(first);
 for(const t of tracks){const q=el('option','',label(t));q.value=t.id;s.append(q);}
 s.value=initial?.id||'';s.onchange=run(()=>onChange(tracks.find(t=>t.id===Number(s.value))));parent.append(s);return s;
}
function infoCard(card,title,lines,track){const h=el('h2','font-title text-title-lg',title);card.replaceChildren(h);for(const l of lines)card.append(el('div','font-mono text-mono-sm',l));if(track)card.append(btn(tr('Preview','پیش‌شنوی'),()=>playTrack(track)));}
async function similarPage(){
 const top=main.children[0],grid=main.children[1],template=grid.firstElementChild?.cloneNode(true)||el('article','bs-notice');
 markLive(grid);$$('a,select',top).forEach(e=>e.remove());const desc=$('p',top);let seq=0;
 async function render(t){const n=++seq;grid.replaceChildren();text(desc,t?tr('Acoustic similarity estimates for: ','برآورد شباهت صوتی به: ')+label(t):tr('Choose a track to compare','آهنگ مرجع را انتخاب کن'));if(!t)return;
 const r=await api('similar/'+t.id);if(n!==seq||!desc?.isConnected)return;
 for(const v of r){const c=template.cloneNode(false);infoCard(c,label(v.track),[tr('Similarity score: ','امتیاز شباهت: ')+Math.round(v.score*100)+'%',tempoText(v.track)+' · '+keyDisplay(v.track.camelot||v.track.key)],v.track);grid.append(c);}
 if(!r.length)grid.append(el('p','bs-empty',tr('No comparable tracks. Rescan to build audio descriptors.','آهنگ قابل‌مقایسه‌ای نیست. برای ساخت ویژگی‌های صوتی دوباره اسکن کن.')));}
 const seed=selected||tracks[0];liveSelect(top,render,seed);await render(seed);
}
function camelotPage(){
 const top=main.children[0],cards=$$('article',main),anchor=$('span',top),matrix=cards[0],matches=cards[1];
 const buttons=$$('button',matrix),proto=buttons[0];if(!proto)return;const parent=proto.parentElement,map={};markLive(matches);
 for(const b of buttons){const m=b.textContent.match(/\b(\d{1,2}[AB])\b/);if(m)map[m[1]]=b;}
 for(let i=1;i<=12;i++)if(!map[i+'B']){const b=proto.cloneNode(false);text(b,i+'B');parent.append(b);map[i+'B']=b;}
 function render(key){text(anchor,tr('Anchor: ','گام مرجع: ')+key);for(const [k,b] of Object.entries(map)){b.setAttribute('aria-pressed',String(k===key));b.style.outline=k===key?'2px solid #FF5722':'';text(b,k);}
 const i=parseInt(key),m=key.slice(-1),allowed=[key,((i+10)%12+1)+m,(i%12+1)+m,i+(m==='A'?'B':'A')];
 matches.replaceChildren(el('h2','font-title text-title-lg',tr('Harmonic matches: ','آهنگ‌های هم‌گام: ')+key));
 for(const t of tracks.filter(t=>allowed.includes(t.camelot))){const c=el('div','bs-notice');c.append(el('span','font-mono',label(t)+' · '+tempoText(t)+' · '+t.camelot),btn(tr('Play','پخش'),()=>playTrack(t)));matches.append(c);}
 if(matches.children.length===1)matches.append(el('p','bs-empty',tr('No tracks in compatible keys.','آهنگ سازگاری برای این گام نیست.')));}
 for(const [k,b] of Object.entries(map))b.onclick=()=>render(k);render(selected?.camelot||'8A');
}
function analysisPage(){
 const top=main.children[0],cards=$$('article',main),desc=$('p',top),heading=$('h1',top),re=$('button',top);if(re)re.hidden=true;$$('select',top).forEach(s=>s.remove());markLive(heading);
 function render(t){
 text(heading,tr('Audio Analysis','تحلیل صدا')+(t?' — '+label(t):''));text(desc,t?([t.format,time(t.duration),tr('Audio analyzed up to 120 seconds','حداکثر ۱۲۰ ثانیه از صدا تحلیل شده')].join(' · ')):tr('Scan a music folder first','اول یک پوشهٔ موسیقی را اسکن کن'));
 const fields=[
 [tr('Estimated tempo','تمپوی تخمینی'),tempoText(t||{})+(tempoAlternate(t)?' · '+tempoAlternate(t):''),tr('Confidence: ','اطمینان: ')+(t?.confidence??'—')],
 [tr('Musical key','گام موسیقی'),keyDisplay(t?.key),[t?.camelot||'—',keySource(t?.key_source),tr('Margin: ','فاصلهٔ امتیاز: ')+(t?.key_confidence??'—')].join(' · ')],
 [tr('RMS level','سطح مؤثر صدا (RMS)'),t?.rms_db==null?'—':t.rms_db+' dBFS',tr('Not integrated LUFS','این مقدار LUFS یکپارچه نیست')],
 [tr('Sample peak','اوج نمونه'),t?.peak_db==null?'—':t.peak_db+' dBFS',tr('Not true peak','این مقدار اوج واقعی نیست')]];
 cards.forEach((c,i)=>{markLive(c);if(i<4)infoCard(c,fields[i][0],fields[i].slice(1));else if(i>4)c.hidden=true;});
 if(cards[4]){const c=cards[4];c.replaceChildren(el('h2','font-title text-title-lg',tr('Waveform: peak envelope','شکل موج: پوشِ دامنه')));const w=el('div','h-28 flex items-end gap-1');for(const v of t?.wave||[]){const b=el('div','bs-chart-bar');b.style.cssText='flex:1;height:'+Math.max(1,v*100)+'%';w.append(b);}c.append(w);if(t)c.append(btn(tr('Preview','پیش‌شنوی'),()=>playTrack(t)));}
 }
 const t=selected||tracks[0];liveSelect(top,render,t);render(t);
}
let currentExportType='csv';
function exportPage(){
 const top=main.children[0],cards=$$('article',main);markLive($('span',top));text($('span',top),tr(tracks.length+' tracks',tracks.length+' آهنگ'));
 const types=[
 ['xml',tr('Rekordbox XML','خروجی XML برای Rekordbox'),tr('Metadata only; beatgrid, hot cues and compatibility are not verified.','فقط فراداده؛ شبکهٔ ضرب و نشانگرها در خروجی نیستند. سازگاری با Rekordbox هنوز تأیید نشده.')],
 ['m3u8',tr('M3U8 Playlist','پلی‌لیست M3U8'),tr('UTF-8 playlist with original absolute paths.','پلی‌لیست UTF-8 با مسیر کامل فایل‌های اصلی.')],
 ['csv',tr('CSV Metadata','فرادادهٔ CSV'),tr('Includes BPM, estimated key, Camelot, confidence and paths.','شامل BPM، گام تخمینی، کاملوت، اطمینان و مسیر فایل‌ها.')],
 ['tsv',tr('TSV Metadata','فرادادهٔ TSV'),tr('Tab-separated inventory for spreadsheets.','فهرست جداشده با تب برای صفحه‌گسترده‌ها.')],
 ['json',tr('JSON Metadata','فرادادهٔ JSON'),tr('Structured output for other tools.','خروجی ساختاریافته برای ابزارهای دیگر.')]];
 const config=cards[4],preview=cards[5];if(!config||!preview)return;
 function render(){markLive(config);markLive(preview);config.replaceChildren(el('h2','font-title text-title-lg',tr('Export settings','تنظیمات خروجی')),el('p','bs-muted',tr(tracks.length+' indexed tracks · originals untouched',tracks.length+' آهنگ فهرست‌شده · فایل‌های اصلی دست‌نخورده‌اند')));
 const s=el('select','bs-action');s.setAttribute('aria-label',tr('Output format','قالب خروجی'));for(const [v,n] of types){const o=el('option','',n);o.value=v;s.append(o);}s.value=currentExportType;s.onchange=()=>{currentExportType=s.value;render();};config.append(s,btn(tr('Download ','دریافت ')+currentExportType.toUpperCase(),()=>exportTracks(currentExportType)));
 preview.replaceChildren(el('h2','font-title text-title-lg',tr('Output preview','پیش‌نمایش خروجی')),el('p','bs-muted',tr('Entire indexed library','همهٔ آهنگ‌های فهرست‌شده')+' · '+currentExportType.toUpperCase()));for(const t of tracks.slice(0,6))preview.append(el('div','bs-notice bs-path',label(t)+' · '+tempoText(t)+' · '+(t.camelot||'—')+'\n'+t.path));}
 for(let i=0;i<4;i++){const [v,n,desc]=types[i];markLive(cards[i]);infoCard(cards[i],n,[desc]);cards[i].append(btn(tr('Select','انتخاب'),()=>{currentExportType=v;render();}));}render();
}
