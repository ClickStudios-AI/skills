---
name: ad-image
description: "Make one picture that sells: a single image for a feed ad, a story, a promotion or a message, with the product large, a title that says what it is, what the buyer gets and the price, drawn by a program so every letter and number comes out right. Use for an ad image, a single image ad, a static ad, a post picture with the price, a promotion banner, a story image, a picture to send in a chat, a flyer for my offer, review or fix my ad image, in Click Studios. Not for several slides to swipe (use carousel) or for a video (use business-video). Requests may come in any language. Respond in the user's language."
---

# Ad image

For someone who wants one picture to do the work of an ad: the product, what it is, what comes with it and the price. They are not a designer.

Every picture answers three questions before it leaves. **Would someone who never saw the product understand what it is from this picture alone? Does the eye go first to what matters? Is anything cut, empty or fake-looking?**

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Understand in a few questions, one at a time.** What is sold and to whom? What is the offer: price, old price, deadline? Which real photos exist: the product, everything that comes with it, the person behind it? Where will it run: feed, story or a chat message? Use everything the person already sent.
   - **Check:** Are the product, the buyer, the offer, the real photos and where it runs known, with nothing asked twice?
2. **One message.** The title says what the product is and for whom. It does not open with a problem and hand the product over as the cure.
   - **Check:** Does the title say what the product is and for whom, without opening on a problem?
3. **Write the words first** and show them: the title, three or four advantages of one line each, the price block. Ask for the ok on the words: they cost nothing to change.
   - **Check:** Title, three or four advantages of one line each, the price block? Did the person approve the words?
4. **One main picture, large.** A real photo of the product comes first. A product cut out of its background stands on the picture whole. Generate only the scene around it, with the cost shown first, and never ask a picture model to redraw a label, a book cover or a screen: the real one is placed on top.
   - **Check:** Is the main picture a real photo of the product, large? Was only the scene around it generated, with no label, cover or screen redrawn?
5. **Draw with the program,** described below, in the format of where it will run.
   - **Check:** Was the program's check run and fixed first? Is the format the one of where it runs?
6. **Look at it in full size** and go back to the three questions. Then read every number against what the person gave.
   - **Check:** Was it opened in full size? Was every number read against what the person gave?
7. **Delivery.** One file per format, and a caption with the same offer. Say what the person must check with their own eyes: the price, the deadline, the name.
   - **Check:** One file per format and a caption with the same offer? Was the person told to check the price, the deadline and the name?

## The mould

- **A large title that fills the width,** with its last words in the highlight band, close to the picture. A small title with room around it is the first thing to fix.
- **One picture, large.** Two small photos stacked look odd. With a testimonial on the picture, the product stays large and the testimonial shrinks.
- **Under the picture, what the buyer gets on the left and the price on the right,** the price larger. Give the plan a list and a price and the program sets them side by side.
- **No drawn button.** The network puts its own button under an ad, and a drawn one only takes room from the picture and the price.
- **No label on top and no tag naming what the picture already shows.** Without them the product gets larger.
- **A lying picture leaves a hole.** Use a taller one, or let the title, the list and the price grow.
- **A promotion** shows the old price struck out, the new price large and the real deadline, in the place of the plain price.

## What sells

- **Say what the product is.** "Fresh pasta delivered the same day" sells; "Tired of cooking?" followed by the product as the answer does not say what is sold.
- **A cheap bundle sells by being seen.** Show everything that comes, put together, large, so the buyer understands at a glance what they get.
- **To test, change one thing.** On a picture that already works, change only the photo.
- **No number of customers and no superlative without proof.**

## Real things stay real

- **Everything that comes is shown, and each item is the real one:** the real cover, the real label, a real frame of the video on the screen. Place the real items over the scene, in the right proportion and never stretched, with the shadow on the side away from the light. If it looks like a sticker, it is not done.
- **The face of a real person comes from a real photo of that person,** only cut and resized. No sharpening, smoothing or picture model on a face: it stops being them. Never take a face from a picture a model made.
- **The product is the lead,** larger than the person holding it.
- **Clean cut-outs.** After cutting a photo out of its background, look at its edges over a strong colour: no dark dot, no loose shadow, no missing corner.

## Formats

- **Feed, 4:5.** The standard.
- **Story, 9:16.** The app covers the top and the foot with its own bars. The program keeps everything between them.
- **Chat message, 1:1.** A standing picture is cut in the message bubble; a square is not. A square has less height: keep the title, the picture and the price, and use a lying photo or leave the list out.
- **Every picture is a first contact.** The product is in it, one line explains it, and the offer is clear. A photo of a happy family alone does not say what is sold.

## The program

`scripts/make_slide.py`, in this skill's folder, draws the picture from a plan. It needs Python and Pillow and no connection. Use it instead of asking a picture model to write text: a price or a phone number written by a model often comes out wrong.

1. **Write `plan.json`** with one entry in "slides": `title`, `image`, `list` for what the buyer gets, and the price in "price_label", "price_was" for the old price, `price` and "price_note" for the deadline. The top of the program lists every field with an example.
2. **Mark the words.** `*stars*` put the highlight band behind the words that carry the offer. The band never cuts a letter.
3. **Brand.** `colours` takes the highlight, ink and paper of the business; `font` takes its bold font file.
4. **Check.** `python scripts/make_slide.py plan.json --check` saves nothing and says what does not fit, when the photo is too small for its place and how much of it the card cuts. Give "focus" to keep the subject in, or a taller photo.
5. **Draw.** `python scripts/make_slide.py plan.json` saves `01.jpg`. Change "format" to 9:16 or 1:1 and draw again for the story and the chat message: the same plan serves the three.
6. **Change.** Edit the plan and draw again. Show the old and the new side by side with one sentence on why.

Drawing and redrawing cost no credits, in any language written from left to right. Text that runs right to left is not drawn: the program stops and says so.

**If programs cannot be run in this chat,** deliver the words and the plan file and say the picture is drawn where programs run. As a second choice, offer to generate the whole picture with the words inside, and warn that every letter and number must then be checked and that every try costs credits.

## When it is a paid ad

- **Speak of the product, not of the reader,** when the subject is health, money trouble, age, religion or the like. Said by the platform: Meta's advertising standards say an ad must not assert or imply a personal attribute, list those among others, and refuse "you" or "your" next to one of them (read in December 2026).
- **No promise of a result.** Said by the platform: the same standards refuse ads that promise or suggest unrealistic outcomes in health, weight loss or making money (read in December 2026).
- **A deadline, a "last units" or a struck price** is only written when it is true.

**Example** — A sweets shop, for the feed: the title "Honey cake made today, *delivered today*" over a close photo of the cake; on the left "Belgian chocolate shell", "No preservatives", "Delivered within the hour"; on the right "Box of 6", the old price struck out, "$9" large and "Until Sunday". No button.

## Who works on this

The Scriptwriter for the words, the Director for a generated scene, the Set creator for a product or a logo that must look the same in every picture. If those skills are installed, follow each one's way of working at its stage. If they are not, follow only this text.

## Before spending credits

**Spend little first.** Four rules come before the steps below:

- **A sample before the series.** The first paid result of any job is one sample: one image, one clip of 4 to 5 seconds or one sentence of the voice. Show it and wait for a yes to the look or the sound. A yes to the budget, or "go ahead with everything", is not a yes to the look: nobody has seen it yet. Where a step asks for two or three options to choose from, that round is the sample.
- **The cheapest model that does the job.** Among the models that can do it, start with the one that costs least, at its lowest sharpness and the shortest length that shows the idea. Move up one step only for a reason said in one line, or when the person asks.
- **Drafts cheap, the final once.** Options, tests and retakes stay at the draft setting. Only what was approved is made again sharper, and only if the person wants it.
- **A ceiling for the whole job.** Say the total before the first generation and keep the running total. After two results in a row rejected for the look, stop generating and go back to one sample with a changed request or the next model up.

1. Call `list_models` for images and choose from what the catalog shows today. Never pick a model from memory. Compare the prices of the models that can do the job and say in one line which one you chose and why. If a free generation is marked and fits, start with it.
2. Call `estimate_cost` with the final model and options. Tell the person, in one line, how many credits it will cost and how many they have. Generate only after a yes, and send the agreed amount in `max_credits` so the charge never passes what you said.
   - **Check:** Is the model one that `list_models` shows today, and the cheapest setting that does the job? Is this the one sample, or was the sample already approved? Were the cost and the balance said in one line? Did the person say yes to this exact request? Is `max_credits` the amount agreed?
3. A picture usually comes back in the same call of `generate_image`. If the connection drops, look at `list_generations` before asking again, so nothing is charged twice.
4. Show the result, say how many credits it spent, the total of the job so far and the balance (`get_balance`), and ask what to change. Fix one thing at a time and say the cost of each new attempt. A generation that fails returns its credits by itself.
5. If the Click Studios connection is not on, the picture can still be made with the person's own photos: drawing needs no connection. Explain that the connection is set up at clickstudios.ai.

Always answer in the person's language, in plain words. No technical terms such as prompt, model or resolution unless they use them first. Do not promise views or sales. Do not imitate a real person, brand or voice without permission.
