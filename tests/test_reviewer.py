"""Checks for the reviewer measuring script. The video test needs ffmpeg and is skipped without it."""
import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/reviewer/scripts'))
import check_video as c


def talk(rate, start, count, word='banana'):
    """`count` words of three units each, `rate` units a second, no gaps."""
    length = 3 / rate
    return [(start + i * length, start + (i + 1) * length, word, 0.9) for i in range(count)]


class TestMeasures(unittest.TestCase):
    def test_units_in_any_language(self):
        for word, expected in [('banana', 3), ('strength', 1), ('niño', 2), ('привет', 2), ('東京に行きます', 7),
                               ('한국어', 3), ('39', 1), ('—', 0)]:
            self.assertEqual(c.units(word), expected, word)
        self.assertGreaterEqual(c.units('مرحبا'), 1)

    def test_pauses_follow_the_volume_of_the_file(self):
        for loud in (-12.0, -40.0):                                      # a loud file and a very quiet one
            db = [loud] * 200 + [loud - 50] * 60 + [loud] * 200 + [loud - 50] * 20 + [loud] * 100
            report = c.sound_report(db, seams=(1.0, 2.3))
            self.assertEqual(report['pauses'], [dict(at=2.0, seconds=0.6)], loud)   # the 0.2 s gap is fine
            self.assertEqual(report['seams_on_sound'], [1.0])            # 2.3 s falls inside the silence
            self.assertTrue(report['starts_on_sound'] and report['ends_on_sound'])
            self.assertAlmostEqual(report['speaking_seconds'], 5.0)

    def test_pace_windows(self):
        even = talk(6, 0, 40)
        self.assertEqual(c.pace(even)['windows_off'], [])
        self.assertAlmostEqual(c.pace(even)['median_units_per_second'], 6.0, delta=0.1)
        slow_end = talk(6, 0, 40) + talk(4, 20, 14)                      # the last lines drag
        off = c.pace(slow_end)['windows_off']
        self.assertTrue(off and all(w['against_median'].startswith('-') for w in off))
        self.assertGreaterEqual(min(w['at'] for w in off), 15)
        self.assertIsNone(c.pace(talk(6, 0, 3)))                         # too little speech to judge

    def test_script_differences(self):
        words = [(0.0, 0.4, 'Is', 0.9), (0.4, 0.8, 'your', 0.9), (0.8, 1.3, 'coffee', 0.9), (1.3, 1.9, 'better?', 0.4)]
        self.assertEqual(c.compare('Is your coffee bitter?', words), [dict(at=1.3, script='bitter', heard='better')])
        self.assertEqual(c.compare('is YOUR coffee, better', words), [])
        self.assertEqual(c.tokens('¿Está bien? Sí.'), ['está', 'bien', 'sí'])


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg is not installed')
class TestVideo(unittest.TestCase):
    def test_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            video = folder / 'v.mp4'
            # 6 s: a tone with one second of silence in the middle, and half a second of black picture
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                            '-f', 'lavfi', '-i', 'testsrc=size=270x480:rate=30:duration=6',
                            '-f', 'lavfi', '-i', 'sine=frequency=300:duration=6',
                            '-vf', "drawbox=t=fill:color=black:enable='between(t,4,4.5)'",
                            '-af', "volume='if(between(t,2,3),0,0.05)':eval=frame",
                            '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
                            '-shortest', str(video)], check=True)
            report = c.review(video, script='one two three four five six', seams=[2.5, 5.0],
                              sheet_folder=folder / 'sheets')
            self.assertEqual((report['file']['width'], report['file']['height'], report['file']['fps']), (270, 480, 30.0))
            self.assertEqual(len(report['sound']['pauses']), 1)
            self.assertAlmostEqual(report['sound']['pauses'][0]['seconds'], 1.0, delta=0.1)
            self.assertEqual(report['sound']['seams_on_sound'], [5.0])
            self.assertLess(report['loudness']['lufs'], c.LOUD_QUIET)
            problems = ' '.join(report['problems'])
            for word in ('too quiet', 'No sound at all', 'Black picture'):
                self.assertIn(word, problems)
            self.assertAlmostEqual(report['pace']['words_per_minute'], 72, delta=6)   # 6 words in 5 s of sound
            self.assertIn('run again with --transcribe', ' '.join(report['not_checked']))
            names = sorted(Path(p).name for p in report['sheets'])
            self.assertEqual(len([n for n in names if n.startswith('seam-')]), 2)
            self.assertIn('second-by-second-01.jpg', names)
            with contextlib.redirect_stderr(io.StringIO()) as shown:
                self.assertEqual(c.main([str(folder / 'missing.mp4')]), 1)
            self.assertIn('ERROR', shown.getvalue())


if __name__ == '__main__':
    unittest.main(verbosity=2)
