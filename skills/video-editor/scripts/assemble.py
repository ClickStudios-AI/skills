#!/usr/bin/env python3
"""Join scenes into one video, with captions, at the size each network shows.

Usage:
    python assemble.py plan.json           assemble and check the result
    python assemble.py plan.json --check   only check the plan, assemble nothing

The plan is a JSON file:
    {
      "format": "9:16",                  9:16, 1:1, 4:5 or 16:9
      "output": "final-video.mp4",
      "fit": "cover",                    cover (crop the excess) or contain (black bars)
      "caption_style": "standard",       standard (yellow, two thirds of the way down) or ad (capitals, centre)
      "speed": 1.2,                      1.0 changes nothing; 1.2 is 20% faster
      "tighten_pauses": true,            speed through silences longer than 0.3 s inside a scene
      "volume": "ad",                    ad (-9 LUFS), social (-14 LUFS) or original (untouched)
      "scenes": [{"file": "scene1.mp4", "start": 0.0, "end": 4.8, "focus": [0.3, 0.5]},
                 {"file": "scene1.mp4", "start": 4.8, "end": 8.0, "zoom": 1.3, "focus": [0.5, 0.3]},
                 {"file": "scene2.mp4", "start": 2.0, "end": 4.5, "cover": "screen.png", "zoom": [1.0, 1.1]}],
      "captions": [{"start": 0.2, "end": 2.4, "text": "Is your coffee bitter?", "y": 0.25}],
      "narration": [{"file": "voice1.mp3", "at": 0.3, "start": 0.0, "end": 4.1, "speed": 1.0}],
      "scene_sound": "duck",             duck (10 dB under the narration), keep or off
      "music": [{"file": "track.mp3", "from": 0.0, "to": 12.0, "start": 8.0, "level": -6, "duck": 12}],
      "ending": "ending-9x16.mp4"        the fixed ending of the brand, the same file in every video
    }

"start" and "end" of a scene are seconds inside its file. "speed" changes picture
and voice together and keeps the tone of the voice; a scene can carry its own.
"focus" is optional: where the subject is in that scene, as fractions of its width
and height, so that a crop to another shape keeps it in the picture (the middle
when left out). Caption times are seconds of the final video, after speed and
tightened pauses: run --check first to learn the final duration. "y" is optional:
where the middle of that one caption sits, as a fraction of the height counted
from the top, to move it off a face. "keep_pauses": true on a scene leaves its
silences as they are even with "tighten_pauses" on: a silent opening, where the
quiet is the hook. Delivers the video with captions, the video
without captions and an .srt file.

"zoom" is optional and costs nothing: 1.3 shows the same clip 30% closer, around "focus". List the
same file twice, the second part with a zoom, and one generated clip gives two framings: the picture
changes without a new generation. From 1.2 up it reads as another framing; under that it reads as a
jump. Two numbers, such as [1.0, 1.1], move slowly from the first to the second while the scene plays:
a slow push in, or out with [1.1, 1.0]. "cover" is optional too: a picture file (png, jpg, webp) or
another video that is shown in place of the picture of that scene while its sound goes on. It is how
the viewer sees what a line talks about: the voice keeps speaking and the picture goes to the screen,
the product or the result. Split the scene in parts and cover only the part where the line names the
thing. "zoom" and "focus" of a covered part apply to the cover, and a picture with a slow zoom is never
still. The "file" of a scene can also be a picture: it stays for "end" seconds (3 when left out), with
no sound, for a video carried by a narration.
The report lists the takes of the final video and warns when one framing stays longer than 6 seconds.

"narration" is optional: voice recorded or generated apart from the picture. "at" is the second of
the final video where the clip starts; "start" and "end" cut it inside its own file; "speed" speeds up a
slow AI voice and keeps its tone (picture untouched). Clips may not overlap. Every clip and the sound of
the scenes are brought to one loudness before they are mixed. "scene_sound" says what happens to the
sound of the scenes while the narration speaks: "duck" (the default with narration) lowers it 10 dB,
"keep" leaves it, "off" mutes the scenes from start to end.

"music" is optional: one track, or one block per mood, in order and without overlapping. "from" and "to"
are seconds of the final video (the whole video when left out); "start" is the second of the track where
it enters, to skip a long introduction. "level" is the music against the voice, in dB, where nobody speaks
(-6 by default); "duck" is how many dB it drops under every line of the narration and of the scenes (12 by
default), starting a quarter of a second before the voice and coming back after it. Music is added after
the speed-up, so its tempo never changes. The voice is levelled to "volume" first and the music goes under
it, so the music never ends up louder than the voice.

"ending" is optional: a finished video that closes every video of the brand. It enters after the last
scene, whole, at its own speed and with its own pauses, even when the plan speeds up or tightens the rest
or mutes the scenes. Its sound is brought to the loudness of the scenes (untouched with "volume":
"original"). Music with no "to" stops where the ending starts, and captions, narration and music may not
run into it: it is a finished piece. Make one file for each format, so no text is cropped.
Needs ffmpeg and ffprobe. Uses only the
standard library of Python 3.9 or newer.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

# Short side of 1080 px: what Reels, TikTok and Shorts show without scaling down.
SIZES = {'9:16': (1080, 1920), '1:1': (1080, 1080), '4:5': (1080, 1350), '16:9': (1920, 1080)}
# 60 frames a second, every piece cut to a whole number of frames: picture and sound
# stay together to the end, and a 24 fps scene sped up by 20% keeps every frame.
FPS = 60
AUDIO_HZ = 48000
SAMPLES_PER_FRAME = AUDIO_HZ // FPS
FADE_IN, FADE_OUT = 0.025, 0.06   # seconds of sound fade where two takes meet, so the join does not click
TOLERANCE = 0.1                   # accepted gap between the planned and the delivered duration, in seconds
MAX_LINES = 2
PICTURES = ('.png', '.jpg', '.jpeg', '.webp')
PICTURE_SECONDS = 3.0             # how long a picture stays when the plan does not say
ZOOM_MAX = 1.6                    # closer than this, a generated clip turns soft
ZOOM_NEW_FRAMING = 1.2            # from here up a closer cut reads as another framing, under it as a jump
LONG_TAKE = 6.0                   # one framing for longer than this reads as a still video
# Letters near 3% of the height (standard) and 4.5% (ad): readable on a phone without hiding the face.
# The standard caption ends at 70% of the height, clear of the app buttons and inside a 4:5 crop.
STYLES = {
    'standard': dict(size=0.030, colour='&H0000FFFF', align=2, margin=0.30, capitals=False, per_line=28),
    'ad': dict(size=0.045, colour='&H00FFFFFF', align=5, margin=0.0, capitals=True, per_line=16),
}
# Outside this range an older ffmpeg cannot change the tempo in one step and the result is unusable anyway.
SPEED_MIN, SPEED_MAX = 0.5, 2.0
# Above 30% speech starts to blur and gestures look like a cartoon: warn so that someone listens.
SPEED_WARNING = 1.3
# Loudness targets in LUFS. Ads that hold attention on a phone speaker sit near -9; -14 is where
# most platforms level music and long videos. The true peak stays at or under -1 dBTP in the delivered file.
VOLUMES = {'ad': -9.0, 'social': -14.0, 'original': None}
PEAK_CEILING = -1.0
LOUDNESS_TOLERANCE = 0.5
# A voice only gets louder up to a point. Past it, each decibel of gain raises the room and the breaths and
# not the voice: stop when a decibel of gain gives less than MIN_RETURN of loudness, and never push more than
# MAX_PUSH past the plain difference between the sound and the target.
LEVEL_TRIES = 12
MAX_STEP = 4.0
MAX_PUSH = 12.0
MIN_RETURN = 0.2
# A pause is sound more than 34 dB under the loudest moment of the scene for more than 0.3 s.
PAUSE_MIN = 0.3
PAUSE_DROP = 34.0
PAUSE_KEEP = 0.1                  # natural silence left on each side of a tightened pause
EDGE = 0.05                       # silence this close to the start or the end of a scene touches it
# Captions of a tall video stay inside what a 4:5 feed crop still shows, clear of the app buttons.
CAPTION_TOP, CAPTION_BOTTOM = 0.17, 0.80
PAUSE_FACTOR = 3.5                # a pause is sped up, never cut out: a cut makes hands and objects jump
# Mixing narration and music. Every voice (the scenes and each narration clip) is brought to VOICE_REF before
# mixing, so a clip generated quietly does not disappear under the scenes. The whole mix is levelled afterwards.
VOICE_REF = -18.0
MAX_GAIN = 30.0                   # never more than this to bring one source to VOICE_REF
SCENE_SOUNDS = ('duck', 'keep', 'off')
SCENE_UNDER = 10.0                # dB the sound of the scenes drops while the narration speaks ("duck")
MUSIC_LEVEL = -6.0                # music against the voice where nobody speaks, in dB
MUSIC_DUCK = 12.0                 # dB the music drops under the voice: 12 to 18 is the studio range
LEVEL_RANGE, DUCK_RANGE = (-30.0, 6.0), (0.0, 30.0)
DUCK_LEAD, DUCK_RELEASE = 0.25, 0.4
# The music ducks under voice, not under the hum of the room: a stretch counts as voice when it is within
# VOICE_DROP of the loudest moment. Generated scenes often carry room sound 25 to 35 dB under it.
VOICE_DROP = 20.0   # the music starts going down before the voice and comes back after it
MUSIC_FADE_IN, MUSIC_FADE_OUT = 0.05, 0.4
NARRATION_FADE = 0.01, 0.03       # in and out of each narration clip, so it does not click
CUT_TOLERANCE = 0.1               # a music change this close to a cut lands on the cut


class PlanError(ValueError):
    """The plan has a problem the person or the assistant must fix."""


def size(fmt):
    if fmt not in SIZES:
        raise PlanError('Format "%s" does not exist. Use one of: %s.' % (fmt, ', '.join(SIZES)))
    return SIZES[fmt]


def letters(text):
    """Room the text takes on a line: a wide letter (Chinese, Japanese, Korean) counts as two, a mark
    that sits on another letter counts as none."""
    return sum(0 if unicodedata.category(c)[0] == 'M' else 2 if unicodedata.east_asian_width(c) in 'WF' else 1
               for c in text)


def wrap(text, per_line):
    """Split the text into lines of up to `per_line` letters, never inside a word.

    A run with no space in it that is longer than a whole line, as in Chinese, Japanese or Thai, is cut
    where the line ends, never between a letter and its mark."""
    lines, current = [], ''
    for word in text.split():
        if current and letters(current) + 1 + letters(word) > per_line:
            lines.append(current)
            current = ''
        while letters(word) > per_line:                       # no spaces to break at: fill the line and go on
            room = per_line - (letters(current) + 1 if current else 0)
            cut = 0
            while cut < len(word) and letters(word[:cut + 1]) <= room:
                cut += 1
            while 0 < cut < len(word) and unicodedata.category(word[cut])[0] == 'M':
                cut -= 1
            if cut == 0 and not current:
                cut = 1                                       # one letter wider than the line still has to go somewhere
            if cut:
                lines.append((current + ' ' + word[:cut]).strip())
                word = word[cut:]
            else:
                lines.append(current)
            current = ''
        current = (current + ' ' + word).strip()
    if current:
        lines.append(current)
    return lines


def speed(plan, scene):
    """How many times faster the scene plays. The scene's own value wins over the video's."""
    return scene.get('speed', plan.get('speed', 1.0))


def pieces(plan, pauses=None):
    """Cut the scenes into the pieces that are joined: (file, start, end, speed, scene number).

    `pauses` maps a scene number to its silences, as (start, end) in seconds of the file.
    Each silence keeps a little natural quiet on both sides and plays its middle fast."""
    out = []
    for n, scene in enumerate(plan['scenes']):
        v, cursor = speed(plan, scene), scene['start']
        for begin, finish in (pauses or {}).get(n, []):
            fast_from, fast_to = begin + PAUSE_KEEP, finish - PAUSE_KEEP
            if fast_to - fast_from < 0.05 or fast_from <= cursor:
                continue
            factor = max(PAUSE_FACTOR, (fast_to - fast_from) / (PAUSE_MIN - 2 * PAUSE_KEEP))
            out.append(dict(file=scene['file'], start=cursor, end=fast_from, speed=v, scene=n, pause=False))
            out.append(dict(file=scene['file'], start=fast_from, end=fast_to, speed=v * factor, scene=n, pause=True))
            cursor = fast_to
        out.append(dict(file=scene['file'], start=cursor, end=scene['end'], speed=v, scene=n, pause=False))
    return out


def frames(piece):
    """Whole frames the piece takes in the final video. Never less than one, or the join breaks."""
    return max(1, round((piece['end'] - piece['start']) / piece['speed'] * FPS))


def total_duration(plan, pauses=None):
    return sum(frames(p) for p in pieces(plan, pauses)) / FPS


def number(value, what):
    """The value as a number, or a PlanError that names what is wrong in the plan."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PlanError('%s must be a number of seconds, such as 4.8.' % what)
    return value


def focus(scene):
    """Where the subject of the scene is, as fractions of its width and height. The middle when not said."""
    point = scene.get('focus', [0.5, 0.5])
    if (not isinstance(point, (list, tuple)) or len(point) != 2
            or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1 for v in point)):
        raise PlanError('"focus" must be two numbers from 0 to 1, such as [0.3, 0.5]: where the subject is, '
                        'counted from the left and from the top.')
    return point


def zoom(scene):
    """How close the scene is shown, at its start and at its end. (1.0, 1.0) when not said."""
    z = scene.get('zoom', 1.0)
    pair = list(z) if isinstance(z, (list, tuple)) else [z, z]
    if (len(pair) != 2 or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not 1.0 <= v <= ZOOM_MAX
                              for v in pair)):
        raise PlanError('"zoom" must be a number from 1.0 to %.1f, such as 1.3 (30%% closer), or two of them, '
                        'such as [1.0, 1.1], for a slow move from the first to the second.' % ZOOM_MAX)
    return float(pair[0]), float(pair[1])


def is_picture(file):
    return str(file).lower().endswith(PICTURES)


def takes(plan, pauses=None):
    """The framings of the final video, in order: (start, end, first scene number), in seconds of the final video.

    Two scenes in a row that continue the same file at the same zoom are one framing to the viewer."""
    out, cursor, parts = [], 0.0, pieces(plan, pauses)
    for n, scene in enumerate(plan['scenes']):
        length = sum(frames(p) for p in parts if p['scene'] == n) / FPS
        before = plan['scenes'][n - 1] if n else None
        same = (before is not None and before['file'] == scene['file'] and not is_picture(scene['file'])
                and not before.get('cover') and not scene.get('cover')
                and abs(before['end'] - scene['start']) < 0.05 and zoom(before) == zoom(scene)
                and zoom(scene)[0] == zoom(scene)[1] and focus(before) == focus(scene))
        if same:
            out[-1][1] = cursor + length
        else:
            out.append([cursor, cursor + length, n + 1])
        cursor += length
    return [(round(a, 2), round(b, 2), n) for a, b, n in out]


def add_ending(plan):
    """Turn "ending" into the last scene, played exactly as the file is. The plan may give the name alone."""
    ending = plan.get('ending')
    if ending is None:
        return
    if isinstance(ending, dict):
        ending = ending.get('file')
    if not isinstance(ending, str) or not ending.strip():
        raise PlanError('"ending" must be the name of a video file, such as "ending-9x16.mp4".')
    if is_picture(ending):
        raise PlanError('"ending" must be a video. Assemble the picture into a short video first, with its own plan.')
    if not plan.get('scenes'):
        raise PlanError('The plan has no scenes.')
    plan['scenes'].append(dict(file=ending, speed=1.0, keep_pauses=True, ending=True))


def ending_seconds(plan):
    """How long the fixed ending lasts in the final video. Zero when there is none."""
    last = plan['scenes'][-1]
    if not last.get('ending'):
        return 0.0
    return frames(dict(start=last['start'], end=last['end'], speed=1.0)) / FPS


def check(plan, probes, pauses=None, sounds=None):
    """Return the list of warnings. Raise PlanError at the first problem that prevents assembling.

    `sounds` maps the files of the narration and of the music to what probe_sound found."""
    warnings = []
    width, height = size(plan.get('format', '9:16'))
    if plan.get('fit', 'cover') not in ('cover', 'contain'):
        raise PlanError('"fit" must be "cover" or "contain".')
    style = plan.get('caption_style', 'standard')
    if style not in STYLES:
        raise PlanError('"caption_style" must be one of: %s.' % ', '.join(STYLES))
    if plan.get('volume', 'ad') not in VOLUMES:
        raise PlanError('"volume" must be one of: %s.' % ', '.join(VOLUMES))
    scenes = plan.get('scenes') or []
    if not scenes:
        raise PlanError('The plan has no scenes.')
    for n, scene in enumerate(scenes, 1):
        probe = probes.get(scene.get('file'))
        if probe is None:
            raise PlanError('%s: file "%s" was not found.' % (
                'The ending' if scene.get('ending') else 'Scene %d' % n, scene.get('file')))
        scene.setdefault('start', 0.0)
        scene.setdefault('end', scene['start'] + PICTURE_SECONDS if probe.get('picture') else probe['duration'])
        number(scene['start'], 'Scene %d: "start"' % n)
        number(scene['end'], 'Scene %d: "end"' % n)
        focus(scene)
        if scene.get('cover') is not None:
            shown = probes.get(scene['cover'])
            if shown is None:
                raise PlanError('Scene %d: the cover "%s" was not found, or is not a picture or a video.'
                                % (n, scene['cover']))
            if shown['duration'] + TOLERANCE < scene['end'] - scene['start']:
                raise PlanError('Scene %d: the cover lasts %.2f s and has to hide %.2f s. Cover a shorter part.'
                                % (n, shown['duration'], scene['end'] - scene['start']))
        else:
            shown = probe
        near, far = sorted(zoom(scene))
        if near == far and 1.0 < far < ZOOM_NEW_FRAMING:
            warnings.append('Scene %d: a zoom of %.2f is too little to read as another framing. Use %.1f or more, '
                            'or two numbers for a slow move.' % (n, far, ZOOM_NEW_FRAMING))
        if far > 1.0 and min(shown['width'], shown['height']) / far < min(width, height) * 0.3:
            warnings.append('Scene %d: zoom %.2f on a small picture (%dx%d) may look soft. Open a frame.'
                            % (n, far, shown['width'], shown['height']))
        if not 0 <= scene['start'] < scene['end']:
            raise PlanError('Scene %d: "start" must be smaller than "end".' % n)
        if scene['end'] > probe['duration'] + TOLERANCE:
            raise PlanError('Scene %d: "end" (%.2f s) is past the end of the file (%.2f s).'
                            % (n, scene['end'], probe['duration']))
        scene['end'] = min(scene['end'], probe['duration'])
        v = speed(plan, scene)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not SPEED_MIN <= v <= SPEED_MAX:
            raise PlanError('Scene %d: "speed" must be a number from %.1f to %.1f (1.2 is 20%% faster).'
                            % (n, SPEED_MIN, SPEED_MAX))
        if v > SPEED_WARNING:
            warnings.append('Scene %d is %d%% faster: listen for blurred words and rushed gestures.'
                            % (n, round((v - 1) * 100)))
        if not probe['has_audio'] and not probe.get('picture') and not plan.get('narration') and not plan.get('music'):
            warnings.append('Scene %d has no sound: it went in silent.' % n)
        if scene.get('ending') and abs(probe['width'] / probe['height'] - width / height) > 0.02:
            warnings.append('The ending has another shape (%dx%d): its text may be cropped. Make one ending for '
                            'each format.' % (probe['width'], probe['height']))
        elif abs(probe['width'] / probe['height'] - width / height) > 0.02:
            how = 'cropped at the edges' if plan.get('fit', 'cover') == 'cover' else 'with black bars'
            warnings.append('Scene %d has another shape (%dx%d): it went in %s. Check the framing.'
                            % (n, probe['width'], probe['height'], how))
        if min(probe['width'], probe['height']) < min(width, height) * 0.6:
            warnings.append('Scene %d was generated small (%dx%d) and was enlarged.'
                            % (n, probe['width'], probe['height']))
    for a, b, n in takes(plan, pauses):
        if b - a > LONG_TAKE and not scenes[n - 1].get('ending'):   # the ending has cuts of its own
            warnings.append('From %.1f to %.1f s (scene %d) the picture stays %.1f s in one framing. Split it: '
                            'list the same file again from the middle with "zoom": 1.3, or cover part of it '
                            'with a picture of what is being said. Neither spends credits.' % (a, b, n, b - a))
    # Captions, narration and music belong to the story: they stop where the fixed ending starts.
    total = total_duration(plan, pauses) - ending_seconds(plan)
    finish = 'the end of the video' if not ending_seconds(plan) else 'the start of the ending'
    previous = 0.0
    per_line = STYLES[style]['per_line']
    for n, cap in enumerate(plan.get('captions') or [], 1):
        if not isinstance(cap, dict) or not isinstance(cap.get('text'), str) or not cap['text'].strip():
            raise PlanError('Caption %d is empty.' % n)
        number(cap.get('start'), 'Caption %d: "start"' % n)
        number(cap.get('end'), 'Caption %d: "end"' % n)
        if 'y' in cap:
            y = cap['y']
            if isinstance(y, bool) or not isinstance(y, (int, float)) or not 0.05 <= y <= 0.95:
                raise PlanError('Caption %d: "y" must be a number from 0.05 to 0.95: where the middle of the '
                                'caption sits, counted from the top.' % n)
            if height > width * 1.5 and not CAPTION_TOP <= y <= CAPTION_BOTTOM:
                warnings.append('Caption %d sits at %d%% of the height, outside what a 4:5 feed crop shows '
                                '(%d%% to %d%%).' % (n, round(y * 100), CAPTION_TOP * 100, CAPTION_BOTTOM * 100))
        if not 0 <= cap['start'] < cap['end']:
            raise PlanError('Caption %d: "start" must be smaller than "end".' % n)
        if cap['start'] < previous - 0.001:
            raise PlanError('Caption %d starts before the previous one ends.' % n)
        if cap['end'] > total + TOLERANCE:
            raise PlanError('Caption %d ends at %.2f s, after %s (%.2f s).'
                            % (n, cap['end'], finish, total))
        if len(wrap(cap['text'], per_line)) > MAX_LINES:
            warnings.append('Caption %d takes more than %d lines: split it in two captions.' % (n, MAX_LINES))
        previous = cap['end']
    if sounds is not None:                                     # once the final length is known
        warnings += check_narration(plan, sounds, total)
        warnings += check_music(plan, sounds, total, cuts(plan, pauses))
    return warnings


def narration(plan):
    return plan.get('narration') or []


def music(plan):
    """The music blocks as a list: a single track may be written as one object."""
    blocks = plan.get('music') or []
    return [blocks] if isinstance(blocks, dict) else blocks


def scene_sound(plan):
    return plan.get('scene_sound', 'duck' if narration(plan) else 'keep')


def _sound_file(item, sounds, what):
    if not isinstance(item, dict):
        raise PlanError('%s must be an object with "file".' % what)
    found = sounds.get(item.get('file'))
    if found is None:
        raise PlanError('%s: file "%s" was not found.' % (what, item.get('file')))
    if not found['has_audio']:
        raise PlanError('%s: file "%s" has no sound.' % (what, item.get('file')))
    return found


def check_narration(plan, sounds, total):
    """Check the narration clips and fill in their defaults. Returns warnings."""
    clips = plan.get('narration')
    if clips is None:
        if 'scene_sound' in plan and plan['scene_sound'] not in SCENE_SOUNDS:
            raise PlanError('"scene_sound" must be one of: %s.' % ', '.join(SCENE_SOUNDS))
        return []
    if not isinstance(clips, list):
        raise PlanError('"narration" must be a list of clips, such as [{"file": "voice.mp3", "at": 0.3}].')
    if scene_sound(plan) not in SCENE_SOUNDS:
        raise PlanError('"scene_sound" must be one of: %s.' % ', '.join(SCENE_SOUNDS))
    warnings, previous = [], 0.0
    for n, clip in enumerate(clips, 1):
        what = 'Narration %d' % n
        found = _sound_file(clip, sounds, what)
        number(clip.get('at'), '%s: "at"' % what)
        clip.setdefault('start', 0.0)
        clip.setdefault('end', found['duration'])
        clip.setdefault('speed', 1.0)
        number(clip['start'], '%s: "start"' % what)
        number(clip['end'], '%s: "end"' % what)
        if not 0 <= clip['start'] < clip['end']:
            raise PlanError('%s: "start" must be smaller than "end".' % what)
        if clip['end'] > found['duration'] + TOLERANCE:
            raise PlanError('%s: "end" (%.2f s) is past the end of the file (%.2f s).'
                            % (what, clip['end'], found['duration']))
        clip['end'] = min(clip['end'], found['duration'])
        v = clip['speed']
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not SPEED_MIN <= v <= SPEED_MAX:
            raise PlanError('%s: "speed" must be a number from %.1f to %.1f.' % (what, SPEED_MIN, SPEED_MAX))
        if v > SPEED_WARNING:
            warnings.append('%s is %d%% faster: listen for blurred words.' % (what, round((v - 1) * 100)))
        if clip['at'] < 0:
            raise PlanError('%s: "at" must be 0 or more.' % what)
        if clip['at'] < previous - 0.001:
            raise PlanError('%s starts at %.2f s, before the previous clip ends (%.2f s). Two voices of the '
                            'narration never speak at once: move "at" or cut the previous clip with "end".'
                            % (what, clip['at'], previous))
        finish = clip['at'] + (clip['end'] - clip['start']) / v
        if finish > total + TOLERANCE:
            raise PlanError('%s ends at %.2f s, after the end of the scenes (%.2f s). Cut it with "end", move it '
                            'earlier or make the last scene longer.' % (what, finish, total))
        previous = finish
    return warnings


def check_music(plan, sounds, total, cut_times):
    """Check the music blocks and fill in their defaults. Returns warnings."""
    if plan.get('music') is None:
        return []
    blocks = music(plan)
    if not isinstance(blocks, list) or not blocks:
        raise PlanError('"music" must be a track, such as {"file": "track.mp3"}, or a list of blocks.')
    warnings, previous = [], 0.0
    for n, block in enumerate(blocks, 1):
        what = 'Music %d' % n
        found = _sound_file(block, sounds, what)
        # "from" and "to" left out follow the video, whose length changes when pauses are tightened:
        # the values in use are kept apart, and the plan keeps what the person wrote.
        block['_from'] = block.get('from', previous)
        block['_to'] = block.get('to', total if n == len(blocks) else None)
        if block['_to'] is None:
            raise PlanError('%s: "to" is missing. Every block but the last says where it ends.' % what)
        block.setdefault('start', 0.0)
        block.setdefault('level', MUSIC_LEVEL)
        block.setdefault('duck', MUSIC_DUCK)
        for key in ('_from', '_to', 'start', 'level', 'duck'):
            number(block[key], '%s: "%s"' % (what, key.strip('_')))
        if not 0 <= block['_from'] < block['_to']:
            raise PlanError('%s: "from" must be smaller than "to".' % what)
        if block['_from'] < previous - 0.001:
            raise PlanError('%s starts at %.2f s, before the previous block ends (%.2f s).'
                            % (what, block['_from'], previous))
        if block['_to'] > total + TOLERANCE:
            raise PlanError('%s ends at %.2f s, after the end of the scenes (%.2f s).' % (what, block['_to'], total))
        block['_to'] = min(block['_to'], total)
        if not 0 <= block['start'] < found['duration']:
            raise PlanError('%s: "start" must be a second inside the track (0 to %.2f).' % (what, found['duration']))
        if not LEVEL_RANGE[0] <= block['level'] <= LEVEL_RANGE[1]:
            raise PlanError('%s: "level" must be from %d to %d dB against the voice.' % ((what,) + LEVEL_RANGE))
        if not DUCK_RANGE[0] <= block['duck'] <= DUCK_RANGE[1]:
            raise PlanError('%s: "duck" must be from %d to %d dB.' % ((what,) + DUCK_RANGE))
        if block['duck'] < 10:
            warnings.append('%s drops only %d dB under the voice: listen that every word is clear.'
                            % (what, block['duck']))
        room = found['duration'] - block['start']
        if room < block['_to'] - block['_from'] - 0.05:
            warnings.append('%s: the track ends %.2f s into the video, %.2f s before the block. The rest of '
                            'the block has no music: enter earlier in the track ("start") or end the block there.'
                            % (what, block['_from'] + room, block['_to'] - block['_from'] - room))
        for edge, key in ((block['_from'], 'from'), (block['_to'], 'to')):
            if 0.05 < edge < total - 0.05 and cut_times and min(abs(edge - c) for c in cut_times) > CUT_TOLERANCE:
                near = min(cut_times, key=lambda c: abs(edge - c))
                warnings.append('%s: "%s" at %.2f s is not on a cut. A change of music lands on a picture cut: '
                                'the nearest is at %.2f s.' % (what, key, edge, near))
        previous = block['_to']
    return warnings


def cuts(plan, pauses=None):
    """Seconds of the final video where one scene gives way to the next."""
    times, count, parts = [], 0, pieces(plan, pauses)
    for i, piece in enumerate(parts[:-1]):
        count += frames(piece)
        if parts[i + 1]['scene'] != piece['scene']:
            times.append(count / FPS)
    return times


def _clock(seconds, separator):
    ms = int(round(seconds * 1000))
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    secs, ms = divmod(ms, 1000)
    return '%02d:%02d:%02d%s%03d' % (hours, minutes, secs, separator, ms)


def srt(captions):
    blocks = []
    for n, cap in enumerate(captions, 1):
        blocks.append('%d\n%s --> %s\n%s\n' % (n, _clock(cap['start'], ','), _clock(cap['end'], ','),
                                               cap['text'].strip()))
    return '\n'.join(blocks)


def ass(captions, width, height, style='standard'):
    """Captions in the studio standard: bold, sans serif, thin black outline, no box behind."""
    e = STYLES[style]
    letter = round(height * e['size'])
    header = (
        '[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 2\n\n'
        '[V4+ Styles]\n'
        'Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, '
        'Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n'
        'Style: Caption,Arial,%d,%s,&H00000000,&H00000000,-1,1,%d,0,%d,%d,%d,%d\n\n'
        '[Events]\nFormat: Layer, Start, End, Style, Text\n'
    ) % (width, height, letter, e['colour'], max(2, round(letter * 0.08)), e['align'],
         round(width * 0.2), round(width * 0.2), round(height * e['margin']))
    lines = []
    for cap in captions:
        text = cap['text'].strip()
        if e['capitals']:
            text = text.upper()
        text = '\\N'.join(wrap(text.replace('{', '(').replace('}', ')'), e['per_line']))
        if 'y' in cap:                                        # this caption only, moved off a face or a card
            text = '{\\an5\\pos(%d,%d)}' % (width // 2, round(height * cap['y'])) + text
        begin, finish = _clock(cap['start'], '.')[1:-1], _clock(cap['end'], '.')[1:-1]
        lines.append('Dialogue: 0,%s,%s,Caption,%s' % (begin, finish, text))
    return header + '\n'.join(lines) + '\n'


def _tempo(factor):
    """atempo filters for any factor. Each step stays within 0.5 to 2.0, which every ffmpeg accepts."""
    steps = []
    while factor > 2.0:
        steps.append(2.0)
        factor /= 2.0
    if abs(factor - 1.0) > 1e-6:
        steps.append(factor)
    return ''.join(',atempo=%.4f' % s for s in steps)


def command(plan, probes, output, ass_file=None, pauses=None, sound=None):
    """ffmpeg arguments. `ass_file` is a bare name in the working folder.

    Without `sound`, the result carries the joined sound uncompressed, ready to be levelled.
    With `sound` (a finished audio file), only the picture is built and that file is copied in."""
    width, height = size(plan.get('format', '9:16'))

    def fit(scene, piece):
        x, y = focus(scene)
        z0, z1 = zoom(scene)
        if plan.get('fit', 'cover') != 'cover':
            whole = 'scale=%d:%d:force_original_aspect_ratio=decrease:flags=lanczos,pad=%d:%d:(ow-iw)/2:(oh-ih)/2' % (
                width, height, width, height)
        else:
            whole = 'scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d' % (
                width, height, width, height)
            if (x, y) != (0.5, 0.5):                          # keep the subject in the picture, as far as the edge allows
                whole += ':clip(iw*%.4f-%d\\,0\\,iw-%d):clip(ih*%.4f-%d\\,0\\,ih-%d)' % (
                    x, width // 2, width, y, height // 2, height)
        if z0 == z1 == 1.0:
            return whole
        # Closer on the same clip: enlarge and keep the window around the subject. A piece of a scene that was
        # split at a pause takes its share of a slow move, so the move never restarts.
        span = (scene['end'] - scene['start']) or 1.0
        a = z0 + (z1 - z0) * (piece['start'] - scene['start']) / span
        b = z0 + (z1 - z0) * (piece['end'] - scene['start']) / span
        seconds = frames(piece) / FPS
        if abs(a - b) < 0.001:
            grow = 'scale=%d:%d:flags=lanczos' % (2 * round(width * a / 2), 2 * round(height * a / 2))
        else:
            factor = '(%.4f+(%.4f)*min(t/%.4f\\,1))' % (a, b - a, seconds)
            grow = "scale=w='2*trunc(%d*%s/2)':h='2*trunc(%d*%s/2)':eval=frame:flags=bilinear" % (
                width, factor, height, factor)
        return whole + ',%s,crop=%d:%d:(iw-%d)*%.4f:(ih-%d)*%.4f' % (grow, width, height, width, x, height, y)

    parts = pieces(plan, pauses)
    args, filters, joined = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y'], [], ''
    inputs = 0

    def add(file, seconds):
        """One more input for ffmpeg. A picture is held for as long as it is needed."""
        nonlocal inputs
        if probes[file].get('picture'):
            args.extend(['-loop', '1', '-framerate', str(FPS), '-t', '%.3f' % (seconds + 0.5)])
        args.extend(['-i', str(file)])
        inputs += 1
        return inputs - 1

    for i, piece in enumerate(parts):
        scene = plan['scenes'][piece['scene']]
        own = add(piece['file'], piece['end'])
        seen, seen_from = own, piece['start']
        if scene.get('cover'):                                # the sound goes on, the picture shows something else
            seen_from = piece['start'] - scene['start']
            seen = add(scene['cover'], seen_from + piece['end'] - piece['start'])
        n, v = frames(piece), piece['speed']
        # Picture and voice change speed together, so the mouth stays in time. atempo keeps the tone of the voice.
        step = 'setpts=PTS-STARTPTS' if v == 1 else 'setpts=(PTS-STARTPTS)/%.4f' % v
        filters.append('[%d:v]trim=start=%.3f:end=%.3f,%s,%s,setsar=1,fps=%d,tpad=stop_mode=clone:stop_duration=0.2,'
                       'trim=end_frame=%d,setpts=PTS-STARTPTS,format=yuv420p[v%d]'
                       % (seen, seen_from, seen_from + piece['end'] - piece['start'], step, fit(scene, piece), FPS, n, i))
        joined += '[v%d]' % i
        if sound:
            continue
        samples = n * SAMPLES_PER_FRAME
        if probes[piece['file']]['has_audio']:
            source = '[%d:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS%s,aresample=%d,' \
                     'aformat=channel_layouts=stereo,apad,atrim=end_sample=%d' % (
                         own, piece['start'], piece['end'], _tempo(v), AUDIO_HZ, samples)
        else:
            source = 'anullsrc=r=%d:cl=stereo,atrim=end_sample=%d' % (AUDIO_HZ, samples)
        # Fade only where two different takes meet. Pieces of the same scene continue each other.
        if i == 0 or parts[i - 1]['scene'] != piece['scene']:
            source += ',afade=t=in:d=%.3f' % FADE_IN
        if i == len(parts) - 1 or parts[i + 1]['scene'] != piece['scene']:
            source += ',afade=t=out:st=%.3f:d=%.3f' % (max(0.0, n / FPS - FADE_OUT), FADE_OUT)
        filters.append('%s[a%d]' % (source, i))
        joined += '[a%d]' % i
    video = '[vj]'
    if sound:
        filters.append('%sconcat=n=%d:v=1:a=0[vj]' % (joined, len(parts)))
    else:
        filters.append('%sconcat=n=%d:v=1:a=1[vj][aj]' % (joined, len(parts)))
    if ass_file:
        filters.append('[vj]subtitles=%s[vl]' % ass_file)
        video = '[vl]'
    picture = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
    if sound:
        args += ['-i', str(sound), '-filter_complex', ';'.join(filters), '-map', video,
                 '-map', '%d:a' % inputs] + picture + ['-c:a', 'copy', '-movflags', '+faststart', str(output)]
    else:
        args += ['-filter_complex', ';'.join(filters), '-map', video, '-map', '[aj]'] + picture + [
            '-c:a', 'pcm_s16le', str(output)]
    return args


def probe(file):
    """Duration, size and whether it has sound. None when the file is missing or is not a video."""
    if not Path(file).is_file():
        return None
    r = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams',
                        str(file)], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    data = json.loads(r.stdout)
    videos = [s for s in data.get('streams', []) if s.get('codec_type') == 'video']
    if not videos:
        return None
    wide, tall = int(videos[0]['width']), int(videos[0]['height'])
    turn = [side.get('rotation') for side in videos[0].get('side_data_list', []) if 'rotation' in side]
    turn = turn[0] if turn else (videos[0].get('tags') or {}).get('rotate', 0)
    try:
        if abs(int(float(turn))) % 180 == 90:                 # a phone video stored lying down: ffmpeg turns it upright
            wide, tall = tall, wide
    except (TypeError, ValueError):
        pass
    if is_picture(file):                                      # a picture lasts as long as the plan says
        return dict(duration=3600.0, width=wide, height=tall, has_audio=False, picture=True)
    return dict(duration=float(data['format']['duration']), width=wide, height=tall,
                has_audio=any(s.get('codec_type') == 'audio' for s in data['streams']))


def probe_sound(file):
    """Duration and whether it has sound, for a narration clip or a music track. None when missing."""
    if not Path(file).is_file():
        return None
    r = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams',
                        str(file)], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    data = json.loads(r.stdout)
    try:
        duration = float(data['format']['duration'])
    except (KeyError, ValueError):
        return None
    return dict(duration=duration, has_audio=any(s.get('codec_type') == 'audio' for s in data.get('streams', [])))


def has_filter(name):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True)
    return any(line.split()[1:2] == [name] for line in r.stdout.splitlines())


def silences(file, start, end, drop=PAUSE_DROP):
    """Every stretch more than `drop` dB under the loudest moment inside start..end, as (start, end) in
    seconds counted from `start`."""
    span = ['-ss', '%.3f' % start, '-t', '%.3f' % (end - start), '-i', str(file), '-vn']
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats'] + span + ['-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True)
    peak = re.search(r'max_volume: (-?[\d.]+) dB', r.stderr)
    if not peak or float(peak.group(1)) < -60:
        return []
    noise = float(peak.group(1)) - drop
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats'] + span + [
        '-af', 'silencedetect=noise=%.1fdB:d=%.2f' % (noise, EDGE), '-f', 'null', '-'],
        capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', r.stderr)]
    ends = [float(x) for x in re.findall(r'silence_end: (-?[\d.]+)', r.stderr)]
    ends += [end - start] * (len(starts) - len(ends))        # still silent when the scene ends
    return [(max(0.0, begin), min(end - start, finish)) for begin, finish in zip(starts, ends)]


def inner_pauses(found, start, end):
    """Silences longer than PAUSE_MIN strictly inside the scene, as (start, end) in seconds of the file.

    Silence that touches the start or the end of the scene is trimmed with "start" and "end", not sped up."""
    return [(round(start + begin, 3), round(start + finish, 3)) for begin, finish in found
            if finish - begin > PAUSE_MIN and begin > EDGE and finish < (end - start) - EDGE]


def edge_silence(found, start, end):
    """Seconds of silence at the very start and at the very end of the scene."""
    lead = max([finish for begin, finish in found if begin <= EDGE], default=0.0)
    tail = max([(end - start) - begin for begin, finish in found if finish >= (end - start) - EDGE], default=0.0)
    return round(lead, 3), round(tail, 3)


def find_pauses(file, start, end):
    """Silences longer than PAUSE_MIN strictly inside start..end, as (start, end) in seconds of the file."""
    return inner_pauses(silences(file, start, end), start, end)


def join_notes(plan, edges):
    """Warnings for dead time the pause tightening cannot reach: where two scenes meet and where the video starts.

    `edges` maps a scene number to its (silence at the start, silence at the end), in seconds of the file."""
    notes, scenes = [], plan['scenes']
    lead = edges.get(0, (0.0, 0.0))[0]
    if lead / speed(plan, scenes[0]) > PAUSE_MIN:
        notes.append('The video starts with %.2f s before the first sound. Unless the picture needs that time, '
                     'set "start" of scene 1 near %.2f.' % (lead / speed(plan, scenes[0]),
                                                           scenes[0]['start'] + lead - EDGE))
    for n in range(len(scenes) - 1):
        tail, lead = edges.get(n, (0.0, 0.0))[1], edges.get(n + 1, (0.0, 0.0))[0]
        gap = tail / speed(plan, scenes[n]) + lead / speed(plan, scenes[n + 1])
        if gap > PAUSE_MIN:
            notes.append('%.2f s with no sound where scenes %d and %d meet (%.2f s at the end of scene %d, %.2f s '
                         'at the start of scene %d, in seconds of the files). Tightening does not reach the edges '
                         'of a scene: unless the picture needs that time, set "end" of scene %d near %.2f and '
                         '"start" of scene %d near %.2f.'
                         % (gap, n + 1, n + 2, tail, n + 1, lead, n + 2, n + 1, scenes[n]['end'] - tail + PAUSE_KEEP,
                            n + 2, scenes[n + 1]['start'] + max(0.0, lead - EDGE)))
    return notes


def measure(file, start=None, duration=None):
    """Integrated loudness in LUFS and true peak in dBTP of a file, or of `duration` seconds of it from
    `start`. None when it is silent."""
    span = [] if start is None else ['-ss', '%.3f' % start, '-t', '%.3f' % duration]
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats'] + span + ['-i', str(file), '-vn',
                        '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    summary = r.stderr[r.stderr.rfind('Summary:'):]
    loud = re.search(r'I:\s+(-?[\d.]+) LUFS', summary)
    peak = re.search(r'Peak:\s+(-?[\d.]+) dBFS', summary)
    if not loud or not peak or float(loud.group(1)) < -60:
        return None
    return float(loud.group(1)), float(peak.group(1))


def voiced(found, length):
    """The stretches with sound between the silences `found`, as (start, end) within 0..length."""
    out, cursor = [], 0.0
    for begin, finish in sorted(found):
        if begin - cursor > 0.05:
            out.append((round(cursor, 3), round(begin, 3)))
        cursor = max(cursor, finish)
    if length - cursor > 0.05:
        out.append((round(cursor, 3), round(length, 3)))
    return out


def speech(file, start, end):
    """Stretches with voice inside start..end, counted from `start`: within VOICE_DROP of the loudest moment.
    Nothing when the whole stretch is silent."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', '%.3f' % start, '-t', '%.3f' % (end - start),
                        '-i', str(file), '-vn', '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True)
    peak = re.search(r'max_volume: (-?[\d.]+) dB', r.stderr)
    if not peak or float(peak.group(1)) < -60:
        return []
    return voiced(silences(file, start, end, VOICE_DROP), end - start)


def joined(spans, gap=DUCK_LEAD + DUCK_RELEASE):
    """Spans in order, with the ones closer than `gap` joined: between two close lines the music stays down,
    and the ramps of two spans never overlap."""
    out = []
    for begin, finish in sorted(spans):
        if out and begin - out[-1][1] < gap:
            out[-1] = (out[-1][0], max(out[-1][1], finish))
        else:
            out.append((begin, finish))
    return out


def ducking(spans, depth):
    """ffmpeg volume expression (evaluated per frame, t in seconds of the final video) that lowers a sound
    `depth` dB under every span: going down over DUCK_LEAD before it, back up over DUCK_RELEASE after it."""
    spans = joined(spans)
    if not spans or depth <= 0:
        return None
    terms = '+'.join('clip(min((t-%.3f)/%.3f,(%.3f-t)/%.3f),0,1)' % (begin - DUCK_LEAD, DUCK_LEAD,
                                                                      finish + DUCK_RELEASE, DUCK_RELEASE)
                     for begin, finish in spans)
    return "volume='pow(10,-%.2f*(%s)/20)':eval=frame" % (depth, terms)


def gain_to(loudness, target):
    """dB that bring a source to `target`, kept within MAX_GAIN. Nothing to do for a silent source."""
    return 0.0 if loudness is None else max(-MAX_GAIN, min(MAX_GAIN, target - loudness[0]))


def _run_mix(args, filters, labels, samples, output):
    filters.append('%samix=inputs=%d:normalize=0:duration=first,atrim=end_sample=%d[mix]'
                   % (''.join(labels), len(labels), samples))
    r = subprocess.run(args + ['-filter_complex', ';'.join(filters), '-map', '[mix]', '-c:a', 'pcm_f32le',
                               str(output)], capture_output=True, text=True)
    if r.returncode != 0:
        raise PlanError('ffmpeg failed while mixing the narration and the music:\n%s' % r.stderr.strip()[-800:])


def _silence(samples):
    return 'anullsrc=r=%d:cl=stereo,atrim=end_sample=%d[base]' % (AUDIO_HZ, samples)


def voice_bed(plan, raw, output, total, scenes_heard):
    """Lay the narration over the joined sound of the scenes, into `output` (WAV, not levelled).

    Returns the stretches of voice, in seconds of the final video, that the music ducks under."""
    samples = round(total * FPS) * SAMPLES_PER_FRAME
    args = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(raw)]
    filters, labels, said = [_silence(samples)], ['[base]'], []
    for n, clip in enumerate(narration(plan)):
        args += ['-i', str(clip['file'])]
        cut = clip['end'] - clip['start']
        length = cut / clip['speed']
        gain = gain_to(measure(clip['file'], clip['start'], cut), VOICE_REF)
        filters.append('[%d:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS%s,aresample=%d,'
                       'aformat=channel_layouts=stereo,volume=%.2fdB,afade=t=in:d=%.3f,afade=t=out:st=%.3f:d=%.3f,'
                       'adelay=delays=%d:all=1[n%d]'
                       % (n + 1, clip['start'], clip['end'], _tempo(clip['speed']), AUDIO_HZ, gain, NARRATION_FADE[0],
                          max(0.0, length - NARRATION_FADE[1]), NARRATION_FADE[1], round(clip['at'] * 1000), n))
        labels.append('[n%d]' % n)
        said += [(clip['at'] + a / clip['speed'], clip['at'] + b / clip['speed'])
                 for a, b in speech(clip['file'], clip['start'], clip['end'])]
    voices = list(said)
    mode = scene_sound(plan)
    if scenes_heard and mode != 'off':
        # The scenes are brought to the loudness of the narration, so neither buries the other.
        chain = '[0:a]aformat=channel_layouts=stereo,volume=%.2fdB' % gain_to(measure(raw), VOICE_REF)
        under = ducking(said, SCENE_UNDER) if mode == 'duck' else None
        if under:
            chain += ',' + under
        filters.append(chain + '[scenes]')
        labels.append('[scenes]')
        voices += speech(raw, 0.0, total)
    elif scenes_heard and ending_seconds(plan):
        # The scenes are muted, and the ending keeps its sound.
        length = ending_seconds(plan)
        begin = total - length
        filters.append('[0:a]aformat=channel_layouts=stereo,volume=%.2fdB,volume=0:enable='
                       "'lt(t,%.3f)'[ending]" % (gain_to(measure(raw, begin, length), VOICE_REF), begin))
        labels.append('[ending]')
    _run_mix(args, filters, labels, samples, output)
    return joined(voices)


def match_ending(plan, raw, output, total):
    """Bring the sound of the fixed ending to the loudness of the scenes before it, in a copy of `raw`.

    A finished ending is usually louder than scenes straight from the generator, and levelling the whole
    would leave the scenes low. False when one of the two is silent and there is nothing to match."""
    length = ending_seconds(plan)
    begin = total - length
    scenes, ending = measure(raw, 0.0, begin), measure(raw, begin, length)
    if scenes is None or ending is None:
        return False
    r = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(raw), '-map', '0', '-c:v', 'copy',
                        '-af', "volume=%.2fdB:enable='gte(t,%.3f)'" % (gain_to(ending, scenes[0]), begin),
                        '-c:a', 'pcm_f32le', str(output)], capture_output=True, text=True)
    if r.returncode != 0:
        raise PlanError('ffmpeg failed while levelling the ending:\n%s' % r.stderr.strip()[-800:])
    return True


def add_music(plan, voice, output, total, voices):
    """Lay the music blocks under `voice` (the levelled voice), ducked under `voices`, into `output` (WAV).

    The music is set against the loudness the voice really has, after levelling."""
    samples = round(total * FPS) * SAMPLES_PER_FRAME
    heard = measure(voice)
    reference = heard[0] if heard else VOICE_REF
    args = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(voice)]
    filters, labels = [_silence(samples), '[0:a]aformat=channel_layouts=stereo[voice]'], ['[base]', '[voice]']
    for n, block in enumerate(music(plan)):
        args += ['-i', str(block['file'])]
        length = block['_to'] - block['_from']
        found = measure(block['file'], block['start'], length)
        chain = ('[%d:a]atrim=start=%.3f:duration=%.3f,asetpts=PTS-STARTPTS,aresample=%d,aformat=channel_layouts=stereo,'
                 'volume=%.2fdB,afade=t=in:d=%.3f,afade=t=out:st=%.3f:d=%.3f,adelay=delays=%d:all=1'
                 % (n + 1, block['start'], length, AUDIO_HZ, gain_to(found, reference + block['level']),
                    MUSIC_FADE_IN, max(0.0, length - MUSIC_FADE_OUT), MUSIC_FADE_OUT, round(block['_from'] * 1000)))
        under = ducking(voices, block['duck'])
        if under:
            chain += ',' + under
        filters.append(chain + '[m%d]' % n)
        labels.append('[m%d]' % n)
    _run_mix(args, filters, labels, samples, output)


def level(source, sound, target, compress=True, codec='aac'):
    """Write `sound` (AAC, or WAV with codec "wav") from the sound of `source`, at `target` LUFS with the
    peak under the ceiling. Without `compress`, only the gain and the limiter: for a mix whose voice was
    already levelled, so that the voice is not squeezed a second time under the music.

    The peak is measured in the encoded file, because the encoder raises it. Returns (LUFS, dBTP) or None.
    When the target cannot be reached, the closest try with the peak under the ceiling is the one delivered:
    past a point more gain only raises the room and the breaths, and the search stops there."""
    encode = ['-c:a', 'aac', '-b:a', '192k', '-aac_pns', '0']   # the noise substitution tool can add a click
    if codec == 'wav':
        encode = ['-c:a', 'pcm_f32le']
    base = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(source), '-vn']
    start = measure(source)
    if target is None or start is None:
        subprocess.run(base + encode + [str(sound)], check=True)
        return measure(sound)

    def attempt(gain, ceiling):
        # A light compressor makes the voice full and even; the limiter holds the peaks while the gain goes up.
        chain = ('acompressor=threshold=-18dB:ratio=3:attack=3:release=80,' if compress else '') + (
            'volume=%.2fdB,alimiter=limit=%.4f:attack=4:release=60:level=disabled' % (gain, 10 ** (ceiling / 20)))
        subprocess.run(base + ['-af', chain] + encode + [str(sound)], check=True)
        return measure(sound)

    plain = target - start[0]
    gain, ceiling = plain, PEAK_CEILING - 1.0
    best = previous = result = None      # best: (distance from the target, gain, ceiling, result)
    used = (gain, ceiling)
    for _ in range(LEVEL_TRIES):
        used, result = (gain, ceiling), attempt(gain, ceiling)
        if result is None:
            return None
        over = result[1] - PEAK_CEILING
        if over > 0:
            ceiling -= over + 0.2             # the encoder pushed the peak past the ceiling: hold it lower
            continue
        if over < -0.8 and best is None:
            ceiling += min(0.4, -over - 0.5)  # room left under the ceiling on the first good try: use it once
        miss = target - result[0]
        if best is None or abs(miss) < best[0]:
            best = (abs(miss), used[0], used[1], result)    # the gain and the ceiling this try was made with
        if abs(miss) <= LOUDNESS_TOLERANCE / 2:
            break
        if miss < 0:
            previous, gain = None, gain + miss    # too loud: come straight down
            continue
        gave = 0.5                            # loudness one more decibel of gain gives, until it is measured
        if previous and previous[2] == ceiling and gain - previous[0] > 0.5:
            gave = (result[0] - previous[1]) / (gain - previous[0])
            if gave < MIN_RETURN and miss > 1.0:
                break                         # far from the target and more gain no longer makes the voice louder
        step = min(MAX_STEP, miss / min(1.0, max(gave, MIN_RETURN)), plain + MAX_PUSH - gain)
        if step < 0.3:
            break
        previous = (gain, result[0], used[1])
        gain += step
    if best is None:
        return result                         # every try passed the ceiling: the caller warns about the peak
    if used != best[1:3]:
        attempt(best[1], best[2])             # the file on disk must be the best try, not the last one
    return best[3]


def assemble(plan_file, only_check=False):
    """Check the plan, assemble and check the result. Returns the report."""
    for program in ('ffmpeg', 'ffprobe'):
        if not shutil.which(program):
            raise PlanError('The program %s is missing. Without it, deliver the assembly map.' % program)
    plan_file = Path(plan_file).resolve()
    folder = plan_file.parent
    try:
        plan = json.loads(plan_file.read_text(encoding='utf8'))
    except (OSError, json.JSONDecodeError) as error:
        raise PlanError('Could not read the plan: %s' % error)
    add_ending(plan)
    for scene in plan.get('scenes') or []:
        scene['file'] = str((folder / str(scene.get('file', ''))).resolve())
    for scene in plan.get('scenes') or []:
        if scene.get('cover') is not None:
            scene['cover'] = str((folder / str(scene['cover'])).resolve())
    probes = {s['file']: probe(s['file']) for s in plan.get('scenes') or []}
    probes.update({s['cover']: probe(s['cover']) for s in plan.get('scenes') or [] if s.get('cover') is not None})
    for item in narration(plan) + music(plan):
        if isinstance(item, dict):
            item['file'] = str((folder / str(item.get('file', ''))).resolve())
    sounds = {i['file']: probe_sound(i['file']) for i in narration(plan) + music(plan) if isinstance(i, dict)}
    warnings = check(plan, probes)
    output = folder / str(plan.get('output', 'final-video.mp4'))
    for n, scene in enumerate(plan['scenes'], 1):
        if output.resolve() == Path(scene['file']):
            raise PlanError('"output" is the file of %s. Choose another name: the originals are kept.'
                            % ('the ending' if scene.get('ending') else 'scene %d' % n))
    pauses, edges = {}, {}
    for n, scene in enumerate(plan['scenes']):
        if probes[scene['file']]['has_audio'] and not scene.get('ending'):   # a finished ending is not trimmed
            quiet = silences(scene['file'], scene['start'], scene['end'])
            if not scene.get('keep_pauses'):            # a silent opening keeps its quiet
                pauses[n] = inner_pauses(quiet, scene['start'], scene['end'])
            edges[n] = edge_silence(quiet, scene['start'], scene['end'])
    warnings += join_notes(plan, edges)
    found = [dict(scene=n + 1, start=a, seconds=round(b - a, 2)) for n in sorted(pauses) for a, b in pauses[n]]
    tighten = bool(plan.get('tighten_pauses'))
    if not tighten:
        if found:
            warnings.append('%d pause(s) longer than %.1f s inside the scenes. Set "tighten_pauses" to speed '
                            'through them.' % (len(found), PAUSE_MIN))
        pauses = {}
    # Captions, narration and music are checked against the final video, after the pauses are tightened.
    warnings += [w for w in check(plan, probes, pauses, sounds) if w not in warnings]
    captions = plan.get('captions') or []
    total = total_duration(plan, pauses)
    untouched = sum(s['end'] - s['start'] for s in plan['scenes'])
    report = dict(duration=round(total, 2), format=plan.get('format', '9:16'), warnings=warnings, files=[],
                  pauses=found)
    report['takes'] = [dict(start=a, end=b, seconds=round(b - a, 2), scene=n) for a, b, n in takes(plan, pauses)]
    if ending_seconds(plan):
        report['ending'] = dict(start=round(total - ending_seconds(plan), 2), seconds=round(ending_seconds(plan), 2))
    if abs(untouched - total) > 0.02:
        report['duration_before'] = round(untouched, 2)
    if narration(plan):
        report['narration'] = [dict(at=c['at'], ends=round(c['at'] + (c['end'] - c['start']) / c['speed'], 2))
                               for c in narration(plan)]
        report['scene_sound'] = scene_sound(plan)
    if music(plan):
        report['music'] = [dict(start=round(b['_from'], 2), end=round(b['_to'], 2), level=b['level'], duck=b['duck'])
                           for b in music(plan)]
    if only_check:
        return report
    clean = output.with_name(output.stem + '-no-captions' + output.suffix) if captions else output
    raw, sound = folder / '_joined.mkv', folder / '_sound.m4a'
    matched = folder / '_matched.mkv'
    bed, voice, mixed = folder / '_voice.wav', folder / '_voice-levelled.wav', folder / '_mix.wav'
    try:
        r = subprocess.run(command(plan, probes, raw, pauses=pauses), cwd=folder, capture_output=True, text=True)
        if r.returncode != 0:
            raise PlanError('ffmpeg failed while joining the scenes:\n%s' % r.stderr.strip()[-800:])
        target = VOLUMES[plan.get('volume', 'ad')]
        if ending_seconds(plan) and target is not None and match_ending(plan, raw, matched, total):
            matched.replace(raw)
        if narration(plan) or music(plan):
            # The voice (scenes and narration) is levelled first, then the music goes under it and only the
            # peaks are held: levelled together, the limiter squeezes the voice and leaves the music above it.
            heard = any(probes[s['file']]['has_audio'] for s in plan['scenes'])
            voices = voice_bed(plan, raw, bed, total, heard)
            report['voice_stretches'] = len(voices)
            if music(plan):
                # Music in the gaps between lines lowers the measured loudness of the whole, so the voice is
                # aimed a little higher once, by what the music took away.
                aim, got = target, None
                for _ in range(2):
                    if aim is not None and measure(bed) is not None:
                        level(bed, voice, aim, codec='wav')
                    else:
                        shutil.copy(bed, voice)
                    add_music(plan, voice, mixed, total, voices)
                    got = measure(mixed)
                    if aim is None or got is None or abs(got[0] - target) <= LOUDNESS_TOLERANCE / 2:
                        break
                    aim += target - got[0]
                # Only the peaks are held now: more gain on the whole would raise the music and not the voice.
                loud = level(mixed, sound, got[0] if got and target is not None else None, compress=False)
            else:
                loud = level(bed, sound, target)
        else:
            loud = level(raw, sound, target)
        if loud is None:
            warnings.append('The video has no sound to level.')
        else:
            report['loudness'] = dict(lufs=round(loud[0], 1), true_peak=round(loud[1], 1))
            if target is not None and abs(loud[0] - target) > LOUDNESS_TOLERANCE:
                if music(plan):
                    warnings.append('Loudness ended at %.1f LUFS, not at %.0f: the voice is as loud as it gets, '
                                    'and more volume on the whole would only bring the music up over it. Listen '
                                    'before delivering.' % (loud[0], target))
                else:
                    warnings.append('Loudness ended at %.1f LUFS, not at %.0f: past that, more volume only raised '
                                    'the background and the breaths. Listen before delivering.' % (loud[0], target))
            if loud[1] > PEAK_CEILING + 0.05:
                warnings.append('The peak is at %.1f dBTP, above %.0f. Listen for distortion.'
                                % (loud[1], PEAK_CEILING))
        steps = [(clean, None)]
        if captions:
            output.with_suffix('.srt').write_text(srt(captions), encoding='utf8')
            report['files'].append(str(output.with_suffix('.srt')))
            if has_filter('subtitles'):
                width, height = size(report['format'])
                (folder / '_captions.ass').write_text(
                    ass(captions, width, height, plan.get('caption_style', 'standard')), encoding='utf8')
                steps.append((output, '_captions.ass'))
            else:
                warnings.append('This ffmpeg cannot burn captions. Delivered the video without captions '
                                'and the .srt file.')
        for target_file, ass_file in steps:
            if ass_file is None:
                args = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(raw), '-i', str(sound),
                        '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', str(target_file)]
            else:
                args = command(plan, probes, target_file, ass_file, pauses, sound)
            r = subprocess.run(args, cwd=folder, capture_output=True, text=True)
            if r.returncode != 0:
                raise PlanError('ffmpeg failed while writing %s:\n%s' % (target_file.name, r.stderr.strip()[-800:]))
            made = probe(target_file)
            if made is None or abs(made['duration'] - total) > TOLERANCE:
                raise PlanError('%s came out with a different duration from the plan (%.2f s). '
                                'Do not deliver this file.' % (target_file.name, total))
            report['files'].append(str(target_file))
    finally:
        for leftover in (raw, matched, sound, bed, voice, mixed, folder / '_captions.ass'):
            leftover.unlink(missing_ok=True)
    return report


def main(argv=None):
    cli = argparse.ArgumentParser(description='Join scenes into one video, with captions.')
    cli.add_argument('plan', help='JSON file with the assembly plan')
    cli.add_argument('--check', action='store_true', help='only check the plan, assemble nothing')
    args = cli.parse_args(argv)
    try:
        print(json.dumps(assemble(args.plan, args.check), ensure_ascii=False, indent=2))
    except PlanError as error:
        print('ERROR: %s' % error, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
