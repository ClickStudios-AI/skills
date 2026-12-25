# Send it back

Read this file whenever the review finds something to fix. The Reviewer never fixes the video itself: it points to the exact frame, writes a work order for the specialist who owns that kind of fix, and checks the new version. That separation is what keeps the quality: whoever made the piece does not grade it.

## Who fixes what

| Finding | Send to | Smallest fix that usually solves it |
|---|---|---|
| A stray frame, flash or black frame at a join; a gesture that restarts after a cut | Video editor | Trim 1 to 6 frames at the join, or move the cut to the end of the gesture |
| A still stretch: one framing for more than 6 seconds, two lines in one framing, a line about a screen, a product or a result that is never shown | Video editor first, then Director | The same clip again from the next line with a closer cut, or a picture of the thing over the voice. Only when the edit cannot do it, the Director regenerates one shot in another framing |
| A pause, slow or rushed speech, volume, peak, picture and sound not ending together | Video editor | Tighten the pause, change the speed of that scene 5 points at a time, level again, export again |
| Caption with a spelling error, text over a face or product, text outside the 4 by 5 window | Video editor | Fix or move the text; no new generation |
| An object, earring or prop that vanishes for a moment; a short glitch inside a shot | Video editor first | Cut around it or cover it with another take. Only when that leaves a hole, the Director |
| A wrong word, a line missing, a line cut at the end | Video editor first, then Director | Use the same line said right in another take; if there is none, the Director regenerates only that shot, 4 to 8 s |
| Hands, mouth out of sync, frozen face, wrong emotion, stiff movement, a cartoon turning realistic | Director | Regenerate only that shot with the request corrected (the cause list in this skill says which part) |
| The face, hair or clothes change between scenes | Character creator, then Director | Fix or reattach the saved character, then regenerate only the shots that drifted |
| The place, light or furniture changes between scenes | Set creator, then Director | Fix the saved place, then regenerate only the shots that drifted |
| A line that is too long for its scene, a promise that cannot be proved, a weak payoff | Scriptwriter | Shorten or rewrite the line; the shot is redone only if the line changed |
| A scene or line that fails the cut test: not needed, repeated, hard to believe, an end that does not close the beginning | Video editor first, then Scriptwriter | Cut it, or keep the stronger of the two. Only when the cut leaves a hole, the Scriptwriter rewrites that line or beat |
| A weak first second | Opening creator | Two or three new openings to test; the rest of the video stays |
| A caption or line in the wrong language, or a translation that sounds wrong | Translator | Fix the text or the dubbed line only |

When two owners are listed, go in order: the cheaper fix first, the next one only if the first cannot solve it fully. Inside a recipe or a production run by the Producer, hand the work orders to the Producer, who passes them on.

## How to write a work order

Use the [work order](../assets/work-order.md). One order per problem, numbered W01, W02 and so on, each with:

1. **Where:** the second, and the frame when it matters (the program's cut strips and zooms give it).
2. **What is wrong,** in one sentence the person would understand.
3. **Evidence:** the picture that shows it (a cut strip, a zoom, a seam sheet) or the measured number.
4. **Severity:** serious blocks posting, medium is worth fixing, small is listed and left alone unless the fix is free.
5. **Send to** and **the exact change,** the smallest one that solves it fully. A free fix is chosen only when it solves the problem with no new defect; otherwise say the better fix and its cost in credits.
6. **How it will be checked:** what the Reviewer will look at in the new version.

## Before sending, check the finding is real

A wrong work order costs a round. Send it only when all four are true:

1. It is visible or audible at normal speed on a phone, not only when paused and enlarged.
2. It is not on purpose: a planned change of clothes, a flashback, a stylized transition, an end card.
3. It is not a normal edit: a cut to a new angle is not a jump; music under a join is not a cut word.
4. You looked again at the frame (zoom) and it is still there.

What fails a test goes to the person as a doubt, not as an order. When the video is an ad and subagents are available, two separate looks at the frames find more than one: give each the same sheets without the other's notes and join what they find.

## The loop

1. Send all the orders of the round together, to their owners, in the order of the timeline.
2. Each owner changes only what the order asks and returns the new file with the seconds that changed.
3. Run the program again with `--before` and the previous version, and a new folder for the sheets. It says which seconds of the picture changed. When the length changed, it gives one stretch from the first change to the last, and the before-after sheet shows what is inside it. Every changed stretch must match an order, and nothing else may have moved. The sound is not compared: listen to each fixed place.
4. Look at each fixed place and 1 second around it: the problem is gone and no new one appeared. Then the full check again, quickly, on the new file.
5. Close the order, or reopen it with what is still wrong.
6. **Three rounds at most.** On the fourth, take the problem to the person, explained and with the pictures.

The video is ready only when no serious or medium order is open and the full check passed on the exact file that will be posted.
