"""Offline evidence metadata; heuristic audio profiles are never asserted genre."""
import re
import unicodedata
import numpy as np
from scipy.signal import correlate,find_peaks

_LABELS={
'Tech House': ('tech house','techhouse','house tech','تک هاوس','تک هوس'),
'Hard Techno': ('hard techno','hardtechno','هارد تکنو'),
'Hard Groove': ('hardgroove','hard groove','هارد گروو'),
'Groove': ('groove','گروو'),
'Peak-Time Techno': ('peak time techno','driving techno'),
'Minimal / Deep Tech': ('minimal deep tech','deep tech','minimal tech'),
'Melodic House & Techno': ('melodic house techno','melodic house and techno','melodic techno','melodic house'),
'Progressive House': ('progressive house','prog house'),
'Deep House': ('deep house','دیپ هاوس'),
'Acid Techno': ('acid techno',), 'Dub Techno': ('dub techno',),
'Industrial Techno': ('industrial techno',), 'House': ('house','هاوس'),
'Techno': ('techno','تکنو'), 'Trance': ('trance','ترنس'),
'Drum & Bass': ('drum and bass','drum n bass','drum bass','dnb'), 'UK Garage': ('uk garage','ukg'),
'Afro House': ('afro house',), 'Disco': ('disco',), 'Dance': ('dance',)
}
def normal(s):
 s=unicodedata.normalize('NFKC',str(s)).casefold().replace('&',' and ').replace('ي','ی').replace('ك','ک')
 s=s.replace('‌',' ').replace('‍',' ').replace('ـ','')
 return ' '.join(re.findall(r'[^\W_]+',s,re.UNICODE))
_INDEX={normal(alias):name for name,aliases in _LABELS.items() for alias in (*aliases,name)}
_IGNORE={'','unknown','unknown genre','other','unclassified','unspecified','none','null','n a','na','not available','not specified','music','audio','track','موسیقی','آهنگ','نامشخص','ژانر نامشخص','سایر'}
def is_generic(label):
 return normal(label or '') in _IGNORE or bool(re.fullmatch(r'\(?\d+\)?',str(label or '').strip()))
def canonical_label(label):
 return _INDEX.get(normal(label),str(label).strip())
def acoustic_profile(y,rate,bpm,quality):
 # Low band pulse repetition independent from full-spectrum tempo and brightness.
 if bpm is None or quality is None or quality<.20 or len(y)<12*rate:return None
 hop=max(1,rate//100);n=1024
 frames=np.lib.stride_tricks.sliding_window_view(y[:rate*45],n)[::hop]
 power=abs(np.fft.rfft(frames*np.hanning(n)))**2
 freqs=np.fft.rfftfreq(n,1/rate);total=power[:,freqs>=30].sum()
 if not np.isfinite(total) or total<1e-6:return None
 low=power[:,(freqs>=35)&(freqs<155)].sum(axis=1)
 bright=float(power[:,freqs>=1800].sum()/total)
 bass=float(low.sum()/total)
 onset=np.maximum(0,np.diff(np.log1p(low)));onset-=onset.mean()
 ac=correlate(onset,onset,mode='full',method='fft')[len(onset)-1:]
 lag=round(60*rate/hop/bpm)
 pulse=float(max(ac[max(1,lag-2):lag+3])/ac[0]) if 3<=lag<len(ac)-3 and ac[0]>1e-8 else 0
 if not (.18<=bass<=.94 and .01<=bright<=.72 and pulse>=.28 and 112<=bpm<=165):return None
 label='Fast club rhythm' if bpm>=140 else 'Mid-tempo club rhythm'
 return {'label':label,'beat_regularity':round(pulse,2),'bass_share':round(bass,2),'high_share':round(bright,2)}
def evidence(tag,stem,folders,y,rate,bpm,quality):
 original=str(tag or '').strip()
 exact=_INDEX.get(normal(original))
 if exact:
  return dict(genre=exact,genre_source='tag',genre_raw=original,genre_hint='')
 # Preserve known labels containing '/', and discard N/A as an entire token before
 # slash-separated conflicts are evaluated. Never promote numeric subparts of a placeholder.
 parts=[]
 for part in re.split(r'[;,|]+',original):
  if is_generic(part):continue
  if normal(part) in _INDEX:parts.append(part);continue
  cleaned=re.sub(r'(?<![\w])n\s*/\s*a(?![\w])','Unknown',part,flags=re.I)
  parts.extend(x for x in cleaned.split('/') if not is_generic(x))
 hits={_INDEX.get(normal(part),part.strip()[:100]) for part in parts}
 if len(hits)>1:return dict(genre='Review',genre_source='conflict',genre_raw=original,genre_hint=' / '.join(sorted(hits)))
 if hits and not is_generic(original):
  return dict(genre=next(iter(hits),_INDEX.get(normal(original),original[:100])),genre_source='tag',genre_raw=original,genre_hint='')
 # A folder must be a whole known label. Filename evidence must be explicitly bracketed.
 f={_INDEX[normal(x)] for x in folders if normal(x) in _INDEX}
 f|={_INDEX[normal(x)] for x in re.findall(r'\[([^\[\]]+)\]|\(([^()]*)\)',stem) for x in x if normal(x) in _INDEX}
 if len(f)==1:return dict(genre=next(iter(f)),genre_source='path',genre_raw='',genre_hint='')
 if f:return dict(genre='Review',genre_source='conflict',genre_raw='',genre_hint=' / '.join(sorted(f)))
 profile=acoustic_profile(y,rate,bpm,quality)
 return dict(genre='Review' if profile else 'Unknown',genre_source='audio' if profile else 'unknown',genre_raw='',genre_hint=profile['label'] if profile else '',genre_features=profile)
def folder(s):
 s=unicodedata.normalize('NFC',str(s or 'Unknown'))
 s=re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',s).strip().rstrip('. ')[:100].rstrip('. ')
 if not s or s in {'.','..'}:s='Unknown'
 if re.match(r'^(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])([.]|$)',s,re.I):s='_'+s
 return s

