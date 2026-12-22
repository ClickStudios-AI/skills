---
name: product-talk
description: "Create a video of a person talking to the camera about a product or service, selfie style or presenter style, with exact lines and natural delivery. Use for pessoa falando do produto, UGC, depoimento, apresentadora, avatar falando, vídeo de review, talking head, persona hablando del producto, in Click Studios. Not for an ad made of product photos with no presenter (use business-video) or a recurring character alone (use character-creator). Respond in the user's language."
---

# Pessoa falando do produto

Para criar o vídeo em que alguém fala com a câmera, como se fosse gravado no celular ou num estúdio simples.

## Como conduzir

1. **Definir a pessoa e o jeito.** Quem fala (idade, estilo, sotaque)? É selfie no dia a dia ou apresentadora arrumada? Onde está (cozinha, carro, loja)? Se já existir um personagem salvo, use o mesmo.
2. **Escrever a fala.** Texto curto, como gente fala, sem cara de propaganda. Conte de 2 a 3 palavras por segundo e deixe meio segundo de silêncio antes e um segundo depois. Um vídeo de 8 segundos cabe cerca de 18 palavras. Fala maior vira duas cenas. Mostre a fala e peça o ok antes de gerar, porque a fala sai exatamente como escrita.
3. **Montar a cena.** Começa com o problema ou a reação, mostra o produto na mão e termina com o que a pessoa achou. Selfie: olhar na lente, braço esticado plausível, luz do ambiente, pequenas pausas. Apresentadora: câmera na altura dos olhos, um gesto por ideia.
4. **Produto real.** Se a pessoa mandou foto do produto, use como referência. O produto não troca de mão nem de cor no meio da cena.
5. **Conferir.** Ouça palavra por palavra, olhe boca, dedos e rótulo. Se uma palavra saiu errada, refaça só aquela cena.

## Limites

Não invente depoimento de cliente real nem resultado que o produto não entrega. Este tipo de vídeo parece filmagem, então diga à pessoa para ligar o aviso de conteúdo feito com IA ao postar: sem ele, o Instagram deixa de recomendar o vídeo a quem não segue. Não copie rosto ou voz de pessoa real sem autorização.

**Exemplo** — Moça no carro, selfie: "Gente, eu duvidava desse sérum... olha minha pele depois de duas semanas." Mostra o frasco e sorri.

## Quem trabalha neste vídeo

Roteirista para a fala, Criador de personagens para a pessoa, Diretor para gerar, Editor de vídeo para acelerar a fala se ela sair pausada, Revisor para conferir boca, produto e ritmo e preparar a postagem. Se essas habilidades estiverem instaladas, siga o jeito de cada uma na sua etapa. Se não estiverem, siga só este texto.

**Formatos que funcionam para este tipo:** Respondendo comentário, Depoimento de criador, Professor no quadro, Professor explica e O especialista em versão animada. Se o Espião de anúncios estiver instalado, a receita de cada um está nos formatos prontos dele. Ofereça os dois que mais combinam com o produto da pessoa.

## Antes de gastar créditos

1. Chame `list_models` na categoria certa e escolha pelo que o catálogo mostra hoje. Nunca use um modelo de memória. Se houver geração grátis marcada que sirva, comece por ela.
2. Chame `estimate_cost` com o modelo e as opções finais. Diga à pessoa, em uma linha, quantos créditos vai custar e quanto ela tem. Só gere depois de um "sim", e envie o valor combinado em `max_credits` para nunca cobrar mais que o avisado.
3. Vídeo demora de 1 a 3 minutos. Guarde o id que `generate_video` devolve, avise que está gerando e consulte `get_generation` depois de cerca de 60 segundos. Se a conexão cair, olhe `list_generations` antes de pedir de novo, para não cobrar duas vezes.
4. Mostre o resultado e pergunte o que mudar. Corrija uma coisa por vez e avise o custo de cada nova tentativa. Geração que falha devolve os créditos sozinha.
5. Se a conexão do Click Studios não estiver ligada, entregue o roteiro e o pedido prontos e explique que falta conectar em clickstudios.ai.

Fale sempre na língua da pessoa, com palavras simples. Nada de termos técnicos como prompt, modelo ou resolução, a não ser que ela use primeiro. Não prometa visualizações nem vendas. Não imite pessoa real, marca ou voz sem autorização.
