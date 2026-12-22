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
      "scenes": [{"file": "scene1.mp4", "start": 0.0, "end": 4.8, "focus": [0.3, 0.5]}],
      "captions": [{"start": 0.2, "end": 2.4, "text": "Is your coffee bitter?", "y": 0.25}]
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
without captions and an .srt file. Needs ffmpeg and ffprobe. Uses only the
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


def check(plan, probes, pauses=None):
    """Return the list of warnings. Raise PlanError at the first problem that prevents assembling."""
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
            raise PlanError('Scene %d: file "%s" was not found.' % (n, scene.get('file')))
        scene.setdefault('start', 0.0)
        scene.setdefault('end', probe['duration'])
        number(scene['start'], 'Scene %d: "start"' % n)
        number(scene['end'], 'Scene %d: "end"' % n)
        focus(scene)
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
        if not probe['has_audio']:
            warnings.append('Scene %d has no sound: it went in silent.' % n)
        if abs(probe['width'] / probe['height'] - width / height) > 0.02:
            how = 'cropped at the edges' if plan.get('fit', 'cover') == 'cover' else 'with black bars'
            warnings.append('Scene %d has another shape (%dx%d): it went in %s. Check the framing.'
                            % (n, probe['width'], probe['height'], how))
        if min(probe['width'], probe['height']) < min(width, height) * 0.6:
            warnings.append('Scene %d was generated small (%dx%d) and was enlarged.'
                            % (n, probe['width'], probe['height']))
    total = total_duration(plan, pauses)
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
            raise PlanError('Caption %d ends at %.2f s, after the end of the video (%.2f s).'
                            % (n, cap['end'], total))
        if len(wrap(cap['text'], per_line)) > MAX_LINES:
            warnings.append('Caption %d takes more than %d lines: split it in two captions.' % (n, MAX_LINES))
        previous = cap['end']
    return warnings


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

    def fit(scene):
        if plan.get('fit', 'cover') != 'cover':
            return 'scale=%d:%d:force_original_aspect_ratio=decrease:flags=lanczos,pad=%d:%d:(ow-iw)/2:(oh-ih)/2' % (
                width, height, width, height)
        cover = 'scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d' % (
            width, height, width, height)
        x, y = focus(scene)
        if (x, y) != (0.5, 0.5):                              # keep the subject in the picture, as far as the edge allows
            cover += ':clip(iw*%.4f-%d\\,0\\,iw-%d):clip(ih*%.4f-%d\\,0\\,ih-%d)' % (
                x, width // 2, width, y, height // 2, height)
        return cover

    parts = pieces(plan, pauses)
    args, filters, joined = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y'], [], ''
    for i, piece in enumerate(parts):
        args += ['-i', str(piece['file'])]
        n, v = frames(piece), piece['speed']
        # Picture and voice change speed together, so the mouth stays in time. atempo keeps the tone of the voice.
        step = 'setpts=PTS-STARTPTS' if v == 1 else 'setpts=(PTS-STARTPTS)/%.4f' % v
        filters.append('[%d:v]trim=start=%.3f:end=%.3f,%s,%s,setsar=1,fps=%d,tpad=stop_mode=clone:stop_duration=0.2,'
                       'trim=end_frame=%d,setpts=PTS-STARTPTS,format=yuv420p[v%d]'
                       % (i, piece['start'], piece['end'], step, fit(plan['scenes'][piece['scene']]), FPS, n, i))
        joined += '[v%d]' % i
        if sound:
            continue
        samples = n * SAMPLES_PER_FRAME
        if probes[piece['file']]['has_audio']:
            source = '[%d:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS%s,aresample=%d,' \
                     'aformat=channel_layouts=stereo,apad,atrim=end_sample=%d' % (
                         i, piece['start'], piece['end'], _tempo(v), AUDIO_HZ, samples)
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
                 '-map', '%d:a' % len(parts)] + picture + ['-c:a', 'copy', '-movflags', '+faststart', str(output)]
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
    return dict(duration=float(data['format']['duration']), width=wide, height=tall,
                has_audio=any(s.get('codec_type') == 'audio' for s in data['streams']))


def has_filter(name):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True)
    return any(line.split()[1:2] == [name] for line in r.stdout.splitlines())


def silences(file, start, end):
    """Every silence inside start..end, as (start, end) in seconds counted from `start`."""
    span = ['-ss', '%.3f' % start, '-t', '%.3f' % (end - start), '-i', str(file), '-vn']
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats'] + span + ['-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True)
    peak = re.search(r'max_volume: (-?[\d.]+) dB', r.stderr)
    if not peak or float(peak.group(1)) < -60:
        return []
    noise = float(peak.group(1)) - PAUSE_DROP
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


def measure(file):
    """Integrated loudness in LUFS and true peak in dBTP of a finished file. None when it is silent."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(file), '-vn',
                        '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    summary = r.stderr[r.stderr.rfind('Summary:'):]
    loud = re.search(r'I:\s+(-?[\d.]+) LUFS', summary)
    peak = re.search(r'Peak:\s+(-?[\d.]+) dBFS', summary)
    if not loud or not peak or float(loud.group(1)) < -60:
        return None
    return float(loud.group(1)), float(peak.group(1))


def level(source, sound, target):
    """Write `sound` (AAC) from the sound of `source`, at `target` LUFS with the peak under the ceiling.

    The peak is measured in the encoded file, because the encoder raises it. Returns (LUFS, dBTP) or None.
    When the target cannot be reached, the closest try with the peak under the ceiling is the one delivered:
    past a point more gain only raises the room and the breaths, and the search stops there."""
    encode = ['-c:a', 'aac', '-b:a', '192k', '-aac_pns', '0']   # the noise substitution tool can add a click
    base = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(source), '-vn']
    start = measure(source)
    if target is None or start is None:
        subprocess.run(base + encode + [str(sound)], check=True)
        return measure(sound)

    def attempt(gain, ceiling):
        # A light compressor makes the voice full and even; the limiter holds the peaks while the gain goes up.
        chain = ('acompressor=threshold=-18dB:ratio=3:attack=3:release=80,volume=%.2fdB,'
                 'alimiter=limit=%.4f:attack=4:release=60:level=disabled' % (gain, 10 ** (ceiling / 20)))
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
    for scene in plan.get('scenes') or []:
        scene['file'] = str((folder / str(scene.get('file', ''))).resolve())
    probes = {s['file']: probe(s['file']) for s in plan.get('scenes') or []}
    warnings = check(plan, probes)
    output = folder / str(plan.get('output', 'final-video.mp4'))
    for n, scene in enumerate(plan['scenes'], 1):
        if output.resolve() == Path(scene['file']):
            raise PlanError('"output" is the file of scene %d. Choose another name: the originals are kept.' % n)
    pauses, edges = {}, {}
    for n, scene in enumerate(plan['scenes']):
        if probes[scene['file']]['has_audio']:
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
    check(plan, probes, pauses)                                # captions must fit the tightened video too
    captions = plan.get('captions') or []
    total = total_duration(plan, pauses)
    untouched = sum(s['end'] - s['start'] for s in plan['scenes'])
    report = dict(duration=round(total, 2), format=plan.get('format', '9:16'), warnings=warnings, files=[],
                  pauses=found)
    if abs(untouched - total) > 0.02:
        report['duration_before'] = round(untouched, 2)
    if only_check:
        return report
    clean = output.with_name(output.stem + '-no-captions' + output.suffix) if captions else output
    raw, sound = folder / '_joined.mkv', folder / '_sound.m4a'
    try:
        r = subprocess.run(command(plan, probes, raw, pauses=pauses), cwd=folder, capture_output=True, text=True)
        if r.returncode != 0:
            raise PlanError('ffmpeg failed while joining the scenes:\n%s' % r.stderr.strip()[-800:])
        target = VOLUMES[plan.get('volume', 'ad')]
        loud = level(raw, sound, target)
        if loud is None:
            warnings.append('The video has no sound to level.')
        else:
            report['loudness'] = dict(lufs=round(loud[0], 1), true_peak=round(loud[1], 1))
            if target is not None and abs(loud[0] - target) > LOUDNESS_TOLERANCE:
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
        for leftover in (raw, sound, folder / '_captions.ass'):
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
