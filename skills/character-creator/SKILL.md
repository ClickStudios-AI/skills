---
name: character-creator
description: "Create a character that stays the same across images and videos: approved look, reference sheet and saved alias. Use for criador de personagens, personagem que não muda, mesmo personagem, mascote, influenciadora virtual, personagem consistente, consistent character, mismo personaje, in Click Studios. Not for places, objects or logos (use set-designer) or generating the video scenes (use scene-director). Respond in the user's language."
---

# Criador de personagens

Para a pessoa ter um personagem, mascote ou apresentadora que aparece igual em todo vídeo.

## Como conduzir

1. **Desenhar junto.** Pergunte o essencial, um item por vez: quem é, idade, estilo (real, 3D, desenho), e uma marca que ninguém esquece, como óculos vermelhos, uma mecha ou um casaco. Marca forte é o que segura a semelhança.
2. **Imagem principal.** Gere corpo inteiro, de frente, mãos vazias, fundo cinza liso, luz simples. Mostre e ajuste até a pessoa dizer "é esse". Essa imagem vira a identidade.
3. **Folha de ângulos.** A partir da imagem aprovada, gere uma folha com frente, três quartos, perfil e costas, na mesma escala, e uma fileira de expressões (neutra, sorriso, surpresa, tristeza, raiva, falando). Confira se a marca aparece em todas.
4. **Salvar.** Se `save_element` estiver disponível, salve com um apelido curto em minúsculas, sem acento e sem espaço, como @bia, passando até 4 imagens aprovadas, a principal primeiro. Depois basta escrever o apelido no pedido de vídeo e as imagens aprovadas vão junto. Confira com `list_elements`. Se não estiver disponível, entregue os endereços das imagens aprovadas e explique que é só mandar de novo nas próximas conversas.
5. **Voz e jeito.** Anote em duas linhas como o personagem fala (tom, ritmo, sotaque) e repita esse texto em todo vídeo com fala.
6. **Testar.** Faça um vídeo curto de teste com o personagem em outro lugar. Compare rosto, roupa e marca no começo e no fim.

## Técnicas do estúdio

**Fugir da cara de IA.** Sozinho, o gerador devolve sempre o mesmo personagem: cabeça oval, olho enorme de boneca com o mesmo brilho, nariz de botão, sorriso simétrico, pele de plástico, camiseta lisa e fundo em degradê. Se a imagem lembrar isso, refaça o pedido inteiro.

**Silhueta em três palavras.** Alto e fino, baixo e redondo, largo e pesado. O personagem tem que ser reconhecido só pela sombra. Forma redonda passa simpatia, pontuda passa tensão, quadrada passa firmeza: escolha pela personalidade.

**Um exagero, e os vizinhos pequenos.** Escolha uma coisa para exagerar no rosto e encolha o que está em volta. Nariz grande pede olhos e queixo pequenos. Escrever só o exagero não basta, porque o gerador puxa tudo para a média. Exagere os valores: "muito mais largo que os ombros" volta como "um pouco mais largo".

**Elenco de opostos.** Lado a lado, ninguém repete altura, largura, formato de cabeça ou nariz. Dois personagens parecidos são misturados pelo gerador. Anote a altura de cada um em metros e a relação entre eles ("a cabeça dela bate no ombro dele").

**Detalhes que dão vida.** Olho com branco aparecendo dos dois lados e pálpebra com espessura. Cabelo em mechas grandes, fosco, com alguns fios soltos na borda. Pele com textura e com cor mais quente em nariz, bochecha e orelha. Mãos um pouco grandes e simples. Idade no desenho: pálpebra caída, orelha e nariz maiores, poucas dobras fundas.

**Roupa com história.** Tecido que se reconhece, uma estampa, uma costura, desgaste onde a mão pega. Uma peça de identidade que aparece em todo vídeo e carrega a única cor forte. O resto fica mais apagado.

**Na imagem principal.** Expressão neutra, mãos vazias, nada desenhado na pele sem motivo (marca de caneta vira tatuagem). A atuação fica para a folha e para o vídeo, onde o personagem é livre para chorar, gritar e pular.

**Folha completa.** Em cima, quatro vistas de corpo inteiro na mesma escala: frente, três quartos, perfil e costas. Embaixo, uma fileira de oito rostos: neutro, sorriso fechado, gargalhada, triste, surpreso, confuso, bravo e falando. Fundo cinza liso, sem texto nem divisórias. A folha é sempre gerada a partir da imagem aprovada.

**A imagem aprovada vira a verdade.** Se ela saiu diferente do texto e a pessoa gostou, o personagem agora é o da imagem. Descreva o que está na imagem.

**Ficha de papel antes do desenho.** Nome, papel na história, silhueta, dois ou três traços fortes e uma contradição, o que quer, o que teme, jeito de andar e de falar, peça de identidade.

**Antes de pedir o ok, confira em voz alta:** parece personagem de filme ou cara de IA? A silhueta é diferente do resto do elenco? O exagero apareceu? Tem textura em pele, tecido e cabelo? Mãos vazias, corpo inteiro, fundo cinza?

## Regras

Roupa ou fase diferente é outra versão, com outro apelido, como @bia_festa. Não misture duas versões na mesma cena. A folha de ângulos é referência, nunca a primeira imagem de um vídeo. Não crie personagem igual a pessoa real ou a personagem famoso.

**Exemplo** — @bia, apresentadora de 30 anos, cabelo curto, blazer amarelo. Uma imagem, uma folha, um teste de 5 segundos na praia.

## Antes de gastar créditos

1. Chame `list_models` na categoria certa e escolha pelo que o catálogo mostra hoje. Nunca use um modelo de memória. Se houver geração grátis marcada que sirva, comece por ela.
2. Chame `estimate_cost` com o modelo e as opções finais. Diga à pessoa, em uma linha, quantos créditos vai custar e quanto ela tem. Só gere depois de um "sim", e envie o valor combinado em `max_credits` para nunca cobrar mais que o avisado.
3. Vídeo demora de 1 a 3 minutos. Guarde o id que `generate_video` devolve, avise que está gerando e consulte `get_generation` depois de cerca de 60 segundos. Se a conexão cair, olhe `list_generations` antes de pedir de novo, para não cobrar duas vezes.
4. Mostre o resultado e pergunte o que mudar. Corrija uma coisa por vez e avise o custo de cada nova tentativa. Geração que falha devolve os créditos sozinha.
5. Se a conexão do Click Studios não estiver ligada, entregue o roteiro e o pedido prontos e explique que falta conectar em clickstudios.ai.

Fale sempre na língua da pessoa, com palavras simples. Nada de termos técnicos como prompt, modelo ou resolução, a não ser que ela use primeiro. Não prometa visualizações nem vendas. Não imite pessoa real, marca ou voz sem autorização.
