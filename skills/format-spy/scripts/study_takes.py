#!/usr/bin/env python3
"""Take a reference video apart, take by take, and hold a new script or a new recording to its pace.

Usage:
    python study_takes.py reference.mp4 --out study/
    python study_takes.py reference.mp4 --out study/ --script new.txt
    python study_takes.py reference.mp4 --out study/ --compare new.mp4      (or a narration: new.mp3)

    --out DIR         folder for takes.md (the table), takes.json and one strip of pictures per take
    --language xx     language of the speech, such as en, es, pt, ja; detected when left out
    --model NAME      transcription model: small (default), medium or large-v3 when words come out wrong
    --words FILE      captions of the reference (.srt), used instead of hearing it
    --new-words FILE  captions of the new video (.srt), used instead of hearing it
    --cuts T ...      seconds of cuts the program missed, found by looking at the strips
    --not-cuts T ...  seconds the program took for a cut and are not one (a flash, a fast movement)
    --script FILE     the new lines, one per line of the file: "3: text" for take 3, "4-6: text" for one
                      sentence over takes 4 to 6, "7:" for a take where nobody speaks. A text with no take
                      numbers is timed instead: how long it lasts at the pace of the reference
    --compare FILE    the new video, or only its narration, to compare with the reference

For each take: when it starts and ends, the words said in it, words per second, and how much the
picture moves. For the whole video: words per second, the speed of the speech without the pauses,
every pause, and each sentence with its own pace. Syllables are counted too, because words are longer in some languages than in others:
the limits of --script and --compare use syllables, and words are given for reading.
The columns the program cannot see (what is in the picture, framing, camera, text on screen) are left
empty in takes.md for whoever looks at the strips.

Hearing the words needs the faster-whisper package. Without it and without --words, the table comes out
with no speech and "not_checked" says so. Needs ffmpeg and ffprobe. Prints a JSON summary.
"""
import argparse
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_pace

SURE_CUT = 0.3         # a change of picture this large is a cut
SOFT_CUT = 0.08        # a smaller one is a cut only when it stands far above the moments around it
STANDS_OUT = 6.0       # this many times the largest change around it
AROUND = 0.4           # seconds looked at on each side
PAUSE = 0.3            # silence between two words that is heard as a pause
WORD_GAP = 0.2         # shorter gaps belong to the speech, longer ones do not count as speaking time
TAKE_BAND = 0.15       # a line may have 15% more or fewer syllables than the take it replaces
TAKE_SLACK = 2         # and never less than 2 syllables of room, because short takes have few
TOTAL_BAND = 0.05      # the whole script and the whole recording stay within 5%
STRIP_FRAMES = 4       # a strip has at least 4 pictures, and one for each second of a longer take:
STRIP_MOST = 32        # a person talking for 20 s in one take still has things coming in and out around them
STRIP_ROW = 8
STRIP_HEIGHT = 320
STRIP_FPS = 30
VOWELS = set('aeiouy' 'аеёиоуыэюя' 'αεηιουω')


# --- words ---------------------------------------------------------------------------------------

def _unspaced(c):
    """Scripts written without spaces between words: Chinese, Japanese, Thai, Lao, Khmer, Burmese."""
    return ('\u2e80' <= c <= '\u9fff' or '\uf900' <= c <= '\ufaff' or '\u0e00' <= c <= '\u0eff'
            or '\u1000' <= c <= '\u109f' or '\u1780' <= c <= '\u17ff')


def count_words(text):
    """Words of a text; one for each letter in a script written without spaces."""
    total, inside = 0, False
    for c in unicodedata.normalize('NFC', text):
        kind = unicodedata.category(c)[0]
        if kind == 'M' or (inside and c in "'\u2019-.,"):   # marks, and what joins one word: don't, 1,000
            continue
        if kind in 'LN' and _unspaced(c):
            total, inside = total + 1, False
        elif kind in 'LN':
            total, inside = total + (not inside), True
        else:
            inside = False
    return total


def syllables(text):
    """Rough count of spoken units, for any language: vowel groups in Latin, Cyrillic and Greek, one for
    each character in Chinese, Japanese and Korean, half the letters elsewhere."""
    total = 0
    for word in unicodedata.normalize('NFC', text.lower()).split():
        wide = sum('\u2e80' <= c <= '\u9fff' or '\uac00' <= c <= '\ud7af' for c in word)
        plain = ''.join(c for c in unicodedata.normalize('NFD', word) if not unicodedata.combining(c))
        letters = [c for c in plain if c.isalpha()]
        if wide:
            total += wide
        elif any(c in VOWELS for c in letters):
            total += len(re.findall('[%s]+' % ''.join(sorted(VOWELS)), plain))
        elif letters:
            total += max(1, round(len(letters) / 2))
        total += sum(c.isdigit() for c in plain)     # read aloud, a digit takes at least one syllable
    return total


def read_srt(path):
    """Words with times from captions. Inside a caption the time is shared by the length of each word."""
    clock = r'(\d+):(\d\d):(\d\d)[,.](\d{1,3})'
    seconds = lambda h, m, s, ms: int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, '0')) / 1000
    words, blocks = [], re.split(r'\n\s*\n', Path(path).read_text(encoding='utf-8-sig').replace('\r', ''))
    for block in blocks:
        found = re.search(clock + r'\s*-->\s*' + clock + r'[^\n]*\n(.*)', block, re.S)
        if not found:
            continue
        start, end = seconds(*found.groups()[:4]), seconds(*found.groups()[4:8])
        parts = re.sub(r'<[^>]+>', '', found.group(9)).split()
        weight = sum(len(p) for p in parts)
        for part in parts:
            stop = start + (end - start) * len(part) / weight
            words.append((start, stop, part))
            start, end, weight = stop, end, weight - len(part)
    if not words:
        raise SystemExit('No captions with times found in "%s".' % path)
    return words


def hear(path, model, language):
    """Every word with its time. Raises ImportError without the package."""
    from faster_whisper import WhisperModel      # imported here so that the rest runs without it
    import numpy                                 # comes with faster-whisper
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', '16000',
                          '-f', 'f32le', '-'], capture_output=True).stdout
    if not raw:
        return []
    segments, _ = WhisperModel(model, device='cpu', compute_type='int8').transcribe(
        numpy.frombuffer(raw, numpy.float32), language=language, word_timestamps=True, beam_size=5)
    return joined([(w.start, w.end, w.word) for s in segments for w in s.words])


def joined(pieces):
    """The transcriber splits "260,000" and "step-by-step" into pieces, and only a piece that opens a word
    starts with a space. Puts them together, and drops what has no letter or digit (dots heard in music)."""
    words = []
    for start, end, text in pieces:
        if words and text and not text[0].isspace() and not _unspaced(text[0]):
            words[-1] = (words[-1][0], end, words[-1][2] + text)
        else:
            words.append((start, end, text.strip()))
    return [w for w in words if any(c.isalnum() for c in w[2])]


def remembered(path, model, language, folder):
    """Hears a file once: a second round, after correcting the cuts, reads the words back."""
    info = Path(path).stat()
    key = [str(Path(path).resolve()), info.st_size, info.st_mtime_ns, model, language]
    store = folder / 'words.json'
    saved = json.loads(store.read_text(encoding='utf8')) if store.exists() else []
    for item in saved:
        if item['key'] == key:
            return [tuple(w) for w in item['words']]
    words = hear(path, model, language)
    store.write_text(json.dumps(saved + [dict(key=key, words=words)], ensure_ascii=False), encoding='utf8')
    return words


def sentences(words):
    """Each sentence with its time and pace. It ends at its final mark or at a long silence."""
    groups, group = [], []
    for n, w in enumerate(words):
        group.append(w)
        ends = w[2].rstrip('"\'\u201d\u2019)').endswith(('.', '?', '!', '\u2026', '\u3002', '\uff1f', '\uff01', '\u0964'))
        if ends or n == len(words) - 1 or words[n + 1][0] - w[1] > 2 * PAUSE:
            text, seconds = ' '.join(x[2] for x in group), group[-1][1] - group[0][0]
            groups.append(dict(at=round(group[0][0], 2), seconds=round(seconds, 2), said=text, words=count_words(text),
                               words_per_second=round(count_words(text) / seconds, 2) if seconds > 0 else 0))
            group = []
    return groups


def speech(words, total):
    """The pace of the whole: with the pauses, and without them."""
    if not words:
        return None
    text = ' '.join(w[2] for w in words)
    n, units = count_words(text), syllables(text)
    talking = sum(min(b[0], a[1] + WORD_GAP) - a[0] for a, b in zip(words, words[1:]))
    talking += words[-1][1] - words[-1][0]
    pauses = [dict(at=round(a[1], 2), seconds=round(b[0] - a[1], 2), after=a[2])
              for a, b in zip(words, words[1:]) if b[0] - a[1] > PAUSE]
    span = words[-1][1] - words[0][0]
    return dict(words=n, syllables=units, first_word_at=round(words[0][0], 2), last_word_ends=round(words[-1][1], 2),
                words_per_second=round(n / span, 2) if span else 0,
                syllables_per_second=round(units / span, 2) if span else 0,
                words_per_second_talking=round(n / talking, 2) if talking else 0,
                syllables_per_second_talking=round(units / talking, 2) if talking else 0,
                silence_at_end=round(total - words[-1][1], 2), pauses=pauses, sentences=sentences(words))


# --- takes ---------------------------------------------------------------------------------------

def has_picture(path):
    out = compare_pace.run(['ffprobe', '-v', 'error', '-select_streams', 'V', '-show_entries', 'stream=index',
                            '-of', 'csv=p=0', str(path)])
    return bool(out.stdout.strip())


def pick_cuts(scores):
    """Cuts in a list of (second, change of picture 0 to 1). A small change counts when it stands alone:
    two scenes of the same colours change little, but the moments around the cut change far less."""
    marks = []
    for n, (t, score) in enumerate(scores):
        if score < SOFT_CUT:
            continue
        if score < SURE_CUT:
            near = [s for step in (-1, 1) for s in _side(scores, n, step)]
            if near and score < STANDS_OUT * max(max(near), 0.005):
                continue
        if marks and t - marks[-1][0] < compare_pace.CUT_GAP:
            if score > marks[-1][1]:
                marks[-1] = (t, score)
        else:
            marks.append((t, score))
    return [round(t, 3) for t, _ in marks]


def _side(scores, n, step):
    k = n + step
    while 0 <= k < len(scores) and abs(scores[k][0] - scores[n][0]) <= AROUND:
        yield scores[k][1]
        k += step


def find_cuts(path, total):
    out = compare_pace.run(['ffmpeg', '-hide_banner', '-nostats', '-v', 'error', '-i', str(path), '-an', '-vf',
                            "scale=320:-2,select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file=-",
                            '-f', 'null', '-'])
    scores = [(float(t), float(s)) for t, s in
              re.findall(r'pts_time:([\d.]+)\s+lavfi\.scene_score=([\d.]+)', out.stdout)]
    return [t for t in pick_cuts(scores) if 0.05 < t < total - 0.05]


def split(total, cuts, words, moves=()):
    """The takes. A word belongs to the take where its middle falls."""
    edges, takes = [0.0] + sorted(cuts) + [total], []
    for n, (a, b) in enumerate(zip(edges, edges[1:]), 1):
        last = n == len(edges) - 1
        said = [w for w in words if a <= (w[0] + w[1]) / 2 and ((w[0] + w[1]) / 2 < b or last)]
        text, seconds = ' '.join(w[2] for w in said), b - a
        inside = [v for t, v in moves if a + compare_pace.CUT_GUARD < t < b - compare_pace.CUT_GUARD / 2]
        takes.append(dict(
            take=n, start=round(a, 2), end=round(b, 2), seconds=round(seconds, 2), said=text,
            words=count_words(text), syllables=syllables(text),
            words_per_second=round(count_words(text) / seconds, 2) if seconds else 0,
            movement=round(statistics.fmean(inside), 1) if inside else None))
    return takes


def study(path, words, cuts=(), not_cuts=()):
    total = compare_pace.duration(str(path))
    picture = has_picture(path)
    marks, moves = [], []
    if picture:
        with ThreadPoolExecutor(2) as pool:      # the two readings of the picture at the same time
            found, moved = pool.submit(find_cuts, path, total), pool.submit(compare_pace.movement, str(path))
        marks = [t for t in found.result() if all(abs(t - x) > 0.15 for x in not_cuts)]
        marks += [t for t in cuts if 0 < t < total and all(abs(t - m) > 0.05 for m in marks)]
        moves = [(t, statistics.fmean(z)) for t, z in moved.result()]
    takes = split(total, marks, words, moves)
    lengths = [t['seconds'] for t in takes]
    return dict(file=str(path), duration=round(total, 2), takes=takes, speech=speech(words, total),
                shots=dict(count=len(takes), median=round(statistics.median(lengths), 2),
                           shortest=min(lengths), longest=max(lengths)) if picture else None)


# --- what is written -----------------------------------------------------------------------------

def strips(path, takes, folder):
    """One picture per take, its moments from the first to the last, in rows of up to eight."""
    for old in folder.glob('take-*.jpg'):
        old.unlink()
    wanted = {}
    for t in takes:
        count = min(STRIP_MOST, max(STRIP_FRAMES, round(t['seconds']) + 1))
        first, last = math.ceil(t['start'] * STRIP_FPS) + 1, math.ceil(t['end'] * STRIP_FPS) - 2
        last = max(first, last)
        wanted[t['take']] = sorted({round(first + k * (last - first) / (count - 1)) for k in range(count)})
    every = sorted({n for frames in wanted.values() for n in frames})
    files = []
    with tempfile.TemporaryDirectory() as tmp:
        # The video is read once, however many takes it has.
        chain = "fps=%d,select='%s',setpts=N/(%d*TB),scale=-2:%d,setsar=1" % (
            STRIP_FPS, '+'.join('eq(n,%d)' % n for n in every), STRIP_FPS, STRIP_HEIGHT)
        compare_pace.run(['ffmpeg', '-v', 'error', '-i', str(path), '-an', '-vf', chain,
                          '-q:v', '2', str(Path(tmp) / '%05d.jpg')])
        place = {n: k for k, n in enumerate(every, 1)}
        for t in takes:
            frames = [place[n] for n in wanted[t['take']] if (Path(tmp) / ('%05d.jpg' % place[n])).exists()]
            if not frames:
                continue
            target = folder / ('take-%02d.jpg' % t['take'])
            done = compare_pace.run(['ffmpeg', '-v', 'error', '-y', '-start_number', str(frames[0]),
                                     '-i', str(Path(tmp) / '%05d.jpg'), '-vf',
                                     'trim=end_frame=%d,tile=%dx%d' % (len(frames), min(len(frames), STRIP_ROW),
                                                                       -(-len(frames) // STRIP_ROW)),
                                     '-frames:v', '1', '-q:v', '3', str(target)])
            if done.returncode == 0 and target.exists():
                files.append(str(target))
    return files


def table(result):
    """The table in Markdown, with the columns only eyes and ears can fill left empty."""
    lines = ['# Take by take', '', '%.1f s, %d takes.' % (result['duration'], len(result['takes']))]
    s = result['speech']
    if s:
        lines.append('%d words, %.2f words a second (%.2f while talking), %d pauses over %.1f s.'
                     % (s['words'], s['words_per_second'], s['words_per_second_talking'], len(s['pauses']), PAUSE))
    lines += ['', '| Take | Time | Seconds | Said | Words | Words/s | Movement | Seen | Framing and camera | '
              'Text on screen | Sound |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for t in result['takes']:
        lines.append('| %d | %.2f to %.2f | %.2f | %s | %d | %.1f | %s |  |  |  |  |' % (
            t['take'], t['start'], t['end'], t['seconds'], t['said'].replace('|', '/') or '(nobody speaks)',
            t['words'], t['words_per_second'], '-' if t['movement'] is None else t['movement']))
    return '\n'.join(lines) + '\n'


def read_script(text, takes):
    """Lines of the new script: [(first take, last take, words to say)]. Every take once, in order."""
    lines, expected = [], 1
    for number, raw in enumerate(text.lstrip('\ufeff').splitlines(), 1):
        if not raw.strip():
            continue
        found = re.match(r'\s*(\d+)\s*(?:-\s*(\d+))?\s*:\s*(.*)$', raw)
        if not found:
            raise SystemExit('Line %d of the script needs the take in front, such as "3: text" or "4-6: text".' % number)
        first, last = int(found.group(1)), int(found.group(2) or found.group(1))
        if first != expected or last < first or last > takes:
            raise SystemExit('Line %d of the script should start at take %d and stay within the %d takes.'
                             % (number, expected, takes))
        lines.append((first, last, found.group(3).strip()))
        expected = last + 1
    if expected != takes + 1:
        raise SystemExit('The script stops at take %d and the reference has %d.' % (expected - 1, takes))
    return lines


DIGITS = ('There are digits in the script: write numbers and prices the way they are said, or the count is wrong.')


def numbered(text):
    lines = [x for x in text.lstrip('\ufeff').splitlines() if x.strip()]
    return bool(lines) and bool(re.match(r'\s*\d+\s*(-\s*\d+)?\s*:', lines[0]))


def timed(result, text):
    """How long a finished text lasts when it is spoken at the pace of the reference, line by line."""
    pace, at, rows = result['speech']['syllables_per_second'], 0.0, []
    for said in (x.strip() for x in text.lstrip('\ufeff').splitlines()):
        if said:
            seconds = syllables(said) / pace
            rows.append(dict(at=round(at, 1), seconds=round(seconds, 1), said=said, words=count_words(said)))
            at += seconds
    return dict(lines=rows, words=sum(r['words'] for r in rows), seconds=round(at, 1),
                look=[DIGITS] if re.search(r'\d', text) else [])


def fit(result, text):
    """Does each new line fit the time of the take it replaces, at the pace of the reference?"""
    takes, rows, problems = result['takes'], [], []
    for first, last, said in read_script(text, len(takes)):
        group = takes[first - 1:last]
        seconds = sum(t['seconds'] for t in group)
        old, new = sum(t['syllables'] for t in group), syllables(said)
        name = 'Take %d' % first if first == last else 'Takes %d to %d' % (first, last)
        rows.append(dict(takes=[first, last], seconds=round(seconds, 2), said=said,
                         words=count_words(said), reference_words=sum(t['words'] for t in group),
                         words_per_second=round(count_words(said) / seconds, 2),
                         syllables=new, reference_syllables=old))
        if abs(new - old) > max(TAKE_SLACK, old * TAKE_BAND):
            if old == 0:
                problems.append('%s: nobody speaks there in the reference and the new line has %d words.'
                                % (name, count_words(said)))
            elif new == 0:
                problems.append('%s: the reference speaks there (%d words) and the new version is silent.'
                                % (name, rows[-1]['reference_words']))
            else:
                problems.append('%s: %s by about %d syllables (%d against %d in %.1f s).'
                                % (name, 'too long' if new > old else 'too short', abs(new - old), new, old, seconds))
    old, new = sum(r['reference_syllables'] for r in rows), sum(r['syllables'] for r in rows)
    if old and abs(new / old - 1) > TOTAL_BAND:
        problems.append('The whole script has %+d%% syllables against the reference.' % round((new / old - 1) * 100))
    look = []
    if re.search(r'\d', ' '.join(r['said'] for r in rows)):
        look.append(DIGITS)
    return dict(lines=rows, syllables=new, reference_syllables=old, problems=problems, look=look)


def compare(reference, new):
    """The recording against the reference: speed of the speech, pauses, start, and each take in order."""
    problems, look, speed = [], [], None
    a, b = reference['speech'], new['speech']
    if a and not b:
        problems.append('Nobody speaks in the new version.')
    elif b and not a:
        problems.append('The new version has speech and the reference has none.')
    elif a and b:
        speed = round(a['syllables_per_second'] / b['syllables_per_second'], 2) if b['syllables_per_second'] else None
        gap = b['syllables_per_second'] / a['syllables_per_second'] - 1 if a['syllables_per_second'] else 0
        if abs(gap) > TOTAL_BAND:
            problems.append('The speech is %d%% %s than the reference (%.2f words a second against %.2f). '
                            'Speed %.2f in the edit gives the same pace.'
                            % (round(abs(gap) * 100), 'slower' if gap < 0 else 'faster',
                               b['words_per_second'], a['words_per_second'], speed))
        longest = max([p['seconds'] for p in a['pauses']] + [PAUSE])
        for p in b['pauses']:
            if p['seconds'] > longest + 0.15:
                problems.append('A pause of %.1f s at %.1f s, after "%s": the longest of the reference is %.1f s.'
                                % (p['seconds'], p['at'], p['after'], longest))
        if new['shots'] and abs(b['first_word_at'] - a['first_word_at']) > 0.5:
            look.append('The first word comes at %.1f s, against %.1f s in the reference.'
                        % (b['first_word_at'], a['first_word_at']))
    rows = []
    if reference['shots'] and new['shots']:
        if reference['shots']['count'] != new['shots']['count']:
            look.append('%d takes against %d in the reference: the takes are not compared one by one. '
                        'Study the new video on its own too and look at its strips: a cut may be missing, extra or hidden.'
                        % (new['shots']['count'], reference['shots']['count']))
        else:
            for r, n in zip(reference['takes'], new['takes']):
                rows.append(dict(take=r['take'], seconds=[r['seconds'], n['seconds']],
                                 words_per_second=[r['words_per_second'], n['words_per_second']]))
                if abs(n['seconds'] - r['seconds']) > max(0.3, r['seconds'] * 0.2):
                    problems.append('Take %d lasts %.1f s against %.1f s in the reference.'
                                    % (r['take'], n['seconds'], r['seconds']))
    return dict(speed_to_match=speed, takes=rows, problems=problems, look=look)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('reference')
    cli.add_argument('--out', required=True, metavar='DIR')
    cli.add_argument('--language')
    cli.add_argument('--model', default='small')
    cli.add_argument('--words', metavar='SRT')
    cli.add_argument('--new-words', metavar='SRT')
    cli.add_argument('--cuts', nargs='+', type=float, default=[], metavar='T')
    cli.add_argument('--not-cuts', nargs='+', type=float, default=[], metavar='T')
    cli.add_argument('--script', metavar='FILE')
    cli.add_argument('--compare', metavar='FILE')
    args = cli.parse_args(argv)
    for tool in ('ffmpeg', 'ffprobe'):
        if not shutil.which(tool):
            raise SystemExit('%s is not installed, so the video cannot be taken apart here.' % tool)
    not_checked = []
    folder = Path(args.out)
    folder.mkdir(parents=True, exist_ok=True)

    def words_of(path, captions, language):
        if captions:
            return read_srt(captions)
        try:
            return remembered(path, args.model, language, folder)
        except ImportError:
            not_checked.append('The words of "%s" were not heard: install faster-whisper, or give the captions '
                               'in a .srt file.' % Path(path).name)
            return []

    result = study(args.reference, words_of(args.reference, args.words, args.language), args.cuts, args.not_cuts)
    if result['shots']:
        result['strips'] = strips(args.reference, result['takes'], folder)
    (folder / 'takes.md').write_text(table(result), encoding='utf8')
    report = dict(reference=result)
    if args.script:
        if result['speech']:
            text = Path(args.script).read_text(encoding='utf8')
            report['script'] = (fit if numbered(text) else timed)(result, text)
        else:
            not_checked.append('The script was not measured: the reference has no words to compare with.')
    if args.compare:
        # The language of the new version is left to be detected: it may not be the one of the reference.
        new = study(args.compare, words_of(args.compare, args.new_words, None))
        report['new'] = new
        if any('not heard' in line for line in not_checked):
            not_checked.append('The speech of the two versions was not compared.')
            new['speech'] = result['speech'] = None
        report['comparison'] = compare(result, new)
    report['look'] = ['Open every strip before writing: the program finds cuts, it does not see what is in the picture. '
                      'A slow dissolve can hide a cut and a flash can look like one.']
    if result['speech']:
        report['look'].append('Read the words against the video: a name or a brand may have been heard wrong.')
    report['not_checked'] = not_checked
    (folder / 'takes.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf8')
    json.dump(report, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == '__main__':
    main()
