# Click Studios Skills

## 2.11.0

One approved story becomes a series.

- New recipe: Business series. The first story is written as a template, with each beat marked as one that stays or one that changes, and finished before any other starts. The order protects the credits: words, one picture of the character, a silent storyboard of pictures, the few scenes that move, and the voice only after the silent version is approved. The next stories pay only for what is new. The cost is said stage by stage, with one total for the first story and another for each next one.
- New sheet, Series sheet: template, costs, stories and corrections, to continue the series in another conversation.
- Reviewer: the cut test, on every scene and line. Does it need to be there, does it repeat, is it understood by itself, would it really happen, does the end close the beginning? It also runs on a script or on a storyboard, before anything is spent.
- Translator: a whole series at once. One table, repeated lines translated and recorded once, one story approved before the others, the picture reused and only the voices and texts changed. A mouth that speaks in close-up is listed apart, with its price.
- Video editor: the fixed ending of the brand, made once for each shape and language. In the program, `"ending": "ending-9x16.mp4"` closes the video with it: at its own speed, with its own sound at the loudness of the rest, and with the music, the captions and the narration of the story kept out of it.
- Animated story sends a request for many videos of a business to the new recipe.
- Tests for the order of the series, the ending and a silent storyboard made only of pictures.

## 2.10.1

The person always knows whether the pack is working.

- Every skill: in its first answer on a job, the assistant says in one line which skill of the pack it is following and why, and again only when another one takes over. It never names one it did not open. A person who sees no such line knows the pack was not used and can ask for the specialist by name.
- Producer: before the order, one line on who works on this video and who is left out. A video with no character skips the Character creator; a finished script skips the Scriptwriter.
- Start here and the manual say that nothing has to be switched on per conversation, and what to do when the line is missing.
- A test fails when a skill loses the line or words it differently.

## 2.10.0

Keep it moving: the picture changes while people talk, and the change costs nothing.

- Five rules, word for word the same in the Scriptwriter, the Director, the Video editor, the Reviewer and the Animated story. A new line, a new picture. Show what is being talked about: when someone talks to an assistant or a phone, the request being typed and the answer arriving are on screen. At most two lines in the same place from the same side. Something moves in every take, and no framing stays longer than 6 seconds. More takes, not more generations.
- The change of picture never raises the cost: first two or three shots inside one generation, then the edit, and a new generation only last. The rule adds no generation to a plan.
- Video editor program: `"zoom": 1.3` shows the same clip closer, so one generated clip gives two framings; two numbers make a slow push. `"cover": "screen.png"` keeps the sound of a scene and shows a picture or another video in its place: the voice goes on and the viewer sees the screen, the product or the result. A scene can be a picture file. The report lists the takes and the check warns about a framing longer than 6 seconds.
- Reviewer program: counts the takes, the longest one and how often the picture changes; one framing for more than 6 seconds comes back as a work order, with the fix that spends nothing first. New sheet `takes.jpg`, one picture per take. `--long-take` for a take planned as one piece.
- Reviewer: a still video is sent back. Two lines in one framing, a third line in the same place from the same side, or a line about a screen, a product or a result that is never shown.
- Scriptwriter: the column of what is seen changes at every line. Director: each shot says what changed from the one before and how the change is made; a screen is never generated.
- A test fails when one of the five rules is lost or when the text differs between the skills.

## 2.9.0

The team spends little before it spends much.

- Every skill that generates, in "Before spending credits": four rules ahead of the steps. A sample before the series (one image, one clip of 4 to 5 seconds or one sentence of the voice, approved for the look before anything else). The cheapest model that does the job, at its lowest sharpness. Drafts cheap and the final once. A ceiling for the whole job, the running total after each result, and a stop after two results in a row rejected for the look.
- A yes to the budget, or "go ahead with everything", is no longer read as a yes to the look.
- New skill: Budget keeper. It marks what needs no generation, compares up to three models with today's prices, shows a budget table with a ceiling, runs the cheap sample, decides whether a bad sample was the request or the model, and says where the credits went. New reference, Saving rules: how a price list hides its cost, the ladder from sample to final and where credits are usually thrown away.
- Producer: the look and one sentence of the voice are approved before any scene, narration or music. The gates say so, and tests and drafts stay at the lowest sharpness with test clips of 5 seconds or less.
- Director: the plan marks the scenes the edit can make for free and adds up the cost at the draft setting; the first image is shown alone as the look of the whole video; one sentence of a narration is approved before the rest is recorded.
- A test fails when a generating skill loses one of the four rules or when its text differs from the Budget keeper's.

## 2.8.0

The Ad spy takes a commercial apart take by take, and the new one keeps its pace.

- `study_takes.py`, in the Ad spy: finds the takes of a reference video, writes what is said in each one, counts the words a second, lists the pauses and saves a strip of pictures per take, one a second in a long take. A cut it missed or invented is corrected by hand and the words are not heard again.
- The new script is held to the same time: line by line against the take each one replaces, or, for a text that is already closed, how long it lasts at the pace of the reference. It counts syllables, so it works from one language to another.
- The new voice, or the finished video, is compared with the reference: how much faster or slower the speech is, the speed that matches it, the pauses that are too long and the takes that changed length.
- In a narrated video the voice is recorded and compared before any scene is made.
- New reference, Take by take: how to read the strips, what to write about each take and what never goes across to the new video.
- Hearing the words needs the faster-whisper package, or the captions in a .srt file. Without them the program says that the speech was not measured.

## 2.7.1

A check at the end of each step, so a rule written in a skill is run and not only read.

- Every specialist and every recipe, Carousel and Ad image included: the steps now end with a **Check**, two to six yes-or-no questions the assistant answers to itself before the next step. One "no" means the step is fixed first, and the person only sees work that passed. The questions are the rules of that step that were easiest to skip: words counted against the seconds, the image approved before it is animated, an alias only where it works, nothing in quotes except the lines, a price read letter by letter, one question at a time.
- Before spending credits: one check before any generation. The model comes from today's catalog, the cost and the balance were said, the person said yes to this exact request and the ceiling is the amount agreed.
- Scriptwriter, Set creator and Video editor: the "before delivering, check" lists moved from the techniques into the step where they apply.
- The Reviewer is still the last step of every production. The checks catch a skipped rule early; they do not replace the review of the finished video.
- Character creator got its checks in 2.6.1.
- A test fails when a step loses its check, when a check grows long or when the Reviewer stops being last.

## 2.7.0

- Ask for the video format menu and pick a number. The original 1 to 16 stay in place. The 23 showcase formats occupy 17 to 39. Nine experiments extend the menu to 48.
- Each choice has a short interview, a customizable English direction and a shot check. Planning spends no credits.

## 2.6.1

The Character creator no longer hands over the generic AI face.

- The first round asks for one exaggeration, written with a comparison ("hair much wider than her head"), and one attitude, a movement of the face with a thought behind it ("half smile on one side, one eyebrow raised, like she already knows the answer"). Smiling, friendly or neutral are not an attitude.
- It makes two or three options that differ in silhouette and in what is exaggerated, and leaves out the words that pull to the average face.
- Before showing anything, each image goes through the AI face test: it fails when the exaggeration or the attitude did not show, or when it has three of the signs (mirrored face, stock smile, glossy doll eyes, plastic skin and the rest). A failed image is redone once inside the agreed cost, and one that fails again is not offered as a choice.
- The main image carries the character's attitude instead of a neutral face, and the sheet keeps it among the eight faces.
- Every step ends with a check the assistant runs before moving on, so the rules are actually followed: exaggeration still there after an adjustment and in every view of the sheet, alias confirmed, alias used only where it works, voice notes an actor could read, drift checked at the end of the test video.
- Learned from a real run: three options with good details (texture, freckles, ordinary proportions) but only a "warm smile"; the two without a forced exaggeration and attitude came back generic.
## 2.6.0

The first recipes that are not a video: the carousel and the single picture.

- New skill: Carousel. It takes a post people swipe from the first question to the finished slides: one idea told as a story, a cover that speaks of a real worry without judging the reader, four things on a slide at most, real photos first, and one ask at the end. A reference holds the fit of each slide and the review of the whole, for a carousel that sells, one that teaches and a promotion.
- `make_slide.py`, in the Carousel: draws the slides from a plan with Python and Pillow, with no connection and no credits. Title, photo in a rounded card, text, list, price, a call and the swipe call always at the same place; a highlight band and an alert band that never cut a letter; the title at the largest size that keeps its lines; two photos side by side at the same height; 4:5, 1:1 and 9:16 with the bars of the app left clear. It says what does not fit, which photo repeats or is too small, and how much of a photo the card cuts. It saves a sheet of the slides as the feed shows them and, against an older version, the before and after with only the slides that changed. The font and the colours of the brand go in the plan. Text that runs right to left is refused with a message, not drawn wrong.
- New skill: Ad image. One picture that sells, for the feed, a story or a chat message: a title that says what the product is, one large picture, what the buyer gets on the left and the price on the right, no drawn button. It keeps real things real (each item of a bundle, the face of a person), and states with their weight the platform rules on personal attributes and on promised results.
- `make_slide.py` serves both: a list and a price on the same slide go side by side, with the price in a block of its own; the old price is struck out; a product cut out of its background stands whole, with no card around it. The same file lives in both skills and a test keeps the two copies equal.
- Start here lists the two new recipes, and its manual says that putting a carousel or an ad image together spends nothing.

## 2.5.0

A guide for the first day, and lessons from a long animated series.

- New skill: Start here, the manual of the pack. It welcomes someone who just installed it, says how many credits the account has, shows the three ways to ask and asks what to make first. Asked for more, it answers from one manual: what each specialist and each recipe does, what to bring, what comes back, whether it spends credits, which one to use for what, how a full video flows, what the team does not do and what to do when something goes wrong. It spends no credits.
- The manual states the installed version and what is new in it. A test keeps it in step with the pack: every skill has an entry, the entry agrees with the skill about credits and the version matches.
- My first video leaves the tour of the pack to Start here.
- Director: a shot where nobody on screen speaks says that lips stay closed, so mouths do not move under a narrator; several people at one table get a seating line; one line to two people becomes two lines with the head turn between them; an interruption starts before the previous word ends; a held pose still breathes and blinks; a saved character is kept off any screen or poster inside the scene; filter words are avoided inside a "no" as well.
- Scriptwriter: the good work gets a scene of its own, nobody in the story is the villain, and pictures of easy money are flagged in a paid ad.
- Ad spy: in a narrated story, nobody on screen moves the lips while the narrator speaks.
- Character creator: the height in heads sets how animated a 3D character looks (more heads when it came out too cartoonish, fewer when too human); the skin under the eyes is never darker than around it; whatever the character always wears is declared in all four views of the sheet.

## 2.4.4

The Video editor lays a narration recorded apart and music under the voice. The Director and the Translator already counted on it.

- `assemble.py`: `"narration"` places voice clips recorded or generated apart from the picture on the final video (`"at"`, with `"start"`, `"end"` and `"speed"` for each clip). Clips cannot overlap or run past the end. Each clip and the sound of the scenes are brought to one loudness before mixing, and `"scene_sound"` says what the scenes do while the narration speaks: `duck` (10 dB under it, the default), `keep` or `off`.
- `assemble.py`: `"music"` takes one track or one block per mood (`"from"`, `"to"`, `"start"` inside the track). The music drops 12 dB under every line, from the narration and from the scenes, a quarter of a second before the voice and back after it, and sits 6 dB under the voice between lines (`"duck"` and `"level"` change that). Room sound in a generated scene does not count as a line. The check warns when a change of music does not land on a cut and when a track ends before its block. Music is added after the speed-up, so its tempo never changes.
- Volume with music: the voice is levelled first and the music goes under it, then only the peaks are held. Levelled all together, the limiter squeezed the voice and the music came out louder than it (measured with real scenes). The master stays at -9 LUFS with the peak at or under -1 dBTP when the voice allows; when the music in the gaps keeps the whole under it, the program keeps the voice in front and says the loudness it reached.
- Video editor, Translator, Director and Animated story say how the narration and the music go in. A silent opening keeps the narration and the music out until it ends.

## 2.4.3

The silent opening: two or three seconds of a scene with nobody talking, made to stop someone who scrolls with the sound off.

- Opening creator: a sixth kind of opening, the silent scene. Someone in the middle of an ordinary task of their trade, eyes down on their hands and not on the camera, only the sound of the action, no text or one short line, and the first line around the third second continuing the same action. Nothing important is said before then, because whoever tapped to hear did not hear it. It is tested against a hook written on screen.
- Scriptwriter: the silent opening is a valid start for the first two seconds.
- Director: how to ask the model for it (its own shot of 2 to 3 seconds, eyes down, mouth closed, "no dialogue", the sound of the action named), because without that the person tends to look at the camera and talk.
- Video editor: `assemble.py` takes `"keep_pauses": true` on a scene, so `tighten_pauses` leaves the quiet of a silent opening alone. No caption over it.
- Reviewer: `check_video.py --silent-opening S` does not send back the quiet inside the planned opening as a pause, and points out an opening longer than 3 seconds as a still stretch. The score sheet counts three seconds for the promise when the video opens silent, and the ad test accepts a silent opening in place of a hook written on screen.

## 2.4.2

A review of the Character creator, Set creator, Video editor, Reviewer and Translator, with the two programs run on real scenes.

- The Reviewer is the last step of every production: after the Video editor, and after the Translator when there is a version in another language. The Video editor and the Translator now hand over to it, and the tables list the three in that order.
- `assemble.py`, volume: the search for the ad loudness kept raising the gain after the voice had stopped getting louder (more than 30 decibels in a test with real scenes), which lifted the room and the breaths, and it delivered the last try even when an earlier one was closer. It now stops when more gain stops paying and delivers the best try.
- `assemble.py`, joins: silence at the edges of a scene is out of reach of `tighten_pauses`, so dead time where two scenes meet went through. The check now measures it and says where to move the end of one scene and the start of the next.
- `assemble.py`: `"focus"` keeps the subject in the picture when a scene is cropped to another shape, `"y"` moves one caption off a face, captions wrap in languages written without spaces (Chinese, Japanese, Thai), a phone video stored lying down is read upright, and the output can no longer overwrite a scene file.
- `check_video.py`: the strip at each cut could show one frame before and three after, not two and two; fixed. With music or background noise all the way through it reported pauses that were not there ("no sound at all" over a music bed); it now says the pauses cannot be measured and asks to listen. A pause on a join is sent to the scene edges, not to `tighten_pauses`.
- `check_video.py`, `--before`: it compared nothing when the fix changed the length of the video, which is what most fixes do. It now matches the frames from the start and from the end and gives the stretch that changed. Old sheets are cleared, so a picture of an earlier version is never read as the new one, and a badly written `--zoom` stops at once.
- `check_video.py`: the comparison of the transcription with the script works in scripts written without spaces and keeps the marks of Hindi, Thai and Arabic with their letters.
- Character creator and Set creator: where a saved alias works (a video request with a model that takes reference images and no opening image), what `save_element` takes (images generated here), how the person's own picture gets in (sent once at clickstudios.ai) and what saving under an existing alias does. Both say how to answer a work order from the Reviewer. The angle sheet is the same in the steps and in its description (four views, eight faces).
- Translator: asks for the version without captions, tells text added in the edit from text drawn inside the picture, never sends an alias and an opening image in one request, and says how to answer a work order.
- Video editor and Reviewer no longer disagree on two numbers: the silence left where two scenes meet (under 0.3 seconds for the two sides together) and the spare time after the last word of a scene (two seconds, as in the Director).

## 2.4.1

A review of the Producer, Scriptwriter, Opening creator, Ad spy and Director against what the Click Studios connection really does.

- The customer's own photo. A photo only attached in the chat has no address the generator can open. The Director, the Ad spy and the five video recipes now ask the customer to send it once in Click Studios (My creations, Elements, New element) and never invent an address.
- Where a saved alias works. It is only replaced in a video request, with a model that takes reference images and with no opening image in the same request; in an image request the approved images go by address. Before, an alias written in an image request was charged and came out with another face. Fixed in the Director, the Ad spy, Animated story and Viral trend.
- Director: the short order of a request now matches the generation rules (style first, one line per shot, technical exclusions only), the spare silence at the end of a scene is two seconds everywhere, and the voice reference is described the way the connection takes it.
- Director: a refusal by the generator is first read as possibly right. Only a harmless scene is reworded, once.
- Producer: the board has a review line and the Producer passes the Reviewer's work orders on. The Scriptwriter and the Opening creator say how to answer one.
- Ad spy: a table says which demands apply to each of the 16 ready formats. `compare_pace.py` points out a different number of cuts, which made the entrance strips compare different moments without saying so.
- Scriptwriter: the list of what does not go in a paid ad no longer assumes one kind of product.

## 2.4.0

The reviewer sends the work back until the video is good.

- Reviewer: it no longer fixes or approves on its own. Every problem becomes a work order with the second, the frame, the evidence, the severity and the smallest change that solves it, addressed to the specialist who owns that fix: the Video editor for cuts, pauses, speed, text and volume; the Director for a shot to regenerate; the Character creator or Set creator when a face or a place drifts; the Scriptwriter, Opening creator or Translator for words. It checks the new version, closes or reopens each order, goes three rounds at most and never hands over a video with a serious or medium order open.
- Reviewer: four tests before an order is sent (visible on a phone at normal speed, not on purpose, not a normal edit, still there when enlarged), so that no round is spent on a false alarm.
- `check_video.py` finds the cuts by itself and writes a strip at each one (two frames before, two after), finds picture that freezes while the video plays, enlarges any part of the picture around a moment with `--zoom`, and with `--before` says which seconds changed against the previous version and writes a before and after sheet. Every measured failure comes out as a work order already addressed to its owner.
- Video editor and Director: how to answer a work order (only the change asked, a new file, the seconds that changed).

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
