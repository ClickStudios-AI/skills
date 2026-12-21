# Click Studios Skills · Super Studios

[English](README.md) · [Catálogo das 18 skills](docs/catalog.md) · [Método de sete etapas](skills/animation-studio/SKILL.md)

A conexão dá ao assistente acesso aos modelos. A skill orienta a produção e organiza os arquivos. O modelo recebe os anexos e cria a imagem ou o vídeo. Você pode usar a conexão sozinha para pedidos simples.

[Downloads da versão atual](https://github.com/ClickStudios-AI/skills/releases/latest) · [Histórico](CHANGELOG.md) · [Privacidade](https://clickstudios.ai/privacy)

## Instalação

No Claude Code, com o repositório disponível no GitHub, execute os comandos abaixo. Para usar a cópia local, troque ClickStudios-AI/skills pelo caminho da pasta.

```text
/plugin marketplace add ClickStudios-AI/skills
/plugin install click-studios@super-studios
```

Confira a conexão do Click Studios nas configurações de MCP e autentique-se no próprio serviço. Para iniciar, use `/click-studios:animation-studio`. Se já existir uma conexão com o mesmo serviço, mantenha apenas uma ativa.

Em clientes compatíveis com a ferramenta de instalação de skills, use `npx skills add ClickStudios-AI/skills`. Outra opção é copiar a pasta inteira de uma skill. Conecte separadamente o MCP em `https://clickstudios.ai/mcp`. No ChatGPT ou Claude, se o cliente só aceitar arquivos de projeto, adicione as instruções da skill e as referências necessárias. O cadastro de um aplicativo nas lojas é separado. O PDF do curso continua com o aluno.

Para instalar no Codex CLI, use o terminal.

```sh
codex plugin marketplace add ClickStudios-AI/skills
codex plugin add click-studios@super-studios
codex plugin list --marketplace super-studios --json
```

O [manifesto do Cursor](.cursor-plugin/plugin.json) acompanha o repositório. Use um cliente que aceite a importação de plugins por repositório. Se a versão aceitar apenas skills, instale as pastas e configure o MCP separadamente.

## Uso contínuo no projeto do curso

Cole as instruções [em português](docs/instrucoes-projeto-pt-BR.txt) ou [em inglês](docs/project-instructions-en.txt) nas instruções do projeto do Claude ou ChatGPT. Anexe seu manual. Ative a skill no cliente que vai usar. A conexão MCP dá acesso às ferramentas. A seleção automática da skill depende do cliente e do pedido. Para indicar o método explicitamente, selecione `animation-studio` na conversa. O texto no PDF por si só não instala a skill.

## Primeira história

> Quero uma história da Íris, mecânica de bicicletas. Ela ouve uma campainha que reconhece da infância. Me dê três caminhos e pare antes de gastar créditos.

1. Aprove a história e as falas.
2. Confira o mapa de segmentos e as pausas.
3. Aprove cada personagem de corpo inteiro e depois a ficha de vistas e expressões.
4. Aprove os lugares e os objetos recorrentes.
5. Revise os prompts em dez blocos com as falas no idioma final.
6. Confira o orçamento e cada trecho gerado antes do lote seguinte.
7. Confira a montagem com e sem legenda. Use apenas música existente autorizada.

## Como reaproveitar um personagem

Abra o [painel opcional](skills/animation-studio/assets/painel.html) no navegador a partir da pasta baixada. Carregue [o projeto de exemplo](examples/workshop.json). A aba Referências guarda nomes, versões e arquivos. Para continuar em outro chat, salve e envie o JSON à conversa autorizada. O painel não faz uploads nem gera conteúdo. Os links do exemplo são fictícios.

A ficha de Íris e a referência da oficina podem orientar a composição de um quadro. O quadro aprovado pode iniciar um vídeo. Verifique primeiro o campo aceito pela variante do modelo. A segunda imagem de um par inicial/final representa a chegada do movimento. Para vários personagens independentes é preciso um campo próprio. [Como verificar](skills/animation-studio/references/connector.md).

Antes de pagar, confirme o modelo, a cotação com os anexos certos e o teto autorizado. Uma alteração que exige nova geração tem seu próprio custo. Não coloque arquivos de alunos, dados de conta ou endereços privados no GitHub.

## Para quem mantém o projeto

Use Python 3.10 ou superior e execute `python tests/check.py` na raiz. O teste funciona sem conta e sem dependências externas. Os [exemplos de resolução de referências](README.md#named-references-in-practice) produzem um rascunho local. As instruções respondem no idioma do diretor.
