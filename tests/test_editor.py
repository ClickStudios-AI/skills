"""Checks for the video editor assembly script. The render test needs ffmpeg and is skipped without it."""
import contextlib
import io
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/video-editor/scripts'))
import assemble as m


def probe(duration=5.0, width=1080, height=1920, audio=True):
    return dict(duration=duration, width=width, height=height, has_audio=audio)


class TestPlan(unittest.TestCase):
    def plan(self, **extra):
        return dict(scenes=[dict(file='a.mp4', start=0.5, end=4.5), dict(file='b.mp4')], **extra)

    def probes(self, **kw):
        return {'a.mp4': probe(), 'b.mp4': probe(**kw)}

    def test_sizes(self):
        self.assertEqual(m.size('9:16'), (1080, 1920))
        self.assertEqual(m.size('16:9'), (1920, 1080))
        with self.assertRaises(m.PlanError):
            m.size('3:2')

    def test_wrap_keeps_words_whole(self):
        lines = m.wrap('Is your coffee bitter? Look at this right now', 20)
        self.assertEqual(' '.join(lines), 'Is your coffee bitter? Look at this right now')
        self.assertTrue(all(len(x) <= 20 for x in lines))

    def test_wrap_in_scripts_without_spaces(self):
        japanese = 'あなたのコーヒーは苦いですか今すぐこれを見てください'
        lines = m.wrap(japanese, 28)                                     # a wide letter takes the room of two
        self.assertEqual(''.join(lines), japanese)
        self.assertEqual(len(lines), 2)
        self.assertTrue(all(m.letters(x) <= 28 for x in lines))
        thai = 'กาแฟของคุณขมไหมดูสิ่งนี้เดี๋ยวนี้เลยครับ'
        lines = m.wrap(thai, 16)
        self.assertEqual(''.join(lines), thai)
        self.assertTrue(all(m.letters(x) <= 16 for x in lines))
        self.assertFalse(any(unicodedata.category(x[0])[0] == 'M' for x in lines))   # no mark torn from its letter
        self.assertEqual(m.wrap('커피가 쓴가요? 지금 바로 이걸 보세요', 16), ['커피가 쓴가요?', '지금 바로 이걸', '보세요'])
        notes = m.check(self.plan(captions=[dict(start=0, end=2, text=japanese * 2)]), self.probes())
        self.assertIn('more than 2 lines', ' '.join(notes))              # and a long one is caught, as in any language

    def test_defaults_and_total(self):
        plan = self.plan()
        self.assertEqual(m.check(plan, self.probes()), [])
        self.assertEqual(plan['scenes'][1], dict(file='b.mp4', start=0.0, end=5.0))
        self.assertAlmostEqual(m.total_duration(plan), 9.0)

    def test_warnings(self):
        notes = ' '.join(m.check(self.plan(), self.probes(width=640, height=360, audio=False)))
        for word in ('silent', 'another shape', 'generated small'):
            self.assertIn(word, notes)

    def test_blocks_bad_plans(self):
        cases = [
            dict(scenes=[]),
            dict(scenes=[dict(file='missing.mp4')]),
            dict(scenes=[dict(file='a.mp4', start=3, end=2)]),
            dict(scenes=[dict(file='a.mp4', start=0, end=9)]),
            self.plan(format='3:2'),
            self.plan(fit='stretch'),
            self.plan(caption_style='pink'),
            self.plan(volume='loud'),
            self.plan(captions=[dict(start=0, end=1, text=' ')]),
            self.plan(captions=[dict(start=2, end=1, text='hi')]),
            self.plan(captions=[dict(start=0, end=2, text='a'), dict(start=1, end=3, text='b')]),
            self.plan(captions=[dict(start=8, end=12, text='too late')]),
            self.plan(speed=3),
            self.plan(speed='fast'),
            self.plan(speed=1.2, captions=[dict(start=7, end=8.5, text='after the faster end')]),
            dict(scenes=[dict(file='a.mp4', start='0:01', end=3)]),      # said as a clear error, not a crash
            self.plan(captions=[dict(end=1, text='no start')]),
            self.plan(captions=[dict(start=0, end=1, text=5)]),
            self.plan(captions=[dict(start=0, end=1, text='hi', y=1.4)]),
            self.plan(captions=[dict(start=0, end=1, text='hi', y='top')]),
            dict(scenes=[dict(file='a.mp4', focus='left')]),
            dict(scenes=[dict(file='a.mp4', focus=[0.5, 2])]),
        ]
        for plan in cases:
            with self.assertRaises(m.PlanError, msg=plan):
                m.check(plan, self.probes())

    def test_speed(self):
        plan = self.plan(speed=1.25)
        plan['scenes'][1]['speed'] = 1.0                                 # a scene can keep its own speed
        probes = self.probes()
        self.assertEqual(m.check(plan, probes), [])
        self.assertAlmostEqual(m.total_duration(plan), 4.0 / 1.25 + 5.0)
        graph = ' '.join(m.command(plan, probes, 'out.mkv'))
        self.assertIn('[0:v]trim=start=0.500:end=4.500,setpts=(PTS-STARTPTS)/1.2500', graph)
        self.assertIn('asetpts=PTS-STARTPTS,atempo=1.2500', graph)      # voice follows the picture, tone kept
        self.assertIn('[1:v]trim=start=0.000:end=5.000,setpts=PTS-STARTPTS,', graph)
        self.assertEqual(graph.count('atempo'), 1)
        self.assertIn('afade=t=out:st=3.140', graph)                     # fade lands at the new, shorter end
        self.assertIn('40% faster', ' '.join(m.check(self.plan(speed=1.4), self.probes())))
        plain = self.plan()
        m.check(plain, probes)
        self.assertNotIn('atempo', ' '.join(m.command(plain, probes, 'out.mkv')))

    def test_exact_frames(self):
        plan = self.plan()
        probes = self.probes()
        m.check(plan, probes)
        graph = ' '.join(m.command(plan, probes, 'out.mkv'))
        self.assertIn('fps=60', graph)
        self.assertIn('trim=end_frame=240', graph)                       # 4 s of picture is 240 frames
        self.assertIn('atrim=end_sample=192000', graph)                  # and exactly 4 s of sound
        self.assertEqual(m.frames(dict(start=0, end=0.001, speed=1)), 1) # never an empty piece

    def test_pauses_are_sped_up_not_cut(self):
        plan = self.plan()
        m.check(plan, self.probes())
        parts = m.pieces(plan, {0: [(2.0, 3.0)]})                        # one second of silence in scene 1
        self.assertEqual([(p['start'], p['end'], p['pause']) for p in parts[:3]],
                         [(0.5, 2.1, False), (2.1, 2.9, True), (2.9, 4.5, False)])
        self.assertAlmostEqual(parts[1]['speed'], 8.0)                   # 0.8 s plays in 0.1 s
        self.assertAlmostEqual(m.total_duration(plan, {0: [(2.0, 3.0)]}), 9.0 - 0.7)
        graph = ' '.join(m.command(plan, self.probes(), 'out.mkv', pauses={0: [(2.0, 3.0)]}))
        self.assertIn('atempo=2.0000,atempo=2.0000,atempo=2.0000', graph)
        self.assertEqual(graph.count('afade=t=in'), 2)                   # only where two scenes meet
        self.assertEqual(m.pieces(plan, {0: [(2.0, 2.2)]}), m.pieces(plan))   # too short to touch

    def test_caption_files(self):
        caps = [dict(start=0.1, end=1.4, text='Is your coffee bitter?'), dict(start=61.5, end=63, text='Call {now}')]
        self.assertEqual(m.srt(caps).split('\n')[1], '00:00:00,100 --> 00:00:01,400')
        self.assertIn('00:01:01,500 --> 00:01:03,000', m.srt(caps))
        standard = m.ass(caps, 1080, 1920)
        self.assertIn('PlayResY: 1920', standard)
        self.assertIn('Style: Caption,Arial,58,&H0000FFFF', standard)    # yellow, about 3% of the height
        self.assertIn('Dialogue: 0,0:00:00.10,0:00:01.40,Caption,Is your coffee bitter?', standard)
        self.assertIn('Call (now)', standard)                            # braces would be read as ASS codes
        ad = m.ass(caps, 1080, 1920, 'ad')
        self.assertIn('IS YOUR COFFEE\\NBITTER?', ad)
        self.assertIn(',5,', ad.split('\nStyle: ')[1].split('\n')[0])     # middle of the screen

    def test_one_caption_can_move_off_a_face(self):
        caps = [dict(start=0, end=1, text='Stays in the standard place'), dict(start=1, end=2, text='Moved up', y=0.25)]
        lines = m.ass(caps, 1080, 1920).strip().split('\n')
        self.assertTrue(lines[-2].endswith(',Caption,Stays in the standard place'))
        self.assertTrue(lines[-1].endswith(',Caption,{\\an5\\pos(540,480)}Moved up'))
        self.assertEqual(m.check(self.plan(captions=caps), self.probes()), [])
        low = [dict(start=0, end=1, text='Under the app buttons', y=0.9)]
        self.assertIn('4:5', ' '.join(m.check(self.plan(captions=low), self.probes())))
        wide = m.check(self.plan(format='16:9', captions=low), self.probes())
        self.assertNotIn('4:5', ' '.join(wide))                          # a wide video has no such crop

    def test_focus_keeps_the_subject_in_the_crop(self):
        plan = self.plan(format='1:1')
        plan['scenes'][0]['focus'] = [0.5, 0.2]                          # the face is near the top of scene 1
        probes = self.probes()
        m.check(plan, probes)
        args = m.command(plan, probes, 'out.mkv')
        graph = args[args.index('-filter_complex') + 1]
        first, second = graph.split('[v0];')[0], graph.split('[1:v]')[1].split('[v1];')[0]
        self.assertIn('crop=1080:1080:clip(iw*0.5000-540\\,0\\,iw-1080):clip(ih*0.2000-540\\,0\\,ih-1080)', first)
        self.assertIn('crop=1080:1080,setsar', second)                   # the other scene stays centred

    def test_silence_at_the_edges_of_a_scene(self):
        found = [(0.0, 0.2), (1.0, 1.5), (2.0, 2.1), (4.4, 5.0)]         # a scene from 1 s to 6 s of its file
        self.assertEqual(m.inner_pauses(found, 1.0, 6.0), [(2.0, 2.5)])  # only the long one inside is sped through
        self.assertEqual(m.edge_silence(found, 1.0, 6.0), (0.2, 0.6))
        plan = self.plan()
        m.check(plan, self.probes())
        self.assertEqual(m.join_notes(plan, {0: (0.1, 0.1), 1: (0.1, 0.4)}), [])   # 0.2 s where they meet is fine
        notes = m.join_notes(plan, {0: (0.5, 0.4), 1: (0.2, 0.0)})
        self.assertEqual(len(notes), 2)
        self.assertIn('starts with 0.50 s', notes[0])
        self.assertIn('scenes 1 and 2 meet', notes[1])
        self.assertIn('"end" of scene 1 near 4.20', notes[1])            # 4.5 - 0.4 + a tenth of a second kept
        plan['speed'] = 2.0
        self.assertEqual(m.join_notes(plan, {0: (0.5, 0.3), 1: (0.2, 0.0)}), [])    # at double speed it is 0.25 s

    def level(self, loudness_at):
        """Run the volume search against a pretend voice. Returns (result, the gains tried, in order)."""
        tried = []

        def run(args, **kw):
            if '-af' in args:
                chain = args[args.index('-af') + 1]
                tried.append((float(re.search(r'volume=(-?[\d.]+)dB', chain).group(1)),
                              float(re.search(r'limit=([\d.]+)', chain).group(1))))
            return subprocess.CompletedProcess(args, 0, '', '')

        def measure(file):
            if str(file) == 'joined.mkv':
                return -19.0, -3.0
            gain, limit = tried[-1]
            return round(loudness_at(gain), 2), round(20 * math.log10(limit) + 0.3, 2)   # the encoder adds a little

        with mock.patch.object(m.subprocess, 'run', run), mock.patch.object(m, 'measure', measure):
            return m.level('joined.mkv', 'sound.m4a', -9.0), [gain for gain, _ in tried]

    def test_volume_stops_when_more_gain_stops_paying(self):
        # a voice that follows the gain up to -13 LUFS and then barely moves, as real speech does under a limiter
        result, gains = self.level(lambda gain: -19.0 + gain if gain <= 6 else -13.0 + (gain - 6) * 0.05)
        self.assertLessEqual(max(gains), 10.0 + m.MAX_PUSH)              # never tens of decibels of room noise
        self.assertLessEqual(len(gains), 4)
        self.assertLess(result[0], -12.0)                                # reported as it is: the caller warns
        self.assertLessEqual(result[1], m.PEAK_CEILING)

    def test_volume_delivers_the_best_try_not_the_last(self):
        # past 10 dB of gain this sound gets quieter again: the file on disk must be the first try
        result, gains = self.level(lambda gain: -10.5 - max(0.0, gain - 10.0) * 0.5)
        self.assertEqual(result[0], -10.5)
        self.assertGreater(max(gains), 10.0)
        self.assertEqual(gains[-1], 10.0)                                # written again with the best setting

    def test_volume_reaches_the_target_when_the_sound_allows(self):
        result, gains = self.level(lambda gain: -19.0 + gain * 0.7)     # a limiter that gives 0.7 per decibel
        self.assertAlmostEqual(result[0], -9.0, delta=m.LOUDNESS_TOLERANCE / 2)
        self.assertLessEqual(len(gains), 6)

    def mixed(self, **extra):
        plan = self.plan(**extra)
        sounds = {'voice.mp3': dict(duration=3.0, has_audio=True), 'track.mp3': dict(duration=20.0, has_audio=True),
                  'mute.mp4': dict(duration=3.0, has_audio=False)}
        return plan, sounds

    def test_narration_and_music_defaults(self):
        plan, sounds = self.mixed(narration=[dict(file='voice.mp3', at=0.5)], music=dict(file='track.mp3'))
        self.assertEqual(m.check(plan, self.probes(), sounds=sounds), [])
        self.assertEqual(plan['narration'][0], dict(file='voice.mp3', at=0.5, start=0.0, end=3.0, speed=1.0))
        block = m.music(plan)[0]
        self.assertEqual((block['_from'], block['_to'], block['level'], block['duck']), (0.0, 9.0, -6.0, 12.0))
        self.assertNotIn('to', block)                                    # the plan keeps what the person wrote
        self.assertEqual(m.scene_sound(plan), 'duck')                    # with narration the scenes go under it
        self.assertEqual(m.scene_sound(self.plan()), 'keep')
        self.assertEqual(m.check(plan, self.probes()), [])               # before the final length is known: not checked

    def test_blocks_bad_narration_and_music(self):
        cases = [
            dict(narration=dict(file='voice.mp3', at=0)),
            dict(narration=[dict(file='missing.mp3', at=0)]),
            dict(narration=[dict(file='mute.mp4', at=0)]),
            dict(narration=[dict(file='voice.mp3')]),
            dict(narration=[dict(file='voice.mp3', at=7)]),                       # ends after the video
            dict(narration=[dict(file='voice.mp3', at=0), dict(file='voice.mp3', at=2)]),   # two voices at once
            dict(narration=[dict(file='voice.mp3', at=0, end=4)]),
            dict(narration=[dict(file='voice.mp3', at=0, speed=3)]),
            dict(narration=[dict(file='voice.mp3', at=0)], scene_sound='loud'),
            dict(scene_sound='loud'),
            dict(music=[]),
            dict(music=[dict(file='track.mp3'), dict(file='track.mp3')]),      # the first block needs "to"
            dict(music=[dict(file='track.mp3', to=5), dict(file='track.mp3', **{'from': 4})]),
            dict(music=dict(file='track.mp3', to=12)),
            dict(music=dict(file='track.mp3', start=25)),
            dict(music=dict(file='track.mp3', duck=40)),
            dict(music=dict(file='track.mp3', level=12)),
        ]
        for extra in cases:
            plan, sounds = self.mixed(**extra)
            with self.subTest(extra=extra), self.assertRaises(m.PlanError):
                m.check(plan, self.probes(), sounds=sounds)

    def test_music_warnings(self):
        plan, sounds = self.mixed(music=[dict(file='track.mp3', to=3.0, duck=6),
                                         dict(file='track.mp3', start=15.0)])
        notes = ' '.join(m.check(plan, self.probes(), sounds=sounds))
        self.assertEqual(m.cuts(plan), [4.0])                            # scene 1 lasts 4 s
        self.assertIn('"to" at 3.00 s is not on a cut', notes)
        self.assertIn('the nearest is at 4.00 s', notes)
        self.assertIn('drops only 6 dB', notes)
        self.assertIn('the track ends 8.00 s into the video', notes)    # 5 s of track left for a 6 s block
        plan, sounds = self.mixed(music=[dict(file='track.mp3', to=4.05), dict(file='track.mp3')])
        self.assertEqual(m.check(plan, self.probes(), sounds=sounds), [])   # on the cut: nothing to say

    def test_ducking(self):
        self.assertEqual(m.voiced([(0.0, 0.5), (1.2, 1.5)], 3.0), [(0.5, 1.2), (1.5, 3.0)])
        self.assertEqual(m.voiced([], 2.0), [(0.0, 2.0)])
        self.assertEqual(m.joined([(3.0, 4.0), (0.0, 1.0), (1.3, 2.0)]), [(0.0, 2.0), (3.0, 4.0)])
        self.assertIsNone(m.ducking([], 12))
        self.assertIsNone(m.ducking([(0, 1)], 0))
        expression = m.ducking([(1.0, 2.0), (2.2, 3.0), (5.0, 6.0)], 12)
        self.assertEqual(expression.count('clip('), 2)                    # close lines keep the music down between them
        self.assertIn('-12.00*', expression)
        self.assertIn('(t-0.750)/0.250', expression)                     # starts going down before the voice
        self.assertIn('(3.400-t)/0.400', expression)                     # and comes back after it
        self.assertEqual(m.gain_to(None, -18), 0.0)
        self.assertEqual(m.gain_to((-60.0, -40.0), -18), m.MAX_GAIN)

    def test_command(self):
        plan = self.plan()
        probes = self.probes(audio=False)
        m.check(plan, probes)
        args = m.command(plan, probes, 'out.mkv')
        graph = args[args.index('-filter_complex') + 1]
        self.assertEqual(args.count('-i'), 2)
        self.assertIn('[0:v]trim=start=0.500:end=4.500', graph)
        self.assertIn('crop=1080:1920', graph)
        self.assertIn('anullsrc', graph)                                 # silent scene still gets an audio track
        self.assertIn('concat=n=2:v=1:a=1', graph)
        self.assertEqual(args[-1], 'out.mkv')
        final = m.command(plan, probes, 'out.mp4', '_captions.ass', sound='_sound.m4a')
        graph = final[final.index('-filter_complex') + 1]
        self.assertIn('subtitles=_captions.ass', graph)
        self.assertIn('concat=n=2:v=1:a=0', graph)                       # the levelled sound is copied in
        self.assertEqual(final[final.index('-c:a') + 1], 'copy')
        plan['fit'] = 'contain'
        self.assertIn('pad=1080:1920', ' '.join(m.command(plan, probes, 'out.mkv')))
        self.assertNotIn('subtitles', ' '.join(m.command(plan, probes, 'out.mkv')))

    def test_a_closer_cut_of_the_same_clip_is_a_new_take(self):
        """One generated clip listed twice, the second part closer: two framings and no new generation."""
        plan = dict(scenes=[dict(file='a.mp4', start=0.0, end=2.5), dict(file='a.mp4', start=2.5, end=5.0, zoom=1.3),
                            dict(file='screen.png', zoom=[1.0, 1.1]), dict(file='b.mp4', start=0, end=2),
                            dict(file='b.mp4', start=2, end=5)])
        probes = {'a.mp4': probe(), 'b.mp4': probe(duration=9.0),
                  'screen.png': dict(duration=3600.0, width=1080, height=1920, has_audio=False, picture=True)}
        self.assertEqual(m.check(plan, probes), [])
        self.assertEqual(plan['scenes'][2]['end'], 3.0)                  # a picture stays 3 s when the plan does not say
        self.assertEqual([(a, b) for a, b, _ in m.takes(plan)], [(0.0, 2.5), (2.5, 5.0), (5.0, 8.0), (8.0, 13.0)])
        args = m.command(plan, probes, 'out.mkv')
        graph = args[args.index('-filter_complex') + 1]
        self.assertIn('scale=1404:2496:flags=lanczos,crop=1080:1920', graph)          # 30% closer
        self.assertIn('eval=frame', graph)                               # the picture moves slowly: never still
        self.assertEqual(args[args.index('-loop') + 1], '1')
        covered = dict(scenes=[dict(file='a.mp4', start=0, end=2), dict(file='a.mp4', start=2, end=5, cover='screen.png')])
        self.assertEqual(len(m.takes(covered)), 2)                       # same clip going on, another picture
        m.check(covered, probes)
        args = m.command(covered, probes, 'out.mkv')
        graph = args[args.index('-filter_complex') + 1]
        self.assertEqual(args.count('-i'), 3)
        self.assertIn('[2:v]trim=start=0.000:end=3.000', graph)          # the picture of the cover
        self.assertIn('[1:a]atrim=start=2.000:end=5.000', graph)         # the sound of the scene under it
        covered['scenes'][1]['cover'] = 'missing.png'
        with self.assertRaises(m.PlanError):
            m.check(covered, probes)
        plan['scenes'][3:] = [dict(file='b.mp4', start=0, end=9)]
        self.assertIn('stays 9.0 s in one framing', ' '.join(m.check(plan, probes)))
        plan['scenes'][1]['zoom'] = 1.1
        self.assertIn('too little to read as another framing', ' '.join(m.check(plan, probes)))
        for bad in (0.8, 2.0, [1.0], 'close', True):
            plan['scenes'][1]['zoom'] = bad
            with self.assertRaises(m.PlanError):
                m.check(plan, probes)


    def test_the_fixed_ending_is_a_finished_piece(self):
        probes = {'a.mp4': probe(), 'end.mp4': probe(duration=8.0)}
        def plan(**extra):
            made = dict(scenes=[dict(file='a.mp4')], speed=1.25, ending='end.mp4', **extra)
            m.add_ending(made)
            return made
        made = plan()
        self.assertEqual(m.check(made, probes), [])                      # 8 s in one file, and no note about a still video
        self.assertAlmostEqual(m.total_duration(made), 4.0 + 8.0)        # the story is faster, the ending is not
        self.assertEqual(m.ending_seconds(made), 8.0)
        self.assertTrue(made['scenes'][-1]['keep_pauses'])
        sounds = {'v.wav': dict(duration=3.0, has_audio=True), 't.mp3': dict(duration=60.0, has_audio=True)}
        track = plan(music=dict(file='t.mp3'))
        m.check(track, probes, None, sounds)
        self.assertAlmostEqual(track['music']['_to'], 4.0)               # the music stops where the ending starts
        for bad in (dict(captions=[dict(start=3, end=5, text='Too late')]), dict(narration=[dict(file='v.wav', at=2.0)]),
                    dict(music=dict(file='t.mp3', to=9.0))):
            with self.assertRaises(m.PlanError):
                m.check(plan(**bad), probes, None, sounds)
        self.assertIn('one ending for each format', ' '.join(m.check(plan(format='4:5'), probes)))
        with self.assertRaisesRegex(m.PlanError, 'The ending'):
            m.check(plan(), {'a.mp4': probe()})
        for bad in (5, '', 'card.png', dict(name='x')):
            with self.assertRaises(m.PlanError):
                m.add_ending(dict(scenes=[dict(file='a.mp4')], ending=bad))
        without = dict(scenes=[dict(file='a.mp4')])
        m.add_ending(without)
        m.check(without, probes)
        self.assertEqual((len(without['scenes']), m.ending_seconds(without)), (1, 0.0))


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg is not installed')
class TestRender(unittest.TestCase):
    def clip(self, folder, name, size, seconds, audio, gap=None):
        args = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i',
                'testsrc=size=%s:rate=24:duration=%s' % (size, seconds)]
        if audio:
            args += ['-f', 'lavfi', '-i', 'sine=frequency=440:duration=%s' % seconds]
            if gap:
                args += ['-af', "volume='if(between(t,%s,%s),0,0.3)':eval=frame" % tuple(gap)]
            args += ['-c:a', 'aac', '-shortest']
        subprocess.run(args + ['-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p',
                               str(folder / name)], check=True)

    def pitch(self, video):
        """Tone of the first half second, in Hz rounded to 10, counted from zero crossings."""
        raw = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(video), '-t', '0.5',
                              '-ss', '0.1', '-ac', '1', '-ar', '48000', '-f', 's16le', '-'],
                             capture_output=True, check=True).stdout
        samples = [int.from_bytes(raw[i:i + 2], 'little', signed=True) for i in range(0, len(raw) - 1, 2)]
        crossings = sum(1 for a, b in zip(samples, samples[1:]) if a < 0 <= b)
        return round(crossings / (len(samples) / 48000) / 10) * 10

    def streams(self, video):
        out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,duration,r_frame_rate',
                              '-of', 'json', str(video)], capture_output=True, text=True, check=True).stdout
        return {s['codec_type']: s for s in json.loads(out)['streams']}

    def test_zoom_and_a_picture_change_the_framing(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.clip(folder, 'a.mp4', '540x960', 5, True)
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i',
                            'color=c=red:s=540x960:d=1', '-frames:v', '1', str(folder / 'screen.png')], check=True)
            (folder / 'plan.json').write_text(json.dumps(dict(volume='original', output='out.mp4', scenes=[
                dict(file='a.mp4', start=0, end=2.5), dict(file='a.mp4', start=2.5, end=5, zoom=1.4),
                dict(file='screen.png', end=2, zoom=[1.0, 1.1]),
                dict(file='a.mp4', start=0, end=2, cover='screen.png')])))      # the voice goes on over the picture
            report = m.assemble(folder / 'plan.json')
            self.assertAlmostEqual(report['duration'], 9.0, delta=0.05)
            self.assertEqual([t['seconds'] for t in report['takes']], [2.5, 2.5, 2.0, 2.0])
            self.assertEqual(self.pitch(folder / 'out.mp4'), 440)
            heard = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', '7.5', '-i', str(folder / 'out.mp4'),
                                    '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
            self.assertGreater(float(re.search(r'mean_volume: (-?[\d.]+)', heard).group(1)), -40)   # sound under the cover
            found = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(folder / 'out.mp4'), '-an', '-vf',
                                    "select='gt(scene,0.25)',showinfo", '-f', 'null', '-'],
                                   capture_output=True, text=True).stderr
            cuts = [round(float(x), 1) for x in re.findall(r'pts_time:([\d.]+)', found)]
            self.assertIn(5.0, cuts)                                     # the picture came in

    def test_joins_two_scenes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.clip(folder, 'c1.mp4', '240x426', 1.2, True)
            self.clip(folder, 'c2.mp4', '320x180', 1.0, False)
            plan = dict(format='1:1', output='final.mp4',
                        scenes=[dict(file='c1.mp4', start=0.2, end=1.0), dict(file='c2.mp4')],
                        captions=[dict(start=0.1, end=0.7, text='Look at this'), dict(start=0.9, end=1.7, text='End')])
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            only_check = m.assemble(folder / 'plan.json', only_check=True)
            self.assertEqual(only_check['files'], [])
            report = m.assemble(folder / 'plan.json')
            self.assertAlmostEqual(report['duration'], 1.8)
            names = {Path(p).name for p in report['files']}
            self.assertLessEqual({'final.srt', 'final-no-captions.mp4'}, names)
            for name in names - {'final.srt'}:
                made = m.probe(folder / name)
                self.assertEqual((made['width'], made['height'], made['has_audio']), (1080, 1080, True))
                self.assertAlmostEqual(made['duration'], 1.8, delta=0.1)
                tracks = self.streams(folder / name)
                self.assertEqual(tracks['video']['r_frame_rate'], '60/1')
                self.assertAlmostEqual(float(tracks['video']['duration']), float(tracks['audio']['duration']),
                                       delta=0.05)                       # picture and sound end together
            self.assertEqual([p.name for p in folder.glob('_*')], [])     # no working files left behind
            plan.update(speed=1.25, output='fast.mp4', captions=[])
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            fast = m.assemble(folder / 'plan.json')
            self.assertAlmostEqual(fast['duration'], 86 / 60, delta=0.01)   # 38 + 48 whole frames
            self.assertAlmostEqual(fast['duration_before'], 1.8)
            self.assertAlmostEqual(m.probe(folder / 'fast.mp4')['duration'], 86 / 60, delta=0.1)
            self.assertEqual(self.pitch(folder / 'final-no-captions.mp4'), 440)
            self.assertEqual(self.pitch(folder / 'fast.mp4'), 440)       # faster, same tone: the voice does not go thin
            with contextlib.redirect_stderr(io.StringIO()) as shown:
                self.assertEqual(m.main([str(folder / 'missing.json')]), 1)
            self.assertIn('ERROR', shown.getvalue())

    def test_levels_the_sound_and_tightens_pauses(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.clip(folder, 'talk.mp4', '240x426', 6, True, gap=(2, 3.5))   # 1.5 s of silence in the middle
            plan = dict(output='ad.mp4', scenes=[dict(file='talk.mp4')])
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            plan['scenes'][0]['keep_pauses'] = True                      # a silent opening keeps its quiet
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            self.assertEqual(m.assemble(folder / 'plan.json', only_check=True)['pauses'], [])
            del plan['scenes'][0]['keep_pauses']
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            loose = m.assemble(folder / 'plan.json', only_check=True)
            self.assertEqual(len(loose['pauses']), 1)
            self.assertAlmostEqual(loose['pauses'][0]['seconds'], 1.5, delta=0.1)
            self.assertIn('tighten_pauses', ' '.join(loose['warnings']))
            self.assertAlmostEqual(loose['duration'], 6.0)
            plan['tighten_pauses'] = True
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            report = m.assemble(folder / 'plan.json')
            self.assertAlmostEqual(report['duration'], 6.0 - 1.2, delta=0.06)   # the pause shrank to 0.3 s
            self.assertAlmostEqual(report['loudness']['lufs'], -9.0, delta=0.5)
            self.assertLessEqual(report['loudness']['true_peak'], -1.0)
            self.assertEqual(m.find_pauses(folder / 'ad.mp4', 0, report['duration']), [])
            plan.update(volume='social', output='social.mp4')
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            self.assertAlmostEqual(m.assemble(folder / 'plan.json')['loudness']['lufs'], -14.0, delta=0.5)
            plan.update(output='talk.mp4')                               # the result may never replace an original
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            with self.assertRaises(m.PlanError):
                m.assemble(folder / 'plan.json', only_check=True)

    def test_dead_time_where_two_scenes_meet_is_pointed_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.clip(folder, 'one.mp4', '240x426', 3, True, gap=(2.4, 3))      # ends on 0.6 s of silence
            self.clip(folder, 'two.mp4', '240x426', 3, True, gap=(0, 0.3))      # starts on 0.3 s of silence
            plan = dict(tighten_pauses=True, scenes=[dict(file='one.mp4'), dict(file='two.mp4')])
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            report = m.assemble(folder / 'plan.json', only_check=True)
            self.assertEqual(report['pauses'], [])                       # nothing inside a scene to tighten
            note = ' '.join(report['warnings'])
            self.assertIn('scenes 1 and 2 meet', note)
            self.assertRegex(note, r'"end" of scene 1 near 2\.[45]')

    def band(self, video, start, seconds, hz):
        """Loudness in dB of one tone of the sound, between start and start + seconds."""
        out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', str(start), '-t', str(seconds),
                              '-i', str(video), '-vn', '-af', 'bandpass=f=%d:width_type=q:w=8,volumedetect' % hz,
                              '-f', 'null', '-'], capture_output=True, text=True).stderr
        return float(re.search(r'mean_volume: (-?[\d.]+) dB', out).group(1))

    def tone(self, folder, name, hz, seconds, volume=0.3):
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i',
                        'sine=frequency=%d:duration=%s' % (hz, seconds), '-af', 'volume=%s' % volume,
                        str(folder / name)], check=True)

    def test_narration_over_the_scenes_and_music_under_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.clip(folder, 's1.mp4', '240x426', 2, False)
            self.clip(folder, 's2.mp4', '240x426', 2, False)
            self.tone(folder, 'voice.wav', 300, 1.5, volume=0.02)          # a quiet voice recorded apart
            self.tone(folder, 'track.mp3', 1000, 8)
            plan = dict(output='narrated.mp4', scenes=[dict(file='s1.mp4'), dict(file='s2.mp4')],
                        narration=[dict(file='voice.wav', at=0.5)], music=dict(file='track.mp3', start=1.0))
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            checked = m.assemble(folder / 'plan.json', only_check=True)
            self.assertEqual(checked['narration'], [dict(at=0.5, ends=2.0)])
            self.assertEqual(checked['music'], [dict(start=0.0, end=4.0, level=-6.0, duck=12.0)])
            self.assertNotIn('silent', ' '.join(checked['warnings']))     # the scenes are meant to have no sound
            report = m.assemble(folder / 'plan.json')
            video = folder / 'narrated.mp4'
            self.assertAlmostEqual(m.probe(video)['duration'], 4.0, delta=0.1)
            self.assertAlmostEqual(report['loudness']['lufs'], -9.0, delta=0.5)   # the master holds with music
            self.assertLessEqual(report['loudness']['true_peak'], -1.0 + 0.05)
            self.assertEqual(report['voice_stretches'], 1)
            voice, music_under = self.band(video, 0.8, 0.9, 300), self.band(video, 0.8, 0.9, 1000)
            music_alone = self.band(video, 2.8, 1.0, 1000)
            self.assertLess(self.band(video, 2.8, 1.0, 300), voice - 25)  # the voice is only where it was placed
            self.assertGreater(voice, music_under + 12)                   # speech is the loudest sound
            self.assertGreater(music_alone - music_under, 10)             # the music drops under the voice
            self.assertGreater(voice, music_alone)                        # and never rises above it
            self.assertEqual([p.name for p in folder.glob('_*')], [])

    def test_the_scenes_go_under_the_narration(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.clip(folder, 'talk.mp4', '240x426', 4, True)              # the scene's own sound: 440 Hz
            self.tone(folder, 'voice.wav', 300, 1.0)
            plan = dict(output='under.mp4', scenes=[dict(file='talk.mp4')], narration=[dict(file='voice.wav', at=2.0)])
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            m.assemble(folder / 'plan.json')
            video = folder / 'under.mp4'
            drop = self.band(video, 0.5, 1.0, 440) - self.band(video, 2.2, 0.6, 440)
            self.assertAlmostEqual(drop, m.SCENE_UNDER, delta=3)
            plan.update(output='off.mp4', scene_sound='off')
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            m.assemble(folder / 'plan.json')
            self.assertLess(self.band(folder / 'off.mp4', 0.5, 1.0, 440), -60)

    def test_the_fixed_ending_keeps_its_sound_and_matches_the_loudness(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.clip(folder, 'talk.mp4', '240x426', 2, True)
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(folder / 'talk.mp4'), '-af',
                            'volume=-15dB', '-c:v', 'copy', str(folder / 'quiet.mp4')], check=True)
            self.clip(folder, 'end.mp4', '240x426', 2, True)             # 15 dB louder than the story
            plan = dict(output='out.mp4', scenes=[dict(file='quiet.mp4')], ending='end.mp4')
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            report = m.assemble(folder / 'plan.json')
            self.assertAlmostEqual(report['ending']['start'], 2.0, delta=0.05)
            self.assertAlmostEqual(report['ending']['seconds'], 2.0, delta=0.05)
            self.assertAlmostEqual(m.probe(folder / 'out.mp4')['duration'], 4.0, delta=0.1)
            story, ending = self.band(folder / 'out.mp4', 0.5, 1.0, 440), self.band(folder / 'out.mp4', 2.5, 1.0, 440)
            self.assertAlmostEqual(story, ending, delta=2)
            self.tone(folder, 'voice.wav', 300, 1.0)
            plan.update(output='muted.mp4', scene_sound='off', narration=[dict(file='voice.wav', at=0.0)])
            (folder / 'plan.json').write_text(json.dumps(plan), encoding='utf8')
            m.assemble(folder / 'plan.json')
            self.assertLess(self.band(folder / 'muted.mp4', 1.2, 0.6, 440), -60)       # the story is muted
            self.assertGreater(self.band(folder / 'muted.mp4', 2.5, 1.0, 440), -35)    # the ending is not
            self.assertEqual([p.name for p in folder.glob('_*')], [])

    def test_a_storyboard_of_pictures_with_captions(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name, colour in (('1.png', 'red'), ('2.png', 'blue')):
                subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i',
                                'color=c=%s:s=270x480:d=1' % colour, '-frames:v', '1', str(folder / name)], check=True)
            (folder / 'plan.json').write_text(json.dumps(dict(output='silent.mp4', scenes=[
                dict(file='1.png', end=1.5, zoom=[1.0, 1.1]), dict(file='2.png', end=1.5, zoom=[1.1, 1.0])],
                captions=[dict(start=0.1, end=1.4, text='We are locked out!')])), encoding='utf8')
            report = m.assemble(folder / 'plan.json')                    # no scene has sound: still a video to approve
            self.assertAlmostEqual(report['duration'], 3.0)
            self.assertAlmostEqual(m.probe(folder / 'silent.mp4')['duration'], 3.0, delta=0.1)

    def test_a_phone_video_stored_lying_down(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.clip(folder, 'flat.mp4', '320x180', 1, False)
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-display_rotation', '90',
                            '-i', str(folder / 'flat.mp4'), '-c', 'copy', str(folder / 'phone.mp4')], check=True)
            made = m.probe(folder / 'phone.mp4')
            self.assertEqual((made['width'], made['height']), (180, 320))   # read the way it is shown: upright


if __name__ == '__main__':
    unittest.main(verbosity=2)
