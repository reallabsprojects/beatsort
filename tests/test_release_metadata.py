import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from exports import export
class ReleaseMetadata(unittest.TestCase):
 def test_export_version(self):
  blob,_=export([], 'xml')
  self.assertEqual(ET.fromstring(blob).find('PRODUCT').get('Version'),'0.5.0')
 def test_local_font_path_only(self):
  src=Path(__file__).resolve().parents[1]/'desktop.py'
  code=src.read_text(encoding='utf-8')
  compile(code,str(src),'exec')
  self.assertNotIn('shared=Path(',code)
