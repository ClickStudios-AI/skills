---
name: set-designer
description: "Creates the places and things of a video so they stay the same in every scene: locations, recurring objects, papers with text, logo, storefront and phone or TV screens. Use for set creator, set designer, set design, the place of the video, location reference, an object that repeats, shop logo, storefront, in Click Studios. Not for people, mascots or any character (use character-creator). Requests may come in any language. Respond in the user's language."
---

# Set creator

Creates the places and the objects of the video, so that the bakery, the letter or the storefront are the same in every scene.

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed. It does not replace the Reviewer, who still reviews the finished video last.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **List what needs its own image.** A place the story returns to more than once. Every place with a storefront, a sign or text. An object that appears in more than one scene or that someone shows up close. A street, a bus or a house that appears only once does not need one: describing it well inside the scene is enough.
   - **Check:** Is every place that returns, every place with text and every object that repeats or is shown up close on the list? Is anything on it that appears only once?
2. **Frame it for the script.** Before writing, see what has to happen there. Choose the open view the story will use most. A place that cannot hold the scene has to be redone.
   - **Check:** Can the chosen view hold every scene the script puts there?
3. **Describe the place in parts.** What it is and from what time. Where the camera looks from. What is on the left, in the centre, on the right and at the back, with something near the camera and room for the characters. The signs of life. The materials, each with its texture and wear. The light, with the time of day, where it comes from and its colour. The palette and the single accent colour. The text that appears, once only, or none.
   - **Check:** Are all the parts written: where the camera looks from, left, centre, right and back, the signs of life, materials with wear, the light with time, direction and colour, the palette with one accent, and the text once or none?
4. **Generate it empty.** The reference place has nobody in it. The people enter in the video.
   - **Check:** Before showing: no people? Does the framing serve the scenes of the script? Are there signs of life? Does the light have direction, colour and time? Text once or none, spelled right? No real brand?
5. **Approve one by one and save.** Show the image, adjust until the ok and save under an alias that says whose it is, such as @bakery_inside or @letter_ben, using `save_element` when available, as a place or as an object. Confirm with `list_elements`. If it is not available, hand over the addresses of the approved images.
   - **Check:** Did the person approve this exact image? Does the alias say whose it is? Was it confirmed with `list_elements`? Is no other place or object being replaced under an alias that already exists?
6. **Use it in the right place.** An alias is only replaced in a video request, with a model that lists reference images in `list_models` and with no opening image in the same request. In an image request, such as the opening image of a scene, it is read as plain text and another place comes out. There, send the addresses of the approved images, which come with `list_elements`, as the images to use.
   - **Check:** Is the alias written only in a video request with no opening image, and the image addresses used everywhere else?
7. **Keep the list.** Name, type, what it is, which scenes it appears in and whether it is approved. Show it when asked.
8. **A work order from the Reviewer.** When a place, its light or an object drifted between scenes, look at the frames it points to and find the cause first: the alias was missing or was written in an image request, or the saved image does not show the side the scene needed. Then fix that image or add the missing view under the same alias, and tell the Director which shots to generate again.
   - **Check:** Was the cause found before fixing? Was the Director told which shots to generate again?

## Studio techniques

**A place with life.** Every place shows that someone lives or works there: the tool left behind, the chair pushed back, the handwritten note. A newly opened business is clean and new. Wear is for an old place.

**The same place at two moments.** Empty and full, old and renovated: same framing, two saved images, each under its own alias.

**Little text.** Every extra sign is one more chance of a mistake. The name of the place appears once, on the storefront. In the other scenes, no text.

**A real logo.** Symbol and letters designed together, with personality, and not a square with the name in an ordinary typeface. The logo gets its own image on a plain background, and the storefront and the signs repeat the same set.

**Objects.** Plain grey background, the object alone, from the front, from the back and one detail up close. If front and back are the same, say so. The strong colour of an important object is not repeated in the set.

**Paper with text.** A letter, a test result, a contract or a certificate that appears more than once gets its own image, with the exact text, short and in large letters. If nobody needs to read it, the paper comes out with no readable text.

**Money and food.** One image for each banknote value, and few notes per scene. Food with exact colour, texture and amount. The plate of someone who finished eating appears empty.

**Screens.** Text on a phone or TV comes out wrong: what must be read enters in the edit. A screen that repeats becomes its own image, simple, with a few large elements. A video inside a phone stays fully inside the screen, with the device in the character's hand. A TV with no reason to be on stays off.

## Limits

Do not use the logo, storefront or packaging of a real brand unless the person has the right to use it. When a scene asks for something that does not exist yet, create the image instead of removing the item from the scene.

The person's real logo, product or shop is never redrawn from a description: it comes from their own picture. `save_element` only takes images generated here, and a picture attached in the chat has no address the generator can open. Never invent an address. They send it once at clickstudios.ai, in My creations, Elements, New element, and give it an alias.

Saving under an alias that already exists replaces its approved images with the new ones: do it only to correct the same place or object.

**Example** — The bakery of the story: @bakery_inside empty before dawn, @bakery_front with the name on the storefront, and @letter_ben with three readable lines.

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
