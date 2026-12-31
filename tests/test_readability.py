from collections import Counter
import csv
import unittest
from scripts.readability import distance, normalize


class ReadabilityTest(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize('مي‌روم كجا'), 'میرومکجا')
        self.assertEqual(distance('شب','شیب'), 1)
        self.assertEqual(distance('','پشت'), 3)

    def test_scores_and_coverage(self):
        cases = Counter()
        with open('data/ocr.csv', encoding='utf8') as f:
            for r in csv.DictReader(f):
                ref = normalize(r['expected'])
                edits = distance(ref, normalize(r['observed']))
                self.assertEqual(edits,int(r['edits']))
                self.assertEqual(float(r['ocr_score']),max(0,round(100*(1-edits/len(ref)),1)))
                self.assertIn(r['psm'],('7','13'))
                cases[r['name'],r['scenario']] += 1
        self.assertEqual(len(cases), 96)
        self.assertEqual(set(cases.values()),{3})
