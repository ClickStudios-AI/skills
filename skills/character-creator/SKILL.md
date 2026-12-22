---
name: character-creator
description: "Create a character that stays the same across images and videos: approved look, reference sheet and saved alias. Use for criador de personagens, personagem que não muda, mesmo personagem, mascote, influenciadora virtual, personagem consistente, consistent character, mismo personaje, in Click Studios. Respond in the user's language."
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
