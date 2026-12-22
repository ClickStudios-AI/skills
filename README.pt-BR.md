# Habilidades do Click Studios

**Um time de vídeo dentro do seu assistente.** Onze especialistas e cinco tipos de vídeo prontos para usar com o [Click Studios](https://clickstudios.ai) no Claude, no ChatGPT e no Cursor.

[English](README.md) · [Catálogo](docs/catalog.md) · [Histórico](CHANGELOG.md) · [Privacidade](https://clickstudios.ai/privacy)

A conexão do Click Studios dá ao assistente acesso aos modelos de imagem e vídeo. As habilidades ensinam o assistente a trabalhar como um time de vídeo: perguntar pouco, mostrar o custo antes de gastar e entregar cena por cena.

## Os especialistas

| Habilidade | O que faz |
|---|---|
| [Produtor](skills/producer/SKILL.md) | Conduz o vídeo do começo ao fim, na ordem certa. |
| [Roteirista](skills/scriptwriter/SKILL.md) | Escreve o roteiro, as falas e o texto na tela. |
| [Especialista em ganchos](skills/hook-specialist/SKILL.md) | Cria várias aberturas para o mesmo vídeo. |
| [Espião de formatos](skills/format-spy/SKILL.md) | Estuda um vídeo de referência e refaz no mesmo formato, com conteúdo novo. |
| [Diretor de cena](skills/scene-director/SKILL.md) | Transforma o roteiro em cenas e gera cada uma. |
| [Criador de personagens](skills/character-creator/SKILL.md) | Cria o personagem que não muda de um vídeo para o outro. |
| [Cenógrafo](skills/set-designer/SKILL.md) | Cria os lugares, objetos, logo e telas que se repetem. |
| [Editor de vídeo](skills/video-editor/SKILL.md) | Junta as cenas, põe legenda e entrega no formato de cada rede. |
| [Revisor](skills/reviewer/SKILL.md) | Confere rosto, roupa, mãos, texto e tempo antes de postar. |
| [Tradutor](skills/translator/SKILL.md) | Leva o mesmo vídeo para outra língua. |
| [Especialista em viralização](skills/virality-specialist/SKILL.md) | Dá nota ao vídeo antes de postar, monta a postagem e lê os números depois. |

Produtor, Roteirista, Especialista em ganchos, Revisor, Editor de vídeo e Especialista em viralização não geram imagem nem vídeo. Eles não gastam créditos.

## Tipos de vídeo

| Habilidade | O que faz |
|---|---|
| [Meu primeiro vídeo](skills/first-video/SKILL.md) | Três perguntas, o modelo certo e o custo antes de gastar. |
| [Vídeo do meu negócio](skills/business-video/SKILL.md) | Foto, preço e oferta viram um anúncio curto. |
| [Pessoa falando do produto](skills/product-talk/SKILL.md) | Vídeo estilo selfie ou apresentadora, com as falas exatas. |
| [Novelinha animada](skills/animated-story/SKILL.md) | História animada com os mesmos personagens, cena a cena. |
| [Vídeo viral da moda](skills/viral-trend/SKILL.md) | Bicho falando, novela de frutas, ASMR e outros formatos em alta. |

## Como instalar

**No aplicativo do Claude**

1. Abra Plugins e entre em Skills.
2. Clique em Adicionar marketplace.
3. Cole `ClickStudios-AI/skills` e confirme.

Depois disso as habilidades novas e as atualizações chegam sozinhas.

**No Claude Code**

```text
/plugin marketplace add ClickStudios-AI/skills
/plugin install click-studios@super-studios
```

Para receber as versões seguintes, ligue a atualização automática do marketplace em `/plugin`, ou rode `/plugin marketplace update super-studios`.

**No Codex**

```sh
codex plugin marketplace add ClickStudios-AI/skills
codex plugin add click-studios@super-studios
```

**No Cursor e em outros clientes**

O repositório traz um [manifesto do Cursor](.cursor-plugin/plugin.json). Em clientes compatíveis com a ferramenta de skills, use `npx skills add ClickStudios-AI/skills`. Se o cliente só aceitar habilidades avulsas, copie a pasta da habilidade e conecte o Click Studios em `https://clickstudios.ai/mcp`.

Em qualquer caso, entre na sua conta do Click Studios quando o aplicativo pedir. Se você já tinha a conexão ligada, mantenha só uma ativa.

## Pedidos prontos

Copie um, troque os detalhes e mande para o seu assistente.

> Quero um vídeo curto do meu salão de beleza para o Instagram. Me mostre o custo antes de gerar.

> Este é o roteiro do meu vídeo. Crie cinco aberturas diferentes e diga quais duas você testaria primeiro.

> Vi um anúncio de que gostei. Aqui estão seis prints dele. Faça um no mesmo formato para a minha loja de açaí, com as minhas palavras.

> Junte estas três cenas na ordem, em pé, com legenda amarela, e me entregue também a versão sem legenda.

> Meu vídeo está pronto. Dê uma nota antes de eu postar e escreva a legenda, a chamada e o texto da capa para o Reels.

> Postei este vídeo há dois dias. Aqui está o print dos números. Por que parou em 300 visualizações e o que eu mudo no próximo?

## Para alunos do curso Super Studios

O [método de sete etapas](skills/animation-studio/SKILL.md) continua no pacote. Cole as instruções [em português](docs/instrucoes-projeto-pt-BR.txt) ou [em inglês](docs/project-instructions-en.txt) nas instruções do projeto e anexe o seu manual. O manual do curso não é distribuído aqui.

## Créditos e cuidados

Instalar não gasta créditos. Gerar imagem ou vídeo gasta, e toda habilidade mostra o custo e espera o seu ok antes. As habilidades copiam formato, nunca a fala, o rosto, a voz ou a marca de outra pessoa. Use só fotos e vídeos que você pode usar.

## Para quem mantém o projeto

Use Python 3.10 ou superior e rode `python -m unittest discover -s tests -p '*.py'` na raiz. Os testes funcionam sem conta e sem dependências externas.
