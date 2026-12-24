import unittest
from beatsort_genre_model import enriched
class GenreEvidence(unittest.TestCase):
 def test_trust_and_uncertainty(self):
  base={'genre_source':'unknown','genre':'Unknown'}
  a=enriched(base,[('Hard Techno',.49,.8),('Techno',.21,.4)])
  self.assertEqual((a['genre'],a['genre_source']),('Review','audio_model'))
  self.assertEqual(a['genre_hint'],'Hard Techno')
  self.assertEqual(base['genre'],'Unknown')
  b=enriched(base,[('Schranz',.51,.8),('Hardstyle',.49,.73)])
  self.assertEqual(b['genre'],'Unknown')
  self.assertEqual(b['audio_genre_options'],['Schranz','Hardstyle'])
  c={'genre_source':'tag','genre':'Tech House'}
  self.assertEqual(enriched(c,[('Schranz',.8,.9)]),c)
  self.assertEqual(enriched({'genre':'Review','genre_source':'conflict'},[('Schranz',.8,.9)])['genre'],'Review')
  self.assertEqual(enriched(base,[('Hard Techno',.75,.4)])['genre'],'Unknown')

