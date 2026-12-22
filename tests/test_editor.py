"""Checks for the video editor assembly script. The render test needs ffmpeg and is skipped without it."""
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'skills/video-editor/scripts'))
import montar as m


def probe(duration=5.0, width=1080, height=1920, audio=True):
    return dict(duracao=duration, largura=width, altura=height, tem_audio=audio)


class TestPlan(unittest.TestCase):
    def plan(self, **extra):
        return dict(cenas=[dict(arquivo='a.mp4', inicio=0.5, fim=4.5), dict(arquivo='b.mp4')], **extra)

    def probes(self, **kw):
        return {'a.mp4': probe(), 'b.mp4': probe(**kw)}

    def test_sizes(self):
        self.assertEqual(m.tamanho('9:16'), (1080, 1920))
        self.assertEqual(m.tamanho('16:9'), (1920, 1080))
        with self.assertRaises(m.ErroDoPlano):
            m.tamanho('3:2')

    def test_wrap_keeps_words_whole(self):
        lines = m.quebrar('Seu café fica amargo? Olha isso aqui agora', 20)
        self.assertEqual(' '.join(lines), 'Seu café fica amargo? Olha isso aqui agora')
        self.assertTrue(all(len(x) <= 20 for x in lines))

    def test_defaults_and_total(self):
        plan = self.plan()
        self.assertEqual(m.conferir(plan, self.probes()), [])
        self.assertEqual(plan['cenas'][1], dict(arquivo='b.mp4', inicio=0.0, fim=5.0))
        self.assertAlmostEqual(m.duracao_total(plan), 9.0)

    def test_warnings(self):
        notes = ' '.join(m.conferir(self.plan(), self.probes(width=640, height=360, audio=False)))
        for word in ('silêncio', 'proporção', 'resolução baixa'):
            self.assertIn(word, notes)

    def test_blocks_bad_plans(self):
        cases = [
            dict(cenas=[]),
            dict(cenas=[dict(arquivo='missing.mp4')]),
            dict(cenas=[dict(arquivo='a.mp4', inicio=3, fim=2)]),
            dict(cenas=[dict(arquivo='a.mp4', inicio=0, fim=9)]),
            self.plan(formato='3:2'),
            self.plan(encaixe='esticar'),
            self.plan(estilo_legenda='rosa'),
            self.plan(legendas=[dict(inicio=0, fim=1, texto=' ')]),
            self.plan(legendas=[dict(inicio=2, fim=1, texto='oi')]),
            self.plan(legendas=[dict(inicio=0, fim=2, texto='a'), dict(inicio=1, fim=3, texto='b')]),
            self.plan(legendas=[dict(inicio=8, fim=12, texto='tarde demais')]),
            self.plan(velocidade=3),
            self.plan(velocidade='rapido'),
            self.plan(velocidade=1.2, legendas=[dict(inicio=7, fim=8.5, texto='depois do fim acelerado')]),
        ]
        for plan in cases:
            with self.assertRaises(m.ErroDoPlano, msg=plan):
                m.conferir(plan, self.probes())

    def test_speed(self):
        plan = self.plan(velocidade=1.25)
        plan['cenas'][1]['velocidade'] = 1.0                             # a scene can keep its own speed
        probes = self.probes()
        self.assertEqual(m.conferir(plan, probes), [])
        self.assertAlmostEqual(m.duracao_total(plan), 4.0 / 1.25 + 5.0)
        graph = ' '.join(m.comando(plan, probes, 'out.mp4'))
        self.assertIn('[0:v]trim=start=0.500:end=4.500,setpts=(PTS-STARTPTS)/1.2500', graph)
        self.assertIn('asetpts=PTS-STARTPTS,atempo=1.2500', graph)      # voice follows the picture, pitch kept
        self.assertIn('[1:v]trim=start=0.000:end=5.000,setpts=PTS-STARTPTS,', graph)
        self.assertEqual(graph.count('atempo'), 1)
        self.assertIn('afade=t=out:st=3.160', graph)                     # fade lands at the new, shorter end
        self.assertIn('40% mais rápida', ' '.join(m.conferir(self.plan(velocidade=1.4), self.probes())))
        plain = self.plan()
        m.conferir(plain, probes)
        self.assertNotIn('atempo', ' '.join(m.comando(plain, probes, 'out.mp4')))

    def test_caption_files(self):
        caps = [dict(inicio=0.1, fim=1.4, texto='Seu café fica amargo?'), dict(inicio=61.5, fim=63, texto='Chama {já}')]
        self.assertEqual(m.srt(caps).split('\n')[1], '00:00:00,100 --> 00:00:01,400')
        self.assertIn('00:01:01,500 --> 00:01:03,000', m.srt(caps))
        standard = m.ass(caps, 1080, 1920)
        self.assertIn('PlayResY: 1920', standard)
        self.assertIn('Style: Legenda,Arial,58,&H0000FFFF', standard)   # yellow, about 3% of the height
        self.assertIn('Dialogue: 0,0:00:00.10,0:00:01.40,Legenda,Seu café fica amargo?', standard)
        self.assertIn('Chama (já)', standard)                            # braces would be read as ASS codes
        ad = m.ass(caps, 1080, 1920, 'anuncio')
        self.assertIn('SEU CAFÉ FICA\\NAMARGO?', ad)
        self.assertIn(',5,', ad.split('\nStyle: ')[1].split('\n')[0])     # middle of the screen

    def test_command(self):
        plan = self.plan()
        probes = self.probes(audio=False)
        m.conferir(plan, probes)
        args = m.comando(plan, probes, 'out.mp4', '_legenda.ass')
        graph = args[args.index('-filter_complex') + 1]
        self.assertEqual(args.count('-i'), 2)
        self.assertIn('[0:v]trim=start=0.500:end=4.500', graph)
        self.assertIn('crop=1080:1920', graph)
        self.assertIn('anullsrc', graph)                                 # silent scene still gets an audio track
        self.assertIn('concat=n=2:v=1:a=1', graph)
        self.assertIn('subtitles=_legenda.ass', graph)
        self.assertEqual(args[-1], 'out.mp4')
        plan['encaixe'] = 'caber'
        self.assertIn('pad=1080:1920', ' '.join(m.comando(plan, probes, 'out.mp4')))
        self.assertNotIn('subtitles', ' '.join(m.comando(plan, probes, 'out.mp4')))


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'ffmpeg is not installed')
class TestRender(unittest.TestCase):
    def clip(self, folder, name, size, seconds, audio):
        args = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i',
                'testsrc=size=%s:rate=24:duration=%s' % (size, seconds)]
        if audio:
            args += ['-f', 'lavfi', '-i', 'sine=frequency=440:duration=%s' % seconds, '-c:a', 'aac', '-shortest']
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

    def test_joins_two_scenes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.clip(folder, 'c1.mp4', '240x426', 1.2, True)
            self.clip(folder, 'c2.mp4', '320x180', 1.0, False)
            plan = dict(formato='1:1', saida='final.mp4',
                        cenas=[dict(arquivo='c1.mp4', inicio=0.2, fim=1.0), dict(arquivo='c2.mp4')],
                        legendas=[dict(inicio=0.1, fim=0.7, texto='Olha isso'), dict(inicio=0.9, fim=1.7, texto='Fim')])
            (folder / 'plano.json').write_text(json.dumps(plan), encoding='utf8')
            only_check = m.montar(folder / 'plano.json', so_conferir=True)
            self.assertEqual(only_check['arquivos'], [])
            report = m.montar(folder / 'plano.json')
            self.assertAlmostEqual(report['duracao'], 1.8)
            names = {Path(p).name for p in report['arquivos']}
            self.assertLessEqual({'final.srt', 'final-sem-legenda.mp4'}, names)
            for name in names - {'final.srt'}:
                made = m.sondar(folder / name)
                self.assertEqual((made['largura'], made['altura'], made['tem_audio']), (1080, 1080, True))
                self.assertAlmostEqual(made['duracao'], 1.8, delta=0.2)
            self.assertFalse((folder / '_legenda.ass').exists())
            plan.update(velocidade=1.25, saida='rapido.mp4', legendas=[])
            (folder / 'plano.json').write_text(json.dumps(plan), encoding='utf8')
            fast = m.montar(folder / 'plano.json')
            self.assertAlmostEqual(fast['duracao'], 1.44)
            self.assertAlmostEqual(fast['duracao_sem_acelerar'], 1.8)
            self.assertAlmostEqual(m.sondar(folder / 'rapido.mp4')['duracao'], 1.44, delta=0.2)
            self.assertEqual(self.pitch(folder / 'final-sem-legenda.mp4'), 440)
            self.assertEqual(self.pitch(folder / 'rapido.mp4'), 440)   # faster, same tone: the voice does not go thin
            with contextlib.redirect_stderr(io.StringIO()) as shown:
                self.assertEqual(m.main([str(folder / 'missing.json')]), 1)
            self.assertIn('ERRO', shown.getvalue())


if __name__ == '__main__':
    unittest.main(verbosity=2)
