---
name: animated-story
description: "Direct a short animated story with recurring characters, scene by scene, from idea to final clips. Use for animated story, mini soap opera, cartoon episode, story in episodes, animated short, in Click Studios. Not for many videos of a business from one template (use business-series), a single quick clip (use first-video) or a character alone (use character-creator). Requests may come in any language. Respond in the user's language."
---

# Animated story

To create a story in several scenes, with the same characters from start to finish. It works by itself, with no manual.

## The five stages

Say the five in five short lines at the start and move one at a time. Only go to the next with the person's ok.

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed. It does not replace the Reviewer, who still reviews the finished video last.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Story.** If the person brought only an idea, offer three paths and recommend one. A good short story has someone who wants something, an obstacle, a turn and an ending that is understood even without sound. Close with characters, exact lines and length (start with 30 to 60 seconds).
   - **Check:** Does someone want something, with an obstacle, a turn and an ending understood without sound? Are the characters, the exact lines and the length approved?
2. **Scenes.** Split into scenes of 5 to 10 seconds, one action per scene. For each: place, what happens, who says what, what is on screen at each line and how it ends. Speech fits at 2 to 3 words a second. Follow "Keep it moving" below. Show the list and say the rough cost of the whole film before going on.
   - **Check:** Is every scene 5 to 10 seconds with one action? Do the words fit the seconds? Does the picture change at every line, with at most two lines in the same place from the same side? Where a character talks to a screen or about a result, is it shown? Was the rough cost of the whole film said, with no generation added for the changes of picture?
3. **Characters and places.** For each character that repeats, generate a whole-body image, neutral background, and ask for approval one by one. Set a single style for everything (3D, drawing, anime). If `save_element` and `list_elements` are available, save each approved character and place under an alias, such as @ana, and use the alias in the scenes. An alias is only replaced in a video request, with a model that lists reference images in `list_models` and with no opening image in the same request; in an image request, send the addresses of the approved images instead. If those two tools are not available, keep the addresses of the approved images and send them as reference.
   - **Check:** Was every character and place that repeats approved one by one, in a single style, saved and confirmed?
4. **Generate the scenes.** For each scene, first create the opening image with the approved characters and then animate. Generate one scene, show it, wait for the ok, and only then the next. In a long film, at most three at a time. Check face, clothes, line and whether the end of one scene matches the start of the next.
   - **Check:** Was the opening image approved before animating? Is the alias only in a video request with no opening image? Is the previous scene approved? On each result: face, clothes, line, and the end matching the next start?
5. **Assemble.** Deliver the videos in order, with the cut list and the captions. If the Video editor is installed and can run its program, it joins the scenes and lays the narration and the music, with music the person has the right to use. If not, explain that this is done in a phone editing app.
   - **Check:** Are the videos in order, with the cut list and the captions? Does the person have the right to the music? If the Reviewer is installed, did it review the finished film?

## Keep it moving

A video where the picture stays the same while people talk gets swiped away. Five rules, for every video with more than one line:

- **A new line, a new picture.** Two lines in a row never share one framing. The next line comes closer, wider, from another side, on whoever listens or on what is being talked about.
- **Show what is being talked about.** When someone talks to an assistant, a phone or a computer, or about a product or a result, the picture goes there: the request being typed, the answer arriving, the thing being made. A face that only talks about it is not enough.
- **The place changes with the story.** At most two lines in the same place seen from the same side. A third line there needs another side of the place, or another place.
- **Something moves in every take.** A person, an object or the camera. No framing stays longer than 6 seconds, and something new comes on screen every 2 to 4.
- **More takes, not more generations.** A change of picture is made first inside one generation (two or three shots in the same request), then by the edit (the same clip shown closer, a picture laid over the voice, the listener cut from the spare seconds), and only last by a new generation. This rule never adds a generation to the plan.

A soap opera is the kind that suffers most: three lines in the same room, from the same side, and the viewer is gone. When a character gives an order to an assistant, the film shows the order being typed and the work appearing, not only the face.

## Rules

Never use a character's pose sheet as the first image of a scene. If a scene came out wrong, redo only that one, with the whole request corrected. Keep a short list of what was approved and what was spent, and show it when the person comes back.

**Example** — "The manicurist who finds out her client is the salon's new owner": 6 scenes, 45 seconds, two saved characters.

## Who works on this video

The Producer to keep the order, the Scriptwriter for the story, the Character creator for the cast, the Set creator for places and objects, the Director for each scene, the Video editor to join them, the Reviewer between scenes and before posting, for the score and the post package. If those skills are installed, follow each one's way of working at its stage. If they are not, follow only this text.

**Formats that work for this kind:** Mini soap opera, The professor explains, Everyday cartoon and Another era. If the Ad spy is installed, the recipe of each is in its ready formats. Offer the two that best match the person's product.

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
