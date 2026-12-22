# Click Studios Skills

## 2.3.0

What years of ads that sold taught, written into the team.

- Scriptwriter: ad scripts are built from sentences that already sold and checked word by word against the sales page. A structure test runs before anything is generated, every line is swept for words a generated voice gets wrong, and the delivery is a table of locked lines for approval.
- Producer: five gates against rework. A pilot is finished before a batch, only the failed shot is redone (two retakes per line at most), what exists is reused before generating, and review goes three rounds at most.
- Director: generation rules that avoid redoing. Resolution set explicitly at the lowest that looks good, products placed in the opening image, nothing in quotes but the lines, fixed object counts, a 2-second tail, and the best voice model for narration with the cost said first.
- Video editor: the 4 by 5 window, text only where it adds, inserted images timed to the line, covered joins between scenes and cuts placed by the sound.
- Ad spy: what each sales format demands (narrated story, round table, live-stream seller, unboxing, drawn presenter, slides, talking character).
- Ad spy keeps the energy of the reference. A new program, `compare_pace.py`, counts the cuts and measures the movement inside the shots of the reference and of the new video, in nine zones of the picture. The copy is not shown while it has under 80% of the cuts or of the movement, or while a part of the picture is still where the reference is lively (a still sticker over a moving background, for instance). With `--entrances` it saves a strip of the first second after each cut, reference on top, and the ad spy clones each element's entrance and movement scene by scene instead of inventing one. The movement is written into every request, with distance and speed.
- Reviewer: a scene-by-scene check that every scene shows what is said, and a side-by-side with the best ad of the same format.
- Every skill that generates now says how many credits were spent and the balance after each generation.

## 2.2.0

- Every skill is now written in English and holds no country-specific content. The assistant keeps answering in each customer's own language, whatever it is.
- The video editor's program is new: `assemble.py`. It exports at 60 frames a second with picture and sound ending together, levels the volume to the loudness of ads that hold on a phone speaker (peak kept under the ceiling), and can speed through pauses longer than 0.3 seconds inside a scene instead of cutting them. Plan keys are in English.
- The reviewer gets a program that measures the finished file: loudness and peak, pauses, sound cut at a join, black frames and flashes, and picture sheets with the 4 by 5 window to look at. Where the transcription package can be installed it also hears the words in any language, compares them with the approved script and flags pace that drifts from the rest of the video. It always lists what it could not check.
- The package holds the video team only: ten specialists and five video recipes. The marketplace is now named `click-studios`; a copy installed before this version has to be added again.
- Display names in English: Opening creator, Ad spy, Director and Set creator. Folder names did not change.

## 2.1.2

- The video editor speeds up slow AI speech, picture and voice together, with the tone of the voice kept. A scene can have its own speed. The program warns above 30%.
- The reviewer has a pace test: signs that the speech is still too slow or was sped up too far, and a words-per-second count for when it cannot hear the video.

## 2.1.1

- Reach and posting advice is part of the reviewer, and the team is ten specialists. The reviewer checks for errors, scores whether the video holds attention, prepares the post and reads the numbers afterwards. No name suggests a promise of going viral.
- Four specialists have plainer display names.

## 2.1.0

- The reviewer scores a script or finished video before posting, prepares the post (cover, caption, call to action, time, AI label) and reads the numbers afterwards. It ships with four reference files and three fill-in sheets, states which platform rules come from the platform itself and which are only observed, and never promises virality.
- Realistic AI video gets the AI label reminder. Since December 2026 Instagram stops recommending unlabeled realistic AI content to people who do not follow the account.
- The video editor gets a program that trims, joins, resizes, captions and checks the result with ffmpeg, instead of describing the commands. It delivers the video with and without captions.
- Every description says what the skill is not for and names the skill to use instead, so the assistant picks the right specialist.
- Maintainers get behavior scenarios, trigger queries and written rules in CONTRIBUTING.md. Tests fail when a skill has no boundary, no scenario or an unreferenced file.
- The ad spy gets a library of 16 ready formats taken from video ads that ran for months, plus how to find new ones in the Meta Ad Library.
- The opening creator, video editor, reviewer and producer get what those long-running ads have in common: hooks, captions and cut rhythm, an ad check and the one-format-many-versions plan.
- Each of the five video recipes names the formats that fit it.

## 2.0.0

The package becomes a video team for any Click Studios customer.

- Ten specialists and five video recipes.
- Every skill that can generate shows the cost and waits for a yes, and sends the agreed amount as a spending ceiling.
- Characters, places and objects are saved in the Click Studios elements library and reused by alias.

## 1.0.0

First public package.

- Install from the repository in Claude Code and Codex. Includes a Cursor manifest and a portable Agent Plugins package.
- Download the full plugin ZIP or an individual skill archive. The index lists file URLs and SHA-256 digests.

Real user data and credentials are excluded. Installation alone does not spend credits.
