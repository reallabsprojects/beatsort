"""Metadata-only regressions; no audio generated, loaded or played."""
import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
from engine import analyze, grouping_bpm, tempo_band, parse_bpm_tag, tempo_tag_evidence
from genres import evidence

class MetadataRC3(unittest.TestCase):
    def test_genre_mixed_placeholders(self):
        for tag, folders, want, source in [
            ('N/A; TechHouse', [], 'Tech House','tag'),
            ('Unknown / N/A', ['Hard Techno'], 'Hard Techno','path'),
            ('N/A / Unknown | Other', [], 'Unknown','unknown'),
            ('Minimal / Deep Tech; N/A',[], 'Minimal / Deep Tech','tag'),
            ('TechHouse | HardTechno', [], 'Review','conflict'),
            ('Future Custom Style; N/A', [], 'Future Custom Style','tag'),
            ('Tech House / N / A', [], 'Tech House','tag'),
            ('Unknown Genre; 99; music',[], 'Unknown','unknown'),
        ]:
            with self.subTest(tag=tag):
                result=evidence(tag,'Track',folders,np.zeros(0),11025,None,None)
                self.assertEqual((result['genre'],result['genre_source']),(want,source))

    def test_tag_parser(self):
        for raw,want in [('۱۳۰٫۵ bpm',130.5),('١٤٠',140),('１２８．２ BPM',128.2),('140,50',140.5),(40,40),(250,250),('NaN',None),('251',None),('39.99',None),('N/A',None),('140 / 150',None),('Infinity',None),('140.0.0',None)]:
            with self.subTest(raw=raw):self.assertEqual(parse_bpm_tag(raw),want)

    def test_analyze_metadata_only(self):
        for tags, bpm, conflict, folder in [
            ({'bpm':'Unknown','tbpm':'۱۴۰'},140,False,'140–150 BPM'),
            ({'bpm':'130','tbpm':'180'},130,True,'Unknown BPM'),
            ({'bpm':'140','tbpm':'140.5'},140,False,'140–150 BPM'),
            ({'bpm':'N/A','tbpm':'oops'},None,False,'Unknown BPM'),
            ({'bpm':'۱۳۰٫۵ bpm'},130.5,False,'130–140 BPM')]:
            with self.subTest(tags=tags),tempfile.TemporaryDirectory() as tmp:
                file=Path(tmp)/'metadata-only.flac'; file.write_bytes(b'metadata-test placeholder')
                probe=json.dumps({'streams':[{'codec_type':'audio','tags':{}}], 'format':{'duration':'0','tags':tags}}).encode()
                with patch('media.check_output',side_effect=[probe,b'']): row=analyze(file)
                self.assertEqual(row['bpm'],bpm)
                self.assertEqual(row['tempo_conflict'],conflict)
                self.assertEqual(tempo_band(grouping_bpm(row))[0],folder)
                self.assertEqual(row['analysis_version'],5)

if __name__=='__main__':unittest.main()
