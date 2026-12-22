# Click Studios Skills

## 2.1.2

- The video editor speeds up slow AI speech. `"velocidade": 1.2` in the plan of `montar.py` makes the video 20% faster, picture and voice together, with the tone of the voice kept. A scene can have its own speed. The program warns above 30%.
- The reviewer has a pace test: signs that the speech is still too slow or was sped up too far, and a words-per-second count for when it cannot hear the video.

## 2.1.1

- The virality specialist is folded into the reviewer, and the team is ten specialists again. The reviewer now checks for errors, scores whether the video holds attention, prepares the post and reads the numbers afterwards. The name no longer suggests a promise of going viral.
- Four specialists have plainer Portuguese names: Cenógrafo is now Criador de cenários, Espião de formatos is Espião de anúncios, Especialista em ganchos is Criador de aberturas and Diretor de cena is Diretor. The old names still trigger the skills. Folder names and English names did not change.

## 2.1.0

- New specialist: the virality specialist. It scores a script or finished video before posting, prepares the post (cover, caption, call to action, time, AI label) and reads the numbers afterwards. It ships with four reference files and three fill-in sheets, states which platform rules come from the platform itself and which are only observed, and never promises virality.
- Realistic AI video now gets the AI label reminder. Since December 2026 Instagram stops recommending unlabeled realistic AI content to people who do not follow the account.
- The video editor gets a program that trims, joins, resizes, captions and checks the result with ffmpeg, instead of describing the commands. It delivers the video with and without captions.
- Every description now says what the skill is not for and names the skill to use instead, so the assistant picks the right specialist. The course skill no longer points to a skill removed in 2.0.0.
- Maintainers get behavior scenarios, trigger queries and written rules in CONTRIBUTING.md. Tests now fail when a skill has no boundary, no scenario or an unreferenced file.
- The version is bumped so that people who installed 2.0.0 receive this release and the format library below, which was published without a version change.
- Format spy gets a library of 16 ready formats taken from video ads that ran for months (Professor explains, Inside the body, Over-the-top soap opera, Cut fruit, Live seller, Replying to a comment, Ingredients introduce themselves, The expert as a cartoon and more), plus how to find new ones in the Meta Ad Library.
- Hook specialist, video editor, reviewer and producer get what those long-running ads have in common: hooks, captions and cut rhythm, an ad check and the one-format-many-versions plan.
- Each of the five video recipes names the formats that fit it.

## 2.0.0

The package is now a video team for any Click Studios customer, with no course required. [English](README.md) · [Português](README.pt-BR.md)

- Ten specialists: producer, scriptwriter, hook specialist, format spy, scene director, character creator, set designer, video editor, reviewer and translator.
- Five video recipes: first video, business video, person talking about a product, animated story and viral trend video.
- Every skill that can generate shows the cost and waits for a yes, and sends the agreed amount as a spending ceiling.
- Characters, places and objects are saved in the Click Studios elements library and reused by alias.
- Kept for course students: animation-studio, its offline board, the reference resolver and the course project instructions.
- Removed: the other 17 workflows of 1.0.0. They remain available in the v1.0.0 release.

## 1.0.0

First public package for Super Studios.

- Choose from 18 workflows, including seven-stage animation, cast consistency, continuity review and final editing.
- Install from the repository in Claude Code and Codex. Includes a Cursor manifest and a portable Agent Plugins package.
- Download the full plugin ZIP or an individual skill archive. The index lists file URLs and SHA-256 digests.
- Add [Portuguese](docs/instrucoes-projeto-pt-BR.txt) or [English](docs/project-instructions-en.txt) project instructions to request the studio workflow across chats.
- Check named references with the offline resolver and keep project state in the bilingual board. Actual generation requires a connected Click Studios account and a model that accepts the requested inputs.

The paid manual, real user data and credentials are excluded. Installation alone does not spend credits.
