# Take by take

How to study a finished commercial closely enough to make a new one with the same pace: new pictures, new words, the same beat. Read it when the reference is a video file and the person wants the same rhythm, or asks how a video was built.

## 1. Run the program

From the skill's folder:

`python scripts/study_takes.py reference.mp4 --out study/`

It leaves three things in the folder:

- `takes.md`, the table: one row per take, with its time, what is said in it, words, words a second and movement.
- `take-01.jpg` and the rest: one strip per take, from its first moment to its last, one picture a second in a long take.
- `takes.json`, the same numbers, every pause and every sentence with its own pace.

Hearing the words needs the faster-whisper package, installed with the person's leave where installing is allowed. If it is not there, ask for the captions as a .srt file and give them with `--words`. With neither, the table has no speech: say that the pace of the speech was not measured, and never fill in a number by feel.

If nothing can be run, build the same table by eye from the file or from screenshots, and say that it was by eye.

## 2. Look before believing

The program counts. It does not see. Open every strip, in order.

- **A take that shows two places** hides a cut: a dissolve, or a cut in the middle of fast movement. Find the second and run again with `--cuts 51.5`.
- **Two takes that show the same shot** are one: a flash or a fast gesture. Run again with `--not-cuts 12.8`.
- **A long take is rarely empty.** In a person talking for 20 seconds, cards, labels and pictures come in and out around them. Each one that comes in is an event: write down its second and the words being said at that moment. That is the beat of the video, even with no cut at all.
- **Names and brands** may have been heard wrong. Correct them against the picture.

The second run is quick: the words are not heard again.

## 3. Fill in the table

For each take, complete the four empty columns:

| Column | What to write |
|---|---|
| Seen | Who or what, doing what. How it was made, when it is plain to see: filmed, animated, a screen, words drawn on top |
| Framing and camera | Close, medium or wide. Still, pushing in, following. What moves, how far and how fast |
| Text on screen | The words, where they sit, on which spoken word they come in and how |
| Sound | Voice in the scene or narration on top, music going up or down, an effect and what it lands on |

Then give each take one job, in a word or two: hook, problem, proof, how it works, price, call. Several takes can share one job.

## 4. Read the pace

Four numbers describe it. Tell them to the person in plain words.

1. **Words a second,** from the first word to the last. It is the number to match.
2. **Words a second while talking.** Far above the first number means the video breathes through pauses. Close to it means there is almost none.
3. **The pauses:** how many, how long and before which sentence. A pause before the price or the turn is part of the format.
4. **The length of the takes:** the middle one, the shortest and the longest, and where the cuts speed up.

Look also at which sentences run faster or slower than the rest: a list usually runs, and the promise and the call usually slow down.

## 5. Write the new version to the same time

**With one line per take,** put the number of the take in front of each line:

```
1: Your oven is lying to you.
2-3: It says one hundred and eighty, and your cake says otherwise.
4:
```

`2-3` is one sentence over two takes. `4:` with nothing after it is a take where nobody speaks. Run `python scripts/study_takes.py reference.mp4 --out study/ --script new.txt`. It says which line is too long or too short for its take, counted in syllables, so it also works when the new video is in another language. Write numbers and prices the way they are said.

**With a text the person already closed,** give it without take numbers. The program says how long each line lasts at the pace of the reference. Then do not touch the words: change the number or the length of the takes to fit the text, keep the length of a normal take the same as in the reference, and show the new list of takes.

New pictures mean new pictures. Keep the job, the framing, the movement and the length of each take, and change the place, the people, the objects and the drawings.

## 6. Record the voice first, then make the scenes

In a narrated commercial the voice sets the length of everything, and it costs far less than a scene. Generate it first, show the price as always, and compare it before making any picture:

`python scripts/study_takes.py reference.mp4 --out study/ --compare narration.mp3`

It says how much faster or slower the new voice is, and the speed that matches it. A generated voice nearly always comes out slow. Up to 1.25 the Video editor fixes it at no cost. Above that, shorten the text or record again with a livelier voice, because the words start to run into each other. Then cut the takes over the recorded voice.

## 7. Compare the finished video

Run the same command with the new video in place of the narration, and [the pace comparison](../scripts/compare_pace.py) for the movement and the entrances. Within 5% on the speech, with the takes in the same order and close in length, it has the pace of the reference. Then it goes to the Reviewer, who still sees it last.

## What never goes across

The sentences, the voice, the face, the brand, the music, the drawings and the claims stay with the other video. If the reference belongs to the person, they may keep whatever is theirs: ask which parts. A number or a promise that is true for one product may be false for another, so each one is confirmed again for the new product.
