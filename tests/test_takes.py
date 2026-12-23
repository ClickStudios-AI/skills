"""The ad spy's take-by-take study. Run via python -m unittest discover -s tests -p '*.py'."""
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/format-spy/scripts'))
import study_takes as st


def spoken(text, start, each, gap=0.0):
    out = []
    for word in text.split():
        out.append((start, start + each, word))
        start += each + gap
    return out


def result(words, cuts=(2.0,), total=4.0, picture=True):
    takes = st.split(total, list(cuts), words)
    return dict(file='x', duration=total, takes=takes, speech=st.speech(words, total),
                shots=dict(count=len(takes)) if picture else None)


class TestWords(unittest.TestCase):
    def test_words_in_any_script(self):
        self.assertEqual(st.count_words("Don't stop: 260,000 people, step by step."), 7)
        self.assertEqual(st.count_words('\u4f60\u597d\u4e16\u754c'), 4)
        self.assertEqual(st.count_words('\u0928\u092e\u0938\u094d\u0924\u0947 \u0926\u0941\u0928\u093f\u092f\u093e'), 2)
        self.assertEqual(st.syllables('banana'), 3)
        self.assertEqual(st.syllables('\u4f60\u597d'), 2)

    def test_pieces_of_a_word_are_joined_and_dots_in_music_dropped(self):
        pieces = [(0, 1, ' 260'), (1, 2, ',000'), (2, 3, ' step'), (3, 4, '-by'), (4, 5, ' ...')]
        self.assertEqual(st.joined(pieces), [(0, 2, '260,000'), (2, 4, 'step-by')])
        self.assertEqual(len(st.joined([(0, 1, '\u4f60'), (1, 2, '\u597d')])), 2)

    def test_captions(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / 'a.srt'
            file.write_text('1\n00:00:01,000 --> 00:00:03,000\n<i>One two</i>\n\n2\n00:00:04,000 --> 00:00:05,000\nend\n')
            words = st.read_srt(file)
        self.assertEqual([w[2] for w in words], ['One', 'two', 'end'])
        self.assertAlmostEqual(words[0][1], 2.0)
        self.assertAlmostEqual(words[1][1], 3.0)

    def test_pace_pauses_and_sentences(self):
        words = spoken('one two three four.', 0.0, 0.5) + spoken('five six', 3.0, 0.5)
        s = st.speech(words, 5.0)
        self.assertEqual(s['words_per_second'], 1.5)
        self.assertGreater(s['words_per_second_talking'], s['words_per_second'])
        self.assertEqual([(p['at'], p['seconds']) for p in s['pauses']], [(2.0, 1.0)])
        self.assertEqual([x['words'] for x in s['sentences']], [4, 2])
        self.assertEqual(s['silence_at_end'], 1.0)


class TestTakes(unittest.TestCase):
    def test_a_small_change_that_stands_alone_is_a_cut(self):
        quiet = [(n / 10, 0.004) for n in range(30)]
        alone = quiet[:15] + [(1.5, 0.12)] + quiet[16:]
        self.assertEqual(st.pick_cuts(alone), [1.5])
        self.assertEqual(st.pick_cuts([(t, 0.12) for t, _ in quiet]), [])     # fast movement all along
        self.assertEqual(st.pick_cuts(quiet[:15] + [(1.5, 0.5), (1.6, 0.7)] + quiet[17:]), [1.6])

    def test_a_word_belongs_to_the_take_of_its_middle(self):
        takes = st.split(4.0, [2.0], [(1.0, 1.4, 'one'), (1.7, 2.2, 'two'), (1.9, 2.4, 'three')])
        self.assertEqual([t['said'] for t in takes], ['one two', 'three'])
        self.assertEqual(takes[0]['words_per_second'], 1.0)


class TestScript(unittest.TestCase):
    reference = result(spoken('banana banana banana banana', 0.0, 0.45) + spoken('banana banana', 2.2, 0.45))

    def test_a_line_that_fits_and_one_that_does_not(self):
        self.assertEqual(st.fit(self.reference, '1: tomato tomato tomato tomato\n2: tomato tomato')['problems'], [])
        problems = st.fit(self.reference, '1: ' + 'tomato ' * 8 + '\n2:')['problems']
        self.assertIn('Take 1: too long', problems[0])
        self.assertIn('is silent', problems[1])

    def test_one_line_over_two_takes(self):
        report = st.fit(self.reference, '1-2: ' + 'tomato ' * 6)
        self.assertEqual(report['problems'], [])
        self.assertEqual(report['lines'][0]['takes'], [1, 2])

    def test_a_script_that_skips_a_take_is_refused(self):
        for text in ('1: one', '2: two', '1: one\n1: two', '1: one\ntwo', '1-3: one'):
            with self.assertRaises(SystemExit, msg=text):
                st.fit(self.reference, text)

    def test_a_closed_text_is_timed(self):
        self.assertFalse(st.numbered('Three reasons.\n2: x'))
        report = st.timed(self.reference, 'banana banana\n\nbanana 7')
        pace = self.reference['speech']['syllables_per_second']
        self.assertAlmostEqual(report['lines'][0]['seconds'], 6 / pace, delta=0.06)
        self.assertEqual(len(report['lines']), 2)
        self.assertTrue(report['look'])


class TestCompare(unittest.TestCase):
    def test_slow_voice_gives_the_speed_that_matches(self):
        fast, slow = spoken('banana ' * 10, 0.0, 0.2), spoken('banana ' * 10, 0.0, 0.25)
        report = st.compare(result(fast), result(slow, picture=False))
        self.assertAlmostEqual(report['speed_to_match'], 1.25, delta=0.01)
        self.assertIn('slower', report['problems'][0])
        self.assertEqual(st.compare(result(fast), result(fast))['problems'], [])

    def test_long_pause_and_changed_take(self):
        words = spoken('banana ' * 6, 0.0, 0.3)
        late = words[:3] + [(a + 1, b + 1, w) for a, b, w in words[3:]]
        text = ' '.join(st.compare(result(words), result(late, cuts=(3.0,)))['problems'])
        self.assertIn('A pause of 1.0 s', text)
        self.assertIn('Take 1 lasts 3.0 s against 2.0 s', text)

    def test_other_number_of_takes_is_pointed_out(self):
        words = spoken('banana banana', 0.0, 0.3)
        report = st.compare(result(words), result(words, cuts=(1.0, 2.0)))
        self.assertEqual(report['takes'], [])
        self.assertTrue(any('3 takes against 2' in line for line in report['look']))


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg is not installed')
class TestWholeRun(unittest.TestCase):
    def run_it(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            st.main([str(a) for a in args])
        return json.loads(out.getvalue())

    def test_from_the_file_to_the_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            video, captions, script = tmp / 'a.mp4', tmp / 'a.srt', tmp / 'new.txt'
            subprocess.run(['ffmpeg', '-v', 'error', '-y',
                            '-f', 'lavfi', '-i', 'color=red:s=180x320:r=30:d=1.5',
                            '-f', 'lavfi', '-i', 'color=blue:s=180x320:r=30:d=6',
                            '-filter_complex', '[0:v][1:v]concat=n=2:v=1,format=yuv420p[v]', '-map', '[v]', str(video)],
                           check=True)
            captions.write_text('1\n00:00:00,000 --> 00:00:01,400\nbanana banana\n\n'
                                '2\n00:00:02,000 --> 00:00:04,000\nbanana banana banana\n')
            script.write_text('1: tomato tomato\n2: tomato tomato tomato\n')
            report = self.run_it(video, '--out', tmp / 's', '--words', captions, '--script', script)
            takes = report['reference']['takes']
            self.assertEqual([t['words'] for t in takes], [2, 3])
            self.assertAlmostEqual(takes[0]['end'], 1.5, delta=0.05)
            self.assertEqual(report['script']['problems'], [])
            self.assertEqual(len(report['reference']['strips']), 2)
            self.assertEqual(report['not_checked'], [])
            table = (tmp / 's/takes.md').read_text(encoding='utf8')
            self.assertIn('| 2 | 1.50 to 7.50 | 6.00 | banana banana banana | 3 |', table)
            # one picture a second in the long take, four in the short one, and no colour of the other take
            sizes = [subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width', '-of', 'csv=p=0', f],
                                    capture_output=True, text=True).stdout.strip() for f in report['reference']['strips']]
            self.assertEqual(sizes, ['720', '1260'])
            for file, red in zip(report['reference']['strips'], (True, False)):
                raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', file, '-vf', 'scale=36:4', '-f', 'rawvideo',
                                      '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
                self.assertTrue(all((raw[i] > raw[i + 2]) == red for i in range(0, len(raw), 3)))
            again = self.run_it(video, '--out', tmp / 's', '--words', captions, '--cuts', 5, '--not-cuts', 1.5)
            self.assertEqual([t['end'] for t in again['reference']['takes']], [5.0, 7.5])

    def test_without_the_package_it_says_what_was_not_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / 'a.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=s=180x320:r=30:d=1', str(video)],
                           check=True)
            with mock.patch.object(st, 'hear', side_effect=ImportError):
                report = self.run_it(video, '--out', Path(tmp) / 's', '--compare', video)
            self.assertTrue(any('were not heard' in line for line in report['not_checked']))
            self.assertEqual(report['comparison']['problems'], [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
