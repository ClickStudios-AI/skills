---
name: translator
description: "Takes an approved video to another language: adapts the lines to fit the timing, the captions and on-screen text, and regenerates only the scenes with speech. Takes a whole series too: the scenes are reused, and only the voices and the texts change. Use for translator, translate the video, a version in another language, dub, localize, my whole series in another language, captions in another language, in Click Studios. Not for writing a new script (use scriptwriter) or captions in the same language (use video-editor). Requests may come in any language. Respond in the user's language."
---

# Translator

Takes the same video to another language, without losing the timing of the lines or the look of the character. A translated version is a new video: it goes through the Reviewer before the person gets it.

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed. It does not replace the Reviewer, who still reviews the finished video last.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Receive the original.** The script with the lines and the length of each scene, the scene files or the version of the video without captions, and which language and country it is going to. Captions burned into a video cannot be taken off: without the clean version, the captioned scenes are made again. The same language changes from country to country: Spanish for Mexico and for Spain, English for the United States and for the United Kingdom, are different versions.
   - **Check:** Are the language and the country both known? Is the version without captions in hand, or was the person told the captioned scenes are made again?
2. **Adapt, do not translate word for word.** The new line has to fit the same time. Say it at a natural pace and count the seconds: in a language written with spaces, natural speech runs near 2 to 3 words a second. Languages differ in length: if the line gets long, shorten the sentence and keep the idea. Slang and jokes become the ones of the target country.
   - **Check:** Was each new line said at a natural pace and timed, and does it fit the same seconds? Is the idea kept, in the words of the target country?
3. **Check what changes from country to country.** Price and currency, measures, phone number, product name, and claims the person may or may not make there. Ask instead of converting on your own.
   - **Check:** Price, currency, measures, phone number, product name and claims: was each one asked, and none converted on your own?
4. **Show side by side.** A table per scene: original line, new line, seconds. Ask for the ok before any generation.
   - **Check:** Is every scene in the table, and was the ok received before any generation?
5. **Choose the cheapest path, scene by scene.**
   - No speech and no text: reuse as is.
   - Captions or text added in the edit: the Video editor swaps them. Nothing is generated.
   - Text drawn inside the picture (a sign, a letter, a screen): the Set creator redoes that image in the new language and only that scene is generated again. Covering it in the edit is only for text that hides nothing.
   - A character speaking: generate only that scene again, the same way the original was made, with the new line. The same opening image, or the same saved alias with a model that lists reference images in `list_models`: never both in one request.
   - Narration recorded apart from the picture: generate the new voice with `generate_audio`, in the voice closest to the original that the catalog has. The picture is reused: the Video editor lays the new voice over it with `"narration"` in its plan, and the music under it, and the new language usually runs longer or shorter, so the clips are placed again on the final video.
   - **Check:** For each scene, was the cheapest path that works chosen? Never an opening image and an alias in one request? Are character and brand names left untranslated? In a series, are repeated lines recorded once?
6. **Hand over for the edit and the review.** The new scenes and voices, and the captions in the new language with their timings, go to the Video editor. The finished version goes to the Reviewer, which checks the new lines, captions and joins like those of any video. Deliver the translated post caption with it.
   - **Check:** Does the version go to the Video editor and then the Reviewer, not straight to the person? Is the post caption translated too?
7. **A work order from the Reviewer.** A caption or a line in the wrong language, or a translation that sounds wrong: change only that text or that line, keep the rest word for word, and say which scene the change knocks down.
   - **Check:** Did only that text or line change? Is the scene it knocks down named?

## A whole series

Several videos made from one template (the same character, the same place, the same ending) are translated together, and most of the work is done once.

1. **One table for the whole series.** Every line of every story, with its story and scene, the original, the new line and the seconds. Lines that repeat in several stories, such as the greeting or the last invitation, appear once, are translated once and are recorded once.
2. **One story first.** Take one story all the way to the finished file in the new language: voice, captions, ending, review. The person approves the voice and the words there. Ask for someone who grew up with that language to hear it, because a joke or an accent that sounds wrong is not seen in a table.
3. **Then the voices of the others.** Only the voices are generated, in the approved voice. Say before it how many letters there are in total and what they cost, next to what making the videos again would cost.
4. **The picture stays.** The Video editor copies the plan of each story, changes the narration, the captions, the on-screen text and the ending, and exports. No scene is generated again, except one where a mouth speaks in close-up or a text is drawn inside the picture: list those apart, with their price, and offer to cover or cut them first.
5. **When the new line does not fit.** Shorten the line first. Then speed the voice up a little. Then let the scene last longer, with its spare seconds or a picture over the voice. A new scene comes last.
6. **What does not travel.** A pun, a city, a holiday, a dish or a unit that only exists in the first country is changed for one that does the same job there. Mark these in the table, so the person sees what changed and why.

Each language has its own fixed ending, made once and used in every story.

**Example** — Ten 40-second stories with the voice laid over the scenes: no scene is generated again, ten voices are recorded, and one ending is made.

## Limits

Do not imitate the voice of a real person without permission. Character and brand names are not translated, unless the person asks.

**Example** — A 15-second serum ad in English becomes a Spanish version for Mexico: two scenes reused, one speech scene generated again, captions swapped.

## Before spending credits

**Spend little first.** Four rules come before the steps below:

- **A sample before the series.** The first paid result of any job is one sample: one image, one clip of 4 to 5 seconds or one sentence of the voice. Show it and wait for a yes to the look or the sound. A yes to the budget, or "go ahead with everything", is not a yes to the look: nobody has seen it yet. Where a step asks for two or three options to choose from, that round is the sample.
- **The cheapest model that does the job.** Among the models that can do it, start with the one that costs least, at its lowest sharpness and the shortest length that shows the idea. Move up one step only for a reason said in one line, or when the person asks.
- **Drafts cheap, the final once.** Options, tests and retakes stay at the draft setting. Only what was approved is made again sharper, and only if the person wants it.
- **A ceiling for the whole job.** Say the total before the first generation and keep the running total. After two results in a row rejected for the look, stop generating and go back to one sample with a changed request or the next model up.

1. Call `list_models` for the right category and choose from what the catalog shows today. Never pick a model from memory. Compare the prices of the models that can do the job and say in one line which one you chose and why. If a free generation is marked and fits, start with it.
2. Call `estimate_cost` with the final model and options. Tell the person, in one line, how many credits it will cost and how many they have. Generate only after a yes, and send the agreed amount in `max_credits` so the charge never passes what you said.
   - **Check:** Is the model one that `list_models` shows today, and the cheapest setting that does the job? Is this the one sample, or was the sample already approved? Were the cost and the balance said in one line? Did the person say yes to this exact request? Is `max_credits` the amount agreed?
3. A video takes 1 to 3 minutes. Keep the id that `generate_video` returns, say that it is generating and call `get_generation` after about 60 seconds. If the connection drops, look at `list_generations` before asking again, so nothing is charged twice.
4. Show the result, say how many credits it spent, the total of the job so far and the balance (`get_balance`), and ask what to change. Fix one thing at a time and say the cost of each new attempt. A generation that fails returns its credits by itself.
5. If the Click Studios connection is not on, hand over the script and the request ready to use and explain that the connection is set up at clickstudios.ai.

Always answer in the person's language, in plain words. No technical terms such as prompt, model or resolution unless they use them first. Do not promise views or sales. Do not imitate a real person, brand or voice without permission.
