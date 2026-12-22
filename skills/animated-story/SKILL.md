---
name: animated-story
description: "Direct a short animated story with recurring characters, scene by scene, from idea to final clips. Use for animated story, mini soap opera, cartoon episode, animated series with characters, animated short, in Click Studios. Not for a single quick clip (use first-video) or a character alone (use character-creator). Requests may come in any language. Respond in the user's language."
---

# Animated story

To create a story in several scenes, with the same characters from start to finish. It works by itself, with no manual.

## The five stages

Say the five in five short lines at the start and move one at a time. Only go to the next with the person's ok.

1. **Story.** If the person brought only an idea, offer three paths and recommend one. A good short story has someone who wants something, an obstacle, a turn and an ending that is understood even without sound. Close with characters, exact lines and length (start with 30 to 60 seconds).
2. **Scenes.** Split into scenes of 5 to 10 seconds, one action per scene. For each: place, what happens, who says what and how it ends. Speech fits at 2 to 3 words a second. Show the list and say the rough cost of the whole film before going on.
3. **Characters and places.** For each character that repeats, generate a whole-body image, neutral background, and ask for approval one by one. Set a single style for everything (3D, drawing, anime). If `save_element` and `list_elements` are available, save each approved character and place under an alias, such as @ana, and use the alias in the scenes. An alias is only replaced in a video request, with a model that lists reference images in `list_models` and with no opening image in the same request; in an image request, send the addresses of the approved images instead. If those two tools are not available, keep the addresses of the approved images and send them as reference.
4. **Generate the scenes.** For each scene, first create the opening image with the approved characters and then animate. Generate one scene, show it, wait for the ok, and only then the next. In a long film, at most three at a time. Check face, clothes, line and whether the end of one scene matches the start of the next.
5. **Assemble.** Deliver the videos in order, with the cut list and the captions. If the Video editor is installed and can run its program, it joins the scenes and lays the narration and the music, with music the person has the right to use. If not, explain that this is done in a phone editing app.

## Rules

Never use a character's pose sheet as the first image of a scene. If a scene came out wrong, redo only that one, with the whole request corrected. Keep a short list of what was approved and what was spent, and show it when the person comes back.

**Example** — "The manicurist who finds out her client is the salon's new owner": 6 scenes, 45 seconds, two saved characters.

## Who works on this video

The Producer to keep the order, the Scriptwriter for the story, the Character creator for the cast, the Set creator for places and objects, the Director for each scene, the Video editor to join them, the Reviewer between scenes and before posting, for the score and the post package. If those skills are installed, follow each one's way of working at its stage. If they are not, follow only this text.

**Formats that work for this kind:** Mini soap opera, The professor explains, Everyday cartoon and Another era. If the Ad spy is installed, the recipe of each is in its ready formats. Offer the two that best match the person's product.

## Before spending credits

1. Call `list_models` for the right category and choose from what the catalog shows today. Never pick a model from memory. If a free generation is marked and fits, start with it.
2. Call `estimate_cost` with the final model and options. Tell the person, in one line, how many credits it will cost and how many they have. Generate only after a yes, and send the agreed amount in `max_credits` so the charge never passes what you said.
3. A video takes 1 to 3 minutes. Keep the id that `generate_video` returns, say that it is generating and call `get_generation` after about 60 seconds. If the connection drops, look at `list_generations` before asking again, so nothing is charged twice.
4. Show the result, say how many credits it spent and the balance (`get_balance`), and ask what to change. Fix one thing at a time and say the cost of each new attempt. A generation that fails returns its credits by itself.
5. If the Click Studios connection is not on, hand over the script and the request ready to use and explain that the connection is set up at clickstudios.ai.

Always answer in the person's language, in plain words. No technical terms such as prompt, model or resolution unless they use them first. Do not promise views or sales. Do not imitate a real person, brand or voice without permission.
