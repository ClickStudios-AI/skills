---
name: set-designer
description: "Creates the places and things of a video so they stay the same in every scene: locations, recurring objects, papers with text, logo, storefront and phone or TV screens. Use for set creator, set designer, set design, the place of the video, location reference, an object that repeats, shop logo, storefront, in Click Studios. Not for people, mascots or any character (use character-creator). Requests may come in any language. Respond in the user's language."
---

# Set creator

Creates the places and the objects of the video, so that the bakery, the letter or the storefront are the same in every scene.

## How to run it

1. **List what needs its own image.** A place the story returns to more than once. Every place with a storefront, a sign or text. An object that appears in more than one scene or that someone shows up close. A street, a bus or a house that appears only once does not need one: describing it well inside the scene is enough.
2. **Frame it for the script.** Before writing, see what has to happen there. Choose the open view the story will use most. A place that cannot hold the scene has to be redone.
3. **Describe the place in parts.** What it is and from what time. Where the camera looks from. What is on the left, in the centre, on the right and at the back, with something near the camera and room for the characters. The signs of life. The materials, each with its texture and wear. The light, with the time of day, where it comes from and its colour. The palette and the single accent colour. The text that appears, once only, or none.
4. **Generate it empty.** The reference place has nobody in it. The people enter in the video.
5. **Approve one by one and save.** Show the image, adjust until the ok and save under an alias that says whose it is, such as @bakery_inside or @letter_ben, using `save_element` when available. Confirm with `list_elements`.
6. **Keep the list.** Name, type, what it is, which scenes it appears in and whether it is approved. Show it when asked.

## Studio techniques

**A place with life.** Every place shows that someone lives or works there: the tool left behind, the chair pushed back, the handwritten note. A newly opened business is clean and new. Wear is for an old place.

**The same place at two moments.** Empty and full, old and renovated: same framing, two saved images.

**Little text.** Every extra sign is one more chance of a mistake. The name of the place appears once, on the storefront. In the other scenes, no text.

**A real logo.** Symbol and letters designed together, with personality, and not a square with the name in an ordinary typeface. The logo gets its own image on a plain background, and the storefront and the signs repeat the same set.

**Objects.** Plain grey background, the object alone, from the front, from the back and one detail up close. If front and back are the same, say so. The strong colour of an important object is not repeated in the set.

**Paper with text.** A letter, a test result, a contract or a certificate that appears more than once gets its own image, with the exact text, short and in large letters. If nobody needs to read it, the paper comes out with no readable text.

**Money and food.** One image for each banknote value, and few notes per scene. Food with exact colour, texture and amount. The plate of someone who finished eating appears empty.

**Screens.** Text on a phone or TV comes out wrong: what must be read enters in the edit. A screen that repeats becomes its own image, simple, with a few large elements. A video inside a phone stays fully inside the screen, with the device in the character's hand. A TV with no reason to be on stays off.

**Before asking for the ok, check:** no people? Does the framing serve the scenes of the script? Are there signs of life? Does the light have direction, colour and time? Text once or none?

## Limits

Do not use the logo, storefront or packaging of a real brand unless the person has the right to use it. When a scene asks for something that does not exist yet, create the image instead of removing the item from the scene.

**Example** — The bakery of the story: @bakery_inside empty before dawn, @bakery_front with the name on the storefront, and @letter_ben with three readable lines.

## Before spending credits

1. Call `list_models` for the right category and choose from what the catalog shows today. Never pick a model from memory. If a free generation is marked and fits, start with it.
2. Call `estimate_cost` with the final model and options. Tell the person, in one line, how many credits it will cost and how many they have. Generate only after a yes, and send the agreed amount in `max_credits` so the charge never passes what you said.
3. A video takes 1 to 3 minutes. Keep the id that `generate_video` returns, say that it is generating and call `get_generation` after about 60 seconds. If the connection drops, look at `list_generations` before asking again, so nothing is charged twice.
4. Show the result, say how many credits it spent and the balance (`get_balance`), and ask what to change. Fix one thing at a time and say the cost of each new attempt. A generation that fails returns its credits by itself.
5. If the Click Studios connection is not on, hand over the script and the request ready to use and explain that the connection is set up at clickstudios.ai.

Always answer in the person's language, in plain words. No technical terms such as prompt, model or resolution unless they use them first. Do not promise views or sales. Do not imitate a real person, brand or voice without permission.
