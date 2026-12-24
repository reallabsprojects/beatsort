import csv, io, json, re
from pathlib import Path
from xml.etree import ElementTree as ET
FIELDS=['title','artist','bpm','confidence','key','camelot','key_source','key_confidence','tag_key','genre','genre_source','genre_hint','genre_raw','tempo_source','tempo_conflict','tag_bpm','measured_bpm','duration','format','rms_db','peak_db','path']
def safe(v):
    if v is None:return ''
    s=str(v)
    return "'"+s if isinstance(v,str) and s.lstrip().startswith(('=','+','-','@')) else s
def export(rows,kind):
    if kind in ('csv','tsv'):
        f=io.StringIO(newline='');w=csv.writer(f,delimiter=',' if kind=='csv' else '\t');w.writerow(FIELDS)
        for t in rows:w.writerow([safe(t.get(k)) for k in FIELDS])
        return f.getvalue().encode('utf-8-sig'), 'text/csv' if kind=='csv' else 'text/tab-separated-values'
    if kind=='json':return json.dumps([{k:t.get(k) for k in FIELDS} for t in rows],ensure_ascii=False,indent=2).encode(),'application/json'
    if kind=='m3u8':
        lines=['#EXTM3U'];
        for t in rows:
            if '\n' in t['path'] or '\r' in t['path']:continue
            name=re.sub(r'[\r\n]',' ', ' — '.join(filter(None,[t.get('artist'),t.get('title')])))
            lines.extend([f"#EXTINF:{round(t.get('duration') or 0)},{name}",t['path']])
        return ('\n'.join(lines)+'\n').encode(),'audio/x-mpegurl'
    if kind=='xml':
        root=ET.Element('DJ_PLAYLISTS',Version='1.0.0');ET.SubElement(root,'PRODUCT',Name='BeatSort',Version='0.5.0',Company='Real Labs');col=ET.SubElement(root,'COLLECTION',Entries=str(len(rows)))
        for t in rows:
            attrs=dict(TrackID=str(t['id']),Name=t.get('title',''),Artist=t.get('artist',''),Genre=t.get('genre') or '',TotalTime=str(round(t.get('duration') or 0)),Location=Path(t['path']).as_uri());
            if t.get('bpm'):attrs['AverageBpm']=str(t['bpm'])
            if t.get('key'):attrs['Tonality']=t['key']
            ET.SubElement(col,'TRACK',attrs)
        pls=ET.SubElement(root,'PLAYLISTS');node=ET.SubElement(pls,'NODE',Type='0',Name='ROOT',Count='1');pl=ET.SubElement(node,'NODE',Type='1',Name='BeatSort',KeyType='0',Entries=str(len(rows)))
        for t in rows:ET.SubElement(pl,'TRACK',Key=str(t['id']))
        return ET.tostring(root,encoding='utf-8',xml_declaration=True),'application/xml'
    raise ValueError('Unsupported export format')
