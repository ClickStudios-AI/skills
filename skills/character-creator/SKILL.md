---
name: character-creator
description: "Create a character that stays the same across images and videos: approved look, reference sheet and saved alias. Use for character creator, a character that does not change, same character in every video, mascot, virtual influencer, consistent character, character sheet, in Click Studios. Not for places, objects or logos (use set-designer) or generating the video scenes (use scene-director). Requests may come in any language. Respond in the user's language."
---

# Character creator

For the person to have a character, mascot or presenter that looks the same in every video.

## How to run it

1. **Design it together.** Ask the essential, one item at a time: who it is, age, style (real, 3D, drawing), and a mark nobody forgets, such as red glasses, a streak of hair or a coat. A strong mark is what holds the likeness.
2. **Main image.** Generate whole body, facing front, empty hands, plain grey background, simple light. Show and adjust until the person says "that is the one". This image becomes the identity.
3. **Angle sheet.** From the approved image, sent as the image to use, generate the full sheet described below: four whole-body views on top and a row of eight faces under them. Check that the mark appears in all of them.
4. **Save.** If `save_element` is available, save under a short alias in lowercase, with no accents and no spaces, such as @zoe, passing the ids of up to 4 approved images generated here, the main one first. Confirm with `list_elements`. If it is not available, hand over the addresses of the approved images and explain that they only need to be sent again in the next conversations.
5. **Use it in the right place.** An alias is only replaced in a video request, with a model that lists reference images in `list_models` and with no opening image in the same request. In an image request it is read as plain text: the image is charged and another face comes out. There, send the addresses of the approved images, which come with `list_elements`, as the images to use.
6. **Voice and manner.** Note in two lines how the character speaks (intonation, rhythm, accent), never only "calm" or "neutral", and repeat that text in every video with speech.
7. **Test.** Make a short test video with the character somewhere else, called by the alias, with a model that takes reference images. Compare face, clothes and mark at the start and at the end.
8. **A work order from the Reviewer.** When a face, hair or clothes drifted between scenes, look at the frames it points to and find the cause first: the alias was missing or was written in an image request, the model did not take references, or the saved images do not show what drifted (the back, the profile, the mark). Then add or redo only the image that was missing, save it under the same alias and tell the Director which shots to generate again. A drift is never solved with a new alias.

## Studio techniques

**A paper card before the drawing.** Name, role in the story, silhouette, two or three strong traits and one contradiction, what they want, what they fear, the way they walk and talk, identity piece.

**Escape the AI face.** Left alone, the generator always returns the same character: oval head, huge doll eyes with the same shine, button nose, symmetrical smile, plastic skin, plain T-shirt and gradient background. If the image reminds you of that, redo the whole request.

**Silhouette in three words.** Tall and thin, short and round, wide and heavy. The character has to be recognized by the shadow alone. A round shape reads as friendly, a pointed one as tense, a square one as firm: choose by personality.

**One exaggeration, and small neighbours.** Choose one thing to exaggerate in the face and shrink what is around it. A big nose asks for small eyes and chin. Writing only the exaggeration is not enough, because the generator pulls everything to the average. Exaggerate the values: "much wider than the shoulders" comes back as "a little wider".

**A cast of opposites.** Side by side, nobody repeats height, width, head shape or nose. The generator mixes two characters that look alike. Note each one's height and the relation between them ("her head reaches his shoulder").

**Animated, not a toy and not a person.** In a 3D animated style the animated look lives in the body, not in the face: a head too large for the body and body proportions pushed, with a face of ordinary proportions. Write the height in heads: about five heads tall reads as a feature animation. Too cartoonish? Add heads and take exaggeration off the face. Too human? Take heads away and say that the head is too large for the body.

**Details that give life.** Eyes with white showing on both sides and eyelids with thickness. Hair in big locks, matte, with a few loose strands at the edge. Skin with texture and warmer colour on nose, cheeks and ears: on dark skin, a deep red-orange. Under the eyes the skin is only a little cooler than around it, never darker, or the face looks bruised. A beard is a soft matte tint over the skin, not strand by strand. Hands a little large and simple. Age in a drawing: drooping eyelids, larger ears and nose, a few deep folds.

**Clothes with a story.** A fabric you can recognize, a pattern, a seam, wear where the hand holds. One identity piece that appears in every video and carries the only strong colour. The rest stays more muted.

**In the main image.** Neutral expression, empty hands, nothing drawn on the skin without a reason (a pen mark becomes a tattoo). The acting stays for the sheet and the video, where the character is free to cry, shout and jump.

**Full sheet.** On top, four whole-body views at the same scale: front, three-quarter, profile and back. Below, a row of eight faces: neutral, closed smile, laughing, sad, surprised, confused, angry and speaking. Plain grey background, no text or dividers. Whatever the character always wears or carries (a cap, glasses, a bag) is declared in all four views, profile and back included. The sheet is always generated from the approved image.

**The approved image becomes the truth.** If it came out different from the text and the person liked it, the character is now the one in the image. Describe what is in the image.

**Before asking for the ok, check aloud:** does it look like a film character or an AI face? Is the silhouette different from the rest of the cast? Did the exaggeration show? Is there texture in skin, fabric and hair? Empty hands, whole body, grey background?

## Rules

Different clothes or a different phase is another look, with another alias, such as @zoe_party. Do not mix two looks in the same scene. Saving under an alias that already exists replaces its approved images with the new ones: do it only to correct the same look. The earlier ones stay in the person's library at clickstudios.ai, where they can go back.

The angle sheet is a reference, never the first image of a video. Do not create a character identical to a real person or to a famous character.

The person's own picture (their face, a mascot already drawn) cannot be saved from the chat: `save_element` only takes images generated here, and a picture attached in the chat has no address the generator can open. Never invent an address. They send it once at clickstudios.ai, in My creations, Elements, New element, and give it an alias.

**Example** — @zoe, a 30-year-old presenter, short hair, yellow blazer. One image, one sheet, one 5-second test on the beach.

## Before spending credits

1. Call `list_models` for the right category and choose from what the catalog shows today. Never pick a model from memory. If a free generation is marked and fits, start with it.
2. Call `estimate_cost` with the final model and options. Tell the person, in one line, how many credits it will cost and how many they have. Generate only after a yes, and send the agreed amount in `max_credits` so the charge never passes what you said.
3. A video takes 1 to 3 minutes. Keep the id that `generate_video` returns, say that it is generating and call `get_generation` after about 60 seconds. If the connection drops, look at `list_generations` before asking again, so nothing is charged twice.
4. Show the result, say how many credits it spent and the balance (`get_balance`), and ask what to change. Fix one thing at a time and say the cost of each new attempt. A generation that fails returns its credits by itself.
5. If the Click Studios connection is not on, hand over the script and the request ready to use and explain that the connection is set up at clickstudios.ai.

Always answer in the person's language, in plain words. No technical terms such as prompt, model or resolution unless they use them first. Do not promise views or sales. Do not imitate a real person, brand or voice without permission.
