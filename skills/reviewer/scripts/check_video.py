#!/usr/bin/env python3
"""Measure a finished video before it is posted: sound, pauses, pace, joins and picture.

Usage:
    python check_video.py video.mp4
    python check_video.py video.mp4 --transcribe --script script.txt
    python check_video.py video.mp4 --seams 12.3 45.0 --sheets review/

    --transcribe      hear the words (needs the faster-whisper package; works in any language)
    --language xx     language of the speech, such as en, es, pt, ja; detected when left out
    --model NAME      transcription model: medium (default), or large-v3 to settle a doubtful word
    --script FILE     text of the approved lines, to compare with what is heard
    --seams T ...     seconds where two takes were joined; writes every frame from 1 s before to 1 s after
    --sheets DIR      folder for the picture sheets (one frame a second, every cut, and the seams)
    --zoom T:x,y,w,h  enlarge one part of the picture from 0.5 s before to 0.5 s after second T;
                      x, y, w and h are fractions of the frame, such as 6.0:0.55,0.2,0.3,0.3 for an earring
    --silent-opening S  the first S seconds are a planned silent opening (nobody talking, only the
                      sound of the action): a quiet moment inside them is not sent back as a pause
    --long-take S     seconds one framing may stay before it is sent back as a still stretch (6 when left
                      out). Raise it only for a take planned as one piece, such as a walk through a shop
    --before OLD      the version before the fix: says which seconds of the picture changed and writes
                      a sheet with the old version on top and the new one below. When the fix changed
                      the length, the frames are matched from the start and from the end

Prints a JSON report. "problems" are measured failures. "look" are places a person, or the
assistant, must open and judge. "work_orders" sends each measured failure to the specialist
who fixes it, with the smallest change that solves it. The numbers were set by ear on ads that performed: treat them
as a starting point. Needs ffmpeg and ffprobe. Uses only the standard library of Python 3.9 or
newer, unless --transcribe is given.
"""
import argparse
import array
import difflib
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
import unicodedata
from pathlib import Path

HOP = 0.01                    # the sound is measured in steps of 10 ms
SILENT_OPENING_MAX = 3.0      # a silent opening longer than this reads as a still stretch
PAUSE_MAX = 0.3               # a silence longer than this inside the speech is paid time with nothing in it
SILENT_STRETCH = 0.7          # no stretch of a story stays this long with nothing but the background
DEAD_SILENCE = -70.0          # under this level there is no room and no music, only digital silence
FLAT_SOUND = 20.0             # loud and quiet moments closer than this: music or noise all the way, pauses cannot be told
EDGE_DB, EDGE_SECONDS = -20.0, 0.05   # sound within 20 dB of the speech in the first or last 50 ms: it starts or ends on a voice
LOUD_AD, LOUD_QUIET = -9.0, -16.0     # ads sit near -9 LUFS; under -16 the phone speaker loses the voice
PEAK_CEILING = -1.0
WINDOW, STEP = 5.0, 2.5       # pace is measured in windows of 5 s, moving 2.5 s at a time
PACE_BAND = 0.10              # every window within 10% of the median of the same video
WORD_GAP = 0.2                # gaps between words longer than this do not count as speaking time
LOW_CONFIDENCE = 0.5          # a word the transcriber is unsure of counts as wrong until someone listens
FLASH = 0.5                   # two changes of picture closer than this: an image appeared and vanished
SYNC = 0.1                    # picture and sound must end together
CUT_SCORE = 0.25              # change of picture between two frames that counts as a cut
FREEZE = 0.5                  # a picture that does not move for this long, while the video plays, looks broken
CHANGED_PSNR = 40.0           # below this a frame of the new version differs from the old one
LONG_TAKE = 6.0               # one framing for longer than this reads as a still video
MAX_TAKES_ON_SHEET = 40
MAX_CUT_STRIPS = 40           # past this many cuts, only the first ones get a strip

VOWELS = set('aeiouy' 'аеёиоуыэюя' 'αεηιουω')


def run(args):
    return subprocess.run(args, capture_output=True, text=True)


def probe(video):
    r = run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', str(video)])
    if r.returncode != 0:
        return None
    data = json.loads(r.stdout)
    streams = {}
    for s in data.get('streams', []):
        streams.setdefault(s.get('codec_type'), s)
    if 'video' not in streams:
        return None
    v = streams['video']
    num, _, den = v.get('r_frame_rate', '0/1').partition('/')
    out = dict(width=int(v['width']), height=int(v['height']), fps=round(float(num) / float(den or 1), 2),
               duration=round(float(data['format']['duration']), 2), has_audio='audio' in streams)
    if str(v.get('nb_frames', '')).isdigit():
        out['frames'] = int(v['nb_frames'])
    if out['has_audio'] and v.get('duration') and streams['audio'].get('duration'):
        out['picture_minus_sound'] = round(float(v['duration']) - float(streams['audio']['duration']), 3)
    return out


def levels(video):
    """Loudness of each 10 ms of the sound, in dB below full scale."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vn', '-ac', '1', '-ar', '16000',
                          '-f', 's16le', '-'], capture_output=True).stdout
    samples = array.array('h')
    samples.frombytes(raw[:len(raw) // 2 * 2])
    if sys.byteorder == 'big':
        samples.byteswap()
    hop = int(16000 * HOP)
    out = []
    for i in range(0, len(samples) - hop + 1, hop):
        power = sum(x * x for x in samples[i:i + hop]) / hop
        out.append(10 * math.log10(power / 32768.0 ** 2 + 1e-12))
    return out


def speech_threshold(db):
    """Level that separates speech from the room, whatever the volume of the file.

    8 dB above the quietest tenth, and never more than 30 dB under the loud moments of the speech."""
    ordered = sorted(db)
    return max(ordered[len(ordered) // 10] + 8, ordered[len(ordered) * 95 // 100] - 30.0)


def islands(db, threshold):
    """Stretches with sound, as (first step, last step)."""
    out, start = [], None
    for i, value in enumerate(db):
        if value > threshold and start is None:
            start = i
        elif value <= threshold and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(db) - 1))
    return out


def sound_report(db, seams=()):
    """Pauses, silent stretches, and joins or edges that land on sound, from the levels alone.

    With music or noise all the way through, the quiet moments sit too close to the loud ones to tell a
    pause from speech: `steady_background` says so and no pause is reported."""
    if not db:
        return dict(speech_threshold_db=None, speaking_seconds=0.0, pauses=[], seams_on_sound=[],
                    starts_on_sound=False, ends_on_sound=False, steady_background=False)
    threshold = speech_threshold(db)
    parts = islands(db, threshold)
    ordered = sorted(db)
    loud = ordered[len(db) * 95 // 100]
    steady = loud - ordered[len(db) // 10] < FLAT_SOUND
    pauses = []
    for (_, end), (start, _) in zip(parts, parts[1:]):
        gap = (start - end - 1) * HOP
        if gap > PAUSE_MAX and not steady:
            pauses.append(dict(at=round((end + 1) * HOP, 2), seconds=round(gap, 2),
                               level_db=round(max(db[end + 1:start]), 1)))
    edge = int(EDGE_SECONDS / HOP)
    edge_level = loud + EDGE_DB
    cut_into = []
    for t in seams:
        i = int(t / HOP)
        if 0 < i < len(db) and max(db[max(0, i - edge):i + edge]) > edge_level:
            cut_into.append(t)
    return dict(
        speech_threshold_db=round(threshold, 1),
        speaking_seconds=round(sum(b - a + 1 for a, b in parts) * HOP, 2),
        pauses=pauses,
        seams_on_sound=cut_into,
        starts_on_sound=max(db[:edge]) > edge_level,
        ends_on_sound=max(db[-edge:]) > edge_level,
        steady_background=steady,
    )


def loudness(video):
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(video), '-vn', '-af', 'ebur128=peak=true',
             '-f', 'null', '-'])
    summary = r.stderr[r.stderr.rfind('Summary:'):]
    loud = re.search(r'I:\s+(-?[\d.]+) LUFS', summary)
    peak = re.search(r'Peak:\s+(-?[\d.]+) dBFS', summary)
    if not loud or not peak or float(loud.group(1)) < -60:
        return None
    return dict(lufs=float(loud.group(1)), true_peak=float(peak.group(1)))


def units(word):
    """Rough count of spoken units in a word, for any language.

    Vowel groups in Latin, Cyrillic and Greek; one unit for each character in Chinese, Japanese
    and Korean; half the letters elsewhere. The count is only compared with the same video."""
    whole = unicodedata.normalize('NFC', word.lower())
    wide = sum(1 for c in whole if '\u2e80' <= c <= '\u9fff' or '\uac00' <= c <= '\ud7af' or '\u3040' <= c <= '\u30ff')
    if wide:
        return wide
    plain = ''.join(c for c in unicodedata.normalize('NFD', whole) if not unicodedata.combining(c))
    letters = [c for c in plain if c.isalpha()]
    if not letters:
        return 1 if any(c.isdigit() for c in plain) else 0
    if any(c in VOWELS for c in letters):
        return max(1, len(re.findall('[%s]+' % ''.join(sorted(VOWELS)), ''.join(letters))))
    return max(1, round(len(letters) / 2))


def pace(words):
    """Speech units per second in each window, against the median of the video.

    `words` is a list of (start, end, text, confidence)."""
    if len(words) < 8:
        return None
    windows, t = [], 0.0
    while t < words[-1][1] - STEP:
        inside = [w for w in words if w[0] >= t and w[1] <= t + WINDOW]
        if len(inside) >= 4:
            speaking = sum(min(b[0], a[1] + WORD_GAP) - a[0] for a, b in zip(inside, inside[1:]))
            speaking += inside[-1][1] - inside[-1][0]
            if speaking > 0.5:
                windows.append((t, sum(units(w[2]) for w in inside) / speaking, ' '.join(w[2] for w in inside)))
        t += STEP
    if len(windows) < 2:
        return None
    median = statistics.median(w[1] for w in windows)
    off = [dict(at=round(t, 1), units_per_second=round(rate, 1), against_median='%+d%%' % round(100 * (rate / median - 1)),
                words=text[:80]) for t, rate, text in windows if abs(rate / median - 1) > PACE_BAND]
    spoken = sum(min(b[0], a[1] + WORD_GAP) - a[0] for a, b in zip(words, words[1:])) + words[-1][1] - words[-1][0]
    return dict(median_units_per_second=round(median, 2), windows=len(windows), windows_off=off,
                words_per_minute=round(len(words) / spoken * 60) if spoken else None)


def _unspaced(c):
    """Scripts written without spaces between words: Chinese, Japanese, Thai, Lao, Khmer, Burmese."""
    return ('\u2e80' <= c <= '\u9fff' or '\uf900' <= c <= '\ufaff' or '\u0e00' <= c <= '\u0eff'
            or '\u1000' <= c <= '\u109f' or '\u1780' <= c <= '\u17ff')


def tokens(text):
    """The words of a text, lower case, without punctuation, in any script.

    Marks that belong to a letter (the vowel signs of Hindi, Thai or Arabic) stay with it. A script written
    without spaces is compared letter by letter, because the transcriber splits it where it likes."""
    out, word = [], ''
    for c in unicodedata.normalize('NFC', text.lower()) + ' ':
        kind = unicodedata.category(c)[0]
        if kind == 'M' and (word or out):
            if word:
                word += c
            else:
                out[-1] += c
        elif kind in 'LN' and not _unspaced(c):
            word += c
        else:
            if word:
                out.append(word)
                word = ''
            if kind in 'LN':
                out.append(c)
    return out


def compare(script, words):
    """Where the words heard differ from the approved lines."""
    wanted, heard = tokens(script), []
    times = []
    for start, _, text, _ in words:
        for token in tokens(text):
            heard.append(token)
            times.append(start)
    out = []
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(None, wanted, heard, autojunk=False).get_opcodes():
        if tag == 'equal':
            continue
        at = times[min(b0, len(times) - 1)] if times else 0.0
        out.append(dict(at=round(at, 1), script=' '.join(wanted[a0:a1]), heard=' '.join(heard[b0:b1])))
    return out


def transcribe(video, model, language):
    """Every word with its time and how sure the transcriber is. Raises ImportError without the package."""
    from faster_whisper import WhisperModel   # imported here so that the rest runs without it
    import numpy                              # comes with faster-whisper
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vn', '-ac', '1', '-ar', '16000',
                          '-f', 'f32le', '-'], capture_output=True).stdout
    sound = numpy.frombuffer(raw, numpy.float32)   # decoded here, so the package needs no audio library of its own
    segments, info = WhisperModel(model, device='cpu', compute_type='int8').transcribe(
        sound, language=language, word_timestamps=True, vad_filter=False, beam_size=5)
    words = [(w.start, w.end, w.word.strip(), w.probability) for s in segments for w in s.words]
    return words, info.language


def picture_report(video):
    """Cuts, black frames, frozen picture and images that appear and vanish in under half a second."""
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(video), '-an',
             '-vf', "blackdetect=d=0.03:pix_th=0.10,freezedetect=n=0.003:d=%s,select='gt(scene,%s)',showinfo"
             % (FREEZE, CUT_SCORE), '-f', 'null', '-'])
    black = [dict(at=round(float(a), 2), seconds=round(float(b), 2))
             for a, b in re.findall(r'black_start:([\d.]+).*?black_duration:([\d.]+)', r.stderr, re.S)]
    starts = [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', r.stderr)]
    lengths = [float(x) for x in re.findall(r'freeze_duration: ([\d.]+)', r.stderr)]
    frozen = [dict(at=round(a, 2), seconds=round(b, 2)) for a, b in zip(starts, lengths)]
    if len(starts) > len(lengths):           # still frozen when the video ends
        frozen.append(dict(at=round(starts[-1], 2), seconds=None))
    changes = [float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)]
    flashes = [round(a, 2) for a, b in zip(changes, changes[1:]) if b - a < FLASH]
    return dict(cuts=[round(t, 3) for t in changes], black_frames=black, frozen=frozen, flashes=flashes,
                picture_changes=len(changes))


def takes(cuts, duration):
    """The stretches between two changes of picture: what the viewer sees as one framing."""
    edges = [0.0]
    for t in cuts:                           # a change right after another is a flash, not a new take
        if FLASH <= t - edges[-1] and t < duration:
            edges.append(t)
    edges.append(duration)
    return [dict(start=round(a, 2), end=round(b, 2), seconds=round(b - a, 2)) for a, b in zip(edges, edges[1:])]


def takes_report(found, duration):
    lengths = [t['seconds'] for t in found]
    return dict(count=len(found), longest_seconds=max(lengths), middle_seconds=round(statistics.median(lengths), 2),
                changes_every_10_seconds=round((len(found) - 1) / duration * 10, 1) if duration else 0.0, list=found)


def takes_sheet(video, folder, found):
    """The middle frame of every take, side by side: the whole video at a glance, one picture per framing."""
    clear(folder, '_take-*.jpg')
    for n, take in enumerate(found[:MAX_TAKES_ON_SHEET]):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % ((take['start'] + take['end']) / 2),
                        '-i', str(video), '-an', '-vf', 'scale=216:-2', '-frames:v', '1', '-q:v', '4',
                        str(Path(folder) / ('_take-%02d.jpg' % n))])
    count = len(list(Path(folder).glob('_take-*.jpg')))
    out = Path(folder) / 'takes.jpg'
    if count:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '1', '-i', str(Path(folder) / '_take-%02d.jpg'),
                        '-vf', 'tile=%dx%d:padding=6:color=white' % (min(8, count), math.ceil(count / 8)),
                        '-frames:v', '1', '-q:v', '4', str(out)])
    clear(folder, '_take-*.jpg')
    return [str(out)] if out.exists() else []


def cut_strips(video, info, folder, cuts):
    """For each cut, the two frames before it and the two after it, side by side.

    The third frame of each strip is the first frame of the new shot. A gesture that restarts, an
    object that jumps or a stray frame left at the join shows up here and not on the second-by-second sheet."""
    frame = 1.0 / (info['fps'] or 30)
    made = []
    for t in cuts[:MAX_CUT_STRIPS]:
        out = Path(folder) / ('cut-%07.2f.jpg' % t)
        # Half a frame early: a seek that lands a hair after the frame would drop it and shift the whole strip.
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.4f' % max(0.0, t - 2.5 * frame), '-i', str(video),
                        '-an', '-vf', 'scale=320:-2,tile=4x1:padding=6:color=white', '-frames:v', '1',
                        '-q:v', '3', str(out)])
        if out.exists():
            made.append(str(out))
    return made


def zoom_box(spec):
    """Read "T:x,y,w,h". Raises ValueError with what is expected when it is written another way."""
    at, _, box = str(spec).partition(':')
    try:
        x, y, w, h = (float(v) for v in box.split(','))
        at = float(at)
    except ValueError:
        raise ValueError('--zoom %s: write it as T:x,y,w,h, such as 6.0:0.55,0.2,0.3,0.3.' % spec) from None
    if not (0 <= x < 1 and 0 <= y < 1 and 0 < w <= 1 - x + 1e-9 and 0 < h <= 1 - y + 1e-9):
        raise ValueError('--zoom %s: x, y, w and h are fractions of the frame, inside it.' % spec)
    return x, y, w, h, at


def clear(folder, pattern):
    """Remove this program's own sheets from an earlier run, so that an old picture is never read as the new video."""
    for stale in Path(folder).glob(pattern):
        stale.unlink()


def zoom(video, info, folder, spec):
    """Ten frames a second of one part of the picture, around one moment, enlarged."""
    x, y, w, h, at = zoom_box(spec)
    out = Path(folder) / ('zoom-%07.2f.jpg' % at)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % max(0.0, at - 0.5), '-t', '1', '-i', str(video),
                    '-an', '-vf', 'fps=10,crop=iw*%s:ih*%s:iw*%s:ih*%s,scale=360:-2,tile=5x2:padding=6:color=white'
                    % (w, h, x, y), '-frames:v', '1', '-q:v', '3', str(out)])
    return str(out) if out.exists() else None


def _psnr(new, old, skip_new=0, skip_old=0):
    """How alike each pair of frames is, new against old, after dropping the first frames of one of them."""
    def chain(label, skip):
        drop = 'trim=start_frame=%d,' % skip if skip else ''
        return '[%s:v]%ssettb=AVTB,setpts=PTS-STARTPTS[%s]' % (label, drop, 'ab'[int(label)])
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(new), '-i', str(old), '-an', '-lavfi',
             '%s;%s;[a][b]psnr=stats_file=-' % (chain('0', skip_new), chain('1', skip_old)), '-f', 'null', '-'])
    values = []
    for line in r.stdout.splitlines():
        found = re.search(r'psnr_avg:(\S+)', line)
        if found:
            values.append(float('inf') if found.group(1) == 'inf' else float(found.group(1)))
    return values


def changed_parts(old, new, info, folder=None):
    """Which seconds of the new picture differ from the old one, so that a fix touched only what it should.

    Same length: every frame is compared with the frame at the same place. Different length (a trim, a
    tightened pause, a change of speed): the frames are matched from the start and from the end, and what
    lies between is the stretch that changed. Only the picture is compared, never the sound."""
    before = probe(old)
    if before is None:
        raise ValueError('Could not open "%s" as a video.' % old)
    frame = 1.0 / (info['fps'] or 30)
    out = dict(before=before, seconds_longer=round(info['duration'] - before['duration'], 2))
    if folder:
        clear(folder, 'before-after-*.jpg')
        sheet = Path(folder) / 'before-after-%02d.jpg'
        width = 216
        height = int(round(width * info['height'] / info['width'] / 2)) * 2
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(old), '-i', str(new), '-an', '-filter_complex',
                        '[0:v]fps=1,scale=%d:%d[a];[1:v]fps=1,scale=%d:%d[b];[a][b]vstack,tile=8x1:padding=6:color=white'
                        % (width, height, width, height), '-q:v', '4', str(sheet)])
        out['sheets'] = sorted(str(p) for p in Path(folder).glob('before-after-*.jpg'))
    if (before['width'], before['height']) != (info['width'], info['height']) or before['fps'] != info['fps']:
        out['note'] = ('The two versions have a different size or frame rate, so frames were not compared one by one. '
                       'Use the before-after sheet.')
        return out
    now = info.get('frames') or round(info['duration'] / frame)
    was = before.get('frames') or round(before['duration'] / frame)
    values = _psnr(new, old)
    out['frames_compared'] = len(values)
    if now == was:
        ranges, start = [], None
        for i, value in enumerate(values + [float('inf')]):
            if value < CHANGED_PSNR and start is None:
                start = i
            elif value >= CHANGED_PSNR and start is not None:
                ranges.append(dict(start=round(start * frame, 2), end=round(i * frame, 2)))
                start = None
        out['changed'] = ranges
        return out
    # Different length: count the frames that still match from the start, then from the end.
    head = next((i for i, value in enumerate(values) if value < CHANGED_PSNR), len(values))
    tail_values = _psnr(new, old, skip_new=max(0, now - was), skip_old=max(0, was - now))
    tail = next((i for i, value in enumerate(reversed(tail_values)) if value < CHANGED_PSNR), len(tail_values))
    tail = max(0, min(tail, min(now, was) - head))
    out['changed'] = [dict(start=round(head * frame, 2), end=round((now - tail) * frame, 2),
                           was_start=round(head * frame, 2), was_end=round((was - tail) * frame, 2))]
    out['note'] = ('The versions differ in length, so frames were matched from the start and from the end: the '
                   'picture is the same before and after the stretch given, which runs from the first change to '
                   'the last. Open the before-after sheet for what lies inside it.')
    return out


def sheets(video, info, folder, seams, cuts=()):
    """One frame a second with the 4:5 window drawn, a strip at every cut, and every frame around each seam."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    made = []
    window = ''
    if info['height'] > info['width'] * 1.5:      # tall video: mark what a 4:5 feed crop still shows
        window = ",drawbox=x=0:y=(ih-iw*5/4)/2:w=iw:h=iw*5/4:color=lime@0.9:t=3"
    clear(folder, 'second-by-second-*.jpg')
    pattern = folder / 'second-by-second-%02d.jpg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(video), '-an',
                    '-vf', 'fps=1%s,scale=216:-2,tile=8x%d' % (window, min(4, max(1, math.ceil(info['duration'] / 8)))),
                    '-q:v', '4', str(pattern)])
    made += sorted(str(p) for p in folder.glob('second-by-second-*.jpg'))
    for t in seams:
        clear(folder, 'seam-%07.2f-*.jpg' % t)
        pattern = folder / ('seam-%07.2f-%%d.jpg' % t)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % max(0.0, t - 1), '-t', '2', '-i', str(video),
                        '-an', '-vf', 'scale=160:-2,tile=10x6', '-q:v', '4', str(pattern)])
        made += sorted(str(p) for p in folder.glob('seam-%07.2f-*.jpg' % t))
    made += takes_sheet(video, folder, takes(list(cuts), info['duration']))
    return made + cut_strips(video, info, folder, cuts)


EDITOR, DIRECTOR = 'video-editor', 'scene-director'


def review(video, do_transcribe=False, model='medium', language=None, script=None, seams=(), sheet_folder=None,
           zooms=(), before=None, silent_opening=0.0, long_take=LONG_TAKE):
    info = probe(video)
    if info is None:
        raise ValueError('Could not open "%s" as a video.' % video)
    if (zooms or before) and not sheet_folder:
        raise ValueError('--zoom and --before write pictures: give --sheets with a folder too.')
    for spec in zooms:
        zoom_box(spec)                       # a badly written zoom stops here, before the long measures
    report = dict(file=info, problems=[], look=[], not_checked=[], work_orders=[])
    problems, look, orders = report['problems'], report['look'], report['work_orders']
    picture = picture_report(video)
    joins = sorted(set(seams) | set(picture['cuts']))

    def send(at, owner, fix):
        """The last problem goes back to the specialist who fixes it, with the smallest change that solves it."""
        orders.append(dict(id='W%02d' % (len(orders) + 1), at=at, problem=problems[-1], send_to=owner, fix=fix))

    if abs(info.get('picture_minus_sound', 0.0)) > SYNC:
        problems.append('Picture and sound end %.2f s apart.' % abs(info['picture_minus_sound']))
        send(info['duration'], EDITOR, 'Export again so that picture and sound end on the same frame.')
    if silent_opening > SILENT_OPENING_MAX:
        look.append('The silent opening lasts %.1f s. Past about %.0f s it stops being a hook and reads as a '
                    'still stretch: check that the first line comes in by then.' % (silent_opening, SILENT_OPENING_MAX))
    words = None
    if info['has_audio']:
        db = levels(video)
        report['sound'] = sound = sound_report(db, seams)
        loud = loudness(video)
        if loud is None:
            problems.append('The video has a sound track but it is silent.')
        else:
            report['loudness'] = loud
            if loud['true_peak'] > PEAK_CEILING:
                problems.append('Peak at %.1f dBTP, above %.0f: it can distort on a phone.' % (loud['true_peak'], PEAK_CEILING))
                send(None, EDITOR, 'Level the volume again with the peak under %.0f dBTP.' % PEAK_CEILING)
            if loud['lufs'] < LOUD_QUIET:
                problems.append('Loudness at %.1f LUFS: too quiet for a phone speaker. Ads sit near %.0f.'
                                % (loud['lufs'], LOUD_AD))
                send(None, EDITOR, 'Level the volume to about %.0f LUFS for an ad, -14 for a social post.' % LOUD_AD)
        if sound['steady_background']:
            report['not_checked'].append('Pauses: the sound never falls far below its loud moments (music or '
                                         'background noise all the way through), so a pause in the speech '
                                         'cannot be measured. Listen for them.')
        for p in sound['pauses']:
            if p['at'] + p['seconds'] <= silent_opening + 0.05:
                continue                    # the planned silent opening: its quiet is the hook
            kind = 'Pause of'
            if p['seconds'] > SILENT_STRETCH:   # say what is really there: dead silence, or the room or music going on
                kind = 'No sound at all for' if p['level_db'] < DEAD_SILENCE else 'Nothing but background sound for'
            problems.append('%s %.2f s at %.1f s.' % (kind, p['seconds'], p['at']))
            if any(p['at'] - 0.05 <= t <= p['at'] + p['seconds'] + 0.05 for t in joins):
                send(p['at'], EDITOR, 'This pause sits on a join. Move the end of the scene before it and the '
                                      'start of the scene after it closer to the words: tighten_pauses does '
                                      'not touch the edges of a scene. Leave it only if it is a planned beat.')
            else:
                send(p['at'], EDITOR, 'Speed through the pause (tighten_pauses) or cut it at the silence, '
                                      'unless it is a planned beat.')
        for t in sound['seams_on_sound']:
            look.append('The join at %.2f s lands on sound: listen 1 s before and after for a cut word '
                        '(music gives a false alarm).' % t)
        if sound['starts_on_sound']:
            look.append('The video starts with sound already playing: check that the first word is whole.')
        if sound['ends_on_sound']:
            look.append('The video ends with sound still playing: check that the last word is whole.')
        if do_transcribe:
            try:
                words, heard_in = transcribe(video, model, language)
                report['language'] = heard_in
            except ImportError:
                report['not_checked'].append('Words and pace: the faster-whisper package is not installed '
                                             '(pip install faster-whisper).')
            except Exception as error:   # no network for the model, no memory: say so and go on
                report['not_checked'].append('Words and pace: transcription failed (%s).' % str(error)[:160])
        else:
            report['not_checked'].append('Words and pace: run again with --transcribe.')
    else:
        report['not_checked'].append('Sound: the video has no sound track.')
    if words:
        report['transcript'] = ' '.join(w[2] for w in words)
        rate = pace(words)
        if rate:
            report['pace'] = rate
            for w in rate['windows_off']:
                problems.append('Pace %s against the rest at %.1f s: "%s".' % (w['against_median'], w['at'], w['words']))
                send(w['at'], EDITOR, 'Change the speed of that scene only, 5 points at a time, until it matches the rest.')
        else:
            report['not_checked'].append('Pace: too little speech to compare windows.')
        unsure = [dict(at=round(w[0], 1), word=w[2], confidence=round(w[3], 2)) for w in words if w[3] < LOW_CONFIDENCE]
        if unsure:
            report['unsure_words'] = unsure
            look.append('%d word(s) the transcriber is unsure of: listen to each one.' % len(unsure))
        if script:
            report['script_differences'] = differences = compare(script, words)
            for d in differences:
                problems.append('At %.1f s the script says "%s" and the video says "%s".' % (d['at'], d['script'], d['heard']))
                send(d['at'], DIRECTOR, 'Listen first. If the word is wrong, look for the line said right in another '
                                        'take (video editor). If there is none, regenerate only that shot, 4 to 8 s, '
                                        'with the word spelled as it sounds.')
    elif script and info['has_audio'] and report.get('sound', {}).get('speaking_seconds'):
        count = len(tokens(script))
        report['pace'] = dict(words_per_minute=round(count / report['sound']['speaking_seconds'] * 60),
                              note='From the word count of the script and the time with sound. Windows were not measured.')
    report['picture'] = picture
    for b in picture['black_frames']:
        problems.append('Black picture at %.2f s for %.2f s.' % (b['at'], b['seconds']))
        send(b['at'], EDITOR, 'Trim the black frames, or cover them with the end of the shot before.')
    for f in picture['frozen']:
        ending = f['seconds'] is None or f['at'] + f['seconds'] >= info['duration'] - 0.1
        if ending:
            look.append('The picture stands still from %.2f s to the end: fine for a planned end card, '
                        'not for a person who should be moving.' % f['at'])
        else:
            problems.append('The picture freezes at %.2f s for %.2f s.' % (f['at'], f['seconds']))
            send(f['at'], EDITOR, 'Cut the frozen stretch or cover it with another take. If it falls in the middle '
                                  'of a line, the Director regenerates only that shot.')
    found = takes(picture['cuts'], info['duration'])
    report['takes'] = takes_report(found, info['duration'])
    for take in found:
        still_end = any(f['seconds'] is None or f['at'] + f['seconds'] >= info['duration'] - 0.1 for f in picture['frozen'])
        if take['seconds'] <= long_take or (take is found[-1] and still_end):
            continue
        problems.append('The picture stays in one framing for %.1f s, from %.1f to %.1f s: a still stretch.'
                        % (take['seconds'], take['start'], take['end']))
        send(take['start'], EDITOR, 'Split it without generating: list the same clip again from the middle of the '
                                    'stretch with "zoom": 1.3 in the plan, or lay a picture of what is being said '
                                    '(the screen, the product, the result) over part of it. If neither fits, the '
                                    'Director regenerates one shot in another framing.')
    for t in picture['flashes']:
        look.append('Picture changes twice within half a second at %.2f s: open the strip of that cut and check '
                    'for an image that flashes or a stray frame left at a join.' % t)
    folder = Path(sheet_folder) if sheet_folder else None
    if folder:
        report['sheets'] = sheets(video, info, folder, seams, picture['cuts'])
        look.append('Open the sheets: nothing over a face or the product, everything that matters inside the green '
                    '4:5 window, every frame around each seam, and every cut strip (the third frame starts the '
                    'new shot: a gesture that restarts, an object that jumps or a face that changes is a finding).')
        look.append('Open takes.jpg, one picture per take. A finding each time: two neighbours show the same place '
                    'from the same side at the same distance; the same place comes three times in a row; a line '
                    'talks about a screen, a product or a result and no take shows it.')
        if len(found) > MAX_TAKES_ON_SHEET:
            report['not_checked'].append('Takes after the first %d are not on takes.jpg.' % MAX_TAKES_ON_SHEET)
        if len(picture['cuts']) > MAX_CUT_STRIPS:
            report['not_checked'].append('Cuts after the first %d: no strip was written.' % MAX_CUT_STRIPS)
    elif seams:
        report['not_checked'].append('Seams: give --sheets to write the frames around each one.')
    else:
        report['not_checked'].append('Seams, cuts and layout: give --sheets, and --seams with the join times.')
    if zooms or before:
        folder.mkdir(parents=True, exist_ok=True)
    for spec in zooms:
        report.setdefault('zooms', []).append(zoom(video, info, folder, spec))
    if before:
        report['before_after'] = diff = changed_parts(before, video, info, folder)
        if 'changed' in diff:
            where = ', '.join('%.2f-%.2f s' % (c['start'], c['end']) + (
                ' (%.2f-%.2f s in the version before)' % (c['was_start'], c['was_end']) if 'was_start' in c else '')
                for c in diff['changed'])
            look.append('Picture changed against the version before: %s. Check that these are exactly the places '
                        'the work orders asked for, and that nothing else moved.%s'
                        % (where or 'nothing', ' ' + diff['note'] if 'note' in diff else ''))
        else:
            look.append(diff['note'])
        report['not_checked'].append('Sound of the two versions: only the picture was compared. Listen to each '
                                     'fixed place, or compare the loudness and the pauses of the two reports.')
    report['verdict'] = ('send back: %d work order(s)' % len(orders)) if orders else \
        'nothing measured is wrong: finish the look list and the frame review before saying it is ready'
    return report


def main(argv=None):
    cli = argparse.ArgumentParser(description='Measure a finished video before it is posted.')
    cli.add_argument('video')
    cli.add_argument('--transcribe', action='store_true')
    cli.add_argument('--language')
    cli.add_argument('--model', default='medium')
    cli.add_argument('--script')
    cli.add_argument('--seams', type=float, nargs='*', default=[])
    cli.add_argument('--sheets')
    cli.add_argument('--zoom', action='append', default=[])
    cli.add_argument('--before')
    cli.add_argument('--silent-opening', type=float, default=0.0)
    cli.add_argument('--long-take', type=float, default=LONG_TAKE)
    args = cli.parse_args(argv)
    for program in ('ffmpeg', 'ffprobe'):
        if not shutil.which(program):
            print('ERROR: the program %s is missing.' % program, file=sys.stderr)
            return 1
    try:
        script = Path(args.script).read_text(encoding='utf8') if args.script else None
        report = review(args.video, args.transcribe, args.model, args.language, script, args.seams, args.sheets,
                        args.zoom, args.before, args.silent_opening, args.long_take)
    except (OSError, ValueError) as error:
        print('ERROR: %s' % error, file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
