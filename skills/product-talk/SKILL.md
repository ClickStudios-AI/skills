---
name: product-talk
description: "Create a video of a person talking to the camera about a product or service, selfie style or presenter style, with exact lines and natural delivery. Use for a person talking about the product, UGC, testimonial style, presenter, talking avatar, review video, talking head, in Click Studios. Not for an ad made of product photos with no presenter (use business-video) or a recurring character alone (use character-creator). Requests may come in any language. Respond in the user's language."
---

# Product talk

To create the video in which someone talks to the camera, as if it were recorded on a phone or in a simple studio.

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed. It does not replace the Reviewer, who still reviews the finished video last.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Define the person and the manner.** Who speaks (age, style, accent)? Is it an everyday selfie or a polished presenter? Where are they (kitchen, car, shop)? If a saved character already exists, use the same one.
   - **Check:** Are the speaker, the manner and the place defined? Is a saved character reused when one exists? Is it nobody real without permission?
2. **Write the line.** Short text, the way people talk, with no advert feel. Count 2 to 3 words a second and leave half a second of silence before and one second after. An 8-second video holds about 18 words. A longer line becomes two scenes. Show the line and ask for the ok before generating, because the line comes out exactly as written.
   - **Check:** Were the words counted against the seconds, with the silence before and after? Does a longer line become two scenes? Did the person approve the line?
3. **Build the scene.** It starts with the problem or the reaction, shows the product in hand and ends with what the person thought. Selfie: eyes on the lens, a believable stretched arm, the light of the place, small pauses. Presenter: camera at eye level, one gesture per idea.
   - **Check:** Does it start with the problem or the reaction, show the product in hand and end with what the person thought?
4. **Real product.** If the person sent a photo of the product, use it as reference. A photo only attached in the chat usually has no address the generator can open: ask the person to send it once at clickstudios.ai (My creations, Elements, New element) and find it with `list_elements`. Never invent an address. The product does not change hand or colour in the middle of the scene.
   - **Check:** Is the product from its real photo, with a real address? Is the hand that holds it written, the same from start to finish?
5. **Check.** Listen word by word, look at mouth, fingers and label. If a word came out wrong, redo only that scene.
   - **Check:** Was each word compared with the approved line? Were mouth, fingers and label looked at? If you could not hear or see the clip, did you say so?

## Limits

Do not invent a real customer's testimonial or a result the product does not deliver. This kind of video looks filmed, so tell the person to turn on the label for content made with AI when posting: without it, Instagram stops recommending the video to people who do not follow the account. Do not copy the face or the voice of a real person without permission.

**Example** — A woman in her car, selfie: "I honestly doubted this serum... look at my skin after two weeks." She shows the bottle and smiles.

## Who works on this video

The Scriptwriter for the line, the Character creator for the person, the Director to generate, the Video editor to speed up the speech if it comes out slow, the Reviewer to check mouth, product and pace and to prepare the post. If those skills are installed, follow each one's way of working at its stage. If they are not, follow only this text.

**Formats that work for this kind:** Replying to a comment, Creator testimonial, Teacher at the board, The professor explains and The expert as a cartoon. If the Ad spy is installed, the recipe of each is in its ready formats. Offer the two that best match the person's product.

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
