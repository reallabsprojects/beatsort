import tempfile,unittest,hashlib
from unittest.mock import patch
from pathlib import Path
from engine import Engine,tempo_band,grouping_genre
from beatsort_scanflow import filters,matching
class Bands(unittest.TestCase):
 def test_boundaries(self):
  for bpm,lower in [(40,40),(129.9,120),(130,130),(139.9,130),(140,140),(149.999,140),(150,150),(170,170),(179.9,170),(180,180),(250,250)]:
   self.assertEqual(tempo_band(bpm), (f'{lower}–{lower+10} BPM',lower))
  for bpm,lower in [(129.9,110),(130,130),(140,130),(149.99,130),(150,150),(170,170),(180,170),(190,190)]:
   self.assertEqual(tempo_band(bpm,20),(f'{lower}–{lower+20} BPM',lower))
  for bpm in [None,'140',float('nan'),float('inf'),True,39,251]:
   self.assertEqual(tempo_band(bpm),('Unknown BPM',None))
  with self.assertRaises(ValueError):tempo_band(140,12)
 def test_generic_and_filters(self):
  self.assertEqual(grouping_genre({'genre':'Music','genre_source':'tag'}),'Unknown Genre')
  self.assertEqual(grouping_genre({'genre':'موسیقی','genre_source':'tag'}),'Unknown Genre')
  self.assertEqual(grouping_genre({'genre':'Tech House','genre_source':'conflict'}),'Review')
  self.assertFalse(matching({'genre':'Music','bpm':143},filters({'genre':'known'})))
  self.assertEqual(filters({'genre':'known','tempo':'all'})['band'],'10')
  with self.assertRaises(ValueError):filters({'band':'0'})
 def test_plan_and_copy_both_widths(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);source=root/'Source';source.mkdir()
   rows=[]
   for n,bpm,genre in [('الف',132,'Tech House'),('B',139.9,'Tech House'),('C',140,'Tech House'),('D',172,'Hard Techno'),('E',181,'Hard Techno'),('F',185,'Music'),('G',None,'Tech House')]:
    p=source/(n+'.mp3');p.write_bytes(n.encode())
    rows.append({'path':str(p),'scan_root':str(source),'hash':hashlib.sha256(p.read_bytes()).hexdigest(),'bpm':bpm,'genre':genre,'genre_source':'tag'})
   e=Engine(root/'test.sqlite3')
   for width,expected in [(10,{'Tech House - 130–140 BPM':2,'Tech House - 140–150 BPM':1,'Hard Techno - 170–180 BPM':1,'Hard Techno - 180–190 BPM':1,'Unknown Genre - 180–190 BPM':1,'Tech House - Unknown BPM':1}),
                          (20,{'Tech House - 130–150 BPM':3,'Hard Techno - 170–190 BPM':2,'Unknown Genre - 170–190 BPM':1,'Tech House - Unknown BPM':1})]:
    out=root/str(width);out.mkdir()
    preview,plan=e.preview(out,rows,detached=True,band_width=width)
    self.assertEqual(preview['groups'],expected)
    self.assertFalse(list(out.iterdir()))
    result=e.execute_detached(plan)
    self.assertEqual(result['copied'],len(rows),result['errors'])
    for item in preview['items']:
     old,new=Path(item['src']),Path(item['dst'])
     self.assertEqual(old.name,new.name)
     self.assertEqual(old.read_bytes(),new.read_bytes())
     self.assertEqual(new.parent.parent,out)
    again,_=e.preview(out,rows,detached=True,band_width=width)
    self.assertFalse(again['items']);self.assertEqual(len(again['skipped']),len(rows))


 def test_copy_canonical_destination_alias(self):
  # Windows resolve() can expand an 8.3 short name while abspath() preserves it.
  # Simulate this prefix normalization without requiring 8.3 support on the runner.
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); source=root/'Source'; source.mkdir(); out=root/'OutputAlias'; out.mkdir()
   p=source/'sample.mp3'; p.write_bytes(b'local test fixture')
   rows=[{'path':str(p),'scan_root':str(source),'hash':hashlib.sha256(p.read_bytes()).hexdigest(),'bpm':132,'genre':'Tech House','genre_source':'tag'}]
   e=Engine(root/'test.sqlite3'); preview,plan=e.preview(out,rows,detached=True)
   original_resolve=Path.resolve
   def normalized(path,*args,**kwargs):
    resolved=original_resolve(path,*args,**kwargs)
    alias=original_resolve(out)
    if resolved.is_relative_to(alias):return alias.with_name('CanonicalOutput')/resolved.relative_to(alias)
    return resolved
   with patch.object(Path,'resolve',normalized):
    result=e.execute_detached(plan)
   self.assertEqual(result['copied'],1,result['errors'])
   self.assertEqual(Path(preview['items'][0]['dst']).read_bytes(),p.read_bytes())
   self.assertEqual(e.undo()['removed'],1)
   self.assertTrue(p.is_file())
