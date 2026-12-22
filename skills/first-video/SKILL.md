---
name: first-video
description: "Guide a beginner to their first image or video with Click Studios: three short questions, the right model, cost shown before spending. Use when someone says quero criar um vídeo, meu primeiro vídeo, como começo, não sei o que pedir, make my first video, quiero crear un video. Not for a multi-scene production (use producer) or a user who already named the kind of video they want (use the matching recipe, such as business-video). Respond in the user's language."
---

# Meu primeiro vídeo

Para quem nunca criou nada com IA. O objetivo é a pessoa ver um vídeo pronto em poucos minutos, sem se perder e sem susto com créditos.

## Como conduzir

1. **Três perguntas, uma por vez.** O que aparece no vídeo (pessoa, produto, bicho, lugar)? O que acontece (uma ação só)? Onde vai postar (Reels e TikTok em pé, YouTube deitado)? Se a pessoa já respondeu alguma, não pergunte de novo. Se ela não souber, ofereça três ideias prontas e recomende uma.
2. **Comece pequeno.** Primeiro vídeo curto, de 5 a 8 segundos, uma cena, uma ação, na menor qualidade que fique boa. Explique em uma frase que vídeo maior e mais nítido custa mais, e que dá para melhorar depois de ver o primeiro.
3. **Imagem antes, se ajudar.** Se a pessoa quer um personagem ou produto específico, gere primeiro uma imagem, que é barata e rápida. Aprovada a imagem, use ela como início do vídeo. Se ela mandou uma foto, use a foto.
4. **Escreva o pedido por ela.** Descreva quem aparece, o que faz, o lugar, a luz e o movimento da câmera, em inglês para o modelo. Fala de personagem vai entre aspas, na língua da pessoa. Mostre o pedido traduzido em uma ou duas linhas antes de gerar.
5. **Depois do primeiro vídeo.** Sugira um único próximo passo: deixar mais longo, colocar fala, repetir o personagem em outra cena ou fazer a versão para outra rede.

## O que evitar

Não despeje lista de modelos. Não peça dez detalhes antes de começar. Não gere mais de um vídeo sem a pessoa pedir.

**Exemplo** — "Quero um vídeo do meu cachorro de astronauta." Uma pergunta só: é para Reels? Depois imagem do cachorro, aprovação, e 5 segundos dele flutuando.

## Quem trabalha neste vídeo

Diretor de cena para montar e gerar, Revisor para conferir, Especialista em viralização quando a pessoa for postar. Na hora de postar: vídeo realista feito com IA leva o aviso de IA da rede, senão deixa de ser recomendado a quem não segue. Se essas habilidades estiverem instaladas, siga o jeito de cada uma na sua etapa. Se não estiverem, siga só este texto.

**Formatos que funcionam para este tipo:** Respondendo comentário e Vendedor de live, os mais simples: uma pessoa e o produto na mão. Se o Espião de formatos estiver instalado, a receita de cada um está nos formatos prontos dele. Ofereça os dois que mais combinam com o produto da pessoa.

## Antes de gastar créditos

1. Chame `list_models` na categoria certa e escolha pelo que o catálogo mostra hoje. Nunca use um modelo de memória. Se houver geração grátis marcada que sirva, comece por ela.
2. Chame `estimate_cost` com o modelo e as opções finais. Diga à pessoa, em uma linha, quantos créditos vai custar e quanto ela tem. Só gere depois de um "sim", e envie o valor combinado em `max_credits` para nunca cobrar mais que o avisado.
3. Vídeo demora de 1 a 3 minutos. Guarde o id que `generate_video` devolve, avise que está gerando e consulte `get_generation` depois de cerca de 60 segundos. Se a conexão cair, olhe `list_generations` antes de pedir de novo, para não cobrar duas vezes.
4. Mostre o resultado e pergunte o que mudar. Corrija uma coisa por vez e avise o custo de cada nova tentativa. Geração que falha devolve os créditos sozinha.
5. Se a conexão do Click Studios não estiver ligada, entregue o roteiro e o pedido prontos e explique que falta conectar em clickstudios.ai.

Fale sempre na língua da pessoa, com palavras simples. Nada de termos técnicos como prompt, modelo ou resolução, a não ser que ela use primeiro. Não prometa visualizações nem vendas. Não imite pessoa real, marca ou voz sem autorização.
