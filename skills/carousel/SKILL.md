---
name: carousel
description: "Make a carousel for the feed: the story slide by slide, the cover, the words of each slide and the finished pictures, with every letter drawn by a program so nothing comes out misspelled and changing a word costs nothing. Use for a carousel, a swipe post, slides for Instagram, LinkedIn, Facebook or TikTok, a carousel ad, a post in several images, tips in slides, review or fix my carousel, in Click Studios. Not for one picture alone (use ad-image), a video (use business-video) or the words of a video with no pictures (use scriptwriter). Requests may come in any language. Respond in the user's language."
---

# Carousel

For someone who wants a post people swipe: a few slides that teach, tell or sell, each one pulling the next. They are not a designer.

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Understand in a few questions, one at a time.** What is it about and who reads it? What should the reader do at the end: save it, send a message, buy? What is real and on hand: photos, logo, brand colours, price, things customers really said? Use everything the person already sent.
   - **Check:** Are the subject, the reader, the wanted action and the real material known, with nothing asked twice?
2. **One idea, told as a story.** The cover, then the middle that backs the cover, then proof, then what is offered, then one ask. Every slide answers the one before and pulls the next: a loose list of tips is not a carousel. Five to eight slides; past ten, few people reach the end. A numbered step only exists if the steps before it are there.
   - **Check:** One idea, five to eight slides? Does every slide answer the one before and pull the next? Does each numbered step have the steps before it?
3. **The cover stops the thumb.** A direct question or a fact about something the reader already worries about, with a picture that shows what the title says. It promises only what the carousel delivers. Say the worry with "may", never as a verdict on the reader: "Bitter coffee? It may be the water", not "You are making it wrong". A lukewarm cover ("Do you like coffee?") stops nobody.
   - **Check:** Does the cover promise only what the carousel delivers? Is the worry said with "may", never as a verdict on the reader? Does its picture show what the title says?
4. **Write every slide before drawing any.** Show a list: number, title, the picture it needs, the text, the call at the foot. Ask for the ok on the words first: words cost nothing to change.
   - **Check:** Is every slide written, with its picture, text and call? Did the person approve the words before anything was drawn?
5. **Four things on a slide, at most:** title, picture, a short text and the swipe call. The picture shows what the text says. No photo appears twice. The text is read in two seconds: three lines, not a wall.
   - **Check:** At most four things on each slide? Is no photo used twice? Is each text three lines or less?
6. **Pictures.** Real photos first: the product, the place, the people. A photo the person attached goes straight into the slide when programs can be run here. Generate a picture only when nothing real serves, with the cost shown first, and ask for it with no writing inside: the program writes the words. The face of a real person comes only from a real photo. Never invent a testimonial, a review, a number, a seal or a before and after.
   - **Check:** Were real photos used wherever one exists? Is a generated picture asked for with no writing inside? Is every testimonial, number, seal and face real?
7. **Draw with the program,** described below. Check first, fix what it points out, then draw.
   - **Check:** Was the check run first, and everything it pointed out fixed before drawing?
8. **Look before showing.** Open `contact-sheet.jpg`: the slides side by side and small, as the feed shows them. What cannot be read there will not be read. Then go through [references/fit-and-review.md](references/fit-and-review.md): the fit of each slide and the review of the whole, for a carousel that sells and for one that teaches.
   - **Check:** Did you open the contact sheet? Can every title be read at that size? Was the fit and review list gone through?
9. **Delivery.** The slides numbered in order, the contact sheet and a caption that ends with the same ask as the last slide. Say what the person must check with their own eyes: prices, names, phone numbers.
   - **Check:** Slides in order, contact sheet, a caption ending with the same ask as the last slide? Was the person told which prices, names and numbers to check?

## The program

`scripts/make_slide.py`, in this skill's folder, draws the slides from a plan: title, photo in a rounded card, text, list, price, a call and the swipe call. It needs Python and Pillow and no connection. Use it instead of asking a picture model to write text.

1. **Write `plan.json`.** One entry per slide with `title`, `image` (or `images` for two photos side by side, which always get the same height), `text`, `list`, `label`, `sub`, `price`, `button` and `swipe`. The top of the program lists every field with an example.
2. **Mark the words.** `*stars*` put the highlight band behind the words that carry the meaning; `~tildes~` put the alert band, for the one word that warns. The band never cuts a letter.
3. **Brand.** `colours` takes the highlight, ink, paper and tint of the business; `font` takes its bold font file. Without them it uses a plain marker yellow and a bold font of the computer.
4. **Check.** `python scripts/make_slide.py plan.json --check` saves nothing and says what does not fit, which photo repeats, which is too small for its place, how much of a photo the card cuts, and when the alert band or the bare word "swipe" is overused.
5. **Draw.** `python scripts/make_slide.py plan.json` saves `01.jpg`, `02.jpg` and so on, and `contact-sheet.jpg`. The title takes the largest size that keeps its lines and gives up size only until everything fits; the photo never gets shorter than a third of the slide.
6. **Change.** Edit the plan and draw again; never patch the finished picture. With `--before old-folder` it saves `before-after.jpg`: the old carousel in one row and, under it, only the slides that changed. Under that picture, say for each slide what changed and why.

Drawing and redrawing cost no credits, in any language written from left to right. Text that runs right to left is not drawn: the program stops and says so.

**If programs cannot be run in this chat,** deliver the words of every slide and the plan file, and say the slides are drawn where programs run. As a second choice, offer to generate each slide as a picture with the words inside, and warn that text drawn by a picture model must be checked letter by letter and that every try costs credits.

## The foot of the slide

The swipe call sits at the same place on every slide, on the right: the program sees to that. It says what comes next and makes sense alone ("So what do I change?"), not only "swipe", and never repeats the next title. The last slide has none: it carries the ask.

## Words and marks

- **One band per slide** is enough. The alert band once or twice in the whole carousel.
- **What customers said** is real: cut with (...), never rewritten, two or three lines each. When it speaks of a result, add that results vary.
- **The price** has one form everywhere: slides, caption and checkout page.
- **Backgrounds take turns.** Two slides in a row on the same one look like the same slide, and the swipe does not show. Light backgrounds read best.

## When it is a paid ad

- **Speak of the subject, not of the reader,** when the subject is health, money trouble, age, religion or the like. Said by the platform: Meta's advertising standards say an ad must not assert or imply a personal attribute, list those among others, and refuse "you" or "your" next to one of them (read in December 2026). "What low iron does to a child's energy" passes; "Is your child anemic?" does not.
- **No promise of a result** and no superlative without proof. A deadline or a "last units" is only written when it is true.
- **A carousel is made for the feed,** in 4:5 or 1:1. In a story or a vertical video the sides are cut: make one picture per story, with the Ad image recipe when it is installed.

**Example** — A coffee shop, six slides: "Bitter coffee? It may be the water" over a photo of the cup; "Boiling water burns the grounds"; "Three fixes that cost nothing" as a list; the same beans in two cups, side by side; "What our regulars say" with two real lines; "Try the house blend" with the bag, the price and "Order today".

## Who works on this

The Scriptwriter for the words, the Director for a generated picture, the Character creator and the Set creator when the same person or the same place must appear on several slides. If those skills are installed, follow each one's way of working at its stage. If they are not, follow only this text.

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
5. If the Click Studios connection is not on, the carousel can still be made with the person's own photos: drawing needs no connection. Explain that the connection is set up at clickstudios.ai.

Always answer in the person's language, in plain words. No technical terms such as prompt, model or resolution unless they use them first. Do not promise views or sales. Do not imitate a real person, brand or voice without permission.
