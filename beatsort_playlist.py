"""Deterministic local grouping; no inferred genre is treated as verified."""
import math,re
from pathlib import Path
from genres import folder

def new_target(parent,name):
    if not isinstance(name,str) or not 1<=len(name)<=62 or name!=name.strip() or folder(name)!=name or name in ('.','..'):
        raise ValueError('Enter a valid new playlist folder name.')
    target=parent/name
    if target.exists() or target.is_symlink():raise ValueError('The playlist output folder already exists.')
    return target

def cosine(a,b):
    if not isinstance(a,list) or not isinstance(b,list) or not a or len(a)!=len(b):return None
    d=math.sqrt(sum(x*x for x in a)*sum(x*x for x in b))
    return sum(x*y for x,y in zip(a,b))/d if d else None

def compatible(a,b):
    if abs(a['bpm']-b['bpm'])>8:return False
    ka,kb=(re.fullmatch(r'(1[012]|[1-9])([AB])',r.get('camelot') or '') for r in (a,b))
    if ka and kb:
        x,y=int(ka[1]),int(kb[1])
        if not (x==y or ka[2]==kb[2] and abs(x-y) in (1,11)):return False
    fa,fb=a.get('features') or {},b.get('features') or {}
    timbre=cosine(fa.get('bands'),fb.get('bands'))
    chroma=cosine(fa.get('chroma'),fb.get('chroma'))
    if timbre is not None and timbre<.88:return False
    if chroma is not None and chroma<.62 and not (ka and kb):return False
    return True

def playlist_groups(rows,genre):
    # Compare against every member; a drifting chain cannot merge dissimilar endpoints.
    bins={}; hashes=set()
    for r in sorted(rows,key=lambda x:(str(genre(x)).casefold(),str(x['path']).casefold(),x['path'])):
        g=genre(r); bpm=r.get('bpm')
        if g in ('Unknown Genre','Review') or type(bpm) not in (int,float) or not 40<=bpm<=250 or not r.get('hash') or r['hash'] in hashes:continue
        bins.setdefault(g,[]).append(r);hashes.add(r['hash'])
    out=[]; idx=0
    for g,members in bins.items():
        local=[];active=[]
        for r in sorted(members,key=lambda x:x['bpm']):
            active=[p for p in active if r['bpm']-p[0]['bpm']<=8 and len(p)<24]
            group=next((p for p in active if all(compatible(r,t) for t in p)),None)
            if group is None:
                group=[];local.append(group);active.append(group)
            group.append(r)
        for group in local:
            if len(group)<2:continue
            idx+=1
            label=f"{idx:03d} - {folder(g)[:55]} - {round(group[0]['bpm'])}-{round(group[-1]['bpm'])} BPM"
            out.extend(dict(r,_playlist_group=label) for r in group)
    return out

def write_m3u(root,result,guard):
    groups={}
    for path in result.get('files',[]):
        f=Path(path);groups.setdefault(f.parent,[]).append(f.name)
    for directory,names in groups.items():
        target=directory/'BeatSort.m3u8'
        try:
            if not directory.is_relative_to(root) or not guard(target):raise ValueError('Unsafe playlist path.')
            with target.open('x',encoding='utf-8',newline='\n') as f:
                f.write('#EXTM3U\n' + ''.join('./'+n+'\n' for n in names if '\n' not in n and '\r' not in n))
        except (ValueError,OSError) as exc:result['errors'].append(str(exc))
