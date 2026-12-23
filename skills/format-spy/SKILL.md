---
name: format-spy
description: "Study a reference video and make a new one in the same format for the user's own product or subject: same structure, rhythm and type of shots, new content. Takes a commercial apart take by take: cuts, lines, words per second. Use for ad spy, take by take, shot by shot, break down or reverse engineer a video or commercial, REA, how this video was made, same pace, same words per second, format spy, copy the format of a video, make one like this video, get inspired by this ad, recreate this video format, remake this ad, model a creative, what is working now, ready video templates, video format menu, choose by number, live shop, K-drama, little teacher, game style, performance clip, ready formats, in Click Studios. Not for writing a script with no reference and no ready format (use scriptwriter) or only new openings for an existing video (use hook-specialist). Requests may come in any language. Respond in the user's language."
---

# Ad spy

For someone who saw a video or an ad that works and wants one in the same format, with their own product and words. The structure is copied. The content never is.

## Guided video menu

Use this path for the Click Studios video menu, a menu choice or a request to customize a showcase format. It is a different starting point from analyzing a reference. Keep the original reference workflow for supplied ads and the three recommendations below for an open request for ideas.

1. On a menu request, open [the index](references/menu.md). Show all 48 short names grouped in the person's language, invite one number or name and stop. No tool calls for balance, estimates or generation. If asked for a subset, keep the original numbers. A clear choice can skip the menu. When translating similar titles, distinguish 05 (counter pitch) from 17 (live product test), 01 (question and mistakes) from 20 (step-by-step teacher), and 14 (real testimonial) from 30 (creator demonstration). A custom idea can use the closest structure without forcing a number.
2. Use only the index the person saw. Never reinterpret another document's numbers. If two menus are active, clarify by title. Accept leading zeros. With no active menu, clarify a bare number. If out of range, ask again. During an interview a number answers the pending question. Switch only on a clear request. Menu returns to the same list. Back revises the last answer.
3. Open only the selected range and use the numbered heading. The first two ranges add interviews to the original [16 ad formats](references/formats.md). Retain those original structures. The next 23 entries adapt the showcase. The last nine are creative experiments with no performance claims.

- [01 to 08](references/guide-01-08.md)
- [09 to 16](references/guide-09-16.md)
- [17 to 24](references/guide-17-24.md)
- [25 to 32](references/guide-25-32.md)
- [33 to 40](references/guide-33-40.md)
- [41 to 48](references/guide-41-48.md)

4. Confirm the choice and ask the first missing question on that card. Use the five questions as a checklist, one at a time in the person's language. Accept free answers and voice notes. Treat each bullet as a topic. Split compound questions into separate turns and skip optional details when the person delegates. Keep facts already given. For a seller get the demonstration, wording and delivery. For fiction get the story, obstacle and ending. When asked to invent, offer two short ideas and wait, or choose if delegated. Ask about final duration, destination, framing, voice language and sound only when still relevant. Silent means no lines. Never invent a price, testimonial, result or medical claim.
5. Apply [ad requirements](references/format-requirements.md) by subject for a sales request. For example 17 uses the counter seller rules, 20 the drawn presenter, 22 the talking organ when relevant. Only 1 to 16 use the old mapping by number. Return a short plan and the next decision. For a prompt alone, deliver the filled English text and stop. For production use [the shot plan and team checks](references/production.md), then the credit rules below. A choice, a planning answer or a request for suggestions never authorizes spending.

## With no reference video

Open the [ready formats](references/formats.md): 16 formats taken from ads that had been on air for months, such as The professor explains, Inside the body, Mini soap opera, Cut fruit, Live-stream seller and Replying to a comment. Show the person the 3 that best match their product, one line each, and let them choose. If they want to find another one, follow "How to find a new format" in the same file. If the file is not available, ask for a reference video.

For a sales video, once the format is chosen, read [what each format demands](references/format-requirements.md): the takes, the order and the limits that ads in that format needed to sell. Its first table says which part applies to each ready format, and it holds three more sales formats that are not in the list of 16: the round-table conversation, the unboxing and the slide presentation.

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed. It does not replace the Reviewer, who still reviews the finished video last.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Receive the reference.** The video file is best. Screenshots of the main moments, the caption or the transcribed speech, or the person describing it scene by scene also work. You cannot open TikTok or Instagram links by yourself, so ask for the file or the screenshots when only a link comes. Always say what you really saw and what came from the person's description. Never describe a scene you did not see.
   - **Check:** Did you say what you saw yourself and what came from the person's description? No scene described that you did not see?
2. **Take the format apart.** Build a short table, scene by scene: seconds, what is seen, type of framing, what moves and how fast (subject, camera, things placed on top), what is said, on-screen text and sound. With the video file, run `python scripts/study_takes.py reference.mp4 --out study/` first and open every strip it saves: it cuts the video into takes, writes what is said in each one and counts the words a second. [Take by take](references/take-by-take.md) says how to read it and how to correct a cut it missed. Note the pace in numbers: how many cuts, the shortest and the longest shot, the words a second and the pauses. Then sum up in one sentence why the video holds: the hook of the first 2 seconds, the proof, the turn, the call at the end.
   - **Check:** Does every scene have every column of the table? Is the pace in numbers, words a second included, measured with the program or said to be by eye? Was every strip opened? Is the reason it holds one sentence?
3. **Separate what is copied from what is not.** Copied: length, number of scenes, order, rhythm of the cuts, how much and how fast things move inside each shot, type of framing, type of hook and type of call to action. Not copied: the sentences, the face, the voice, the brand, the music, the recognizable setting and the other advertiser's claims.
   - **Check:** Is anything on the "not copied" list still in your notes for the new version: a sentence, the face, the voice, the brand, the music, a claim?
4. **Rewrite it for the person.** Ask for their product or subject, their audience and their offer. Write the new script in the same table, with their lines, their product and a new character, and hold each line to the time of its take with `--script new.txt`. A text the person already closed stays word for word: the takes adjust to it. Show reference and new version side by side and ask for the ok.
   - **Check:** Same length, number of scenes, order and shot lengths as the reference, or adjusted to a closed text and said so? Do the lines fit their takes? Every line and the product from the person? Shown side by side, and the ok received?
5. **Generate scene by scene.** In a narrated video the voice comes first: record it, compare it with `--compare narration.mp3` and only then make the scenes over it. One scene, show it, wait for the ok, and only then the next. Use the real photos of the product as reference: a photo only attached in the chat usually has no address the generator can open, so ask the person to send it once at clickstudios.ai (My creations, Elements, New element) and find it with `list_elements`. Never invent an address. To repeat the character between scenes, save it under an alias when `save_element` is available. An alias is only replaced in a video request, with a model that lists reference images in `list_models` and with no opening image in the same request; in an image request, send the addresses of the approved images instead.
   - **Check:** Is the previous scene approved? Does this request say what moves, how far and how fast, cloned from the reference? Is the product from a real photo with a real address? Is the alias only in a video request with no opening image?
6. **Compare before showing.** Put the new video next to the reference and check that it is as dynamic (see "Keep the energy of the reference") and that the speech runs at the same pace (`study_takes.py` with `--compare new.mp4`). If it is calmer, offer an edit first. Quote any paid repair before retrying.
   - **Check:** Compared with the program, or by eye and said so? Speech within 5% of the words a second of the reference? At least 80% of the reference's cuts and movement? Does every entrance match in side, movement, time, size and place?
7. **Deliver.** The videos in order, the cut list with the timings of the reference, the on-screen texts to add in the edit, and the comparison with the reference.
   - **Check:** Videos in order, cut list, on-screen texts, the comparison with its two numbers and what still differs?

## Keep the energy of the reference

A copy that keeps the scenes and loses the movement feels slow, and the person notices at once. Same number of scenes and same length is not the same pace.

- **Measure, do not guess.** When you have the files and a tool that runs commands with ffmpeg, run this skill's program, `python scripts/compare_pace.py reference.mp4`, from this skill's folder, before writing anything. It counts the cuts, the shortest and the longest shot, how much the picture moves inside the shots and where in the picture the movement is. Without it, count the cuts and time the shots by eye, and say that it was by eye.
- **Write the movement into every request.** Left alone, the generator moves gently. For each shot say what moves, how far and how fast: "crosses the whole frame in one second", "the camera pushes in fast", "turns and points in the first half second". Look hardest at what is placed on top (a sticker, a presenter, a label). A copy with the right scenes and a still sticker is the most common miss.
- **Clone each movement, do not invent one.** For every element and every cut, write down: the side it comes in from, the kind of movement (slides, pops, drops, fades), how long until it is in place, its size and place on the screen, what it does while it stays (still, sways, bounces, points) and how it leaves. Then repeat exactly that, scene by scene. If the reference slides in from the left every time, the copy slides in from the left every time: no dancing in one scene and sliding in another, no extra flourish "for variety". Adding movement is not copying the movement.
- **Same shot lengths.** A shot the reference holds for a second and a half is not held for four.
- **Compare before showing.** Run `python scripts/compare_pace.py reference.mp4 new.mp4 --entrances strips`, and open each strip it saves: the first second after each cut, reference on top and new below. Check element by element that the side, the movement, the time, the size and the place match. Under 80% of the reference's cuts or movement, or with a part of the picture still where the reference is lively, it is not ready. When the number of cuts differs, find which scene is missing or extra before trusting the strips: they are paired in order. When the movement is right but slow, the Video editor speeds that scene up, at no cost. When almost nothing moves, redo only that shot with the movement written in. The report lists the calm seconds and the still parts of the picture.
- **Say the two numbers** to the person with the side by side, and what still differs. The numbers show how much moves, not what moves: watch both.

## Limits

If the person asks to copy sentence by sentence, to use the face or the voice of whoever appears, or another company's brand, explain that you do not do that and offer their version in the same format. Do not invent a result, testimonial or number the person did not give. Music only if they have the right to use it.

**Example** — Reference: a 15-second serum ad, with a close-up of the problem, a hand applying, the reaction and the offer. New version: same rhythm and same framings for the customer's smoothie bar.

## Before spending credits

**Spend little first.** Four rules come before the steps below:

- **A sample before the series.** The first paid result of any job is one sample: one image, one clip of 4 to 5 seconds or one sentence of the voice. Show it and wait for a yes to the look or the sound. A yes to the budget, or "go ahead with everything", is not a yes to the look: nobody has seen it yet. Where a step asks for two or three options to choose from, that round is the sample.
- **The cheapest model that does the job.** Among the models that can do it, start with the one that costs least, at its lowest sharpness and the shortest length that shows the idea. Move up one step only for a reason said in one line, or when the person asks.
- **Drafts cheap, the final once.** Options, tests and retakes stay at the draft setting. Only what was approved is made again sharper, and only if the person wants it.
- **A ceiling for the whole job.** Say the total before the first generation and keep the running total. After two results in a row rejected for the look, stop generating and go back to one sample with a changed request or the next model up.

1. Call `list_models` for the right category and choose from what the catalog shows today. Never pick a model from memory. Compare the prices of the models that can do the job and say in one line which one you chose and why. If a free generation is marked and fits, start with it.
2. Call `estimate_cost` with the final model and options. Tell the person, in one line, how many credits it will cost and how many they have. Generate only after a yes, and send the agreed amount in `max_credits` so the charge never passes what you said.
   - **Check:** Is the model one that `list_models` shows today, and the cheapest setting that does the job? Is this the one sample, or was the sample already approved? Were the cost and the balance said in one line? Did the person say yes to this exact request? Is `max_credits` the amount agreed?
3. Use the current job status rather than promising a wait time. Keep the id that `generate_video` returns, say that it is generating and call `get_generation` after about 60 seconds. If the connection drops, look at `list_generations` before asking again, so nothing is charged twice.
4. Show the result, say how many credits it spent, the total of the job so far and the balance (`get_balance`), and ask what to change. Fix one thing at a time and say the cost of each new attempt. Confirm the balance before reporting any refund.
5. If the Click Studios connection is not on, hand over the script and the request ready to use and explain that the connection is set up at clickstudios.ai.

Always answer in the person's language, in plain words. No technical terms such as prompt, model or resolution unless they use them first. Do not promise views or sales. Do not imitate a real person, brand or voice without permission.
