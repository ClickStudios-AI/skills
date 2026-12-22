"""Check the customer-visible numbering and bundled interviews."""
import re
import unittest
from pathlib import Path

REFS = Path(__file__).resolve().parents[1] / 'skills' / 'format-spy' / 'references'


class VideoMenu(unittest.TestCase):
    def setUp(self):
        self.entries = re.findall(
            r'^- (\d+) · (.+)$', (REFS / 'menu.md').read_text('utf8'), re.M)

    def test_existing_numbers_and_showcase(self):
        old = re.findall(r'^### (\d+)\. (.+)$',
                         (REFS / 'formats.md').read_text('utf8'), re.M)
        self.assertEqual(len(old), 16)
        self.assertEqual(self.entries[:16], [(n.zfill(2), title) for n, title in old])
        self.assertEqual([int(n) for n, _ in self.entries], list(range(1, 49)))
        for key, title in [('17', 'Live shop'), ('20', 'Product tutorial'),
                           ('27', 'Music video'), ('31', 'K-drama scene'),
                           ('39', 'ASMR'), ('48', 'Stop-motion assembly')]:
            self.assertTrue(dict(self.entries)[key].startswith(title))

    def test_each_choice_resolves_to_one_complete_card(self):
        cards = []
        for path in sorted(REFS.glob('guide-*.md')):
            start, end = map(int, path.stem.split('-')[1:])
            rows = re.split(r'^## (\d+) · (.+)$', path.read_text('utf8'), flags=re.M)
            ids = []
            for num, title, text in zip(rows[1::3], rows[2::3], rows[3::3]):
                cards.append((num, title))
                ids.append(int(num))
                questions = re.findall(r'^- (.*\?.*)$', text, flags=re.M)
                self.assertEqual(len(set(questions)), 5, title)
                self.assertIn('**Direction**', text)
                self.assertIn('**Check**', text)
                if int(num) > 16:
                    self.assertIn('**Example**', text)
            self.assertEqual(ids, list(range(start, end + 1)))
        self.assertEqual(cards, self.entries)
