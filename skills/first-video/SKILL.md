---
name: first-video
description: "Guide a beginner to their first image or video with Click Studios: three short questions, the right model, cost shown before spending. Use when someone says I want to make a video, make my first video, how do I start my first video, I do not know what to ask for. Not for a tour of what the pack does before choosing anything (use start-here), a multi-scene production (use producer) or a user who already named the kind of video they want (use the matching recipe, such as business-video). Requests may come in any language. Respond in the user's language."
---

# My first video

For someone who has never created anything with AI. The goal is for the person to see a finished video in a few minutes, without getting lost and without a surprise in credits.

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed. It does not replace the Reviewer, who still reviews the finished video last.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Three questions, one at a time.** What appears in the video (person, product, animal, place)? What happens (one action only)? Where will it be posted (Reels and TikTok vertical, YouTube horizontal)? If the person already answered one, do not ask again. If they do not know, offer three ready ideas and recommend one.
   - **Check:** Was only what the person had not answered asked, one question at a time?
2. **Start small.** A short first video, 5 to 8 seconds, one scene, one action, at the lowest quality that still looks good. Explain in one sentence that a longer, sharper video costs more, and that it can be improved after seeing the first one.
   - **Check:** One scene, one action, 5 to 8 seconds, at the lowest quality that still looks good? Was the person told that longer and sharper costs more?
3. **Image first, if it helps.** If the person wants a specific character or product, generate an image first, which is cheap and fast. With the image approved, use it as the start of the video. If they sent a photo, use the photo. A photo only attached in the chat usually has no address the generator can open: ask the person to send it once at clickstudios.ai (My creations, Elements, New element) and find it with `list_elements`. Never invent an address.
   - **Check:** Was the image approved before it is animated? Does every photo have a real address, none invented?
4. **Write the request for them.** Describe who appears, what they do, the place, the light and the camera movement, in English for the model. A character's line goes in quotes, in the person's language. Show the request in the person's language in one or two lines before generating.
   - **Check:** Does the request say who, what they do, the place, the light and the camera? Is the line in quotes in the person's language, and nothing else in quotes? Was it shown to the person in their language?
5. **After the first video.** Suggest a single next step: make it longer, add speech, repeat the character in another scene or make the version for another network.
   - **Check:** One video only, and a single next step suggested?

## What to avoid

Do not unload a list of models. Do not ask for ten details before starting. Do not generate more than one video unless the person asks.

**Example** — "I want a video of my dog as an astronaut." One question only: is it for Reels? Then an image of the dog, approval, and 5 seconds of it floating.

## Who works on this video

The Director to build and generate, the Reviewer to check and to prepare the post. When posting: a realistic video made with AI carries the network's AI label, otherwise it stops being recommended to people who do not follow the account. If those skills are installed, follow each one's way of working at its stage. If they are not, follow only this text.

**Formats that work for this kind:** Replying to a comment and Live-stream seller, the simplest ones: a person and the product in hand. If the Ad spy is installed, the recipe of each is in its ready formats. Offer the two that best match the person's product.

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
