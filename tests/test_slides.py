"""Checks for the slide program of the carousel. The drawing tests need Pillow and are skipped without it."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/carousel/scripts'))
import make_slide as m

try:
    from PIL import Image
except ImportError:
    Image = None


def measure(text, size=10):
    """Every character as wide as 0.55 of the size: enough to test the fit without a font."""
    return len(text) * 0.55 * size


def texts(line):
    return [t.text for t in line]


class TestCopies(unittest.TestCase):
    def test_every_skill_that_draws_carries_the_same_program(self):
        """Each skill folder stands alone, so the program is bundled in each. The copies must not drift apart."""
        copies = sorted(ROOT.glob('skills/*/scripts/make_slide.py'))
        self.assertEqual([p.parts[-3] for p in copies], ['ad-image', 'carousel'])
        self.assertEqual(len({p.read_bytes() for p in copies}), 1)


class TestWords(unittest.TestCase):
    def test_marks(self):
        tokens = m.parse('Is your *coffee* bitter, ~not~ sweet?')
        self.assertEqual([(t.text, t.style) for t in tokens], [
            ('Is', ''), ('your', ''), ('coffee', 'mark'), ('bitter,', ''), ('not', 'alert'), ('sweet?', '')])
        self.assertEqual(m.plain('Is your *coffee* ~bitter~?'), 'Is your coffee bitter?')

    def test_sign_after_a_mark_stays_with_the_word(self):
        tokens = m.parse('Is it *bitter*? Yes')
        sign = tokens[3]
        self.assertEqual((sign.text, sign.space, sign.breaks), ('?', False, False))
        self.assertTrue(tokens[4].space and tokens[4].breaks)
        lines = m.wrap(tokens, 1, measure)          # as narrow as it gets: the sign never starts a line
        self.assertNotIn('?', [line[0].text for line in lines])

    def test_short_band_stays_on_one_line(self):
        tokens = m.parse('Try the *house blend of ours* today, and the *very long band that has many words* too')
        self.assertEqual([t.breaks for t in tokens[2:6]], [True, True, True, True])       # four words: free to break
        short = m.parse('Try the *house blend* today')
        self.assertEqual([(t.text, t.breaks) for t in short[2:4]], [('house', True), ('blend', False)])
        for line in m.wrap(short, measure('Try the house'), measure):
            self.assertNotEqual(line[0].text, 'blend')

    def test_newline_is_a_break(self):
        self.assertEqual([texts(x) for x in m.wrap(m.parse('One\ntwo three'), 9999, measure)], [['One'], ['two', 'three']])

    def test_writing_without_spaces_breaks_anywhere(self):
        tokens = m.parse('\u4eca\u65e5\u306f\u3044\u3044\u5929\u6c17\u3067\u3059\u3002')
        self.assertEqual(len(tokens), 10)
        lines = m.wrap(tokens, measure('\u4eca') * 4, measure)
        self.assertGreater(len(lines), 1)
        self.assertNotEqual(lines[-1][0].text, '\u3002')      # a full stop does not open a line
        band = m.parse('\u4eca\u65e5\u4f5c\u3063\u3066*\u4eca\u65e5\u5c4a\u304f*')
        self.assertEqual([t.breaks for t in band if t.style], [True, False, False, False])   # a short band stays whole
        for line in m.wrap(band, measure('\u4eca') * 7, measure):
            self.assertIn(len([t for t in line if t.style]), (0, 4))

    def test_wrap_keeps_words_whole_and_inside(self):
        tokens = m.parse('Is your coffee bitter? Look at this right now')
        lines = m.wrap(tokens, 120, measure)
        self.assertEqual(' '.join(' '.join(texts(x)) for x in lines), 'Is your coffee bitter? Look at this right now')
        self.assertTrue(all(m.line_width(x, measure) <= 120 for x in lines))

    def test_balance_leaves_no_word_alone(self):
        text = 'Three fixes that cost nothing at home today'
        width = measure('Three fixes that cost nothing at home') + 1
        self.assertEqual(texts(m.wrap(m.parse(text), width, measure)[-1]), ['today'])
        even = m.balance(m.parse(text), width, measure)
        self.assertEqual(len(even), 2)
        self.assertGreater(len(even[-1]), 1)
        self.assertTrue(all(m.line_width(x, measure) <= width for x in even))

    def test_bands_on_two_lines_do_not_touch(self):
        plain = m.set_text('One two three four five six', 60, 300, measure, m.LEADING)
        marked = m.set_text('*One two three four five six*', 60, 300, measure, m.LEADING)
        self.assertGreater(len(marked['lines']), 1)
        self.assertEqual(plain['pitch'], round(60 * m.LEADING))
        self.assertGreaterEqual(marked['pitch'], (m.BAND_UP + m.BAND_DOWN) * 60 + 4)


class TestFit(unittest.TestCase):
    def compose(self, fmt='4:5', swipe=True, **slide):
        return m.compose(slide, fmt, measure, swipe)

    def block(self, plan, kind):
        return next(b for b in plan['blocks'] if b['kind'] == kind)

    def assert_in_order(self, plan):
        end = 0
        for block in plan['blocks']:
            self.assertGreaterEqual(block['y'], end)
            end = block['y'] + block['h'] + block.get('chips', 0)
        self.assertLessEqual(end, plan['limit'] + 1)

    def test_short_title_stays_big(self):
        plan = self.compose(title='Is your *coffee* bitter?', image='a.jpg', text='It is the water.')
        self.assertEqual((plan['text'], plan['problems']), (m.TEXT, []))
        self.assertGreaterEqual(plan['title'], m.TITLE_BIG)
        self.assertEqual(len(self.block(plan, 'title')['lines']), 1)
        self.assert_in_order(plan)

    def test_title_grows_while_it_keeps_its_lines(self):
        self.assertEqual(self.compose(title='Hi', image='a.jpg')['title'], m.TITLE_BIG + m.TITLE_GROWS)
        two = 'Three fixes that cost nothing at home'
        base = len(m.set_text(two, m.TITLE_BIG, 960, measure)['lines'])
        plan = self.compose(title=two, image='a.jpg')
        self.assertEqual(len(self.block(plan, 'title')['lines']), base)

    def test_long_title_starts_smaller(self):
        plan = self.compose(title='A title that has clearly more than forty-five letters in it', image='a.jpg')
        self.assertTrue(m.TITLE_SMALL <= plan['title'] <= m.TITLE_BIG)

    def test_photo_never_under_its_floor(self):
        plan = self.compose(title='A title of some length that takes lines ' * 3, image='a.jpg', text='Words to read. ' * 22)
        self.assertEqual(plan['problems'], [])
        self.assertLess(plan['title'], m.TITLE_SMALL)
        self.assertGreaterEqual(self.block(plan, 'image')['h'], m.MIN_IMAGE['4:5'])
        self.assert_in_order(plan)

    def test_sizes_come_down_in_order_and_stop_at_the_floor(self):
        tried = list(m.steps(m.TITLE_BIG))
        self.assertEqual(tried[0], (m.TITLE_BIG, m.TEXT))
        self.assertEqual(tried[-1], (m.TITLE_MIN, m.TEXT_MIN))
        first_small_text = next(i for i, (_, text) in enumerate(tried) if text < m.TEXT)
        self.assertEqual(tried[first_small_text - 1], (m.TITLE_KEEPS, m.TEXT))

    def test_too_much_is_said(self):
        plan = self.compose(title='Title', image='a.jpg', text='Words to read. ' * 90)
        self.assertEqual(plan['problems'], ['too much for one slide: cut words or split it in two'])
        plan = self.compose(title='Pneumonoultramicroscopicsilicovolcanoconiosisandmorelettersstill')
        self.assertIn('wider than the slide', plan['problems'][0])

    def test_last_line_stays_clear_of_the_swipe_call(self):
        with_call = self.compose(title='Title', image='a.jpg', text='A line.')
        without = self.compose(swipe=False, title='Title', image='a.jpg', text='A line.')
        self.assertEqual(without['limit'] - with_call['limit'], m.SWIPE_ROOM)
        only_photo = self.compose(title='Title', image='a.jpg')
        self.assertEqual(only_photo['limit'], without['limit'])

    def test_words_alone_sit_in_the_middle_and_larger(self):
        plan = self.compose(title='Three fixes', list=['Cooler water', 'A coarser grind'], text='Try it.')
        first, last = plan['blocks'][0], plan['blocks'][-1]
        above = first['y'] - m.TOP
        below = plan['limit'] - (last['y'] + last['h'])
        self.assertLessEqual(abs(above - below), 2)
        self.assertGreaterEqual(self.block(plan, 'text')['size'], round(m.TEXT * m.ROOMY))
        self.assertLessEqual(self.block(plan, 'text')['size'], round(m.TEXT * m.ROOMY_TOP))
        used = last['y'] + last['h'] - first['y']
        self.assertLessEqual(used, (plan['limit'] - m.TOP) * m.ROOMY_FILLS + 1)
        self.assertIn('no picture', ' '.join(plan['notes']))
        self.assertNotIn('no picture', ' '.join(self.compose(title='Three fixes', image='a.jpg')['notes']))

    def test_two_photos_get_one_height(self):
        plan = m.compose(dict(title='Before and after', images=['a.jpg', 'b.jpg'], captions=['Monday', 'Friday']),
                         '4:5', measure, True, [0.75, 0.5])
        pair = self.block(plan, 'pair')
        self.assertLessEqual(pair['h'], m.PAIR_MAX)
        self.assertLessEqual(pair['h'] * 1.25 + m.PAIR_GAP, pair['w'])
        self.assert_in_order(plan)

    def test_list_and_price_go_side_by_side(self):
        plan = self.compose(title='Try the house blend', image='a.jpg', text='Roasted here.',
                            list=['Roasted this week', 'Ground to order', 'Free delivery'],
                            price_label='250 g', price_was='$15', price='$12', price_note='Until Sunday')
        kinds = [b['kind'] for b in plan['blocks']]
        self.assertEqual(kinds, ['title', 'image', 'text', 'offer'])
        offer = self.block(plan, 'offer')
        self.assertEqual(offer['h'], max(offer['list']['h'], offer['card']))
        self.assertEqual([key for key, _ in offer['price']['rows']], ['price_label', 'price_was', 'price', 'price_note'])
        self.assert_in_order(plan)
        alone = self.compose(title='Title', image='a.jpg', price='$12')
        self.assertEqual([b['kind'] for b in alone['blocks']], ['title', 'image', 'price'])

    def test_long_price_shrinks_to_one_line_of_its_block(self):
        plan = self.compose(title='Title', image='a.jpg', list=['One'], price='$1,299.00')
        price = dict(self.block(plan, 'offer')['price']['rows'])['price']
        self.assertLess(price['size'], m.PRICE)
        self.assertEqual(len(price['lines']), 1)
        self.assertFalse(price['too_wide'])

    def test_story_keeps_clear_of_the_bars_of_the_app(self):
        plan = self.compose(fmt='9:16', title='Title', image='a.jpg', text='A line.')
        self.assertGreaterEqual(plan['blocks'][0]['y'], 250)
        self.assertLessEqual(plan['bottom'], 1640)


class TestPlan(unittest.TestCase):
    def plan(self, *slides, **extra):
        return dict(slides=list(slides) or [dict(title='One'), dict(title='Two'), dict(title='Three')], **extra)

    def test_defaults(self):
        plan = m.read_plan(self.plan())
        self.assertEqual(plan['format'], '4:5')
        self.assertEqual([s['background'] for s in plan['slides']], ['paper', 'tint', 'paper'])
        self.assertEqual([s['swipe'] for s in plan['slides']], ['swipe', 'swipe', ''])
        self.assertEqual([s['output'] for s in plan['slides']], ['01.jpg', '02.jpg', '03.jpg'])
        self.assertRegex(plan['colours']['tint'], r'^#[0-9A-F]{6}$')

    def test_swipe_call(self):
        plan = m.read_plan(self.plan(swipe='desliza'))
        self.assertEqual(plan['slides'][0]['swipe'], 'desliza')
        self.assertEqual(m.read_plan(self.plan(swipe=''))['slides'][0]['swipe'], '')
        own = m.read_plan(self.plan(dict(title='One', swipe='And if it fails?'), dict(title='Two', swipe=False),
                                    dict(title='Three', swipe=True)))
        self.assertEqual([s['swipe'] for s in own['slides']], ['And if it fails?', '', 'swipe'])
        self.assertIn('1 slides only say "swipe"', ' '.join(m.review(own)))

    def test_refuses_what_it_cannot_draw(self):
        for bad, said in [
            (dict(slides=[]), 'no slides'),
            (self.plan(format='3:2'), 'format'),
            (self.plan(dict(tittle='One')), 'tittle'),
            (self.plan(dict(title='One', image='a.jpg', images=['a.jpg', 'b.jpg'])), 'not both'),
            (self.plan(dict(title='One', images=['a.jpg'])), 'two photos'),
            (self.plan(dict(label='Only a label')), 'empty'),
            (self.plan(dict(title='\u0645\u0631\u062d\u0628\u0627')), 'right to left'),
            (self.plan(colours=dict(highlight='yellow')), 'colours'),
            (self.plan(fonts='x.ttf'), 'fonts'),
        ]:
            with self.assertRaises(m.PlanError) as error:
                m.read_plan(bad)
            self.assertIn(said, str(error.exception))

    def test_review_reads_the_carousel_as_a_whole(self):
        plan = m.read_plan(self.plan(
            dict(title='~One~ and ~two~', image='a.jpg'), dict(title='~Three~', image='a.jpg'), dict(title='End')))
        notes = ' | '.join(m.review(plan))
        self.assertIn('slide 2 repeats the photo of slide 1', notes)
        self.assertIn('alert band is used 3 times', notes)
        calls = [dict(title=t, swipe='What comes next?') for t in ('One', 'Two', 'Three')]
        self.assertEqual(m.review(m.read_plan(self.plan(*calls))), [])
        self.assertIn('12 slides', ' '.join(m.review(m.read_plan(self.plan(*calls * 4)))))
        same = m.read_plan(self.plan(*[dict(title='T', background='paper') for _ in range(3)]))
        self.assertIn('same background', ' '.join(m.review(same)))

    def test_one_picture_with_a_drawn_button_is_pointed_out(self):
        one = m.read_plan(self.plan(dict(title='Try it', image='a.jpg', button='Order today')))
        self.assertIn('drawn button', ' '.join(m.review(one)))
        self.assertEqual(one['slides'][0]['swipe'], '')
        self.assertNotIn('drawn button', ' '.join(m.review(m.read_plan(self.plan(dict(title='Try it', image='a.jpg'))))))

    def test_colours(self):
        self.assertEqual(m.mix('#000000', '#FFFFFF', 0.5), '#808080')
        self.assertTrue(m.dark('#141414'))
        self.assertFalse(m.dark('#FFE14D'))
        with self.assertRaises(m.PlanError):
            m.ground(dict(background='blue'), m.COLOURS)


@unittest.skipUnless(Image, 'Pillow is not installed')
class TestDrawing(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.base = Path(self.folder.name)
        Image.new('RGB', (1200, 900), '#8A5A3C').save(self.base / 'cup.jpg')
        Image.new('RGB', (600, 900), '#3C5A8A').save(self.base / 'tall.jpg')
        Image.new('RGB', (900, 900), '#5A8A3C').save(self.base / 'square.jpg')

    def tearDown(self):
        self.folder.cleanup()

    def run_plan(self, plan, **options):
        (self.base / 'plan.json').write_text(json.dumps(plan), encoding='utf-8')
        said = []
        clean = m.run(self.base / 'plan.json', say=said.append, **options)
        return clean, said

    def carousel(self, **extra):
        return dict({'output': 'out', **extra}, slides=[
            dict(label='MISTAKE 1', title='Is your *coffee* bitter?', image='cup.jpg', text='It is the water, ~not~ the beans.'),
            dict(title='Three fixes', list=['Cooler water', 'A coarser grind']),
            dict(title='Same beans, *two cups*', images=['tall.jpg', 'square.jpg'], captions=['Boiling', 'Cooler']),
            dict(title='Try the *house blend*', price_label='250 g', price='$12', price_note='Free delivery',
                 button='Order today', background='dark'),
        ])

    def test_draws_every_slide_and_the_sheet(self):
        clean, said = self.run_plan(self.carousel())
        self.assertTrue(clean, said)
        for name in ('01.jpg', '02.jpg', '03.jpg', '04.jpg'):
            with Image.open(self.base / 'out' / name) as page:
                self.assertEqual(page.size, (1080, 1350))
        self.assertTrue((self.base / 'out/contact-sheet.jpg').is_file())
        with Image.open(self.base / 'out/01.jpg') as page:
            paper = page.getpixel((5, 5))
            self.assertLess(max(abs(a - b) for a, b in zip(paper, m.rgb(m.COLOURS['paper']))), 6)
            self.assertLess(sum(page.getpixel((540, 700))), sum(paper) - 120)       # the photo is there
        with Image.open(self.base / 'out/04.jpg') as page:
            self.assertLess(sum(page.getpixel((5, 5))), 120)                        # the dark slide is dark

    def test_single_picture_with_cut_out_product_and_offer(self):
        product = Image.new('RGBA', (900, 900), (0, 0, 0, 0))
        product.paste((200, 30, 30, 255), (300, 100, 600, 800))
        product.save(self.base / 'product.png')
        clean, said = self.run_plan(dict(format='1:1', output='ad', slides=[dict(
            title='Try the *house blend*', image='product.png', list=['Roasted this week', 'Ground to order'],
            price_label='250 g', price_was='$15', price='$12', price_note='Until Sunday')]))
        self.assertTrue(clean, said)
        with Image.open(self.base / 'ad/01.jpg') as page:
            self.assertEqual(page.size, (1080, 1080))
            plan = m.compose(m.read_plan(json.loads((self.base / 'plan.json').read_text()))['slides'][0], '1:1',
                             m.find_font('x').measure, False)
            box = next(b for b in plan['blocks'] if b['kind'] == 'image')
            paper = m.rgb(m.COLOURS['paper'])
            corner = page.getpixel((box['x'] + 6, box['y'] + 6))           # no card: the paper shows around the product
            self.assertLess(max(abs(a - b) for a, b in zip(corner, paper)), 8)
            middle = page.getpixel((540, box['y'] + box['h'] // 2))
            self.assertGreater(middle[0], 150)
            self.assertLess(middle[1], 80)
            offer = next(b for b in plan['blocks'] if b['kind'] == 'offer')
            block = page.getpixel((box['x'] + box['w'] - 20, offer['y'] + offer['h'] // 2))
            self.assertLess(max(abs(a - b) for a, b in zip(block, m.rgb(m.COLOURS['highlight']))), 12)

    def test_check_saves_nothing(self):
        clean, said = self.run_plan(self.carousel(), check=True)
        self.assertTrue(clean)
        self.assertFalse((self.base / 'out').exists())
        self.assertIn('nothing saved', said[-1])

    def test_story_leaves_the_top_to_the_app(self):
        clean, _ = self.run_plan(dict(format='9:16', output='out', slides=[
            dict(title='Is your *coffee* bitter?', image='cup.jpg', text='It is the water.')]))
        self.assertTrue(clean)
        with Image.open(self.base / 'out/01.jpg') as page:
            self.assertEqual(page.size, (1080, 1920))
            band = page.crop((0, 0, 1080, 250)).getcolors(1080 * 250)
            self.assertEqual(len(band), 1)                                          # nothing drawn up there

    def test_says_what_does_not_fit_and_what_is_missing(self):
        plan = self.carousel()
        plan['slides'][0]['text'] = 'Words to read. ' * 90
        clean, said = self.run_plan(plan, check=True)
        self.assertFalse(clean)
        self.assertTrue(any('slide 1: DOES NOT FIT' in line for line in said))
        plan = self.carousel()
        plan['slides'][0]['image'] = 'gone.jpg'
        with self.assertRaises(m.PlanError) as error:
            self.run_plan(plan)
        self.assertIn('slide 1: photo not found: gone.jpg', str(error.exception))

    def test_small_photo_is_pointed_out(self):
        Image.new('RGB', (300, 300), '#777777').save(self.base / 'tiny.jpg')
        _, said = self.run_plan(dict(output='out', slides=[dict(title='Title', image='tiny.jpg')]), check=True)
        self.assertTrue(any('tiny.jpg is small for its place' in line for line in said))

    def test_before_and_after(self):
        old = self.base / 'old'
        old.mkdir()
        Image.new('RGB', (1080, 1350), '#DDDDDD').save(old / '01.jpg')
        clean, said = self.run_plan(self.carousel(), before=str(old))
        with Image.open(self.base / 'out/before-after.jpg') as both, Image.open(self.base / 'out/contact-sheet.jpg') as one:
            self.assertGreater(both.height, one.height * 1.8)
        self.assertIn('changed: 1, 2, 3, 4', said[-1])

    def test_before_and_after_shows_only_what_changed(self):
        self.run_plan(self.carousel())
        plan = self.carousel(output='new')
        plan['slides'][1]['title'] = 'Four fixes'
        _, said = self.run_plan(plan, before=str(self.base / 'out'))
        self.assertIn('changed: 2)', said[-1])
        _, said = self.run_plan(self.carousel(output='again'), before=str(self.base / 'out'))
        self.assertIn('nothing changed', said[-1])
        self.assertFalse((self.base / 'again/before-after.jpg').exists())

    def test_heavy_crop_is_pointed_out(self):
        _, said = self.run_plan(dict(output='out', slides=[
            dict(title='Title', image='tall.jpg', text='Words. ' * 40)]), check=True)
        self.assertTrue(any('of tall.jpg' in line and 'focus' in line for line in said), said)

    def test_font_that_cannot_draw_the_text_is_refused(self):
        face = m.find_font('Is your coffee bitter?')
        self.assertEqual(face.missing('Is your coffee bitter?'), [])
        self.assertTrue(face.missing('\U000F0000'))
        with self.assertRaises(m.PlanError):
            m.find_font('x', 'no-such-font.ttf', self.base)

    def test_command_line(self):
        (self.base / 'plan.json').write_text(json.dumps(self.carousel()), encoding='utf-8')
        out = io.StringIO()
        real, sys.stdout = sys.stdout, out
        try:
            code = m.main([str(self.base / 'plan.json'), '--check'])
        finally:
            sys.stdout = real
        self.assertEqual(code, 0)
        self.assertIn('checked 4 slides', out.getvalue())


if __name__ == '__main__':
    unittest.main()
