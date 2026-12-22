"""The ad spy's pace comparison. Run via python -m unittest discover -s tests -p '*.py'."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/format-spy/scripts'))
import compare_pace


def video(seconds, cuts, movement, still=0.2, longest=None):
    return dict(file='x.mp4', duration=seconds, cuts=cuts, cut_times=[], cuts_per_10s=round(cuts / seconds * 10, 2),
                shot_median=1.5, shot_shortest=1.0, shot_longest=longest or 1.5, movement=movement,
                still_share=still, movement_by_second=[movement] * int(seconds))


class TestCompare(unittest.TestCase):
    def test_same_pace_has_no_problem(self):
        report = compare_pace.compare(video(6, 3, 10.0), video(6, 3, 9.5))
        self.assertEqual(report['problems'], [])
        self.assertEqual(report['ratios']['cuts'], 1.0)

    def test_calmer_copy_is_flagged(self):
        report = compare_pace.compare(video(6, 3, 10.0), video(6, 3, 4.0, still=0.5))
        text = ' '.join(report['problems'])
        self.assertIn('Less movement', text)
        self.assertIn('Almost nothing moves', text)
        self.assertTrue(any('Calm seconds' in line for line in report['look']))

    def test_fewer_cuts_and_long_shot_are_flagged(self):
        report = compare_pace.compare(video(6, 3, 10.0), video(6, 1, 10.0, longest=4.0))
        text = ' '.join(report['problems'])
        self.assertIn('Fewer cuts', text)
        self.assertIn('longest shot', text)

    def test_still_corner_is_flagged_even_when_the_whole_moves_more(self):
        reference, new = video(6, 3, 1.5), video(6, 3, 2.0)
        reference['movement_by_zone'] = [[0.9, 1.5, 0.7], [1.2, 1.1, 1.0], [3.1, 0.7, 3.0]]
        new['movement_by_zone'] = [[2.3, 2.6, 2.1], [1.6, 2.6, 1.7], [0.9, 1.5, 0.9]]
        problems = compare_pace.compare(reference, new)['problems']
        self.assertEqual(len(problems), 2)
        self.assertIn('lower left', problems[0])
        self.assertIn('lower right', problems[1])

    def test_a_different_number_of_cuts_is_pointed_out(self):
        # Shorter copy with one scene missing: the cuts per 10 s still pass, so the count has to be said.
        report = compare_pace.compare(video(6.2, 3, 10.0), video(5.1, 2, 10.0))
        self.assertEqual(report['problems'], [])
        self.assertTrue(any('2 cuts against 3' in line and 'paired in order' in line for line in report['look']))
        same = compare_pace.compare(video(6, 3, 10.0), video(6, 3, 10.0))
        self.assertFalse(any('cuts against' in line for line in same['look']))

    def test_reference_without_cuts_does_not_divide_by_zero(self):
        report = compare_pace.compare(video(6, 0, 0.0), video(6, 2, 3.0))
        self.assertIsNone(report['ratios']['cuts'])
        self.assertIsNone(report['ratios']['movement'])


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg is not installed')
class TestMeasure(unittest.TestCase):
    def test_slowed_copy_measures_slower(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref, slow = str(Path(tmp) / 'ref.mp4'), str(Path(tmp) / 'slow.mp4')
            subprocess.run(['ffmpeg', '-v', 'error', '-y',
                            '-f', 'lavfi', '-i', 'testsrc2=s=180x320:r=30:d=1.5',
                            '-f', 'lavfi', '-i', 'testsrc=s=180x320:r=30:d=1.5',
                            '-f', 'lavfi', '-i', 'gradients=s=180x320:r=30:speed=0.2:d=1.5',
                            '-filter_complex', '[0:v][1:v][2:v]concat=n=3:v=1,format=yuv420p[v]',
                            '-map', '[v]', ref], check=True)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ref, '-vf', 'setpts=2*PTS', '-r', '30', slow], check=True)
            a, b = compare_pace.measure(ref), compare_pace.measure(slow)
            self.assertEqual(a['cuts'], 2)
            self.assertAlmostEqual(a['cut_times'][0], 1.5, delta=0.1)
            self.assertEqual(b['cuts'], 2)
            self.assertLess(b['cuts_per_10s'], a['cuts_per_10s'] * 0.6)
            self.assertLess(b['movement'], a['movement'] * 0.8)
            report = compare_pace.compare(a, b)
            self.assertTrue(any('Fewer cuts' in p for p in report['problems']))
            self.assertTrue(any('Less movement' in p for p in report['problems']))
            self.assertEqual(compare_pace.compare(a, a)['problems'], [])
            self.assertEqual([len(row) for row in a['movement_by_zone']], [3, 3, 3])
            strips = compare_pace.entrances(a, b, str(Path(tmp) / 'strips'))
            self.assertEqual(len(strips), 3)
            self.assertTrue(all(Path(s).stat().st_size > 1000 for s in strips))


if __name__ == '__main__':
    unittest.main(verbosity=2)
