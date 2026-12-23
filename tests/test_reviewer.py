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
            self.assertEqual(report['pauses'], [dict(at=2.0, seconds=0.6, level_db=loud - 50)], loud)   # the 0.2 s gap is fine
            self.assertEqual(report['seams_on_sound'], [1.0])            # 2.3 s falls inside the silence
            self.assertTrue(report['starts_on_sound'] and report['ends_on_sound'])
            self.assertAlmostEqual(report['speaking_seconds'], 5.0)

    def test_music_all_the_way_gives_no_false_pause(self):
        # a voice over a music bed only 12 dB under it: the dips are music, not silence, and nothing can be told
        db = [-12.0] * 200 + [-24.0] * 80 + [-12.0] * 200 + [-24.0] * 80 + [-12.0] * 100
        report = c.sound_report(db)
        self.assertTrue(report['steady_background'])
        self.assertEqual(report['pauses'], [])
        self.assertFalse(c.sound_report([-12.0] * 200 + [-60.0] * 80 + [-12.0] * 200)['steady_background'])
        self.assertEqual(c.sound_report([])['pauses'], [])              # a sound track with nothing in it

    def test_pace_windows(self):
        even = talk(6, 0, 40)
        self.assertEqual(c.pace(even)['windows_off'], [])
        self.assertAlmostEqual(c.pace(even)['median_units_per_second'], 6.0, delta=0.1)
        slow_end = talk(6, 0, 40) + talk(4, 20, 14)                      # the last lines drag
        off = c.pace(slow_end)['windows_off']
        self.assertTrue(off and all(w['against_median'].startswith('-') for w in off))
        self.assertGreaterEqual(min(w['at'] for w in off), 15)
        self.assertIsNone(c.pace(talk(6, 0, 3)))                         # too little speech to judge

    def test_takes_are_the_stretches_between_changes_of_picture(self):
        found = c.takes([3.0, 6.0, 6.2, 14.5], 15.0)                     # 6.2 is a flash, not a new take
        self.assertEqual([t['seconds'] for t in found], [3.0, 3.0, 8.5, 0.5])
        summary = c.takes_report(found, 15.0)
        self.assertEqual((summary['count'], summary['longest_seconds']), (4, 8.5))
        self.assertEqual(c.takes([], 5.0), [dict(start=0.0, end=5.0, seconds=5.0)])

    def test_script_differences(self):
        words = [(0.0, 0.4, 'Is', 0.9), (0.4, 0.8, 'your', 0.9), (0.8, 1.3, 'coffee', 0.9), (1.3, 1.9, 'better?', 0.4)]
        self.assertEqual(c.compare('Is your coffee bitter?', words), [dict(at=1.3, script='bitter', heard='better')])
        self.assertEqual(c.compare('is YOUR coffee, better', words), [])
        self.assertEqual(c.tokens('¿Está bien? Sí.'), ['está', 'bien', 'sí'])

    def test_words_in_every_script(self):
        self.assertEqual(c.tokens('हिन्दी में बोलो'), ['हिन्दी', 'में', 'बोलो'])        # vowel signs stay with their letters
        self.assertEqual(c.tokens('東京に行きます。'), list('東京に行きます'))           # no spaces: letter by letter
        self.assertEqual(len(c.tokens('สวัสดีครับ')), 7)                                # a mark stays with its letter
        # the transcriber cuts an unspaced script where it likes: the same sentence must not look different
        heard = [(0.0, 0.5, '東京', 0.9), (0.5, 0.8, 'に', 0.9), (0.8, 1.6, '行きます', 0.9)]
        self.assertEqual(c.compare('東京に行きます。', heard), [])
        self.assertEqual(c.compare('大阪に行きます。', heard), [dict(at=0.0, script='大 阪', heard='東 京')])

    def test_zoom_is_read_before_anything_runs(self):
        self.assertEqual(c.zoom_box('6.0:0.55,0.2,0.3,0.3'), (0.55, 0.2, 0.3, 0.3, 6.0))
        for bad in ('6.0', '6.0:0.5,0.5', 'six:0,0,1,1', '3.0:0.9,0.9,0.5,0.5'):
            with self.assertRaises(ValueError, msg=bad):
                c.zoom_box(bad)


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
            self.assertTrue(report['work_orders'])
            self.assertTrue(all(w['send_to'] in ('video-editor', 'scene-director') for w in report['work_orders']))
            self.assertTrue(report['verdict'].startswith('send back'))
            with contextlib.redirect_stderr(io.StringIO()) as shown:
                self.assertEqual(c.main([str(folder / 'missing.mp4')]), 1)
            self.assertIn('ERROR', shown.getvalue())


    def test_frozen_picture_cuts_and_before_after(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            old, new = folder / 'old.mp4', folder / 'new.mp4'
            # 6 s with a hard cut at 3.067 s (the picture turns into a red field) and the picture frozen from
            # 1 s to 2 s. The cut sits on a frame whose time rounds up, the case that used to shift the strip.
            base = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi',
                    '-i', 'testsrc=size=270x480:rate=30:duration=6', '-c:v', 'libx264', '-preset', 'ultrafast',
                    '-pix_fmt', 'yuv420p']
            cut = "drawbox=t=fill:color=red:enable='gte(t,3.05)',split[a][b];[a][b]freezeframes=first=30:last=60:replace=30"
            subprocess.run(base[:-6] + ['-vf', cut] + base[-6:] + [str(old)], check=True)
            # the fix: the same video with a box drawn from 4 s to 4.5 s, nothing else touched
            subprocess.run(base[:-6] + ['-vf', cut + ",drawbox=x=20:y=20:w=80:h=80:t=fill:color=blue:"
                                        "enable='between(t,4,4.5)'"] + base[-6:] + [str(new)], check=True)
            report = c.review(old, sheet_folder=folder / 'a', zooms=['3.0:0.25,0.25,0.5,0.5'])
            self.assertTrue(any(abs(t - 3.067) < 0.02 for t in report['picture']['cuts']), report['picture']['cuts'])
            self.assertTrue(any(abs(f['at'] - 1.0) < 0.1 for f in report['picture']['frozen']), report['picture'])
            self.assertIn('freezes', ' '.join(report['problems']))
            self.assertIn('video-editor', [w['send_to'] for w in report['work_orders']])
            names = [Path(x).name for x in report['sheets']]
            self.assertTrue(any(n.startswith('cut-0003.0') for n in names), names)
            self.assertTrue(Path(report['zooms'][0]).exists())
            diff = c.review(new, sheet_folder=folder / 'b', before=old)['before_after']
            self.assertEqual(len(diff['changed']), 1, diff)
            self.assertAlmostEqual(diff['changed'][0]['start'], 4.0, delta=0.1)
            self.assertAlmostEqual(diff['changed'][0]['end'], 4.5, delta=0.1)
            self.assertTrue(Path(diff['sheets'][0]).exists())
            with self.assertRaises(ValueError):
                c.review(old, zooms=['3.0:0.9,0.9,0.5,0.5'], sheet_folder=folder / 'c')
            with self.assertRaises(ValueError):
                c.review(old, before=old)                                # pictures need a folder: said at once
            # the strip of the cut: two frames of the old shot, then the first two of the red one
            strip = next(x for x in report['sheets'] if Path(x).name.startswith('cut-0003.0'))
            self.assertEqual(self.reds(strip), [False, False, True, True])

    def reds(self, strip):
        """For each of the four frames of a cut strip, whether it is the plain red field."""
        size = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0',
                               str(strip)], capture_output=True, text=True, check=True).stdout.strip().split(',')
        width, height = int(size[0]), int(size[1])
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(strip), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                             capture_output=True, check=True).stdout
        out = []
        for n in range(4):
            x = 160 + n * 326                                            # middle of each 320 px frame, 6 px apart
            spots = [raw[(y * width + x + dx) * 3:(y * width + x + dx) * 3 + 3]
                     for y in (height // 4, height // 2, 3 * height // 4) for dx in (-90, 0, 90)]
            out.append(all(r > 180 and g < 80 and b < 80 for r, g, b in spots))
        return out

    def test_before_after_when_the_fix_changed_the_length(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            old, new = folder / 'old.mp4', folder / 'new.mp4'
            base = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi',
                    '-i', 'testsrc=size=270x480:rate=30:duration=6']
            write = ['-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '12', '-pix_fmt', 'yuv420p']
            subprocess.run(base + write + [str(old)], check=True)
            # the fix: half a second trimmed out at 4 s, as when the editor moves a cut. The rest is the same picture.
            subprocess.run(base + ['-vf', "select='not(between(t,4,4.49))',setpts=N/FRAME_RATE/TB"] + write
                           + [str(new)], check=True)
            report = c.review(new, sheet_folder=folder / 'sheets', before=old)
            diff = report['before_after']
            self.assertAlmostEqual(diff['seconds_longer'], -0.5, delta=0.05)
            self.assertEqual(len(diff['changed']), 1, diff)
            part = diff['changed'][0]
            self.assertAlmostEqual(part['start'], 4.0, delta=0.07)       # same picture up to the trim
            self.assertAlmostEqual(part['end'], 4.0, delta=0.07)         # and again right after it
            self.assertAlmostEqual(part['was_end'], 4.5, delta=0.07)     # what left was 4.0 to 4.5 s of the old one
            self.assertIn('in the version before', ' '.join(report['look']))
            self.assertIn('only the picture was compared', ' '.join(report['not_checked']))

    def test_a_still_stretch_is_sent_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / 'v.mp4'
            # 12 s: one framing for 9 s, then the picture changes
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i',
                            'testsrc=size=270x480:rate=30:duration=12', '-vf',
                            "drawbox=t=fill:color=red:enable='gte(t,9)'", '-c:v', 'libx264', '-preset', 'ultrafast',
                            '-pix_fmt', 'yuv420p', str(video)], check=True)
            report = c.review(video, sheet_folder=Path(tmp) / 'sheets')
            self.assertEqual([t['seconds'] for t in report['takes']['list']], [9.0, 3.0])
            order = [w for w in report['work_orders'] if 'one framing' in w['problem']]
            self.assertEqual(len(order), 1)
            self.assertEqual((order[0]['send_to'], order[0]['at']), ('video-editor', 0.0))
            self.assertIn('without generating', order[0]['fix'])         # the free fix comes first
            self.assertTrue((Path(tmp) / 'sheets/takes.jpg').exists())
            planned = c.review(video, long_take=10)                      # a take planned as one piece
            self.assertFalse([w for w in planned['work_orders'] if 'one framing' in w['problem']])

    def test_old_sheets_do_not_pass_for_the_new_video(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name, seconds in (('long.mp4', 40), ('short.mp4', 6)):
                subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i',
                                'testsrc=size=90x160:rate=5:duration=%d' % seconds, '-c:v', 'libx264', '-preset',
                                'ultrafast', '-pix_fmt', 'yuv420p', str(folder / name)], check=True)
            first = c.review(folder / 'long.mp4', sheet_folder=folder / 'sheets')['sheets']
            self.assertEqual(len([x for x in first if 'second-by-second' in x]), 2)       # 32 s a sheet
            again = c.review(folder / 'short.mp4', sheet_folder=folder / 'sheets')['sheets']
            self.assertEqual(len([x for x in again if 'second-by-second' in x]), 1)
            self.assertEqual(len(list((folder / 'sheets').glob('second-by-second-*.jpg'))), 1)

    def test_a_pause_on_a_join_is_sent_to_the_scene_edges(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / 'v.mp4'
            # 6 s of tone with room noise under it; silent from 1 s to 1.6 s and from 2.8 s to 3.4 s; a cut at 3 s
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
                            '-f', 'lavfi', '-i', 'testsrc=size=270x480:rate=30:duration=6',
                            '-f', 'lavfi', '-i', 'sine=frequency=300:duration=6',
                            '-vf', "drawbox=t=fill:color=red:enable='gte(t,3)'",
                            '-af', "volume='if(between(t,1,1.6)+between(t,2.8,3.4),0,0.3)':eval=frame",
                            '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
                            '-shortest', str(video)], check=True)
            orders = {round(w['at'], 1): w['fix'] for w in c.review(video)['work_orders'] if w['at']}
            self.assertIn('tighten_pauses) or cut it', orders[1.0])      # inside a scene: the pause is sped through
            self.assertIn('sits on a join', orders[2.8])                 # on a join: the scene edges move
            quiet = {round(w['at'], 1) for w in c.review(video, silent_opening=2.0)['work_orders'] if w['at']}
            self.assertNotIn(1.0, quiet)                                 # inside the planned silent opening
            self.assertIn(2.8, quiet)                                    # after it, still a pause
            self.assertIn('still stretch', ' '.join(c.review(video, silent_opening=4.0)['look']))


if __name__ == '__main__':
    unittest.main(verbosity=2)
