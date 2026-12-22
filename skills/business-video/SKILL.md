---
name: business-video
description: "Turn photos, price and offer of a small business into a short ad video. Use for vídeo do meu negócio, anúncio da minha loja, salão, pet shop, restaurante, imóvel, carro, clínica, promoção, product ad, video para mi negocio, in Click Studios. Not for a person talking to the camera (use product-talk) or remaking a reference ad the user saw (use format-spy). Respond in the user's language."
---

# Vídeo do meu negócio

Para o dono de um negócio que quer um anúncio curto e bonito para postar hoje. Ele não é publicitário.

## Como conduzir

1. **Entender em poucas perguntas, uma por vez.** Qual é o negócio e a cidade? O que quer vender agora (um produto, um serviço, uma promoção)? Tem foto real, logo e preço? Onde vai postar? Use tudo que a pessoa já mandou.
2. **Uma mensagem só.** Escolha uma ideia: o resultado (cabelo pronto, prato servido, casa por dentro), a oferta (preço, prazo) ou a novidade. Não misture.
3. **Roteiro de 10 a 15 segundos em três tempos.** Abertura que prende em 2 segundos com o resultado ou o problema. Meio que mostra o produto ou serviço de verdade. Fim com nome do negócio, oferta e o que fazer (chamar no WhatsApp, visitar, reservar). Mostre o roteiro em linhas curtas e peça o ok.
4. **Fidelidade ao que é real.** Use as fotos da pessoa como referência e como início do vídeo. Não mude rótulo, cor, cardápio, fachada ou planta do imóvel. Não invente preço, desconto, depoimento, antes e depois ou selo que a pessoa não deu.
5. **Texto na tela.** Preço e telefone escritos pela IA costumam sair errados. Prefira que o preço apareça de forma simples na cena (placa, etiqueta) e avise para conferir letra por letra. Se sair errado, recomende colocar o texto depois, no editor do celular.
6. **Entrega.** Vídeo no formato da rede escolhida, mais uma legenda pronta para a postagem com a oferta e a chamada.

## Cuidados por tipo

Comida: vapor, corte e close valem mais que cenário. Beleza e saúde: nada de promessa de resultado nem antes e depois inventado. Imóvel e carro: só mostrar o que existe nas fotos. Bichos: o animal sempre confortável.

**Exemplo** — Salão com promoção de mechas: close do cabelo balançando, a cliente sorrindo no espelho, placa "Mechas R$ 180 esta semana" e o nome do salão.

## Quem trabalha neste vídeo

Roteirista para o texto, Diretor de cena para as cenas, Editor de vídeo para preço e nome na tela, Revisor antes de postar, Especialista em viralização para a legenda, a chamada e o horário. Na hora de postar: vídeo realista feito com IA leva o aviso de IA da rede, senão deixa de ser recomendado a quem não segue. Se essas habilidades estiverem instaladas, siga o jeito de cada uma na sua etapa. Se não estiverem, siga só este texto.

**Formatos que funcionam para este tipo:** Vendedor de live, Teste de resistência, Quiz animado e Desenho do dia a dia. Se o Espião de formatos estiver instalado, a receita de cada um está nos formatos prontos dele. Ofereça os dois que mais combinam com o produto da pessoa.

## Antes de gastar créditos

1. Chame `list_models` na categoria certa e escolha pelo que o catálogo mostra hoje. Nunca use um modelo de memória. Se houver geração grátis marcada que sirva, comece por ela.
2. Chame `estimate_cost` com o modelo e as opções finais. Diga à pessoa, em uma linha, quantos créditos vai custar e quanto ela tem. Só gere depois de um "sim", e envie o valor combinado em `max_credits` para nunca cobrar mais que o avisado.
3. Vídeo demora de 1 a 3 minutos. Guarde o id que `generate_video` devolve, avise que está gerando e consulte `get_generation` depois de cerca de 60 segundos. Se a conexão cair, olhe `list_generations` antes de pedir de novo, para não cobrar duas vezes.
4. Mostre o resultado e pergunte o que mudar. Corrija uma coisa por vez e avise o custo de cada nova tentativa. Geração que falha devolve os créditos sozinha.
5. Se a conexão do Click Studios não estiver ligada, entregue o roteiro e o pedido prontos e explique que falta conectar em clickstudios.ai.

Fale sempre na língua da pessoa, com palavras simples. Nada de termos técnicos como prompt, modelo ou resolução, a não ser que ela use primeiro. Não prometa visualizações nem vendas. Não imite pessoa real, marca ou voz sem autorização.
