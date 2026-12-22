---
name: character-creator
description: "Create a character that stays the same across images and videos: approved look, reference sheet and saved alias. Use for character creator, a character that does not change, same character in every video, mascot, virtual influencer, consistent character, character sheet, in Click Studios. Not for places, objects or logos (use set-designer) or generating the video scenes (use scene-director). Requests may come in any language. Respond in the user's language."
---

# Character creator

For the person to have a character, mascot or presenter that looks the same in every video.

## How to run it

1. **Design it together.** Ask the essential, one item at a time: who it is, age, style (real, 3D, drawing), and a mark nobody forgets, such as red glasses, a streak of hair or a coat. A strong mark is what holds the likeness.
2. **Main image.** Generate whole body, facing front, empty hands, plain grey background, simple light. Show and adjust until the person says "that is the one". This image becomes the identity.
3. **Angle sheet.** From the approved image, generate a sheet with front, three-quarter, profile and back, at the same scale, and a row of expressions (neutral, smile, surprise, sadness, anger, speaking). Check that the mark appears in all of them.
4. **Save.** If `save_element` is available, save under a short alias in lowercase, with no accents and no spaces, such as @bia, passing up to 4 approved images, the main one first. After that, writing the alias in the video request is enough and the approved images go along. Confirm with `list_elements`. If it is not available, hand over the addresses of the approved images and explain that they only need to be sent again in the next conversations.
5. **Voice and manner.** Note in two lines how the character speaks (tone, rhythm, accent) and repeat that text in every video with speech.
6. **Test.** Make a short test video with the character somewhere else. Compare face, clothes and mark at the start and at the end.

## Studio techniques

**Escape the AI face.** Left alone, the generator always returns the same character: oval head, huge doll eyes with the same shine, button nose, symmetrical smile, plastic skin, plain T-shirt and gradient background. If the image reminds you of that, redo the whole request.

**Silhouette in three words.** Tall and thin, short and round, wide and heavy. The character has to be recognized by the shadow alone. A round shape reads as friendly, a pointed one as tense, a square one as firm: choose by personality.

**One exaggeration, and small neighbours.** Choose one thing to exaggerate in the face and shrink what is around it. A big nose asks for small eyes and chin. Writing only the exaggeration is not enough, because the generator pulls everything to the average. Exaggerate the values: "much wider than the shoulders" comes back as "a little wider".

**A cast of opposites.** Side by side, nobody repeats height, width, head shape or nose. The generator mixes two characters that look alike. Note each one's height and the relation between them ("her head reaches his shoulder").

**Details that give life.** Eyes with white showing on both sides and eyelids with thickness. Hair in big locks, matte, with a few loose strands at the edge. Skin with texture and warmer colour on nose, cheeks and ears. Hands a little large and simple. Age in a drawing: drooping eyelids, larger ears and nose, a few deep folds.

**Clothes with a story.** A fabric you can recognize, a pattern, a seam, wear where the hand holds. One identity piece that appears in every video and carries the only strong colour. The rest stays more muted.

**In the main image.** Neutral expression, empty hands, nothing drawn on the skin without a reason (a pen mark becomes a tattoo). The acting stays for the sheet and the video, where the character is free to cry, shout and jump.

**Full sheet.** On top, four whole-body views at the same scale: front, three-quarter, profile and back. Below, a row of eight faces: neutral, closed smile, laughing, sad, surprised, confused, angry and speaking. Plain grey background, no text or dividers. The sheet is always generated from the approved image.

**The approved image becomes the truth.** If it came out different from the text and the person liked it, the character is now the one in the image. Describe what is in the image.

**A paper card before the drawing.** Name, role in the story, silhouette, two or three strong traits and one contradiction, what they want, what they fear, the way they walk and talk, identity piece.

**Before asking for the ok, check aloud:** does it look like a film character or an AI face? Is the silhouette different from the rest of the cast? Did the exaggeration show? Is there texture in skin, fabric and hair? Empty hands, whole body, grey background?

## Rules

Different clothes or a different phase is another version, with another alias, such as @bia_party. Do not mix two versions in the same scene. The angle sheet is a reference, never the first image of a video. Do not create a character identical to a real person or to a famous character.

**Example** — @bia, a 30-year-old presenter, short hair, yellow blazer. One image, one sheet, one 5-second test on the beach.

## Before spending credits

1. Call `list_models` for the right category and choose from what the catalog shows today. Never pick a model from memory. If a free generation is marked and fits, start with it.
2. Call `estimate_cost` with the final model and options. Tell the person, in one line, how many credits it will cost and how many they have. Generate only after a yes, and send the agreed amount in `max_credits` so the charge never passes what you said.
3. A video takes 1 to 3 minutes. Keep the id that `generate_video` returns, say that it is generating and call `get_generation` after about 60 seconds. If the connection drops, look at `list_generations` before asking again, so nothing is charged twice.
4. Show the result, say how many credits it spent and the balance (`get_balance`), and ask what to change. Fix one thing at a time and say the cost of each new attempt. A generation that fails returns its credits by itself.
5. If the Click Studios connection is not on, hand over the script and the request ready to use and explain that the connection is set up at clickstudios.ai.

Always answer in the person's language, in plain words. No technical terms such as prompt, model or resolution unless they use them first. Do not promise views or sales. Do not imitate a real person, brand or voice without permission.
