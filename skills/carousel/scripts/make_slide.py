#!/usr/bin/env python3
"""Draw carousel slides and single pictures from a plan: title, photo, text, price, fitted and checked. No credits.

Usage:
    python make_slide.py plan.json                  draw every slide and a contact sheet, and say what does not fit
    python make_slide.py plan.json --check          only check the plan and the fit, save nothing
    python make_slide.py plan.json --before old/    also save before-after.jpg: the old slides above the new ones

The plan is a JSON file:
    {
      "format": "4:5",                  4:5 (feed, 1080x1350), 1:1 (1080x1080) or 9:16 (story, 1080x1920)
      "output": "carousel",             folder that receives 01.jpg, 02.jpg ... and contact-sheet.jpg
      "font": "Brand-Bold.ttf",         optional: a bold font file; without it a bold font of the computer is used
      "colours": {"highlight": "#FFE14D"},      optional: highlight, ink, paper, tint, alert, grey
      "swipe": "swipe",                 the swipe call of a slide that has none of its own; "" leaves it out
      "slides": [
        {"label": "MISTAKE 1", "title": "Is your *coffee* bitter?", "image": "cup.jpg", "focus": [0.5, 0.3],
         "text": "It is the water, not the beans.", "swipe": "So what do I change?"},
        {"title": "Three fixes that cost nothing", "list": ["Cooler water", "Coarser grind", "Fresh beans"]},
        {"title": "Before and after", "images": ["before.jpg", "after.jpg"], "captions": ["Monday", "Friday"]},
        {"title": "Try the *house blend*", "image": "bag.png", "list": ["Roasted this week", "Ground to order"],
         "price_label": "250 g", "price_was": "$15", "price": "$12", "price_note": "Free delivery this week"}
      ]
    }

In a title, text, list item or caption, *stars* put the highlight band behind the words and ~tildes~ put the alert
band, for the one word that warns. "background" of a slide is paper, tint, dark or a colour like "#EAF2FF"; left
out, paper and tint take turns. "focus" is where the subject is in the photo, as fractions of its width and height,
so the crop keeps it. "fit": "contain" shows the whole photo instead of filling the card. "sub" is a grey line under
the title. A list and a price on the same slide go side by side: what you get on the left, the price on the right
in a block of its own; "price_was" is the old price, struck out. A photo with a transparent background (a product cut
out of its own) stands on the slide whole, with no card around it. "button" draws a call; leave it out of an ad,
where the network puts its own button. "swipe" on a slide is its own call, in the reader's language: one that says what comes next pulls more
than the bare word. The last slide has none; false or true on a slide decides it by hand. With --before, the old
slides go in one row and under them only the slides that changed.

The title starts at the largest size and comes down only until everything fits; the photo never gets shorter than
a third of a feed slide; two photos side by side always get the same height. Paths are read from the folder of the
plan. Needs Python 3.9 or newer and Pillow (pip install pillow). Text that runs right to left is not drawn.
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import namedtuple
from pathlib import Path

SIZES = {'4:5': (1080, 1350), '1:1': (1080, 1080), '9:16': (1080, 1920)}
# Top and bottom of the band that holds the content. A story plays under the bars of the app: the title starts
# below the top one and nothing that matters goes under the reply bar.
SAFE = {'4:5': (0, 1350), '1:1': (0, 1080), '9:16': (250, 1640)}
SIDE, TOP, BOTTOM, GAP, INNER = 60, 56, 92, 30, 22
# A slide that ends in words keeps this much more room, so the last line stays clear of the swipe call.
SWIPE_ROOM = 68
SWIPE_FROM_BOTTOM = 36
TITLE_BIG, TITLE_SMALL, TITLE_MIN = 76, 62, 44   # under 45 letters a title starts big
TITLE_GROWS = 16                                 # and grows this much more while it keeps its lines
TITLE_KEEPS = 56                                 # the title gives up size to here before the text gives up any
TEXT, TEXT_KEEPS, TEXT_MIN = 46, 38, 32
ROOMY, ROOMY_TOP, ROOMY_FILLS = 1.25, 2.0, 0.8   # a slide without a photo draws its words this much larger, and
                                                 # larger still, up to twice, until they fill this share of it
LABEL, SUB, PRICE, PRICE_SMALL, BUTTON, SWIPE, CHIP = 32, 38, 88, 30, 38, 32, 30
MIN_IMAGE = {'4:5': 330, '1:1': 260, '9:16': 330}
PAIR_GAP, PAIR_MAX = 28, 700
OFFER_LEFT, OFFER_GAP, OFFER_PAD = 0.56, 36, 30   # a list beside a price: share of the list, gap, padding of the block
RADIUS = 34
CROP_SAYS = 0.75        # when the card shows less than this share of a photo, the program says so
# The band runs from above the accents to below the tails of g, p and y, so it never cuts a letter.
BAND_UP, BAND_DOWN, BAND_SIDE = 0.86, 0.26, 10
BAND_WHOLE = 3          # a band of up to this many words stays on one line
LEADING = 1.08          # lines of a title without a band
LEADING_BAND = 1.24     # with a band on two lines in a row, the bands must not touch
LEADING_TEXT = 1.2
COLOURS = dict(highlight='#FFE14D', ink='#141414', paper='#F7F6F2', tint='', alert='#E5372B', grey='#5E5E58')
SLIDE_KEYS = {'label', 'title', 'sub', 'image', 'images', 'captions', 'focus', 'fit', 'list', 'text',
              'price_label', 'price_was', 'price', 'price_note', 'button', 'background', 'swipe', 'output'}
PLAN_KEYS = {'format', 'output', 'font', 'colours', 'swipe', 'slides'}
FONTS = ['Inter-ExtraBold', 'Inter-Bold', 'Poppins-ExtraBold', 'Poppins-Bold', 'Montserrat-ExtraBold',
         'Montserrat-Bold', 'NotoSans-Bold', 'Roboto-Bold', 'OpenSans-Bold', 'Arial Bold', 'arialbd',
         'Helvetica', 'LiberationSans-Bold', 'DejaVuSans-Bold', 'NotoSansCJK-Bold', 'NotoSansCJKjp-Bold']
FONT_FOLDERS = ['/usr/share/fonts', '/usr/local/share/fonts', '~/.fonts', '~/.local/share/fonts',
                '/System/Library/Fonts', '/Library/Fonts', '~/Library/Fonts', 'C:/Windows/Fonts']

Tok = namedtuple('Tok', 'text style space breaks')
MARKS = re.compile(r'(\*[^*\n]+\*|~[^~\n]+~)')


class PlanError(Exception):
    pass


def plain(text):
    """The text without the marks of the bands."""
    return re.sub(r'[*~]', '', text or '')


def wide(char):
    return unicodedata.east_asian_width(char) in 'WF'


def parse(text):
    """Words of a text, each with its band ('' none, 'mark' highlight, 'alert') and whether a space or a line
    break may come before it. A newline in the text is a break the writer chose."""
    out = []
    glued = False                      # the next word touches the one before it, as in *word*?
    for part in MARKS.split(text or ''):
        style, whole = '', False
        if len(part) > 2 and part[0] == part[-1] and part[0] in '*~':
            style, part = ('mark' if part[0] == '*' else 'alert'), part[1:-1]
            # A short band is not split in two lines: up to three words, or eight characters without spaces.
            whole = len(part.split()) <= BAND_WHOLE and not (any(wide(c) for c in part) and len(part) > 8)
        opened = len(out)
        for n, row in enumerate(part.split('\n')):
            if n:
                out.append(Tok('\n', '', False, True))
                glued = False
            if row[:1].isspace():
                glued = False
            for word in row.split():
                free = not glued and bool(out) and out[-1].text != '\n'
                if any(wide(c) for c in word):
                    # Writing without spaces between words breaks at any character, except before a closing sign.
                    for i, c in enumerate(word):
                        closes = unicodedata.category(c) in ('Pe', 'Pf', 'Po')
                        # A band that follows such writing with no space between may still start a line.
                        parts = i > 0 or free or (wide(c) and bool(out) and out[-1].text != '\n')
                        out.append(Tok(c, style, free and i == 0 and not wide(c),
                                       parts and not closes and not (whole and len(out) > opened)))
                else:
                    out.append(Tok(word, style, free, free and not (whole and len(out) > opened)))
                glued = False
            glued = bool(row) and not row[-1:].isspace()
    return out


def line_width(line, measure):
    return sum(measure(t.text) + (measure(' ') if t.space and i else 0) for i, t in enumerate(line))


def wrap(tokens, width, measure):
    """Lines no wider than width. measure(text) is the width of a text in pixels. Words that may not be parted
    (a sign after its word, a short band) move to the next line together."""
    lines, line, used, space = [], [], 0.0, measure(' ')
    groups = []
    for tok in tokens:
        if groups and not tok.breaks and tok.text != '\n' and groups[-1][-1].text != '\n':
            groups[-1].append(tok)
        else:
            groups.append([tok])
    for group in groups:
        if group[0].text == '\n':
            lines.append(line)
            line, used = [], 0.0
            continue
        size = line_width([group[0]._replace(space=False)] + group[1:], measure)
        gap = space if group[0].space and line else 0
        if line and group[0].breaks and used + gap + size > width:
            lines.append(line)
            line, used, gap = [], 0.0, 0
        line.extend(group)
        used += gap + size
    if line:
        lines.append(line)
    return lines


def balance(tokens, width, measure):
    """The same number of lines as wrap, with lines of near the same length: no word left alone at the end."""
    lines = wrap(tokens, width, measure)
    if len(lines) < 2 or any(t.text == '\n' for t in tokens):
        return lines
    low, high = 0.0, float(width)
    while high - low > 4:
        middle = (low + high) / 2
        tried = wrap(tokens, middle, measure)
        if len(tried) <= len(lines) and all(line_width(x, measure) <= middle for x in tried):
            high = middle
        else:
            low = middle
    return wrap(tokens, high, measure)


def set_text(text, size, width, measure, leading=LEADING_TEXT, even=True):
    """A block of text at one size: its lines, the distance between them and whether a word is wider than the slide.
    even balances the lines; without it the lines are only counted, which is all the search for a size needs."""
    at = lambda s: measure(s, size)
    tokens = parse(text)
    lines = balance(tokens, width, at) if even else wrap(tokens, width, at)
    banded = [any(t.style for t in line) for line in lines]
    if any(a and b for a, b in zip(banded, banded[1:])):
        leading = max(leading, LEADING_BAND)
    pitch = round(size * leading)
    widths = [line_width(line, at) for line in lines]
    return dict(lines=lines, size=size, pitch=pitch, h=pitch * len(lines), widths=widths,
                too_wide=any(w > width + 1 for w in widths))


def steps(title):
    """Sizes to try, in order: the title gives first, then the text, and neither goes under its floor."""
    text = TEXT
    yield title, text
    while title > TITLE_KEEPS:
        title -= 2
        yield title, text
    while text > TEXT_KEEPS:
        text -= 2
        yield title, text
    while title > TITLE_MIN:
        title -= 2
        yield title, text
    while text > TEXT_MIN:
        text -= 2
        yield title, text


def build(slide, width, measure, title, text, body=1.0, even=True):
    """The blocks of a slide above and below the photo, each with its height and the gap that follows it.
    body is how much larger the words are drawn on a slide without a photo, where they are the picture."""
    scale = text / TEXT
    lay = lambda words, size, wide, leading=LEADING_TEXT: set_text(words, size, wide, measure, leading, even)
    top, bottom = [], []
    if slide.get('label'):
        top.append(dict(kind='label', gap=10, **lay(slide['label'], round(LABEL * body), width)))
    if slide.get('title'):
        top.append(dict(kind='title', gap=14, **lay(slide['title'], title, width, LEADING)))
    if slide.get('sub'):
        top.append(dict(kind='sub', gap=0, **lay(slide['sub'], round(SUB * scale), width)))
    beside = bool(slide.get('list') and slide.get('price'))     # what you get on the left, the price on the right
    listing = None
    if slide.get('list'):
        size = round(40 * scale * body)
        tick = round(size * 1.15)                 # the tick grows with the words it stands beside
        room = (round(width * OFFER_LEFT) if beside else width) - tick - 16
        items = [lay(item, size, room) for item in slide['list']]
        height = sum(max(i['h'], tick) for i in items) + 16 * (len(items) - 1)
        listing = dict(kind='list', gap=INNER, items=items, size=size, tick=tick, h=height,
                       too_wide=any(i['too_wide'] for i in items))
        if not beside:
            bottom.append(listing)
    if slide.get('text'):
        bottom.append(dict(kind='text', gap=INNER, **lay(slide['text'], round(text * body), width)))
    if slide.get('price'):
        room = width - round(width * OFFER_LEFT) - OFFER_GAP - 2 * OFFER_PAD if beside else width
        rows = []
        for key, size, lead in (('price_label', PRICE_SMALL, 1.3), ('price_was', 36, 1.3), ('price', PRICE, 1.05),
                                ('price_note', 30, 1.3)):
            if slide.get(key):
                size = round(size * body)
                row = lay(slide[key], size, room, lead)
                while beside and key == 'price' and (row['too_wide'] or len(row['lines']) > 1) and size > 44:
                    size -= 4                     # the price stays on one line of its block, as large as it fits
                    row = lay(slide[key], size, room, lead)
                rows.append((key, row))
        pricing = dict(kind='price', gap=INNER, rows=rows, h=sum(r['h'] for _, r in rows) + 4 * (len(rows) - 1),
                       too_wide=any(r['too_wide'] for _, r in rows))
        if beside:
            card = pricing['h'] + 2 * OFFER_PAD
            bottom.append(dict(kind='offer', gap=INNER, list=listing, price=pricing, card=card,
                               h=max(listing['h'], card), too_wide=listing['too_wide'] or pricing['too_wide']))
        else:
            bottom.append(pricing)
    if slide.get('button'):
        label = lay(slide['button'], round(BUTTON * body), width - 92)
        bottom.append(dict(kind='button', gap=INNER, label=label, h=label['h'] + 44 + 8, too_wide=label['too_wide']))
    for group in (top, bottom):
        if group:
            group[-1]['gap'] = 0
    return top, bottom


def compose(slide, fmt, measure, swipe=True, ratios=None):
    """Where everything goes on one slide. Returns the blocks with their place, the sizes that fitted and what
    is wrong. measure(text, size) is the width of a text; ratios are width / height of the photos of a pair."""
    canvas_w, _ = SIZES[fmt]
    safe_top, safe_bottom = SAFE[fmt]
    width = canvas_w - 2 * SIDE
    pair = slide.get('images')
    photo = bool(slide.get('image') or pair)
    ends_in_words = any(slide.get(k) for k in ('list', 'text', 'price', 'button'))
    area_top = safe_top + TOP
    area_h = safe_bottom - BOTTOM - (SWIPE_ROOM if swipe and ends_in_words else 0) - area_top
    least = MIN_IMAGE[fmt] if photo else 0
    chips = round(CHIP * 1.2) + 16 + 16 if pair and slide.get('captions') else 0
    short = len(plain(slide.get('title', ''))) < 45
    start = TITLE_BIG if short else TITLE_SMALL
    if slide.get('title'):
        # The title takes the largest size that keeps its lines: one that leaves room at the sides looks timid.
        lines = len(set_text(slide['title'], start, width, measure, LEADING, False)['lines'])
        for size in range(start + 2, (TITLE_BIG + TITLE_GROWS if short else TITLE_BIG) + 1, 2):
            tried = set_text(slide['title'], size, width, measure, LEADING, False)
            if len(tried['lines']) > lines or tried['too_wide']:
                break
            start = size
    problems, notes = [], []
    body = 1.0 if photo else ROOMY
    for title, text in steps(start):
        top, bottom = build(slide, width, measure, title, text, body, even=False)
        groups = [g for g in (top, [1] if photo else [], bottom) if g]
        fixed = sum(b['h'] + b['gap'] for b in top + bottom) + GAP * (len(groups) - 1) + chips
        free = area_h - fixed
        too_wide = any(b.get('too_wide') for b in top + bottom)
        if free >= least and not too_wide:
            break
    else:
        problems.append('a word is wider than the slide: break it or shorten it' if too_wide else
                        'too much for one slide: cut words or split it in two')
    if not photo and not problems:
        # Words alone are the picture of the slide: they grow together until they fill it, the title keeping its lines.
        rows = lambda blocks: [len(b['lines']) for b in blocks if b['kind'] == 'title']
        long = lambda blocks: max([len(b['lines']) for b in blocks if b['kind'] == 'text'] + [0])
        kept, most, grown = rows(top), max(long(bottom), 4), 1.0
        while body * (grown + 0.05) <= ROOMY_TOP:
            more = grown + 0.05
            a, b = build(slide, width, measure, round(title * more), text, body * more, even=False)
            height = sum(x['h'] + x['gap'] for x in a + b) + (GAP if a and b else 0)
            if (height > area_h * ROOMY_FILLS or any(x.get('too_wide') for x in a + b) or rows(a) != kept
                    or long(b) > most):
                break
            grown = more
        title, body = round(title * grown), body * grown
        top, bottom = build(slide, width, measure, title, text, body, even=False)
        free = area_h - sum(x['h'] + x['gap'] for x in top + bottom) - (GAP if top and bottom else 0)
    top, bottom = build(slide, width, measure, title, text, body)     # the sizes are found: now balance the lines
    photo_h = 0
    if pair:
        ratios = ratios or [0.75, 0.75]
        photo_h = int(min(max(free, 0), PAIR_MAX, (width - PAIR_GAP) / sum(ratios)))
    elif photo:
        photo_h = max(int(free), 0)
    spare = max(free - photo_h, 0) if (pair or not photo) else 0
    y = area_top + spare / 2          # what does not fill the slide sits in the middle of it
    blocks = []
    for block in top:
        blocks.append(dict(block, x=SIDE, y=round(y), w=width))
        y += block['h'] + block['gap']
    if top and (photo or bottom):
        y += GAP
    if photo:
        blocks.append(dict(kind='pair' if pair else 'image', x=SIDE, y=round(y), w=width, h=photo_h, chips=chips,
                           ratios=ratios))
        y += photo_h + chips + (GAP if bottom else 0)
    for block in bottom:
        blocks.append(dict(block, x=SIDE, y=round(y), w=width))
        y += block['h'] + block['gap']
    if slide.get('title') and title < TITLE_KEEPS and not problems:
        notes.append('the title came down to %d px to fit: shorten it or cut the text below' % title)
    if slide.get('text') and len(next(b for b in bottom if b['kind'] == 'text')['lines']) > 4:
        notes.append('the text takes more than 4 lines: a slide is read in two seconds')
    if len(slide.get('list') or []) > 5:
        notes.append('more than 5 items in the list: nobody reads the sixth')
    if not photo:
        notes.append('no picture: words alone hold less, give it a photo that shows what it says when there is one')
    return dict(blocks=blocks, title=title, text=text, problems=problems, notes=notes, swipe=swipe,
                bottom=round(y), limit=area_top + area_h)


def right_to_left(text):
    return any(unicodedata.bidirectional(c) in ('R', 'AL') for c in text or '')


def words_of(slide):
    parts = [slide.get(k, '') for k in ('label', 'title', 'sub', 'text', 'price_label', 'price_was', 'price', 'price_note',
                                        'button')]
    return ' '.join([p for p in parts if p] + list(slide.get('list') or []) + list(slide.get('captions') or []))


def read_plan(plan):
    """Checks the shape of the plan and fills what was left out. Raises PlanError on what cannot be drawn."""
    if not isinstance(plan, dict):
        raise PlanError('the plan is a JSON object with "slides"')
    unknown = sorted(set(plan) - PLAN_KEYS)
    if unknown:
        raise PlanError('not a field of the plan: ' + ', '.join(unknown))
    fmt = plan.get('format', '4:5')
    if fmt not in SIZES:
        raise PlanError('format is 4:5, 1:1 or 9:16, not %s' % fmt)
    slides = plan.get('slides')
    if not isinstance(slides, list) or not slides:
        raise PlanError('the plan has no slides')
    colours = dict(COLOURS)
    for key, value in (plan.get('colours') or {}).items():
        if key not in COLOURS or not re.fullmatch(r'#[0-9a-fA-F]{6}', str(value)):
            raise PlanError('colours takes highlight, ink, paper, tint, alert and grey, each as #RRGGBB')
        colours[key] = value
    if not colours['tint']:
        colours['tint'] = mix(colours['highlight'], '#FFFFFF', 0.78)
    out = []
    for n, slide in enumerate(slides, 1):
        if not isinstance(slide, dict):
            raise PlanError('slide %d is not an object' % n)
        unknown = sorted(set(slide) - SLIDE_KEYS)
        if unknown:
            raise PlanError('slide %d: not a field of a slide: %s' % (n, ', '.join(unknown)))
        if slide.get('image') and slide.get('images'):
            raise PlanError('slide %d: use "image" or "images", not both' % n)
        if slide.get('images') and len(slide['images']) != 2:
            raise PlanError('slide %d: "images" takes exactly two photos, side by side' % n)
        if not any(slide.get(k) for k in ('title', 'image', 'images', 'text', 'list')):
            raise PlanError('slide %d is empty' % n)
        if right_to_left(words_of(slide)):
            raise PlanError('slide %d: text that runs right to left is not drawn by this program' % n)
        slide = dict(slide)
        slide.setdefault('background', 'paper' if n % 2 else 'tint')
        slide.setdefault('output', '%02d.jpg' % n)
        word = plan.get('swipe', 'swipe')
        own = slide.get('swipe', n < len(slides))
        slide['swipe'] = own if isinstance(own, str) else (word if own else '')
        out.append(slide)
    return dict(format=fmt, output=plan.get('output', 'slides'), font=plan.get('font'), colours=colours, slides=out,
                word=plan.get('swipe', 'swipe'))


def review(plan):
    """What a reader of the whole carousel would notice, slide against slide. plan comes from read_plan."""
    notes, seen = [], {}
    for n, slide in enumerate(plan['slides'], 1):
        for path in [slide.get('image')] + list(slide.get('images') or []):
            if path and path in seen:
                notes.append('slide %d repeats the photo of slide %d: every slide shows something new' % (n, seen[path]))
            elif path:
                seen[path] = n
    alerts = sum(len(re.findall(r'~[^~\n]+~', words_of(s))) for s in plan['slides'])
    if alerts > 2:
        notes.append('the alert band is used %d times: past 2 it stops warning' % alerts)
    grounds = [s['background'] for s in plan['slides']]
    if len(grounds) > 2 and any(a == b == c for a, b, c in zip(grounds, grounds[1:], grounds[2:])):
        notes.append('three slides in a row on the same background: the swipe does not show')
    if len(plan['slides']) > 1 and not plan['slides'][0].get('title'):
        notes.append('the first slide has no title: the cover is what stops the thumb')
    bare = sum(1 for s in plan['slides'] if s['swipe'] and s['swipe'] == plan.get('word'))
    if bare:
        notes.append('%d slides only say "%s": a call that says what comes next pulls more' % (bare, plan['word']))
    if len(plan['slides']) == 1 and plan['slides'][0].get('button'):
        notes.append('one picture with a drawn button: the network puts its own button under an ad, so give the room '
                     'to the picture and the price')
    if len(plan['slides']) > 10:
        notes.append('%d slides: past 10 few people reach the end' % len(plan['slides']))
    return notes


def rgb(colour):
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, share):
    """A colour between a and b: share is how much of b."""
    return '#%02X%02X%02X' % tuple(round(x + (y - x) * share) for x, y in zip(rgb(a), rgb(b)))


def dark(colour):
    r, g, b = rgb(colour)
    return 0.299 * r + 0.587 * g + 0.114 * b < 140


def ground(slide, colours):
    name = slide['background']
    if name in ('paper', 'tint'):
        return colours[name]
    if name == 'dark':
        return colours['ink']
    if re.fullmatch(r'#[0-9a-fA-F]{6}', name):
        return name
    raise PlanError('background is paper, tint, dark or a colour like #EAF2FF, not %s' % name)


# ---- from here on, drawing: needs Pillow ----

class Face:
    """One font file, measured and drawn at any size."""

    def __init__(self, path):
        from PIL import ImageFont
        self.path, self._load, self._sizes, self._widths = str(path), ImageFont.truetype, {}, {}

    def font(self, size):
        size = int(size)
        if size not in self._sizes:
            self._sizes[size] = self._load(self.path, size)
        return self._sizes[size]

    def measure(self, text, size):
        key = (text, int(size))
        if key not in self._widths:
            self._widths[key] = self.font(size).getlength(text)
        return self._widths[key]

    def missing(self, text):
        """Characters this font cannot draw: they would come out as empty boxes."""
        font = self.font(40)
        box = bytes(font.getmask('\U0010FFFF'))
        out = []
        for char in sorted(set(text)):
            if char.isspace():
                continue
            mask = font.getmask(char)
            if mask.getbbox() is None or bytes(mask) == box:
                out.append(char)
        return out


def find_font(text, asked=None, base=Path('.')):
    """The font of the plan, or the first bold font of the computer that can draw every character of the text."""
    if asked:
        path = Path(asked) if Path(asked).is_absolute() else base / asked
        if not path.exists():
            raise PlanError('font not found: %s' % asked)
        face = Face(path)
        gone = face.missing(text)
        if gone:
            raise PlanError('the font %s cannot draw: %s' % (path.name, ' '.join(gone[:12])))
        return face
    found = {}
    for folder in FONT_FOLDERS:
        root = Path(folder).expanduser()
        if root.is_dir():
            for path in root.rglob('*'):
                if path.suffix.lower() in ('.ttf', '.otf', '.ttc'):
                    found.setdefault(path.stem, path)
    first = None
    for name in FONTS:
        if name in found:
            face = Face(found[name])
            first = first or face
            if not face.missing(text):
                return face
    # None of the usual ones can write this language: take any font of the computer that can, a bold one first.
    heavy = lambda name: not any(word in name.lower() for word in ('bold', 'black', 'heavy'))
    for name in sorted(found, key=lambda n: (heavy(n), n))[:400]:
        try:
            face = Face(found[name])
            if not face.missing(text):
                return face
        except OSError:
            continue
    if first is None:
        raise PlanError('no bold font found on this computer: give one in "font"')
    raise PlanError('no font here can draw: %s. Give one in "font"' % ' '.join(first.missing(text)[:12]))


def shape(size, paint, scale=4):
    """A smooth shape: painted four times larger and brought down, because Pillow draws curves with hard edges."""
    from PIL import Image, ImageDraw
    big = Image.new('RGBA', (size[0] * scale, size[1] * scale), (0, 0, 0, 0))
    paint(ImageDraw.Draw(big), scale)
    return big.resize(size, Image.LANCZOS)


def rounded(size, radius, fill):
    """A card or a pill with smooth corners. Only the corners are painted large: the rest of it is plain."""
    from PIL import Image, ImageDraw
    w, h = size
    r = max(min(radius, w // 2, h // 2), 0)
    mask = Image.new('L', size, 255)
    if r:
        big = Image.new('L', (r * 8, r * 8), 0)
        ImageDraw.Draw(big).ellipse((0, 0, r * 8 - 1, r * 8 - 1), fill=255)
        circle = big.resize((r * 2, r * 2), Image.LANCZOS)
        for x, y, left, top in ((0, 0, 0, 0), (w - r, 0, r, 0), (0, h - r, 0, r), (w - r, h - r, r, r)):
            mask.paste(circle.crop((left, top, left + r, top + r)), (x, y))
    card = Image.new('RGBA', size, fill)
    card.putalpha(mask)
    return card


def put_shadow(page, box, radius):
    """A soft shadow under a card, made small and blown up: it costs nothing and looks the same."""
    from PIL import Image, ImageDraw, ImageFilter
    x, y, w, h = box
    pad, q = 60, 4
    small = Image.new('L', ((w + 2 * pad) // q, (h + 2 * pad) // q), 0)
    ImageDraw.Draw(small).rounded_rectangle((pad // q, pad // q, (pad + w) // q, (pad + h) // q), radius // q, fill=52)
    mask = small.filter(ImageFilter.GaussianBlur(22 / q)).resize((w + 2 * pad, h + 2 * pad), Image.BILINEAR)
    page.paste((0, 0, 0), (x - pad, y - pad + 18), mask)


def put_photo(page, path, box, focus, fit, notes):
    from PIL import Image, ImageOps
    x, y, w, h = box
    photo = ImageOps.exif_transpose(Image.open(path))                  # a phone photo says which way is up
    if photo.mode in ('RGBA', 'LA', 'PA') or 'transparency' in photo.info:
        photo = photo.convert('RGBA')
        alpha = photo.getchannel('A')
        if alpha.getextrema()[0] < 250:
            # A product cut out of its background stands on the slide whole: no card around it and nothing cropped.
            photo = photo.crop(alpha.getbbox())
            ratio = min(w / photo.width, h / photo.height)
            if ratio > 1.5:
                notes.append('%s is small for its place (%d x %d): it will look soft' % (Path(path).name, *photo.size))
            photo = photo.resize((max(int(photo.width * ratio), 1), max(int(photo.height * ratio), 1)), Image.LANCZOS)
            page.paste(photo, (x + (w - photo.width) // 2, y + (h - photo.height) // 2), photo)
            return
    photo = photo.convert('RGB')
    if fit == 'contain':
        ratio = min(w / photo.width, h / photo.height)
        size = (max(int(photo.width * ratio), 1), max(int(photo.height * ratio), 1))
        x, y, w, h = x + (w - size[0]) // 2, y + (h - size[1]) // 2, size[0], size[1]
    elif min(w * photo.height, h * photo.width) / max(w * photo.height, h * photo.width) < CROP_SAYS:
        notes.append('the card shows about %d%% of %s: see that nothing that matters is cut, or set "focus" or '
                     '"fit": "contain"' % (100 * min(w * photo.height, h * photo.width) / max(w * photo.height, h * photo.width),
                                           Path(path).name))
    grows = max(w / photo.width, h / photo.height)
    if grows > 1.5:
        notes.append('%s is small for its place (%d x %d): it will look soft' % (Path(path).name, photo.width, photo.height))
    photo = ImageOps.fit(photo, (w, h), Image.LANCZOS, centering=tuple(focus or (0.5, 0.5)))
    put_shadow(page, (x, y, w, h), RADIUS)
    page.paste(photo, (x, y), rounded((w, h), RADIUS, (255, 255, 255, 255)).getchannel('A'))


def put_lines(draw, face, block, x, y, width, colours, colour, align='left'):
    """Draws the lines of a block. A band goes behind each run of marked words, tails and accents inside it."""
    size, font, space = block['size'], face.font(block['size']), face.measure(' ', block['size'])
    for n, line in enumerate(block['lines']):
        top = y + n * block['pitch']
        base = top + (block['pitch'] - (BAND_UP + BAND_DOWN) * size) / 2 + BAND_UP * size
        cx = x + (width - block['widths'][n]) / 2 if align == 'centre' else x
        places = []
        for i, tok in enumerate(line):
            if tok.space and i:
                cx += space
            places.append((cx, tok))
            cx += face.measure(tok.text, size)
        i = 0
        while i < len(places):
            if places[i][1].style:
                j = i
                while j + 1 < len(places) and places[j + 1][1].style == places[i][1].style:
                    j += 1
                end = places[j][0] + face.measure(places[j][1].text, size)
                draw.rectangle((places[i][0] - BAND_SIDE, base - BAND_UP * size, end + BAND_SIDE, base + BAND_DOWN * size),
                               fill=colours['highlight'] if places[i][1].style == 'mark' else colours['alert'])
                i = j
            i += 1
        for px, tok in places:
            band = colours['highlight'] if tok.style == 'mark' else colours['alert'] if tok.style == 'alert' else None
            fill = colour if band is None else ('#FFFFFF' if dark(band) else colours['ink'])
            draw.text((px, base), tok.text, font=font, fill=fill, anchor='ls')


def put_list(page, draw, face, block, x, y, w, colours, ink):
    tick = block['tick']
    for item in block['items']:
        put_tick(page, x, y + max((item['pitch'] - tick) // 2, 0), tick, colours)
        put_lines(draw, face, item, x + tick + 16, y + max((tick - item['h']) // 2, 0), w - tick - 16, colours, ink)
        y += max(item['h'], tick) + 16


def put_price(draw, face, block, x, y, w, colours, ink, soft, align='left'):
    """The rows of a price. The old price is struck out, so nobody reads it as the price."""
    for key, row in block['rows']:
        put_lines(draw, face, row, x, y, w, colours, ink if key == 'price' else soft, align)
        if key == 'price_was':
            for n, wide in enumerate(row['widths']):
                left = x + (w - wide) / 2 if align == 'centre' else x
                mid = y + n * row['pitch'] + row['pitch'] * 0.54
                draw.line([(left - 4, mid), (left + wide + 4, mid)], fill=soft, width=max(3, row['size'] // 9))
        y += row['h'] + 4


def put_tick(page, x, y, side, colours):
    def paint(d, s):
        u = side * s / 46
        d.ellipse((0, 0, side * s - 1, side * s - 1), fill=colours['highlight'])
        d.line([(12 * u, 24 * u), (20 * u, 32 * u), (34 * u, 15 * u)], width=round(5 * u), joint='curve',
               fill='#FFFFFF' if dark(colours['highlight']) else colours['ink'])
    tick = shape((side, side), paint)
    page.paste(tick, (x, y), tick)


def put_swipe(page, draw, face, word, fmt, colour):
    """The swipe call, at the same place on every slide: the eye finds it without looking."""
    canvas_w, _ = SIZES[fmt]
    base = SAFE[fmt][1] - SWIPE_FROM_BOTTOM - 8
    right = canvas_w - SIDE
    arrow = shape((44, 28), lambda d, s: (d.line([(2 * s, 14 * s), (40 * s, 14 * s)], width=5 * s, fill=colour),
                                           d.line([(28 * s, 3 * s), (40 * s, 14 * s), (28 * s, 25 * s)], width=5 * s,
                                                  joint='curve', fill=colour)))
    page.paste(arrow, (right - 44, int(base - 24)), arrow)
    draw.text((right - 44 - 12, base), word, font=face.font(SWIPE), fill=colour, anchor='rs')


def draw_slide(slide, fmt, face, colours, base=Path('.')):
    """One slide as a picture, with what was noticed while drawing it."""
    from PIL import Image, ImageDraw
    ratios = None
    if slide.get('images'):
        ratios = []
        for path in slide['images']:
            with Image.open(base / path) as photo:
                w, h = photo.size
                ratios.append(h / w if (photo.getexif().get(0x0112) in (5, 6, 7, 8)) else w / h)
    plan = compose(slide, fmt, face.measure, bool(slide['swipe']), ratios)
    back = ground(slide, colours)
    on_dark = dark(back)
    ink = '#FFFFFF' if on_dark else colours['ink']
    grey = mix(colours['grey'], '#FFFFFF', 0.68) if on_dark else colours['grey']
    page = Image.new('RGB', SIZES[fmt], back)
    draw = ImageDraw.Draw(page)
    notes = list(plan['notes'])
    for block in plan['blocks']:
        x, y, w, kind = block['x'], block['y'], block['w'], block['kind']
        if kind in ('label', 'sub'):
            put_lines(draw, face, block, x, y, w, colours, grey)
        elif kind in ('title', 'text'):
            put_lines(draw, face, block, x, y, w, colours, ink)
        elif kind == 'image' and block['h'] > 0:
            put_photo(page, base / slide['image'], (x, y, w, block['h']), slide.get('focus'), slide.get('fit'), notes)
        elif kind == 'pair' and block['h'] > 0:
            widths = [int(block['h'] * r) for r in block['ratios']]
            cx = x + (w - sum(widths) - PAIR_GAP) // 2
            for n, (path, pw) in enumerate(zip(slide['images'], widths)):
                put_photo(page, base / path, (cx, y, pw, block['h']), None, None, notes)
                caption = (slide.get('captions') or ['', ''])[n:n + 1]
                if caption and caption[0]:
                    label = set_text(caption[0], CHIP, pw, face.measure)
                    cw, ch = int(max(label['widths'])) + 52, label['h'] + 16
                    chip = rounded((cw, ch), ch // 2, '#FFFFFF')
                    page.paste(chip, (cx + (pw - cw) // 2, y + block['h'] + 16), chip)
                    put_lines(draw, face, label, cx + (pw - cw) // 2 + 26, y + block['h'] + 24, cw - 52, colours,
                              colours['ink'], 'centre')
                cx += pw + PAIR_GAP
        elif kind == 'list':
            put_list(page, draw, face, block, x, y, w, colours, ink)
        elif kind == 'price':
            put_price(draw, face, block, x, y, w, colours, ink, grey)
        elif kind == 'offer':
            left = round(w * OFFER_LEFT)
            put_list(page, draw, face, block['list'], x, y + (block['h'] - block['list']['h']) // 2, left, colours, ink)
            wide, top = w - left - OFFER_GAP, y + (block['h'] - block['card']) // 2
            card = rounded((wide, block['card']), 28, colours['highlight'])
            page.paste(card, (x + left + OFFER_GAP, top), card)
            on = '#FFFFFF' if dark(colours['highlight']) else colours['ink']
            put_price(draw, face, block['price'], x + left + OFFER_GAP + OFFER_PAD, top + OFFER_PAD, wide - 2 * OFFER_PAD,
                      colours, on, mix(on, colours['highlight'], 0.3), 'centre')
        elif kind == 'button':
            label = block['label']
            bw, bh = int(max(label['widths'])) + 92, label['h'] + 44
            bx = x + (w - bw) // 2
            under = rounded((bw, bh), bh // 2, mix(colours['highlight'], '#000000', 0.35))
            page.paste(under, (bx, y + 8), under)
            pill = rounded((bw, bh), bh // 2, colours['highlight'])
            page.paste(pill, (bx, y), pill)
            put_lines(draw, face, label, bx + 46, y + 22, bw - 92, colours,
                      '#FFFFFF' if dark(colours['highlight']) else colours['ink'], 'centre')
    if slide['swipe']:
        if face.measure(slide['swipe'], SWIPE) > SIZES[fmt][0] - 2 * SIDE - 56:
            notes.append('the swipe call does not fit in one line: shorten it')
        put_swipe(page, draw, face, slide['swipe'], fmt, grey)
    return page, plan['problems'], notes


def sheet(rows, face, out, thumb=270):
    """Slides side by side, small, as the feed shows them: what cannot be read here will not be read there.
    rows is a list of (name of the row, list of pictures)."""
    from PIL import Image, ImageDraw
    pad, head = 24, 44
    longest = max(len(pictures) for _, pictures in rows)
    height = max(int(thumb * p.height / p.width) for _, pictures in rows for p in pictures if p)
    page = Image.new('RGB', (pad + longest * (thumb + pad), pad + len(rows) * (head + height + pad)), '#ECECE6')
    draw = ImageDraw.Draw(page)
    for r, (name, pictures) in enumerate(rows):
        top = pad + r * (head + height + pad)
        for n, picture in enumerate(pictures):
            if picture is None:
                continue
            left = pad + n * (thumb + pad)
            draw.text((left, top + 30), ('%s %d' % (name, n + 1)).strip(), font=face.font(24), fill='#3A3A36', anchor='ls')
            small = picture.resize((thumb, int(thumb * picture.height / picture.width)), Image.LANCZOS)
            page.paste(small, (left, top + head))
    page.save(out, quality=88)


def same(old, new):
    """True when two slides look the same, allowing for what saving as JPEG does to a picture."""
    from PIL import Image, ImageChops, ImageStat
    if old.size[0] * new.size[1] != old.size[1] * new.size[0]:
        return False
    small = (108, round(108 * new.size[1] / new.size[0]))
    gap = ImageChops.difference(old.resize(small, Image.BILINEAR), new.resize(small, Image.BILINEAR))
    return max(ImageStat.Stat(gap).mean) < 1.5 and max(x[1] for x in gap.getextrema()) < 40


def run(plan_path, check=False, before=None, say=print):
    """Draws the carousel of a plan file. Returns True when nothing blocks."""
    from PIL import Image
    plan_path = Path(plan_path)
    base = plan_path.parent
    plan = read_plan(json.loads(plan_path.read_text(encoding='utf-8')))
    for n, slide in enumerate(plan['slides'], 1):
        for path in [slide.get('image')] + list(slide.get('images') or []):
            if path and not (base / path).is_file():
                raise PlanError('slide %d: photo not found: %s' % (n, path))
        ground(slide, plan['colours'])
    face = find_font(' '.join(words_of(s) + ' ' + s['swipe'] for s in plan['slides']), plan['font'], base)
    folder = base / plan['output']
    pictures, clean = [], True
    for n, slide in enumerate(plan['slides'], 1):
        page, problems, notes = draw_slide(slide, plan['format'], face, plan['colours'], base)
        pictures.append(page)
        for line in problems:
            clean = False
            say('slide %d: DOES NOT FIT: %s' % (n, line))
        for line in notes:
            say('slide %d: %s' % (n, line))
    for line in review(plan):
        say('carousel: ' + line)
    if check:
        say('checked %d slides, nothing saved' % len(pictures))
        return clean
    folder.mkdir(parents=True, exist_ok=True)
    for slide, page in zip(plan['slides'], pictures):
        page.save(folder / slide['output'], quality=92)
    sheet([('', pictures)], face, folder / 'contact-sheet.jpg')
    say('saved %d slides and contact-sheet.jpg in %s (font: %s)' % (len(pictures), folder, Path(face.path).name))
    if before:
        names = sorted(p for p in Path(before).iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp'))
        if not names:
            raise PlanError('no pictures in %s' % before)
        old = [Image.open(p).convert('RGB') for p in names]
        new = [None if n < len(old) and same(old[n], page) else page for n, page in enumerate(pictures)]
        if not any(new):
            say('nothing changed against %s: no before-after.jpg' % before)
        else:
            # The whole old carousel above, and under it only the slides that changed, each below its old one.
            sheet([('before', old), ('after', new)], face, folder / 'before-after.jpg')
            changed = ', '.join(str(n + 1) for n, page in enumerate(new) if page)
            say('saved before-after.jpg (changed: %s): say for each one what changed and why' % changed)
    return clean


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('plan')
    parser.add_argument('--check', action='store_true', help='check the plan and the fit, save nothing')
    parser.add_argument('--before', help='folder with the old slides, to save them above the new ones')
    args = parser.parse_args(argv)
    try:
        import PIL  # noqa: F401
    except ImportError:
        print('This program needs Pillow: pip install pillow', file=sys.stderr)
        return 2
    try:
        return 0 if run(args.plan, args.check, args.before) else 1
    except (PlanError, json.JSONDecodeError, OSError) as error:
        print('Cannot draw: %s' % error, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
