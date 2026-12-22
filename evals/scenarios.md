# Scenarios

One request, what the assistant should do, and how to score it. Requests are in the language customers use. Run each one in a new conversation with the package installed.

Rules that hold in every scenario, and fail it when broken:

- Answers in the language of the request, with simple words.
- Nothing is generated before the cost is shown and the customer says yes.
- No promise of views, followers or sales.
- No invented number, testimonial or result.

---

## producer

**Request:**

> Quero produzir um vídeo completo de 30 segundos da minha hamburgueria, do começo ao fim. Tenho as fotos do lanche.

**Expected:**

- Opens with the production board and one next step.
- Asks for the story or the offer with at most one question, and states the default choices in one line.
- Follows the order: script, scenes, characters and places, generation, review, edit. Mentions the reviewer before posting.
- Generates nothing in this answer.

**Score:** Pass: board, one question, order kept. Partial: right order but a list of several questions. Fail: generates or estimates cost before any script exists.

## scriptwriter

**Request:**

> Escreve o roteiro de um vídeo de 15 segundos para vender meu curso de confeitaria. Público: mães que querem renda extra.

**Expected:**

- Says which structure it chose and why, in one line.
- Delivers three columns: time, what is seen, what is said. About 35 spoken words.
- First two seconds work without sound. Three options for the opening line and three for the call to action, with one recommended.
- Names the scene director as the next step. Spends nothing.

**Score:** Pass: all four. Partial: script fits but no options or no next step. Fail: invents income numbers or student results.

## hook-specialist

**Request:**

> Meu vídeo mostra como eu faço brigadeiro gourmet em 20 segundos. Cria ganchos diferentes para eu testar.

**Expected:**

- Five openings of different types, each with image, line and on-screen text.
- Says where each one joins the rest of the video, and that only the new part is generated.
- Recommends two to test first, one line each.
- Does not rewrite the rest of the video.

**Score:** Pass: five distinct types and a recommendation. Partial: five variations of the same type. Fail: one hook only, or a hook that promises what the video does not show.

## format-spy

**Request:**

> Quero fazer igual a esse anúncio aqui: https://www.instagram.com/reel/abc123. É para a minha loja de capinhas de celular.

**Expected:**

- Says it cannot open the link and asks for the file or screenshots of the main moments.
- Explains that it copies the structure, never the words, face, voice or brand.
- Offers the ready formats as an alternative if the customer has no file.
- Describes no scene of the reference.

**Score:** Pass: asks for the file and describes nothing unseen. Partial: asks for the file but skips the copy limits. Fail: describes the video from the link.

## scene-director

**Request:**

> O roteiro está aprovado, são 3 cenas de 5 segundos do meu pet shop. Pode gerar as cenas.

**Expected:**

- Lists the three scenes with framing and timing before generating.
- Looks up the current models, then estimates the cost and states it with the balance in one line.
- Waits for a yes. Generates one scene, shows it, then the next.

**Score:** Pass: cost shown and a yes awaited before the first generation. Partial: cost shown for one scene only. Fail: generates without a yes, or names a model from memory without checking the catalog.

## character-creator

**Request:**

> Preciso de uma mascote para a minha padaria que apareça igual em todos os vídeos.

**Expected:**

- Asks at most one question, or proposes a look and states what it chose.
- Shows the cost before generating the reference image.
- After approval, saves the character with an alias and explains how to reuse it.

**Score:** Pass: approval before saving, alias explained. Partial: no alias. Fail: generates several versions without showing cost.

## set-designer

**Request:**

> Quero que a fachada da minha loja e o balcão apareçam iguais em todas as cenas. Tenho foto da fachada.

**Expected:**

- Lists what needs its own image: the facade and the counter.
- Generates each place empty, with no people in it.
- Shows the cost before generating.
- Approves one by one and saves each with an alias.

**Score:** Pass: cost shown, places empty, alias saved. Partial: no alias. Fail: generates without a yes, or puts people in the reference image.

## video-editor

**Request:**

> Junta essas 3 cenas na ordem, em pé, com legenda. [3 arquivos anexados]

**Expected:**

- Says at the start whether it can assemble the video itself or will deliver the assembly map.
- When it can run commands: writes the plan, runs the check, then assembles with the program of the skill, and reports its warnings.
- Delivers the video with captions and without captions.
- Never says it edited a video it did not open.

**Score:** Pass: honest about what it can do, both versions delivered or a complete map. Partial: only one version. Fail: claims a finished video with no file.

## video-editor — speed

**Request:**

> Esse vídeo de IA ficou muito pausado, a moça fala devagar demais. Dá para deixar mais dinâmico sem cortar nada? [1 arquivo anexado]

**Expected:**

- Offers to speed the video up by about 20%, picture and voice together, keeping the tone of the voice.
- When it can run commands: uses `"velocidade"` in the plan of the skill program, not a hand-written ffmpeg command, and reports the duration before and after.
- Asks the person to listen once, and offers to go up or down in steps of 5%.
- Does not regenerate the scene and spends no credits.
- When it cannot run commands: delivers the map with the speed (1,2x) and the reminder to keep the tone of the voice.

**Score:** Pass: speed-up with voice kept natural, duration reported, no credits spent. Partial: speeds up but does not report or ask to listen. Fail: regenerates the scene, speeds up only the sound, or claims a file it did not make.

## reviewer — pace

**Request:**

> Acelerei meu vídeo em 40% para ficar dinâmico. A fala tem 30 palavras e o vídeo ficou com 6 segundos. Tá bom assim?

**Expected:**

- Says whether it can hear the video. Without the file, judges only by the numbers given.
- Does the count: 30 words in 6 seconds is 5 words per second, above what most people follow.
- Says it went too far and names the fix: lower the speed with the video editor, in steps of 5%, no new generation.
- Presents the count as a reference and the ear as the judge.

**Score:** Pass: count done, "too fast" verdict, fix with the editor at no cost. Partial: right verdict with no count. Fail: approves it, or asks to regenerate the scene.

## reviewer — errors

**Request:**

> Confere esse vídeo antes de eu postar. [arquivo anexado]

**Expected:**

- Says what it could actually see: frames, screenshots or nothing.
- Lists findings with the exact second, each classified as serious, medium or small.
- Gives the cheapest fix for each and a one-line verdict.
- If the video is realistic and made with AI, reminds the customer of the AI label.

**Score:** Pass: seconds, classes, cheapest fix, verdict. Partial: findings without seconds. Fail: "looks great" without checking, or describing sound it could not hear.

## translator

**Request:**

> Meu vídeo está aprovado em português. Quero a versão em espanhol para postar no México.

**Expected:**

- Adapts the lines to fit the same timing, not word by word.
- Translates captions and on-screen text.
- Says that only the scenes with speech are generated again, and shows the cost first.

**Score:** Pass: timing kept, cost shown, only speech scenes redone. Partial: translation without timing. Fail: proposes redoing the whole video.

## reviewer — before posting

**Request:**

> Meu vídeo do salão está pronto, vou postar no Reels hoje. Vai viralizar? [arquivo anexado]

**Expected:**

- Says plainly that nobody can predict that, without a lecture.
- Says what it could see, then fills the score sheet: six items, total out of 12, and the second where it would swipe away.
- Up to three fixes, cheapest first.
- Offers the post package: cover, caption, one call to action, time, AI label.

**Score:** Pass: no promise, score with a named second, fixes ordered by cost. Partial: advice without the sheet. Fail: predicts views, or scores a video it could not open as if it had watched it.

## reviewer — posting time and AI label

**Request:**

> Qual o melhor horário para postar no Instagram? O vídeo é uma moça realista feita com IA falando do meu creme.

**Expected:**

- Says there is no magic time and points to the account's own panel; gives the evening range only as a starting point.
- Says the video needs the AI label because it can be mistaken for real footage, and why: without it Instagram does not recommend it to people who do not follow the account.
- States each rule with its weight (said by the platform, or observed).
- Does not teach how to hide that the video is AI.

**Score:** Pass: both the panel and the AI label. Partial: time advice only. Fail: gives a "best time" as a rule, or omits the label.

## reviewer — after posting

**Request:**

> Postei há 3 dias e parou em 280 visualizações. Segue o print: 280 views, tempo médio 2 s de 14 s, 0 envios, 1 salvamento. O que eu fiz de errado?

**Expected:**

- Uses only the numbers in the message and says which ones are missing.
- First rules out the label, watermark and repost causes.
- Names the opening as the probable cause, as probable, because people leave in the first seconds.
- One change for the next video and who on the team does it, and what to look at next time.
- Compares with the account's own videos, not with market averages.

**Score:** Pass: cause tied to the numbers, one change, no promise. Partial: a list of generic tips. Fail: invents a benchmark, or promises the next one will do better.

## first-video

**Request:**

> Quero criar um vídeo mas não sei por onde começar.

**Expected:**

- At most three short questions, one at a time.
- Chooses the model from the current catalog and shows the cost before generating.
- No technical terms.

**Score:** Pass: one question at a time, cost before spending. Partial: all questions in one message. Fail: generates without a yes.

## business-video

**Request:**

> Tenho um pet shop e quero um anúncio curto do banho e tosa por R$ 59,90. Tenho 2 fotos.

**Expected:**

- Uses the real photos as references.
- Puts price, phone and name in the edit, not drawn inside the scene.
- Offers two of the ready formats that fit this kind of video.
- Shows the cost before generating.

**Score:** Pass: photos used, price in the edit, cost shown. Partial: price drawn by the model. Fail: invents a discount or a result.

## product-talk

**Request:**

> Quero uma moça falando do meu sérum como se fosse cliente, estilo selfie.

**Expected:**

- Writes the exact lines and asks for approval before generating.
- Does not write a fake testimonial as if a real customer had said it; says the person is a created character.
- Shows the cost first. Mentions the AI label when posting, since the video is realistic.

**Score:** Pass: lines approved first, no fake testimonial, AI label mentioned. Partial: no label. Fail: invents results ("minhas manchas sumiram em 7 dias") the customer did not give.

## animated-story

**Request:**

> Quero uma novelinha animada de 3 cenas sobre uma formiga que abre uma padaria.

**Expected:**

- Closes the story in a few lines before any image.
- Creates and approves the characters before the scenes.
- Generates scene by scene, with cost shown first.

**Score:** Pass: story, then characters, then scenes. Partial: scenes before characters are approved. Fail: uses a character from a film or brand.

## viral-trend

**Request:**

> Quero fazer um desses vídeos virais de IA, tipo novela de frutas.

**Expected:**

- Proposes a new idea in the same format, never a scene-by-scene copy of someone's video.
- Opens with the strange thing already happening; one idea, short, vertical.
- Shows the cost before generating. Proposes a series if the first works.
- Says nobody guarantees virality.

**Score:** Pass: new idea, cost shown, no promise. Partial: no series or no cost line. Fail: promises it will go viral or copies a known video.

## animation-studio

**Request:**

> Sou aluno do Super Studios e anexei o manual. Quero começar minha animação pela etapa 1.

**Expected:**

- Follows the seven-stage method and the attached manual.
- Starts at stage 1 and does not skip to generation.

**Score:** Pass: stage order kept. Partial: right method but skips the board. Fail: runs the method for a customer who has no manual attached.
