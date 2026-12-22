#!/usr/bin/env python3
"""Monta as cenas num vídeo só, com legenda, no formato de cada rede.

Uso:
    python montar.py plano.json            monta e confere o resultado
    python montar.py plano.json --conferir só confere o plano, não monta

O plano é um arquivo JSON:
    {
      "formato": "9:16",                 9:16, 1:1, 4:5 ou 16:9
      "saida": "video-final.mp4",
      "encaixe": "cobrir",               cobrir (corta a sobra) ou caber (faixas pretas)
      "estilo_legenda": "padrao",        padrao (amarela, embaixo) ou anuncio (caixa alta, no meio)
      "velocidade": 1.2,                 1.0 não muda nada; 1.2 deixa 20% mais rápido
      "cenas": [{"arquivo": "cena1.mp4", "inicio": 0.0, "fim": 4.8}],
      "legendas": [{"inicio": 0.2, "fim": 2.4, "texto": "Seu café fica amargo?"}]
    }

"inicio" e "fim" das cenas são segundos dentro de cada arquivo. Os tempos das
legendas são segundos do vídeo final, já acelerado. "velocidade" acelera imagem
e voz juntas, sem deixar a voz fina, e vale para o vídeo todo; uma cena pode ter
a sua ("velocidade" dentro da cena). Entrega o vídeo com legenda, o vídeo sem
legenda e um arquivo .srt. Precisa de ffmpeg e ffprobe. Só usa a biblioteca
padrão do Python 3.9 ou mais novo.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

# Lado menor de 1080 px: o tamanho que Reels, TikTok e Shorts exibem sem reduzir.
TAMANHOS = {'9:16': (1080, 1920), '1:1': (1080, 1080), '4:5': (1080, 1350), '16:9': (1920, 1080)}
QUADROS = 30          # taxa comum a todas as cenas, para a emenda não pular
AUDIO_HZ = 48000
SUAVIZA = 0.04        # segundos de entrada e saída do som em cada emenda, para não estalar
FOLGA = 0.15          # diferença aceita entre a duração pedida e a entregue (um a quatro quadros)
MAX_LINHAS = 2
# Fora desta faixa o ffmpeg mais antigo não acelera o som de uma vez só, e o resultado já não serve.
VELOCIDADE_MIN, VELOCIDADE_MAX = 0.5, 2.0
# Acima de 30% a fala começa a embolar e o gesto fica de desenho animado: avisa para alguém ouvir.
VELOCIDADE_AVISO = 1.3
# Letra com cerca de 3% da altura (padrão) e 4,5% (anúncio): lê-se no celular sem cobrir o rosto.
ESTILOS = {
    'padrao': dict(letra=0.030, cor='&H0000FFFF', alinhamento=2, margem=0.30, caixa_alta=False, por_linha=28),
    'anuncio': dict(letra=0.045, cor='&H00FFFFFF', alinhamento=5, margem=0.0, caixa_alta=True, por_linha=16),
}


class ErroDoPlano(ValueError):
    """O plano tem um problema que a pessoa ou o assistente precisa corrigir."""


def tamanho(formato):
    if formato not in TAMANHOS:
        raise ErroDoPlano('Formato "%s" não existe. Use um destes: %s.' % (formato, ', '.join(TAMANHOS)))
    return TAMANHOS[formato]


def quebrar(texto, por_linha):
    """Divide o texto em linhas de até `por_linha` letras, sem cortar palavra."""
    linhas, atual = [], ''
    for palavra in texto.split():
        if atual and len(atual) + 1 + len(palavra) > por_linha:
            linhas.append(atual)
            atual = palavra
        else:
            atual = (atual + ' ' + palavra).strip()
    if atual:
        linhas.append(atual)
    return linhas


def velocidade(plano, cena):
    """Quantas vezes mais rápido a cena toca. A da cena vale mais que a do vídeo."""
    return cena.get('velocidade', plano.get('velocidade', 1.0))


def duracao_da_cena(plano, cena):
    return (cena['fim'] - cena['inicio']) / velocidade(plano, cena)


def duracao_total(plano):
    return sum(duracao_da_cena(plano, c) for c in plano['cenas'])


def conferir(plano, sondas):
    """Devolve a lista de avisos. Levanta ErroDoPlano no primeiro problema que impede montar."""
    avisos = []
    largura, altura = tamanho(plano.get('formato', '9:16'))
    if plano.get('encaixe', 'cobrir') not in ('cobrir', 'caber'):
        raise ErroDoPlano('"encaixe" deve ser "cobrir" ou "caber".')
    estilo = plano.get('estilo_legenda', 'padrao')
    if estilo not in ESTILOS:
        raise ErroDoPlano('"estilo_legenda" deve ser um destes: %s.' % ', '.join(ESTILOS))
    cenas = plano.get('cenas') or []
    if not cenas:
        raise ErroDoPlano('O plano não tem cenas.')
    for n, cena in enumerate(cenas, 1):
        sonda = sondas.get(cena.get('arquivo'))
        if sonda is None:
            raise ErroDoPlano('Cena %d: arquivo "%s" não foi encontrado.' % (n, cena.get('arquivo')))
        cena.setdefault('inicio', 0.0)
        cena.setdefault('fim', sonda['duracao'])
        if not 0 <= cena['inicio'] < cena['fim']:
            raise ErroDoPlano('Cena %d: "inicio" tem que ser menor que "fim".' % n)
        if cena['fim'] > sonda['duracao'] + FOLGA:
            raise ErroDoPlano('Cena %d: "fim" (%.2f s) passa da duração do arquivo (%.2f s).'
                              % (n, cena['fim'], sonda['duracao']))
        cena['fim'] = min(cena['fim'], sonda['duracao'])
        v = velocidade(plano, cena)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not VELOCIDADE_MIN <= v <= VELOCIDADE_MAX:
            raise ErroDoPlano('Cena %d: "velocidade" deve ser um número entre %.1f e %.1f (1.2 é 20%% mais rápido).'
                              % (n, VELOCIDADE_MIN, VELOCIDADE_MAX))
        if v > VELOCIDADE_AVISO:
            avisos.append('Cena %d está %d%% mais rápida: ouça se a fala não embolou e se o gesto não ficou corrido.'
                          % (n, round((v - 1) * 100)))
        if not sonda['tem_audio']:
            avisos.append('Cena %d não tem som: entrou em silêncio.' % n)
        if abs(sonda['largura'] / sonda['altura'] - largura / altura) > 0.02:
            modo = 'cortada nas bordas' if plano.get('encaixe', 'cobrir') == 'cobrir' else 'com faixas pretas'
            avisos.append('Cena %d tem outra proporção (%dx%d): entrou %s. Confira o enquadramento.'
                          % (n, sonda['largura'], sonda['altura'], modo))
        if min(sonda['largura'], sonda['altura']) < min(largura, altura) * 0.6:
            avisos.append('Cena %d foi gerada em resolução baixa (%dx%d) e foi ampliada.'
                          % (n, sonda['largura'], sonda['altura']))
    total = duracao_total(plano)
    anterior = 0.0
    por_linha = ESTILOS[estilo]['por_linha']
    for n, leg in enumerate(plano.get('legendas') or [], 1):
        if not str(leg.get('texto', '')).strip():
            raise ErroDoPlano('Legenda %d está vazia.' % n)
        if not 0 <= leg['inicio'] < leg['fim']:
            raise ErroDoPlano('Legenda %d: "inicio" tem que ser menor que "fim".' % n)
        if leg['inicio'] < anterior - 0.001:
            raise ErroDoPlano('Legenda %d começa antes de a anterior terminar.' % n)
        if leg['fim'] > total + FOLGA:
            raise ErroDoPlano('Legenda %d termina em %.2f s, depois do fim do vídeo (%.2f s).'
                              % (n, leg['fim'], total))
        if len(quebrar(leg['texto'], por_linha)) > MAX_LINHAS:
            avisos.append('Legenda %d passa de %d linhas: divida em duas legendas.' % (n, MAX_LINHAS))
        anterior = leg['fim']
    return avisos


def _relogio(segundos, separador):
    mili = int(round(segundos * 1000))
    horas, mili = divmod(mili, 3600000)
    minutos, mili = divmod(mili, 60000)
    seg, mili = divmod(mili, 1000)
    return '%02d:%02d:%02d%s%03d' % (horas, minutos, seg, separador, mili)


def srt(legendas):
    blocos = []
    for n, leg in enumerate(legendas, 1):
        blocos.append('%d\n%s --> %s\n%s\n' % (n, _relogio(leg['inicio'], ','), _relogio(leg['fim'], ','),
                                               leg['texto'].strip()))
    return '\n'.join(blocos)


def ass(legendas, largura, altura, estilo='padrao'):
    """Legenda no padrão do estúdio: negrito, sem serifa, contorno preto, sem caixa atras."""
    e = ESTILOS[estilo]
    letra = round(altura * e['letra'])
    cabecalho = (
        '[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 2\n\n'
        '[V4+ Styles]\n'
        'Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, '
        'Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n'
        'Style: Legenda,Arial,%d,%s,&H00000000,&H00000000,-1,1,%d,0,%d,%d,%d,%d\n\n'
        '[Events]\nFormat: Layer, Start, End, Style, Text\n'
    ) % (largura, altura, letra, e['cor'], max(2, round(letra * 0.08)), e['alinhamento'],
         round(largura * 0.2), round(largura * 0.2), round(altura * e['margem']))
    linhas = []
    for leg in legendas:
        texto = leg['texto'].strip()
        if e['caixa_alta']:
            texto = texto.upper()
        texto = '\\N'.join(quebrar(texto.replace('{', '(').replace('}', ')'), e['por_linha']))
        ini, fim = _relogio(leg['inicio'], '.')[1:-1], _relogio(leg['fim'], '.')[1:-1]
        linhas.append('Dialogue: 0,%s,%s,Legenda,%s' % (ini, fim, texto))
    return cabecalho + '\n'.join(linhas) + '\n'


def comando(plano, sondas, saida, arquivo_ass=None):
    """Lista de argumentos do ffmpeg. `arquivo_ass` é um nome simples, na pasta de trabalho."""
    largura, altura = tamanho(plano.get('formato', '9:16'))
    cobrir = plano.get('encaixe', 'cobrir') == 'cobrir'
    args, filtros, entradas = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y'], [], ''
    for i, cena in enumerate(plano['cenas']):
        args += ['-i', str(cena['arquivo'])]
        v = velocidade(plano, cena)
        dur = duracao_da_cena(plano, cena)
        # Imagem e voz aceleram juntas, para a boca continuar no tempo da fala. O atempo mantém o tom da voz.
        passo = 'setpts=PTS-STARTPTS' if v == 1 else 'setpts=(PTS-STARTPTS)/%.4f' % v
        ritmo = '' if v == 1 else ',atempo=%.4f' % v
        if cobrir:
            ajuste = 'scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d' % (
                largura, altura, largura, altura)
        else:
            ajuste = 'scale=%d:%d:force_original_aspect_ratio=decrease:flags=lanczos,pad=%d:%d:(ow-iw)/2:(oh-ih)/2' % (
                largura, altura, largura, altura)
        filtros.append('[%d:v]trim=start=%.3f:end=%.3f,%s,%s,setsar=1,fps=%d,format=yuv420p[v%d]'
                       % (i, cena['inicio'], cena['fim'], passo, ajuste, QUADROS, i))
        if sondas[cena['arquivo']]['tem_audio']:
            origem = '[%d:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS%s' % (i, cena['inicio'], cena['fim'], ritmo)
        else:
            origem = 'anullsrc=r=%d:cl=stereo,atrim=duration=%.3f' % (AUDIO_HZ, dur)
        filtros.append('%s,aresample=%d,aformat=channel_layouts=stereo,afade=t=in:d=%.2f,'
                       'afade=t=out:st=%.3f:d=%.2f[a%d]'
                       % (origem, AUDIO_HZ, SUAVIZA, max(0.0, dur - SUAVIZA), SUAVIZA, i))
        entradas += '[v%d][a%d]' % (i, i)
    filtros.append('%sconcat=n=%d:v=1:a=1[vj][aj]' % (entradas, len(plano['cenas'])))
    video = '[vj]'
    if arquivo_ass:
        filtros.append('[vj]subtitles=%s[vl]' % arquivo_ass)
        video = '[vl]'
    args += ['-filter_complex', ';'.join(filtros), '-map', video, '-map', '[aj]',
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
             '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(saida)]
    return args


def sondar(arquivo):
    """Duração, tamanho e se tem som. None quando o arquivo não existe ou não é vídeo."""
    if not Path(arquivo).is_file():
        return None
    r = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams',
                        str(arquivo)], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    dados = json.loads(r.stdout)
    videos = [s for s in dados.get('streams', []) if s.get('codec_type') == 'video']
    if not videos:
        return None
    return dict(duracao=float(dados['format']['duration']), largura=int(videos[0]['width']),
                altura=int(videos[0]['height']),
                tem_audio=any(s.get('codec_type') == 'audio' for s in dados['streams']))


def tem_filtro(nome):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True)
    return any(linha.split()[1:2] == [nome] for linha in r.stdout.splitlines())


def montar(arquivo_plano, so_conferir=False):
    """Confere o plano, monta e confere o resultado. Devolve o relatório."""
    for programa in ('ffmpeg', 'ffprobe'):
        if not shutil.which(programa):
            raise ErroDoPlano('Falta o programa %s. Sem ele, entregue o mapa de montagem.' % programa)
    arquivo_plano = Path(arquivo_plano).resolve()
    pasta = arquivo_plano.parent
    try:
        plano = json.loads(arquivo_plano.read_text(encoding='utf8'))
    except (OSError, json.JSONDecodeError) as erro:
        raise ErroDoPlano('Não consegui ler o plano: %s' % erro)
    for cena in plano.get('cenas') or []:
        cena['arquivo'] = str((pasta / str(cena.get('arquivo', ''))).resolve())
    sondas = {c['arquivo']: sondar(c['arquivo']) for c in plano.get('cenas') or []}
    avisos = conferir(plano, sondas)
    legendas = plano.get('legendas') or []
    total = duracao_total(plano)
    relatorio = dict(duracao=round(total, 2), formato=plano.get('formato', '9:16'), avisos=avisos, arquivos=[])
    sem_acelerar = sum(c['fim'] - c['inicio'] for c in plano['cenas'])
    if abs(sem_acelerar - total) > 0.005:
        relatorio['duracao_sem_acelerar'] = round(sem_acelerar, 2)
    if so_conferir:
        return relatorio
    saida = pasta / plano.get('saida', 'video-final.mp4')
    limpo = saida.with_name(saida.stem + '-sem-legenda' + saida.suffix) if legendas else saida
    etapas = [(limpo, None)]
    if legendas:
        saida.with_suffix('.srt').write_text(srt(legendas), encoding='utf8')
        relatorio['arquivos'].append(str(saida.with_suffix('.srt')))
        if tem_filtro('subtitles'):
            largura, altura = tamanho(relatorio['formato'])
            (pasta / '_legenda.ass').write_text(ass(legendas, largura, altura,
                                                    plano.get('estilo_legenda', 'padrao')), encoding='utf8')
            etapas.append((saida, '_legenda.ass'))
        else:
            avisos.append('Este ffmpeg não grava legenda no vídeo. Entreguei o vídeo sem legenda e o arquivo .srt.')
    for destino, legenda in etapas:
        r = subprocess.run(comando(plano, sondas, destino, legenda), cwd=pasta, capture_output=True, text=True)
        if r.returncode != 0:
            raise ErroDoPlano('O ffmpeg falhou ao montar %s:\n%s' % (destino.name, r.stderr.strip()[-800:]))
        feito = sondar(destino)
        if feito is None or abs(feito['duracao'] - total) > FOLGA * len(plano['cenas']):
            raise ErroDoPlano('%s saiu com duração diferente da pedida (%.2f s). Não entregue este arquivo.'
                              % (destino.name, total))
        relatorio['arquivos'].append(str(destino))
    (pasta / '_legenda.ass').unlink(missing_ok=True)
    return relatorio


def main(argv=None):
    cli = argparse.ArgumentParser(description='Monta as cenas num vídeo só, com legenda.')
    cli.add_argument('plano', help='arquivo JSON do plano de montagem')
    cli.add_argument('--conferir', action='store_true', help='só confere o plano, não monta')
    args = cli.parse_args(argv)
    try:
        print(json.dumps(montar(args.plano, args.conferir), ensure_ascii=False, indent=2))
    except ErroDoPlano as erro:
        print('ERRO: %s' % erro, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
