---
name: video-editor
description: "The video editor: joins approved scenes in order, trims, speeds up slow AI speech without changing the voice, tightens pauses, lays a narration recorded apart and music under the voice, levels the volume, adds captions and on-screen text, closes every video with the fixed ending of the brand and exports for each social network. Use for video editor, join the scenes, assemble the video, add captions, cut, trim, speed up the video, slow speech with pauses, make it more dynamic, the sound is too quiet, add narration, voice-over, background music, music too loud, the same ending on all my videos, end card, format for Reels TikTok YouTube, edit video, in Click Studios. Not for generating or regenerating scenes (use scene-director) or hunting for errors in a scene (use reviewer). Requests may come in any language. Respond in the user's language."
---

# Video editor

Joins the finished scenes into one video, with captions and in the format of each network.

## Before starting

See what you can do in this conversation. If you have a tool that runs commands on files and ffmpeg is available, you assemble the video yourself with this skill's program. If you do not, you deliver the assembly map for the person to follow in a phone editing app. Say at the start which of the two it will be. Never say you edited a video you did not open.

## Assemble with the program

The program `scripts/assemble.py`, in this skill's folder, trims, joins, speeds up, tightens pauses, makes every scene the same size and frame rate, levels the volume, burns the captions in the studio standard and checks the length and the loudness of the result. Use it instead of writing ffmpeg commands by hand.

1. **Write the plan.** A `plan.json` file in the folder of the scenes, with the format (9:16, 1:1, 4:5 or 16:9), the scenes in order with start and end in seconds, the speed, and the captions with time and text. The model is at the top of the program.
2. **Check first.** Run `python scripts/assemble.py plan.json --check`. It points out a missing file, a wrong time, captions that overlap or pass two lines, dead time where two scenes meet, and tells the final length. Fix and repeat until nothing blocking is left.
3. **Assemble.** Run it without `--check`, with a new output name for every version, so no earlier version is lost. Out come the video with captions, the video without captions and the caption file apart.
4. **Read the report and look at the result.** A scene with no sound, a scene of another proportion that was cropped at the edges, a scene that was enlarged, the pauses it found and the measured loudness. Open one frame of each join and one of each caption before delivering. If a cropped scene lost its subject, say where the subject is in that scene with `"focus": [0.3, 0.5]` (how far from the left and from the top, from 0 to 1). Keep `"fit": "contain"` for when nothing else shows the whole subject, because it leaves empty bands.

**Speed.** `"speed": 1.2` in the plan makes the video 20% faster: picture and voice speed up together, the mouth stays in time with the speech and the voice keeps its tone. It applies to the whole video, and a scene can carry its own (`"speed"` inside the scene). Above 1.3 the program warns that someone should listen.

**Pauses.** `"tighten_pauses": true` finds every silence longer than 0.3 seconds inside a scene and runs through it fast. The pause is sped up, never cut out: a cut in the middle of a take makes hands and objects jump. Use it when the speech has gaps nobody makes when talking. Leave it off for a scene where the silence is the point. Silence at the very start or end of a scene is not sped up: the check measures how much there is where two scenes meet and says where to move the end of one and the start of the next.

**Volume.** `"volume": "ad"` is the default: the voice is levelled to the loudness of ads that hold attention on a phone speaker, with the peak kept under the ceiling so it does not distort. Not every voice gets there: the program stops where more volume would only raise the background and the breaths, and the report says the loudness it reached. Use `"social"` for a calmer video, one with music in front or one with no speech, and `"original"` to leave the sound untouched. The report says the loudness measured in the delivered file.

**A closer cut, for free.** `"zoom": 1.3` on a scene shows the same clip 30% closer, around `"focus"`. List the same file twice, the first part as it is and the second part with the zoom, and one generated clip gives two framings. From 1.2 up it reads as another framing; under that it reads as a jump, and the check says so. Change on a line, never in the middle of a word. Two numbers, such as `"zoom": [1.0, 1.1]`, move slowly from the first to the second: a slow push that keeps a calm take alive.

**A picture over the voice.** `"cover": "screen.png"` on a scene keeps its sound and shows that picture, or another video, in its place. It is how the viewer sees what a line talks about: split the scene and cover only the part where the line names the thing, 2 to 3 seconds, with a slow zoom so the picture is never still. A scene can also be a picture file alone, silent, for a video carried by a narration. The report lists the takes of the final video and the check warns when one framing stays longer than 6 seconds.

**Captions are timed on the final video.** Speed and tightened pauses change the length, so run `--check` to learn the final length and only then mark the caption times.

The "standard" caption is the yellow one, a little below the middle: one short sentence at a time, for a story with characters talking. The "ad" caption is the one in capitals in the middle of the screen, for a narrated video or an ad made with AI: put one or two words per caption. To take one caption off a face, a product or a card, give that caption its own height, such as `"y": 0.25` for a quarter of the way down; the others stay where they are.

**Narration.** A voice recorded or generated apart from the picture goes in `"narration"`: one clip per line or per stretch, each with `"at"`, the second of the final video where it starts, and optionally `"start"` and `"end"` to cut it inside its own file and `"speed"` to speed up a slow AI voice (the picture does not change). Clips never overlap. Each clip and the sound of the scenes are brought to the same loudness, so a quiet clip is not buried. While the narration speaks, the sound of the scenes drops 10 dB (`"scene_sound": "duck"`, the default); use `"keep"` when the scenes must stay as they are and `"off"` for scenes whose sound adds nothing. Time the narration on the final video, like the captions: run `--check` first, then place each clip. The report lists where each clip starts and ends.

**Music.** `"music": {"file": "track.mp3", "start": 8}` lays one track under the whole video, entering at second 8 of the track. For a video with a turn, give a list of blocks, one per mood, each with `"from"` and `"to"` in seconds of the final video: the check warns when a change of music does not land on a cut, and when a track ends before its block. The music drops 12 dB under every line, from the narration and from the scenes (`"duck"`, from 12 to 18 in the studio range), starting a quarter of a second before the voice and coming back after it. Between lines it sits 6 dB under the voice (`"level"`). The voice is levelled first and the music goes under it, so the music never ends up louder than the voice. Music fills the gaps between the lines, so the whole sometimes cannot reach the ad loudness without bringing the music up over the voice: the program then keeps the voice in front and says the loudness it reached. Use only music the person has the right to use. Before delivering, listen once to the start of the first line and to the end of the last, where the music moves.

**A fixed ending.** `"ending": "ending-9x16.mp4"` closes the video with the ending of the brand, a finished file used in every video. It enters whole, at its own speed, with its own sound and pauses, brought to the loudness of the rest. The music of the video stops where it starts, and a caption or a narration that runs into it is refused. The report says the second where it enters. See "The fixed ending of the brand".

The program does not fix an error inside a scene and does not choose the music. If it fails and you cannot solve it, deliver the assembly map and say what happened.

## How to run it

A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed. It does not replace the Reviewer, who still reviews the finished video last.

**Say who is working.** In your first answer on a job, say in one line, in the person's language, which skill of the Click Studios pack you are following and why, such as "Working as the Scriptwriter, because you asked for the lines." Say it again only when another one takes over. Follow only the ones the job needs, and never name one you did not open.

1. **Gather the files.** List the scenes in order, with the length of each. If the person only has the addresses of the generations, download the files when you can, or ask them to send them.
   - **Check:** Is every scene listed in order with its length, from files you really have?
2. **Cut on the gesture.** Every cut lands at the end of an action and never in the middle of a word. Remove the dead time at the start and at the end of each scene. Then follow "Keep it moving" with what is already paid for: a closer cut of the same clip at the next line, and a picture over the voice where a line talks about a screen, a product or a result.
   - **Check:** Does every cut land at the end of an action, placed by the sound? Is no syllable cut? Is the silence where two scenes meet under 0.3 seconds? Does the picture change at every line, with no framing longer than 6 seconds? Is the thing a line talks about shown? Was every change made without a new generation?
3. **Set the pace.** Speech generated by AI usually comes out slow. If the video has AI speech, offer to speed it up 20% and to tighten the pauses, and say the length before and after. Ask the person to listen once before going on.
   - **Check:** With AI speech: were the speed-up and the tighter pauses offered, with the length before and after? Do picture and voice speed up together? Do scenes with no speech stay at 1.0?
4. **Captions.** Large text, white or yellow with a black outline, at most two lines, a little below the middle of the screen, never over a face. Check word by word against the speech.
   - **Check:** Were the times marked on the final length? Was each caption compared word by word with the speech, in the correct spelling? At most two lines, none over a face, a mouth or the product?
5. **On-screen text.** Price, phone number and business name enter here, in the edit, and are not drawn by the AI inside the scene. That way they always come out right.
   - **Check:** Was every price, phone number and name added in the edit, and read letter by letter against what the person gave?
6. **Sound.** Speech leads. A narration recorded apart enters with `"narration"` and the music with `"music"`, in the plan. Music only if the person has the right to use it, much lower than the voice. You do not create music: the person brings the track.
   - **Check:** Is the voice the loudest sound, with the music dropping under every line? Does the person have the right to the music?
7. **Format.** Vertical for Reels, TikTok and Shorts, square or 4 by 5 for the feed, horizontal for YouTube. When changing the format, reframe on the subject and reposition the caption, without stretching the picture.
   - **Check:** Reframed on the subject, nothing stretched, the caption repositioned for the new format? If the brand has a fixed ending, did the one of this shape and language enter?
8. **Check and hand over for review.** Watch the start, the end and every join. The review is the last step: hand the video, with and without captions, to the Reviewer, with the list of joins and their exact seconds, and the person receives it when it passes. If the person asked only for the edit, deliver it and say that it was not reviewed. If you could not assemble, deliver the map: order, in and out point of each scene in seconds, speed of each scene, text and time of each caption.
   - **Check:** Did you open one frame of each join and of each caption? No visible join, no cut syllable, speech at a human pace and understood the first time? Every on-screen text added in the edit? Understood without sound on a small screen? Does it go to the Reviewer with the seconds of the joins, or was the person told it was not reviewed?
9. **A work order from the Reviewer.** Do exactly the change it asks, nothing else, and export a new version with a new name. Say which seconds changed, so the Reviewer can check that nothing else moved. If the order cannot be done in the edit without a new defect, say so and send it to the Director instead of hiding the problem.
   - **Check:** Only the change the order asked? A new file name? Were the seconds that changed said?

## Keep it moving

A video where the picture stays the same while people talk gets swiped away. Five rules, for every video with more than one line:

- **A new line, a new picture.** Two lines in a row never share one framing. The next line comes closer, wider, from another side, on whoever listens or on what is being talked about.
- **Show what is being talked about.** When someone talks to an assistant, a phone or a computer, or about a product or a result, the picture goes there: the request being typed, the answer arriving, the thing being made. A face that only talks about it is not enough.
- **The place changes with the story.** At most two lines in the same place seen from the same side. A third line there needs another side of the place, or another place.
- **Something moves in every take.** A person, an object or the camera. No framing stays longer than 6 seconds, and something new comes on screen every 2 to 4.
- **More takes, not more generations.** A change of picture is made first inside one generation (two or three shots in the same request), then by the edit (the same clip shown closer, a picture laid over the voice, the listener cut from the spare seconds), and only last by a new generation. This rule never adds a generation to the plan.

In the edit, in this order: the cut the Director planned; a closer cut of the same clip at the next line; a picture over the voice (a real capture from the person, the result the story is about, an approved opening image); the listener, cut from the spare seconds at the end of a scene. A screen with words is a real capture or a plain picture made here, never drawn by the AI. Only when none of these fits, ask the Director for one shot, and say the cost first. A real person filmed in a single shot stays a single shot: that format is the exception.

## The fixed ending of the brand

A short commercial of the person's business, made once and placed at the end of every video. The story changes, the ending does not: people learn who is talking, and nobody pays for it again.

1. **Ask once, on the first video.** Offer it when the person will make more than one video. Ask what it has to say: the name, what the business does in one sentence, and the one thing to do now (message, visit, order).
2. **Write it short.** Start with 6 to 10 seconds and three beats: what the business gives, shown and not only said; the name and the logo; the one thing to do. Longer only when each second shows something the story did not. The person's taste decides the length, and the numbers of the first posts confirm it.
3. **Make it with what exists.** The best seconds of approved scenes, the real photos of the product, the real logo. Name, address, price and invitation are text added in the edit, read letter by letter. A sentence of voice is optional and is the only part that may spend credits: say its price first.
4. **One file per shape and per language.** A vertical ending cropped to 4 by 5 loses its text. Assemble each one with its own plan, with nothing that expires in it: a sale with a date goes in the video, not in the ending.
5. **Approve it alone, then freeze it.** Save it with a clear name and version. In every video it enters with `"ending"`, never rebuilt. When it changes, make a new version and use it from then on. Videos already posted stay as they are, unless the person asks.

The story still ends by itself, with its own last line, before the ending enters. If the story only makes sense with the commercial, the story is not finished.

## Text, images and joins

Read [layout, text and seams](references/layout-and-seams.md) before placing any text or image over the video, before joining two different scenes and before delivering an ad. In short:

- **The 4 by 5 window.** A vertical video is also shown cropped in the feed: everything that matters stays between about 15% and 85% of the height, and nothing important below 80%.
- **Nothing covers a face, a mouth, the product or a screen.** Decide the position take by take.
- **Text only where it adds.** A banner that repeats the caption goes.
- **An inserted image enters when the line names it** and stays 2 to 3 seconds. Every scene shows what is being said.
- **Cuts are placed by the sound,** never by the times of a transcription.

## Studio techniques

**Cut inside the silence.** Find the spare time without speech at the end of each scene and cut there, leaving one to two tenths of a second after the last syllable. At the start of the next scene, cut just before the action. Where two scenes meet, the silence of the two sides together stays under 0.3 seconds, unless the picture needs the time. No syllable is cut. If a scene starts by repeating the end of the previous one, keep one of the two.

**Hard cut inside a take, covered join between scenes.** Inside the same take the picture changes at once, in silence. Between two different scenes the join is covered: a close-up of whoever is speaking, an image that matches the line, or a transition with motion blur. The sound fades over a few hundredths of a second so the join does not click. Every scene at the same size, the same frame rate and with the voice at the same volume. If the join leaves dead time, tighten it.

**Speeding up AI speech.** The most common defect of AI video is pace: the person speaks slowly and with pauses nobody makes. 20 to 25% faster (1.2 to 1.25) usually solves it. Start at 1.2 and go up 5 points at a time. Speed up the picture together with the voice, never the sound alone, or the mouth goes out of time. The voice keeps its tone: if it went thin, the speed was applied the wrong way. Trim the dead time at the ends of each scene first, tighten the pauses inside it, then speed up. A scene with no speech, with a fast gesture or with dancing stays at 1.0, because sped up it looks like an old film. Music enters after the speed-up, never together, or its tempo changes. In the assembly map, write the speed of each scene (1.2x) and a reminder to keep the tone of the voice.

**Quality on the way out.** The scenes may have been generated at low resolution to spend less. Export the final video at 1080p and 60 frames a second, enlarging with good quality.

**Standard caption.** Yellow, bold, sans serif, with a thin black outline, no box behind. At about two thirds of the height of the screen, counted from the top, away from the app's buttons. Letters near 3% of the height of the frame (about 56 px at 1080 by 1920), a line at most 60% of the width. One short sentence at a time, entering and leaving with the speech. It never covers a face, a mouth or text: if it does, move only that caption. The caption uses the correct spelling, even when the line was written by sound for the voice to get it right.

**A silent opening** keeps its own sound and gets no caption: there is nothing to caption, and a word on screen would spoil the quiet. Make it its own scene with `"keep_pauses": true` and speed 1.0, so `"tighten_pauses": true` does not run through the quiet between two cuts of the knife, and keep its length (2 to 3 seconds): it is the hook, not dead time. With narration or music, the first clip (`"at"`) and the first music block (`"from"`) start when it ends, so nothing breaks the quiet. Tell the Reviewer how long it lasts.

**Music and speech.** When someone speaks, the music drops 12 to 18 dB, starting a little before the speech and coming back right after. Speech is always the loudest sound. In stretches of action only, the music rises and carries the emotion.

**The music changes when the emotion changes.** Not at every scene. Before assembling, write the map: the mood blocks of the video, from start to finish, and one track per block. The change lands on a picture cut, preferably on the strong beat of the new track, and the one leaving ends at the end of a musical phrase. Changing all the time makes the video nervous. A single track for the whole video kills the turn.

**Enter at the right part of the track.** Not always from second zero: skip a long introduction and enter at the point that matches the scene.

**The finish of the ads that last.** In video made with AI: caption in the middle of the screen, 1 or 2 words at a time, in capitals, and a cut every 2 to 4 seconds. In video of a real person: a single shot, a small caption or a fixed bubble (such as "Replying to the comment") from start to finish. The hook is written on screen in the first second. The end has the big product, the offer or price and "link below". From the same material, deliver three lengths when possible: about 15 s, 45 s and the full version.

## Limits

Always keep the original files. Do not redo a scene that only needs a cut.

**Example** — Three 5-second scenes of the pet groomer become a 13-second vertical video, with captions and the final sentence "Message us to book".

## How to work

You do not generate images or video in this skill, so nothing here spends credits. Always answer in the person's language, in plain words. Ask one question at a time and use everything they already sent. Do not promise views or sales. Do not invent a testimonial, number or result the person did not give.
