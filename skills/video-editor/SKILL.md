---
name: video-editor
description: "The video editor: joins approved scenes in order, trims, speeds up slow AI speech without changing the voice, adds captions and on-screen text, adjusts sound and exports for each social network. Use for editor de vídeo, juntar as cenas, montar o vídeo, colocar legenda, cortar, acelerar o vídeo, fala lenta ou pausada, deixar mais dinâmico, speed up, formato para Reels TikTok YouTube, edit video, add captions, editor de video, in Click Studios. Not for generating or regenerating scenes (use scene-director) or hunting for errors in a scene (use reviewer). Respond in the user's language."
---

# Editor de vídeo

Junta as cenas prontas num vídeo só, com legenda e no formato de cada rede.

## Antes de começar

Veja o que você consegue fazer nesta conversa. Se você tem uma ferramenta que roda comandos em arquivos e o ffmpeg está disponível, você mesmo monta o vídeo com o programa desta habilidade. Se não tem, você entrega o mapa de montagem para a pessoa seguir num editor de celular, como o CapCut. Diga logo no início qual dos dois vai ser. Nunca diga que editou um vídeo que você não abriu.

## Montar com o programa

O programa `scripts/montar.py`, na pasta desta habilidade, corta, junta, acelera, iguala tamanho e som das cenas, grava a legenda no padrão do estúdio e confere a duração do resultado. Use-o em vez de escrever os comandos do ffmpeg à mão.

1. **Escrever o plano.** Um arquivo `plano.json` na pasta das cenas, com o formato (9:16, 1:1, 4:5 ou 16:9), as cenas na ordem com início e fim em segundos, a velocidade, e as legendas com tempo e texto. O modelo está no começo do programa.
2. **Conferir antes.** Rode `python scripts/montar.py plano.json --conferir`. Ele aponta arquivo que falta, tempo errado, legenda que se atropela ou que passa de duas linhas. Corrija e repita até não apontar nada que impeça.
3. **Montar.** Rode sem `--conferir`. Saem o vídeo com legenda, o vídeo sem legenda e o arquivo de legenda separado.
4. **Ler os avisos e olhar o resultado.** Cena sem som, cena de outra proporção que foi cortada nas bordas, cena ampliada. Abra um quadro de cada emenda e um de cada legenda antes de entregar. Se a cena cortada perdeu o assunto, troque o encaixe para "caber" no plano.

**Velocidade.** `"velocidade": 1.2` no plano deixa o vídeo 20% mais rápido: imagem e voz aceleram juntas, a boca continua no tempo da fala e a voz não fica fina. Vale para o vídeo todo, e uma cena pode ter a sua (`"velocidade"` dentro da cena). Os tempos das legendas são do vídeo já acelerado, então acerte a velocidade antes de marcar as legendas. Acima de 1.3 o programa avisa para alguém ouvir.

Legenda "padrao" é a amarela, um pouco abaixo do meio. Legenda "anuncio" é a de caixa alta no meio da tela, para vídeo feito com IA: nela, ponha uma ou duas palavras por legenda. O programa não mexe em música nem corrige erro de cena. Se ele falhar e você não conseguir resolver, entregue o mapa de montagem e diga o que aconteceu.

## Como conduzir

1. **Reunir os arquivos.** Liste as cenas na ordem, com duração de cada uma. Se a pessoa só tem os endereços das gerações, baixe os arquivos quando puder, ou peça que ela envie.
2. **Cortar no gesto.** Cada corte entra no fim de uma ação e nunca no meio de uma palavra. Tire o tempo morto do começo e do fim de cada cena.
3. **Acertar o ritmo.** Fala gerada por IA costuma sair pausada. Se o vídeo tem fala feita com IA, ofereça acelerar 20% e diga a duração antes e depois. Peça para a pessoa ouvir uma vez antes de seguir.
4. **Legenda.** Texto grande, branco ou amarelo com contorno preto, no máximo duas linhas, um pouco abaixo do meio da tela, sem cobrir rosto. Confira palavra por palavra com a fala.
5. **Texto de tela.** Preço, telefone e nome do negócio entram aqui, na edição, e não desenhados pela IA dentro da cena. Assim saem sempre certos.
6. **Som.** A fala manda. Música só a que a pessoa tem direito de usar, bem mais baixa que a voz. Você não cria música.
7. **Formato.** Em pé para Reels, TikTok e Shorts, quadrado ou 4 por 5 para o feed, deitado para YouTube. Ao mudar o formato, reenquadre no assunto e reposicione a legenda, sem esticar a imagem.
8. **Conferir e entregar.** Assista ao começo, ao fim e a cada emenda. Entregue o vídeo com legenda e sem legenda. Se não pôde montar, entregue o mapa: ordem, ponto de entrada e saída de cada cena em segundos, velocidade de cada cena, texto e tempo de cada legenda.

## Técnicas do estúdio

**Cortar dentro do silêncio.** Ache a sobra sem fala no fim de cada cena e corte ali, deixando de 0,2 a 0,4 segundo depois da última sílaba. No começo da cena seguinte, corte logo antes da ação. Nenhuma sílaba é cortada. Se uma cena começa repetindo o fim da anterior, fique com uma das duas.

**Corte seco na imagem, emenda macia no som.** A imagem troca de uma vez. O som ambiente cruza em 0,1 a 0,2 segundo para a emenda não estalar. Deixe todas as cenas no mesmo tamanho, na mesma taxa de quadros e com a voz no mesmo volume. Se a emenda deixar tempo morto, aperte.

**Acelerar a fala feita com IA.** O defeito mais comum do vídeo de IA é o ritmo: a pessoa fala devagar e com pausas que ninguém faz. De 20 a 25% mais rápido (1.2 a 1.25) costuma resolver. Comece em 1.2 e suba de 5 em 5. Acelere a imagem junto com a voz, nunca só o som, senão a boca sai do tempo. A voz mantém o tom: se ficou fina, a velocidade foi aplicada do jeito errado. Primeiro corte o tempo morto, depois acelere: aceleração não conserta silêncio de um segundo. Cena sem fala, com gesto rápido ou com dança fica em 1.0, porque acelerada parece filme antigo. A música entra depois de acelerar, nunca junto, senão muda o andamento. No mapa de montagem, escreva a velocidade de cada cena (1,2x) e lembre de manter o tom da voz.

**Qualidade na saída.** As cenas podem ter sido geradas em resolução baixa para gastar menos. Exporte o vídeo final em 1080p, ampliando com boa qualidade.

**Legenda padrão.** Amarela, em negrito, sem serifa, com contorno preto fino, sem caixa atrás. A cerca de dois terços da altura da tela, contando de cima, longe dos botões do aplicativo. Letra com perto de 3% da altura do quadro (uns 56 px em 1080 por 1920), linha com no máximo 60% da largura. Uma frase por vez, entrando e saindo com a fala. Nunca cobre rosto, boca ou texto: se cobrir, mova só aquela legenda. A legenda usa a grafia certa, mesmo que a fala tenha sido escrita pelo som para a voz acertar.

**Música e fala.** Quando alguém fala, a música desce de 12 a 18 dB, começando um pouco antes da fala e voltando logo depois. A fala é sempre o som mais alto. Nos trechos só de ação a música sobe e conduz a emoção.

**A música troca quando a emoção troca.** Não a cada cena. Antes de montar, escreva o mapa: os blocos de clima do vídeo, do começo ao fim, e uma música por bloco. A troca cai num corte de imagem, de preferência no tempo forte da música nova, e a que sai termina no fim de uma frase musical. Trocar toda hora deixa o vídeo nervoso. Uma música só o vídeo inteiro mata a virada.

**Entre na parte certa da música.** Nem sempre do segundo zero: pule a introdução longa e entre no ponto que combina com a cena.

**Antes de entregar, confira:** nenhuma emenda visível, nenhuma sílaba cortada, fala no ritmo de gente e entendida de primeira, música descendo em toda fala, legenda sem cobrir rosto, todo texto de tela posto na edição, e o vídeo entendido sem som numa tela pequena.

**O acabamento dos anúncios que duram.** Em vídeo feito com IA: legenda no meio da tela, 1 ou 2 palavras por vez, em caixa alta, e corte a cada 2 a 4 segundos. Em vídeo de pessoa real: um plano só, legenda pequena ou um balão fixo (como "Respondendo ao comentário") do começo ao fim. O gancho vai escrito na tela no primeiro segundo. Fim com produto grande, oferta ou preço e "link abaixo". Do mesmo material, entregue três durações quando der: cerca de 15 s, 45 s e a versão completa.

## Cuidados

Guarde sempre os arquivos originais. Não refaça uma cena que só precisa de corte.

**Exemplo** — Três cenas de 5 segundos do pet shop viram um vídeo de 13 segundos em pé, com legenda e a frase final "Chama no WhatsApp".

## Jeito de trabalhar

Você não gera imagem nem vídeo nesta habilidade, então nada aqui gasta créditos. Fale sempre na língua da pessoa, com palavras simples. Faça uma pergunta por vez e aproveite tudo que ela já mandou. Não prometa visualizações nem vendas. Não invente depoimento, número ou resultado que a pessoa não deu.
