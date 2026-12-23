---
name: business-video
description: "Turn photos, price and offer of a small business into a short ad video. Use for a video for my business, an ad for my shop, salon, pet groomer, restaurant, property, car, clinic, a sale or promotion, product ad, in Click Studios. Not for a person talking to the camera (use product-talk) or remaking a reference ad the user saw (use format-spy). Requests may come in any language. Respond in the user's language."
---

# Business video

For the owner of a business who wants a short, good-looking ad to post today. They are not an advertising professional.

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed. It does not replace the Reviewer, who still reviews the finished video last.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Understand in a few questions, one at a time.** What is the business and where is it? What do they want to sell now (a product, a service, a promotion)? Do they have a real photo, a logo and a price? Where will it be posted? Use everything the person already sent.
   - **Check:** Are the business, what it sells now, the real material and the network known, with nothing asked twice?
2. **One message only.** Choose one idea: the result (the finished hair, the dish served, the house from the inside), the offer (price, deadline) or the news. Do not mix.
   - **Check:** Exactly one idea: the result, the offer or the news?
3. **A 10 to 15 second script in three beats.** An opening that holds in 2 seconds with the result or the problem. A middle that shows the real product or service. An end with the name of the business, the offer and what to do (send a message, visit, book). Show the script in short lines and ask for the ok.
   - **Check:** 10 to 15 seconds, three beats, the words fitting the time? Does the opening hold in 2 seconds with the sound off? Does the end have the name, the offer and one thing to do? Was the ok received?
4. **Faithful to what is real.** Use the person's photos as reference and as the start of the video. A photo only attached in the chat usually has no address the generator can open: ask the person to send it once at clickstudios.ai (My creations, Elements, New element) and find it with `list_elements`. Never invent an address. Do not change label, colour, menu, storefront or floor plan. Do not invent a price, discount, testimonial, before and after or seal the person did not give.
   - **Check:** Are the person's photos used, each with a real address? Is nothing real changed? Is every price, discount and claim one the person gave?
5. **On-screen text.** A price or phone number written by the AI usually comes out wrong. Prefer the price shown in a simple way in the scene (a sign, a tag) and warn them to check it letter by letter. If it comes out wrong, recommend adding the text afterwards, in the edit.
   - **Check:** Was every price, phone number and name read letter by letter against what the person gave? If one is wrong, was the text moved to the edit?
6. **Delivery.** The video in the format of the chosen network, plus a caption ready for the post with the offer and the call to action.
   - **Check:** Is the video in the format of the network? Does the caption carry the offer and one call to action, with no promise of sales?

## Care by kind of business

Food: steam, the cut and the close-up are worth more than the setting. Beauty and health: no promise of result and no invented before and after. Property and cars: show only what exists in the photos. Animals: the animal always comfortable.

**Example** — A salon with a highlights promotion: close-up of the hair swinging, the customer smiling in the mirror, a sign "Highlights at half price this week" and the name of the salon.

## Who works on this video

The Scriptwriter for the text, the Director for the scenes, the Video editor for price and name on screen, the Reviewer before posting, who also prepares the caption, the call to action and the posting time. When posting: a realistic video made with AI carries the network's AI label, otherwise it stops being recommended to people who do not follow the account. If those skills are installed, follow each one's way of working at its stage. If they are not, follow only this text.

**Formats that work for this kind:** Live-stream seller, Durability test, Animated quiz and Everyday cartoon. If the Ad spy is installed, the recipe of each is in its ready formats. Offer the two that best match the person's product.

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
