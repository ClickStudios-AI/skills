# Arquivo do projeto

Um projeto por JSON. O assistente pode manter o arquivo diretamente ou usar a página local opcional em assets/painel.html. No painel clique no título do projeto para editar, escolha a etapa e crie um cartão em cada aba relevante. Adicione uma prévia local se quiser ver a imagem e salve o JSON antes de fechar. Para retomar, abra o JSON ou anexe-o à próxima conversa autorizada. O painel não envia dados para o Click Studios. A seleção de etapa é manual e não autoriza gastos.

- Raiz com title (texto), stage (1–7) e cards (lista).
- Cada cartão contém tab, name, text e status. Abas script, style, map, cast, sheets, sets, segments, refs, edit, fixes. Estados pending, generated e approved. Use revised=true para o ponto amarelo em revisões pendentes.
- Em refs use nome único sem @, family comum às fases do personagem, kind entre cast, object, set e frame, id da geração, url HTTPS e ratio do arquivo. Uma prévia local em preview (data URL) não substitui o endereço do arquivo na conexão.
- Diferencie render, ficha aprovada e quadro composto. Mantenha o nome curto na referência ativa. Registre os anteriores nas abas cast e sheets. Alteração na imagem, figurino ou enquadramento implica nova aprovação e revisão dos segmentos dependentes.
- Em fixes inclua data, falha observada, causa, correção e como conferir. Em edit guarde mapa de som, arquivos, cortes e revisão de legendas. Nunca salve tokens de acesso. Trate imagens e links privados como material confidencial.
