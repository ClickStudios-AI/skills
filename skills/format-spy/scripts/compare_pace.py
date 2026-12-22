#!/usr/bin/env python3
"""Measure how dynamic a video is, and compare a new video with its reference.

Usage:
    python compare_pace.py reference.mp4            measure one video
    python compare_pace.py reference.mp4 new.mp4    compare the new video with the reference
    python compare_pace.py reference.mp4 new.mp4 --entrances DIR
                                                    also save, for the opening and for each cut, a strip
                                                    of the first moments of the two videos, reference on top

For each video it reports the cuts (how many, how often, the shortest and the longest shot)
and the movement inside the shots: how much the picture changes from one moment to the next,
how much of the time almost nothing moves, and where in the picture the movement is (nine
zones, three rows from top to bottom). With two videos it also says where the new one is
calmer than the reference, in time and in the picture. Prints a JSON report. "problems" are measured gaps;
the eye still decides, and the strips of --entrances are made for the eye: they show how each
thing comes into the picture, which no number here tells. Needs ffmpeg and ffprobe. Uses only the standard library of
Python 3.9 or newer.
"""
import argparse
import json
import re
import shutil
import statistics
import subprocess
import sys

CUT_SCORE = 0.3        # ffmpeg scene score above which the picture is counted as a new shot
SAMPLE_FPS = 10        # movement is sampled 10 times a second, so videos of any frame rate compare
SIDE = 48              # and on a small grey square, so size, shape and colour do not change the number
ZONE_NAMES = ['top left', 'top centre', 'top right', 'middle left', 'centre', 'middle right',
              'lower left', 'lower centre', 'lower right']
ZONE_OF = [(y * 3 // SIDE) * 3 + (x * 3 // SIDE) for y in range(SIDE) for x in range(SIDE)]
ZONE_SIZE = SIDE * SIDE // 9
CUT_GAP = 0.25         # two changes closer than this are one cut: a flash or a fast transition
CUT_GUARD = 0.15       # samples this close to a cut are left out: a cut is not movement
STILL = 1.0            # mean change under this (0 to 255) reads as a picture where almost nothing moves
SHORTFALL = 0.8        # the new video is flagged when it has under 80% of the reference's cuts or movement
ENTRANCE_FPS = 8       # the strips show 8 moments, one every eighth of a second, from each cut
ENTRANCE_FRAMES = 8
ENTRANCE_HEIGHT = 240
CALM = 0.5             # a second of the new video is calm when under half of the reference's movement


def run(args):
    return subprocess.run(args, capture_output=True, text=True)


def duration(path):
    out = run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path])
    try:
        return float(out.stdout.strip())
    except ValueError:
        raise SystemExit('Could not read "%s" as a video.' % path)


def cuts(path):
    """Seconds where the picture changes to a new shot."""
    out = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-an',
               '-vf', "select='gt(scene,%s)',showinfo" % CUT_SCORE, '-f', 'null', '-'])
    marks = []
    for t in (float(x) for x in re.findall(r'pts_time:([0-9.]+)', out.stderr)):
        if not marks or t - marks[-1] >= CUT_GAP:
            marks.append(round(t, 3))
    return marks


def movement(path):
    """Change of the picture between samples: (second, change in each of the nine zones, 0 to 255)."""
    chain = 'fps=%d,scale=%d:%d,format=gray' % (SAMPLE_FPS, SIDE, SIDE)
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-v', 'error', '-i', path, '-an',
                          '-vf', chain, '-f', 'rawvideo', '-'], capture_output=True).stdout
    size = SIDE * SIDE
    frames = [out[i:i + size] for i in range(0, len(out) - size + 1, size)]
    samples = []
    for n in range(1, len(frames)):
        zones = [0] * 9
        for zone, a, b in zip(ZONE_OF, frames[n - 1], frames[n]):
            zones[zone] += abs(a - b)
        samples.append((n / SAMPLE_FPS, [z / ZONE_SIZE for z in zones]))
    return samples


def measure(path):
    total = duration(path)
    marks = [t for t in cuts(path) if 0.05 < t < total - 0.05]
    edges = [0.0] + marks + [total]
    shots = [round(b - a, 2) for a, b in zip(edges, edges[1:])]
    inside = [(t, z) for t, z in movement(path) if all(abs(t - c) > CUT_GUARD for c in marks)]
    values = [statistics.fmean(z) for _, z in inside]
    seconds = {}
    for (t, _), v in zip(inside, values):
        seconds.setdefault(int(t), []).append(v)
    by_zone = [round(statistics.fmean(z[k] for _, z in inside), 2) if inside else 0.0 for k in range(9)]
    return dict(
        file=path, duration=round(total, 2),
        cuts=len(marks), cut_times=marks,
        cuts_per_10s=round(len(marks) / total * 10, 2) if total else 0,
        shot_median=round(statistics.median(shots), 2), shot_shortest=min(shots), shot_longest=max(shots),
        movement=round(statistics.fmean(values), 2) if values else 0.0,
        still_share=round(sum(v < STILL for v in values) / len(values), 2) if values else 1.0,
        movement_by_second=[round(statistics.fmean(seconds[s]), 2) for s in sorted(seconds)],
        movement_by_zone=[by_zone[0:3], by_zone[3:6], by_zone[6:9]],
    )


def entrances(reference, new, folder):
    """One picture per opening and cut: the first moments after it, reference on top, new below."""
    import os
    os.makedirs(folder, exist_ok=True)
    starts_ref, starts_new = [0.0] + reference['cut_times'], [0.0] + new['cut_times']
    files = []
    for n, (a, b) in enumerate(zip(starts_ref, starts_new), 1):
        target = os.path.join(folder, 'entrance-%02d.jpg' % n)
        row = 'fps=%d,scale=-2:%d,tile=%dx1' % (ENTRANCE_FPS, ENTRANCE_HEIGHT, ENTRANCE_FRAMES)
        span = '%.3f' % (ENTRANCE_FRAMES / ENTRANCE_FPS)
        done = run(['ffmpeg', '-hide_banner', '-nostats', '-v', 'error', '-y',
                    '-ss', '%.3f' % a, '-t', span, '-i', reference['file'],
                    '-ss', '%.3f' % b, '-t', span, '-i', new['file'],
                    '-filter_complex',
                    '[0:v]%s[a];[1:v]%s[b];[b][a]scale2ref=w=iw:h=ih[b2][a2];[a2][b2]vstack' % (row, row),
                    '-frames:v', '1', '-q:v', '3', target])
        if done.returncode == 0:
            files.append(target)
    return files


def ratio(new, old):
    return round(new / old, 2) if old else None


def compare(reference, new):
    problems, look = [], []
    r_cuts, r_move = ratio(new['cuts_per_10s'], reference['cuts_per_10s']), ratio(new['movement'], reference['movement'])
    if r_cuts is not None and r_cuts < SHORTFALL:
        problems.append('Fewer cuts: %.1f every 10 s against %.1f in the reference.'
                        % (new['cuts_per_10s'], reference['cuts_per_10s']))
    if r_move is not None and r_move < SHORTFALL:
        problems.append('Less movement inside the shots: %d%% of the reference. Ask for faster, larger movement '
                        'in the request, or speed the scene up in the edit.' % round(r_move * 100))
    if new['shot_longest'] > reference['shot_longest'] * 1.25 + 0.2:
        problems.append('The longest shot lasts %.1f s against %.1f s in the reference.'
                        % (new['shot_longest'], reference['shot_longest']))
    if new['still_share'] > reference['still_share'] + 0.15:
        problems.append('Almost nothing moves in %d%% of the new video, against %d%% of the reference.'
                        % (round(new['still_share'] * 100), round(reference['still_share'] * 100)))
    ref_zones = [v for row in reference.get('movement_by_zone', []) for v in row]
    new_zones = [v for row in new.get('movement_by_zone', []) for v in row]
    if len(ref_zones) == 9 and len(new_zones) == 9:
        busy = max(STILL, statistics.fmean(ref_zones))
        for name, r, n in zip(ZONE_NAMES, ref_zones, new_zones):
            if r >= busy and n < r * CALM:
                problems.append('The %s of the picture is among the liveliest parts of the reference (%.1f) and '
                                'is almost still in the new video (%.1f). See what moves there in the reference: '
                                'often something placed on top, such as a sticker, a presenter or a label.'
                                % (name, r, n))
    if new['cuts'] != reference['cuts']:
        look.append('The new video has %d cuts against %d in the reference: find which scene is missing or extra '
                    '(a soft transition can hide a cut from this count). The entrance strips are paired in order, '
                    'so from the first cut that differs they show different moments.'
                    % (new['cuts'], reference['cuts']))
    if abs(new['duration'] - reference['duration']) > max(0.5, reference['duration'] * 0.1):
        look.append('Length differs: %.1f s against %.1f s.' % (new['duration'], reference['duration']))
    if r_move is not None and r_move > 1.5:
        look.append('Moves much more than the reference (%d%%). Check that it does not read as restless.'
                    % round(r_move * 100))
    floor = reference['movement'] * CALM
    calm = [s for s, v in enumerate(new['movement_by_second']) if v < floor]
    if calm and reference['movement'] > 0:
        look.append('Calm seconds of the new video, under half of the reference\'s movement: %s.'
                    % ', '.join(str(s) for s in calm[:20]))
    look.append('Watch the two side by side: the numbers do not see what moves, only how much.')
    return dict(reference=reference, new=new,
                ratios=dict(cuts=r_cuts, movement=r_move), problems=problems, look=look)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument('reference')
    cli.add_argument('new', nargs='?')
    cli.add_argument('--entrances', metavar='DIR',
                     help='save a strip of the first second after the opening and after each cut, reference on top')
    args = cli.parse_args()
    for tool in ('ffmpeg', 'ffprobe'):
        if not shutil.which(tool):
            raise SystemExit('%s is not installed, so the videos cannot be measured here.' % tool)
    reference = measure(args.reference)
    report = compare(reference, measure(args.new)) if args.new else reference
    if args.entrances and not args.new:
        report['note'] = '--entrances needs the new video too: no strip was saved.'
    if args.new and args.entrances:
        report['entrances'] = entrances(report['reference'], report['new'], args.entrances)
        expected = min(report['reference']['cuts'], report['new']['cuts']) + 1
        if len(report['entrances']) < expected:
            report['look'].insert(0, 'Only %d of %d entrance strips could be saved: compare the other cuts by eye.'
                                     % (len(report['entrances']), expected))
        report['look'].insert(0, 'Open each strip (reference on top, new below) and compare, cut by cut, how every '
                                 'element comes in: from which side, with which movement, how long it takes, and '
                                 'what it does once in place.')
    json.dump(report, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == '__main__':
    main()
