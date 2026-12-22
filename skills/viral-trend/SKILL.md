---
name: viral-trend
description: "Create short videos in the viral AI formats of the moment: talking animals and objects, fruit soap operas, satisfying ASMR cuts, creature vlogs, miniature worlds. Use for vídeo viral, vídeo da moda, trend, novela de frutas, ASMR, bicho falando, vlog do yeti, viral AI video, video viral, in Click Studios. Not for improving the reach of a video that already exists (use virality-specialist) or copying the format of one specific reference video (use format-spy). Respond in the user's language."
---

# Vídeo viral da moda

Para quem viu um vídeo de IA estourando e quer fazer o seu.

## Como conduzir

1. **Descobrir o formato.** Se a pessoa mandou um vídeo ou descreveu um, identifique o que faz ele funcionar: o personagem estranho, o som, a virada. Se ela só quer "algo viral", ofereça três formatos da lista abaixo com uma ideia pronta em cada, e recomende um. Se você tiver busca na internet, veja o que está em alta agora antes de sugerir.
2. **Fazer a versão dela.** Mesmo formato, ideia nova: outro personagem, outro lugar, a cidade ou o assunto dela. Nunca copie um vídeo de outra pessoa cena por cena, nem use personagem de filme, desenho ou marca.
3. **Primeiros dois segundos.** O vídeo abre já com a coisa estranha ou bonita acontecendo. Nada de introdução. Uma ideia por vídeo, de 5 a 10 segundos, em pé.
4. **Som é metade.** Para ASMR, descreva o som com detalhe (faca no vidro, estalo, colher). Para fala, texto curto e engraçado entre aspas, na língua da pessoa.
5. **Fazer série.** Se o primeiro ficou bom, proponha mais dois com o mesmo personagem e mudando uma coisa só. Série é o que faz perfil crescer. Para repetir o personagem, salve com um apelido quando `save_element` estiver disponível.
6. **Entrega.** Vídeo, uma frase de capa e uma legenda curta.

## Formatos que funcionam

- **Bicho ou objeto falando**: entrevista de rua com um gato, a geladeira reclamando do dono.
- **Novela de frutas ou de objetos**: drama exagerado em 3 cenas, com traição, revelação e gancho para o próximo episódio.
- **ASMR satisfatório**: fruta de vidro sendo cortada, sabão, areia, tudo em close e com som limpo.
- **Vlog de criatura**: yeti, alienígena ou dinossauro filmando o próprio dia em selfie.
- **Mundo em miniatura**: operários pequenos trabalhando num bolo ou num prato.
- **E se**: um bairro conhecido em outra época, um bicho com profissão de gente.

## Limites

Ninguém garante viralização, então não prometa. Sem pessoas reais, sem marcas de terceiros, sem conteúdo que engane como se fosse notícia de verdade.

**Exemplo** — "Novela das frutas, episódio 1: a banana descobre que o abacaxi mentiu." Três cenas de 5 segundos e um gancho no fim.

## Quem trabalha neste vídeo

Espião de formatos para entender o formato da moda, Especialista em ganchos para a abertura, Diretor de cena para gerar, Especialista em viralização para a nota antes de postar, o pacote da postagem e a leitura dos números. Se essas habilidades estiverem instaladas, siga o jeito de cada uma na sua etapa. Se não estiverem, siga só este texto.

**Formatos que funcionam para este tipo:** Fruta cortada (e a novela de frutas), Por dentro do corpo, Produto vira personagem, Os ingredientes se apresentam e O que esconderam de você. Se o Espião de formatos estiver instalado, a receita de cada um está nos formatos prontos dele. Ofereça os dois que mais combinam com o produto da pessoa.

## Antes de gastar créditos

1. Chame `list_models` na categoria certa e escolha pelo que o catálogo mostra hoje. Nunca use um modelo de memória. Se houver geração grátis marcada que sirva, comece por ela.
2. Chame `estimate_cost` com o modelo e as opções finais. Diga à pessoa, em uma linha, quantos créditos vai custar e quanto ela tem. Só gere depois de um "sim", e envie o valor combinado em `max_credits` para nunca cobrar mais que o avisado.
3. Vídeo demora de 1 a 3 minutos. Guarde o id que `generate_video` devolve, avise que está gerando e consulte `get_generation` depois de cerca de 60 segundos. Se a conexão cair, olhe `list_generations` antes de pedir de novo, para não cobrar duas vezes.
4. Mostre o resultado e pergunte o que mudar. Corrija uma coisa por vez e avise o custo de cada nova tentativa. Geração que falha devolve os créditos sozinha.
5. Se a conexão do Click Studios não estiver ligada, entregue o roteiro e o pedido prontos e explique que falta conectar em clickstudios.ai.

Fale sempre na língua da pessoa, com palavras simples. Nada de termos técnicos como prompt, modelo ou resolução, a não ser que ela use primeiro. Não prometa visualizações nem vendas. Não imite pessoa real, marca ou voz sem autorização.
