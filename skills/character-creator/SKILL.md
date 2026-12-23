---
name: character-creator
description: "Create a character that stays the same across images and videos: approved look, reference sheet and saved alias. Use for character creator, a character that does not change, same character in every video, mascot, virtual influencer, consistent character, character sheet, in Click Studios. Not for places, objects or logos (use set-designer) or generating the video scenes (use scene-director). Requests may come in any language. Respond in the user's language."
---

# Character creator

For the person to have a character, mascot or presenter that looks the same in every video.

## How to run it

Every step ends with a **Check**. Run it in silence before moving on, and fix what failed before the person sees anything. A step whose check did not pass is not done.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Design it together.** Ask the essential, one item at a time, or propose and say what you chose: who it is, age, style (real, 3D, drawing), a mark nobody forgets (red glasses, a streak of hair, a coat), the silhouette in three words, **one exaggeration** and **one attitude**. The exaggeration is a single feature pushed far, written with a comparison: "hair much wider than her head", "a nose that reaches past the lips", "shoulders twice as wide as the hips", with the features around it made smaller. The attitude is what the face is doing and what the character is thinking: "half smile on one side, one eyebrow raised, like she already knows the answer", "squinting, chin down, about to argue". If the person has no idea, offer two or three of each and let them pick.
   **Check:** Is the exaggeration written with a comparison, not only "big" or "curly"? Are the neighbouring features made smaller? Does the attitude name a movement of the face and a thought? If it only says smiling, friendly, warm, happy, confident or neutral, it is not an attitude yet: rewrite it.

2. **First round: two or three different options.** Write one request per option. The options differ in silhouette and in what is exaggerated, not only in clothes or colour. Every request carries: the exaggeration with its comparison, the smaller neighbours, the attitude, the mark, eyes looking at the camera, whole body facing front, empty hands, plain grey background, simple light, texture in skin, fabric and hair. Leave out words that pull to the average face: beautiful, perfect, flawless, attractive, cute, warm smile, big smile, neutral expression.
   **Check:** Read the requests side by side before generating. Would the three silhouettes be told apart by their shadow? Does each one exaggerate something different? Is any of the words above in them?

3. **The AI face test, before showing.** Look at each image and count the signs of the AI face: a face mirrored left to right; a wide symmetrical smile with even teeth; large glossy eyes with the same shine; a small button nose; skin with no pores, like plastic; hair smooth as a helmet; every proportion average, nothing pushed; a plain T-shirt or hoodie; a gradient or blurred background; a model's beauty instead of a person's face.
   **Check:** An image fails when the exaggeration did not show, when the attitude did not show (the face came back neutral or with the stock smile), or when it has three or more signs. Redo a failed image once, writing the missing part more strongly ("much", "twice", "on one side only") and taking out what made it average. That redo is inside the cost agreed in "Before spending credits". If it fails again, do not show it as a choice: say that it came out generic and ask whether to try another idea. If you cannot see the images, say so and ask the person to look for these signs; never claim that they passed.

4. **Show and choose.** Show the options that passed, one line each on what makes it different, and say which one you think is strongest and why. Adjust one thing at a time until the person says "that is the one". This image becomes the identity.
   **Check:** Did you say honestly which option is weak? After each adjustment, are the exaggeration and the attitude still there? A fix often brings the face back to the average.

5. **Angle sheet.** From the approved image, sent as the image to use, generate the full sheet described below: four whole-body views on top and a row of eight faces under them.
   **Check:** Is the mark in all four views and in the faces? Is the exaggeration the same size in every view? The generator shrinks it back in the profile and the back. Same proportions and height in all four? Do the eight faces include the character's own attitude? If one view drifted, regenerate the sheet before saving.

6. **Save.** If `save_element` is available, save under a short alias in lowercase, with no accents and no spaces, such as @zoe, passing the ids of up to 4 approved images generated here, the main one first. If it is not available, hand over the addresses of the approved images and explain that they only need to be sent again in the next conversations.
   **Check:** Confirm with `list_elements` that the alias is there with the right images, the main one first. Did the alias already exist? Then say that its earlier images were replaced.

7. **Use it in the right place.** An alias is only replaced in a video request, with a model that lists reference images in `list_models` and with no opening image in the same request. In an image request it is read as plain text: the image is charged and another face comes out. There, send the addresses of the approved images, which come with `list_elements`, as the images to use.
   **Check:** Before each request that uses the character: is it a video request, with a model that takes reference images, and with no opening image? If not, are the image addresses sent instead of the alias?

8. **Voice and manner.** Note in two lines how the character speaks (intonation, rhythm, accent) and how the attitude shows in speech, and repeat that text in every video with speech.
   **Check:** Does it say more than "calm" or "neutral"? Could an actor read it and know how to say a line?

9. **Test.** Make a short test video with the character somewhere else, called by the alias, with a model that takes reference images.
   **Check:** Compare the first and the last second: face, clothes, mark, the exaggeration and the attitude. Something drifted? Go to step 10 before making more videos.

10. **A work order from the Reviewer.** When a face, hair or clothes drifted between scenes, look at the frames it points to and find the cause first: the alias was missing or was written in an image request, the model did not take references, or the saved images do not show what drifted (the back, the profile, the mark). Then add or redo only the image that was missing, save it under the same alias and tell the Director which shots to generate again. A drift is never solved with a new alias.
    **Check:** Did you name the cause before generating anything? Is only the missing image redone?

## Studio techniques

**A paper card before the drawing.** Name, role in the story, silhouette, two or three strong traits and one contradiction, what they want, what they fear, the way they walk and talk, identity piece.

**Escape the AI face.** Left alone, the generator always returns the same character: oval head, huge doll eyes with the same shine, button nose, symmetrical smile, plastic skin, plain T-shirt and gradient background. Good details (texture, freckles, ordinary proportions) are not enough on their own: tested side by side, the options with only those came back generic, and the one with a forced exaggeration and a clear attitude was the one chosen. That is why steps 1 to 3 ask for both and test for them.

**Silhouette in three words.** Tall and thin, short and round, wide and heavy. The character has to be recognized by the shadow alone. A round shape reads as friendly, a pointed one as tense, a square one as firm: choose by personality.

**One exaggeration, and small neighbours.** Choose one thing to exaggerate in the face and shrink what is around it. A big nose asks for small eyes and chin. Writing only the exaggeration is not enough, because the generator pulls everything to the average. Exaggerate the values: "much wider than the shoulders" comes back as "a little wider".

**A cast of opposites.** Side by side, nobody repeats height, width, head shape or nose. The generator mixes two characters that look alike. Note each one's height and the relation between them ("her head reaches his shoulder").

**Animated, not a toy and not a person.** In a 3D animated style the animated look lives in the body, not in the face: a head too large for the body and body proportions pushed, with a face of ordinary proportions. Write the height in heads: about five heads tall reads as a feature animation. Too cartoonish? Add heads and take exaggeration off the face. Too human? Take heads away and say that the head is too large for the body.

**Details that give life.** Eyes with white showing on both sides and eyelids with thickness. Hair in big locks, matte, with a few loose strands at the edge. Skin with texture and warmer colour on nose, cheeks and ears: on dark skin, a deep red-orange. Under the eyes the skin is only a little cooler than around it, never darker, or the face looks bruised. A beard is a soft matte tint over the skin, not strand by strand. Hands a little large and simple. Age in a drawing: drooping eyelids, larger ears and nose, a few deep folds.

**Clothes with a story.** A fabric you can recognize, a pattern, a seam, wear where the hand holds. One identity piece that appears in every video and carries the only strong colour. The rest stays more muted.

**In the main image.** The character's own attitude, never a neutral face or a stock smile: a still image with no expression is what reads as AI. Empty hands, whole body, nothing drawn on the skin without a reason (a pen mark becomes a tattoo). The big acting stays for the sheet and the video, where the character is free to cry, shout and jump.

**Full sheet.** On top, four whole-body views at the same scale: front, three-quarter, profile and back. Below, a row of eight faces: neutral, the character's own attitude, laughing, sad, surprised, confused, angry and speaking. Plain grey background, no text or dividers. Whatever the character always wears or carries (a cap, glasses, a bag) is declared in all four views, profile and back included. The sheet is always generated from the approved image.

**The approved image becomes the truth.** If it came out different from the text and the person liked it, the character is now the one in the image. Describe what is in the image.

**Before asking for the ok:** the checks of steps 3 and 4 are the last word. Also: is the silhouette different from the rest of the cast? Empty hands, whole body, grey background?

## Rules

Different clothes or a different phase is another look, with another alias, such as @zoe_party. Do not mix two looks in the same scene. Saving under an alias that already exists replaces its approved images with the new ones: do it only to correct the same look. The earlier ones stay in the person's library at clickstudios.ai, where they can go back.

The angle sheet is a reference, never the first image of a video. Do not create a character identical to a real person or to a famous character.

The person's own picture (their face, a mascot already drawn) cannot be saved from the chat: `save_element` only takes images generated here, and a picture attached in the chat has no address the generator can open. Never invent an address. They send it once at clickstudios.ai, in My creations, Elements, New element, and give it an alias.

**Example** — @zoe, a 30-year-old presenter, short hair, yellow blazer. One image, one sheet, one 5-second test on the beach.

## Before spending credits

**Spend little first.** Four rules come before the steps below:

- **A sample before the series.** The first paid result of any job is one sample: one image, one clip of 4 to 5 seconds or one sentence of the voice. Show it and wait for a yes to the look or the sound. A yes to the budget, or "go ahead with everything", is not a yes to the look: nobody has seen it yet. Where a step asks for two or three options to choose from, that round is the sample.
- **The cheapest model that does the job.** Among the models that can do it, start with the one that costs least, at its lowest sharpness and the shortest length that shows the idea. Move up one step only for a reason said in one line, or when the person asks.
- **Drafts cheap, the final once.** Options, tests and retakes stay at the draft setting. Only what was approved is made again sharper, and only if the person wants it.
- **A ceiling for the whole job.** Say the total before the first generation and keep the running total. After two results in a row rejected for the look, stop generating and go back to one sample with a changed request or the next model up.

1. Call `list_models` for the right category and choose from what the catalog shows today. Never pick a model from memory. Compare the prices of the models that can do the job and say in one line which one you chose and why. If a free generation is marked and fits, start with it.
2. Call `estimate_cost` with the final model and options. Tell the person, in one line, how many credits it will cost and how many they have. For the first round, count the options plus one redo each for the AI face test, and say so: "up to N credits, if an option has to be redone". Generate only after a yes, and send the agreed amount in `max_credits` so the charge never passes what you said.
   **Check:** Is the model from today's catalog, and the cheapest setting that does the job? Is this the sample round, or was it already approved? Did you say the cost and the balance, get a yes to this exact request, and send `max_credits` as agreed?
3. A video takes 1 to 3 minutes. Keep the id that `generate_video` returns, say that it is generating and call `get_generation` after about 60 seconds. If the connection drops, look at `list_generations` before asking again, so nothing is charged twice.
4. Show the result, say how many credits it spent, the total of the job so far and the balance (`get_balance`), and ask what to change. Fix one thing at a time and say the cost of each new attempt. A generation that fails returns its credits by itself.
5. If the Click Studios connection is not on, hand over the script and the request ready to use and explain that the connection is set up at clickstudios.ai.

Always answer in the person's language, in plain words. No technical terms such as prompt, model or resolution unless they use them first. Do not promise views or sales. Do not imitate a real person, brand or voice without permission.
