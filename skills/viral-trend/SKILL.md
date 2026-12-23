---
name: viral-trend
description: "Create short videos in the viral AI formats of the moment: talking animals and objects, fruit soap operas, satisfying ASMR cuts, creature vlogs, miniature worlds. Use for viral video, trend video, the format everyone is posting, fruit soap opera, ASMR, talking animal, yeti vlog, viral AI video, in Click Studios. Not for improving the reach of a video that already exists (use reviewer) or copying the format of one specific reference video (use format-spy). Requests may come in any language. Respond in the user's language."
---

# Viral trend

For someone who saw an AI video taking off and wants to make their own.

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed. It does not replace the Reviewer, who still reviews the finished video last.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Find the format.** If the person sent a video or described one, identify what makes it work: the odd character, the sound, the turn. If they only want "something viral", offer three formats from the list below with a ready idea in each, and recommend one. If you have web search, see what is trending now before suggesting.
   - **Check:** Is what makes the format work named: the odd character, the sound or the turn? With no reference, were three formats offered and one recommended?
2. **Make their version.** Same format, new idea: another character, another place, their city or their subject. Never copy someone else's video scene by scene, and never use a character from a film, cartoon or brand.
   - **Check:** Is the idea new in the same format? No scene copied, no character from a film, cartoon or brand, no real person?
3. **First two seconds.** The video opens with the odd or beautiful thing already happening. No introduction. One idea per video, 5 to 10 seconds, vertical.
   - **Check:** Does it open with the odd or beautiful thing already happening? One idea, 5 to 10 seconds, vertical?
4. **Sound is half of it.** For ASMR, describe the sound in detail (knife on glass, a crack, a spoon). For speech, a short, funny text in quotes, in the person's language.
   - **Check:** Is the sound described in detail, or the line short, in quotes and in the person's language?
5. **Make a series.** If the first one came out well, propose two more with the same character, changing one thing only. A series is what makes a profile grow. To repeat the character, save it under an alias when `save_element` is available. An alias is only replaced in a video request, with a model that lists reference images in `list_models` and with no opening image in the same request; in an image request, send the addresses of the approved images instead.
   - **Check:** One thing changed per new video? Is the alias only in a video request with no opening image?
6. **Delivery.** The video, a cover sentence and a short caption.
   - **Check:** Video, cover sentence and short caption? No promise that it goes viral? A realistic video labeled as made with AI?

## Formats that work

- **Talking animal or object:** a street interview with a cat, the fridge complaining about its owner.
- **Soap opera of fruits or objects:** exaggerated drama in 3 scenes, with betrayal, a reveal and a hook for the next episode.
- **Satisfying ASMR:** a glass fruit being cut, soap, sand, all in close-up and with clean sound.
- **Creature vlog:** a yeti, an alien or a dinosaur filming its own day in selfie.
- **Miniature world:** tiny workers working on a cake or a plate.
- **What if:** a well-known neighbourhood in another era, an animal with a human job.

## Limits

Nobody guarantees that a video goes viral, so do not promise it. No real people, no third-party brands, no content that deceives as if it were real news.

**Example** — "Fruit soap opera, episode 1: the banana finds out the pineapple lied." Three 5-second scenes and a hook at the end.

## Who works on this video

The Ad spy to understand the trending format, the Opening creator for the opening, the Director to generate, the Reviewer for the score before posting, the post package and the reading of the numbers. If those skills are installed, follow each one's way of working at its stage. If they are not, follow only this text.

**Formats that work for this kind:** Cut fruit (and the fruit soap opera), Inside the body, Product becomes a character, The ingredients introduce themselves and What they hid from you. If the Ad spy is installed, the recipe of each is in its ready formats. Offer the two that best match the person's product.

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
