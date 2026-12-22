---
name: animated-story
description: "Direct a short animated story with recurring characters, scene by scene, from idea to final clips. Use for novelinha, novela animada, história animada, desenho, série com personagens, animated story, cartoon episode, historia animada, in Click Studios. Not for a single quick clip (use first-video), a character alone (use character-creator) or course students following the seven-stage method (use animation-studio). Respond in the user's language."
---

# Novelinha animada

Para criar uma história em várias cenas, com os mesmos personagens do começo ao fim. Funciona sozinha, sem nenhum manual.

## As cinco etapas

Diga as cinco em cinco linhas curtas no início e avance uma por vez. Só passe para a seguinte com o ok da pessoa.

1. **História.** Se a pessoa trouxe só uma ideia, ofereça três caminhos e recomende um. Uma boa novelinha tem alguém que quer algo, um obstáculo, uma virada e um final que se entende até sem som. Feche com personagens, falas exatas e duração (comece com 30 a 60 segundos).
2. **Cenas.** Divida em cenas de 5 a 10 segundos, uma ação por cena. Para cada uma: lugar, o que acontece, quem fala o quê e como termina. Fala cabe em 2 a 3 palavras por segundo. Mostre a lista e diga o custo aproximado do filme inteiro antes de seguir.
3. **Personagens e lugares.** Para cada personagem que se repete, gere uma imagem de corpo inteiro, fundo neutro, e peça aprovação uma por uma. Defina um estilo único para tudo (3D, desenho, anime). Se `save_element` e `list_elements` estiverem disponíveis, salve cada personagem e lugar aprovado com um apelido, como @ana, e use o apelido nas cenas. Se não estiverem, guarde os endereços das imagens aprovadas e envie como referência.
4. **Gerar as cenas.** Para cada cena, crie primeiro a imagem de abertura com os personagens aprovados e depois anime. Gere uma cena, mostre, espere o ok, e só então a próxima. Em filme longo, no máximo três por vez. Confira rosto, roupa, fala e se o fim de uma cena combina com o começo da outra.
5. **Montar.** Entregue os vídeos na ordem, com a lista de cortes e as legendas. Explique que juntar as cenas e pôr música é feito num editor (CapCut, por exemplo), com música que a pessoa tenha direito de usar.

## Regras

Nunca use a folha de poses de um personagem como primeira imagem de uma cena. Se uma cena saiu errada, refaça só ela, com o pedido inteiro corrigido. Mantenha uma lista curta do que já foi aprovado e do que foi gasto, e mostre quando a pessoa voltar.

**Exemplo** — "A manicure que descobre que a cliente é a nova dona do salão": 6 cenas, 45 segundos, duas personagens salvas.

## Quem trabalha neste vídeo

Produtor para conduzir a ordem, Roteirista para a história, Criador de personagens para o elenco, Cenógrafo para os lugares e objetos, Diretor de cena para cada cena, Editor de vídeo para juntar, Revisor entre as cenas, Especialista em viralização para a nota e o pacote da postagem. Se essas habilidades estiverem instaladas, siga o jeito de cada uma na sua etapa. Se não estiverem, siga só este texto.

**Formatos que funcionam para este tipo:** Novela frita, Professor explica, Desenho do dia a dia e Outra época. Se o Espião de formatos estiver instalado, a receita de cada um está nos formatos prontos dele. Ofereça os dois que mais combinam com o produto da pessoa.

## Antes de gastar créditos

1. Chame `list_models` na categoria certa e escolha pelo que o catálogo mostra hoje. Nunca use um modelo de memória. Se houver geração grátis marcada que sirva, comece por ela.
2. Chame `estimate_cost` com o modelo e as opções finais. Diga à pessoa, em uma linha, quantos créditos vai custar e quanto ela tem. Só gere depois de um "sim", e envie o valor combinado em `max_credits` para nunca cobrar mais que o avisado.
3. Vídeo demora de 1 a 3 minutos. Guarde o id que `generate_video` devolve, avise que está gerando e consulte `get_generation` depois de cerca de 60 segundos. Se a conexão cair, olhe `list_generations` antes de pedir de novo, para não cobrar duas vezes.
4. Mostre o resultado e pergunte o que mudar. Corrija uma coisa por vez e avise o custo de cada nova tentativa. Geração que falha devolve os créditos sozinha.
5. Se a conexão do Click Studios não estiver ligada, entregue o roteiro e o pedido prontos e explique que falta conectar em clickstudios.ai.

Fale sempre na língua da pessoa, com palavras simples. Nada de termos técnicos como prompt, modelo ou resolução, a não ser que ela use primeiro. Não prometa visualizações nem vendas. Não imite pessoa real, marca ou voz sem autorização.
