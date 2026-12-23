# Generation rules that avoid redoing

Read this file before writing the request of a scene with speech, a scene with a product or object in hand, or any scene of an ad. Every rule here replaced a scene that had to be generated twice.

## Contents

- Settings
- Pilot and retakes
- The request, block by block
- Lines
- Timing inside a scene
- Voice
- Characters and the fixed set
- Faithful objects
- When the generator refuses
- Checklist before sending
- After each scene

## Settings

- **Set the resolution explicitly, at the lowest one that looks good.** Tests and drafts use the lowest one the model offers, and a test clip is 5 seconds or less. The default of a model is often higher and costs more than double. The final video is enlarged in the edit. The exception is a human presenter's face in a wide shot, which looks bad when enlarged: generate that one higher and say the cost first.
- One result per request. Generate another take only of what came out wrong.
- A scene that starts from a finished frame and has no speech can use a cheaper, faster model. A scene with speech in sync with the mouth needs the model that generates voice and picture together. Choose from the catalog of the day and say why.
- Check that every reference named in the request is attached, in the same order. If one is missing, stop.
- A reference is an address the generator can open, or a saved alias. An alias is only replaced in a video request, with a model that lists reference images in the catalog and with no opening image in the same request. In an image request, and when animating from an opening image, send the addresses of the approved images and write no alias. A photo only attached in the chat has no address: the person sends it once at clickstudios.ai (My creations, Elements, New element).

## Pilot and retakes

- Generate the first scene and check it before the others. In a batch of videos, one whole video is finished before the rest is generated.
- Redo **only the shot** that failed, as a short clip of 4 to 8 seconds, never the whole scene.
- At most **two retakes per line.** After that, change the word or cut it.
- A technical failure is sent again as it is. A refusal by the filter of a harmless scene is usually a matter of vocabulary: change the word without changing the scene or the line. At most three attempts per scene; then say so and propose another way.

## The request, block by block

Blocks in English, always in the same order: style, references, voices, goal, positions, continuity, shots, look, camera and performance, sound, technical exclusions, what must stay consistent. The less detail, the more the generator guesses: every shot says setting, light, action and expression.

- **One generation is a whole exchange** when the model allows longer scenes: 3 to 5 shots, one line per shot, the speaker's face in frame. Never end in the middle of an exchange. The first shot repeats the end of the previous scene.
- **Fixed count of objects** in the continuity block ("ONE tablet, in her right hand in shots 1 to 3"). An object is visible before it is used. In the wide shot, say what is **not** on the table.
- **Physical emotion plus a failure condition:** "IF ANYONE LAUGHS WHILE THE TESTIMONIAL IS READ, THE SHOT IS WRONG."
- **Face, motion and hands in every request:** if a voice plays over a still mouth, the shot is wrong; an action for the hands in every reaction shot; five fingers, one object per hand; a phone seen only from the back; a screen always lit, showing the attached image.
- **A shot where nobody on screen speaks says so.** When the voice is a narrator's, or the shot is silent, write that every character keeps the lips closed from start to finish, with closed-mouth expressions only. A mouth that moves under someone else's voice looks like bad dubbing.
- **Several people at one table get a seating line:** each one's fixed place, by side and by order, and the sentence that each appears exactly once, never doubled, never left out, never swapped for someone else. Without it the table is reshuffled at every shot.
- **A held pose still breathes and blinks.** Write it. Write movement with a stop in it (the hand stops in the middle of the gesture and stays there), not an even glide.
- **A saved character leaks onto every screen.** When the scene has a poster, a billboard, a TV or a phone showing something, describe what is on it and add that nobody from the video appears there.
- **Hand gestures:** open palm, a sweeping hand, a thumbs up, a pointing finger or holding an object. Do not ask for counting on the fingers: it comes out as a rude gesture.
- **Negation invokes.** Describe what you want; exclusions are only technical.
- **No generated music and no on-screen text** in the request. Price, names and numbers enter in the edit.
- A presenter at a counter is generated as a single shot with a locked camera in the framing of the opening image. Cuts inside the generation make the set jump.

## Lines

- The line goes exact, on its own row, tagged with who speaks and the language it is heard in.
- **Nothing else in quotes anywhere in the request.** Whatever looks like a line, the generator speaks.
- Do not repeat the line in the sound block and do not describe it ("she reads the testimonial"): the generator invents the words.
- **One line said to two people is two lines,** with the head turn written between them. In a single breath the character says one person's name while looking at the other.
- **An interruption starts before the previous word ends.** Say in the sound block who cuts in on whom, without repeating the lines, or the second speaker waits politely.
- A line heard with no face showing (a voice on the phone, a narrator, a line that runs over a cut) is declared as such. Otherwise every line shows who says it.
- Say the language of the speech and its country variety once, and that each line is said in one breath.
- Ask for the same fast pace on every line, near 3 words a second. Closing lines tend to come out slower.

## Timing inside a scene

A short line 2 seconds. A testimonial read aloud 5 to 7. A reaction 2 to 3.5. A wide shot 4 to 5. The last shot has a **tail of 2 seconds** with the line finished and the faces still moving. Whole seconds, consecutive, adding up to the length asked for.

## Voice

- **Describe prosody, not timbre:** where the pitch climbs and falls inside a sentence, where the volume swells, which word stretches. Close with "never flat, never even, never recited, never robotic". Never calm, measured, even or neutral.
- **The same voice from start to finish.** Use the same voice paragraph in every request. When the model lists reference audio in the catalog, also send one voice sample in every scene: a sound file at an address the generator can open, of the kind and length the catalog states. A voice clip generated here has such an address; a piece cut out of a video on a computer does not. Approve the sample by ear before using it.
- **Mouth and sound only match in the clip's own sound.** Never lay a separately generated voice file over a generated scene.
- **A voice generated apart from the picture** (narration) uses the best voice model the catalog has, with the cost said first. Record one sentence, get the yes to that voice, and only then record the rest. A cheap voice is heard at once, and using one as a reference spoils everything made from it.
- When the format has a character voice, ask for expression: a shout, mockery, despair, a stretched vowel.

## Characters and the fixed set

- Whoever appears in more than one scene gets a whole-body image and a sheet, saved under an alias. Whoever appears once is described in the request. A character that changes state gets one alias per state.
- **A cast of opposites on at least three axes** (hair, height, colour of clothes, way of speaking), so the generator does not merge two people.
- The sheet is generated with the approved image attached, and the identity is described from the image that came out, not from the first request.
- **Fixed set:** an empty image with no people, saved under an alias. The wide shots at the start and at the end use the same camera. Positions are anchored to the frame ("in the LEFT armchair of the frame"), never to another person.
- A real person who sells: whenever possible, their real video inside a phone or a laptop in the scene. When their image is generated, approve the still image first, wide shot, and only then animate.
- A real person on a screen in the scene is a still photo while someone else speaks. If the mouth moved, freeze it in the edit instead of generating again.

## Faithful objects

- An object with a specific cover or label only comes out right when **the opening image already holds the object**, made from its reference. Asked for in text only, a guide becomes a book and turns upside down.
- Describe the material when it must behave: thick, fully opaque card that never turns transparent; a spiral binding that turns like a door; a glued paperback with no spiral.
- An object's reference goes only in the scenes that use it. In the others it makes the object appear by itself.
- One opening image per item and one scene per item is more stable than making an item enter the frame.
- When a hand lifts something to show it, say how high, or it sinks into the caption area.
- Turning a cover comes out clean about one time in three: plan for it, or replace a dark screen in the edit while the object is still.

## When the generator refuses

Some refusals are right: the face or voice of a real person who did not agree, a child in a risky situation, real violence, another company's brand. Those are answered by changing the scene, never by looking for words that pass. The lines below are for a harmless scene that tripped on a word. Reword once; if it is refused again, tell the person.

- An invented presenter read as a real person: describe the kind of footage and the look of the character, and leave out words such as real person or photograph, and an age next to a nationality.
- **The filter reads words, not intention, and reads them after a "no" as well.** Asking for no photorealism, no live action and no real people trips it just like asking for them: say what the scene is instead (stylized animation from start to finish). A framed portrait on a wall does the same: ask for framed pictures.
- A child next to an adult: standing beside, never held, on a lap or hugged.
- An argument or a strong emotion read as violence: avoid scream, punch, slam, fury, rage, and describe the body instead.

## Checklist before sending

- Style at the top and the format stated.
- Only aliases that exist; references in the same order; none missing.
- Every voice by prosody.
- Every line exact, tagged, one per shot, nothing else in quotes.
- Whole seconds; the same number of shots in every block that counts them.
- Starts where the previous scene stopped, ends on a complete exchange, tail of 2 seconds.
- Background described; fixed count of objects; positions anchored to the frame.
- Face, motion and hands; physical emotion and its failure condition.
- Lips closed wherever nobody on screen speaks; a seating line for a shared table; every screen in the scene described.
- No filter word. No music, no on-screen text.
- Hard words in a spelling that was tested.
- Resolution set, one result, cost estimated and noted.

## After each scene

- Was every line said right? Where a transcription is possible, the Reviewer's program checks it; listen to any word it is unsure of.
- Face equal to the sheet? Mouth following the speech, and still under a narrator? Nobody frozen?
- No object changed shape or count? Hands correct? The right mood?
- A tail of 2 seconds and no line cut?
