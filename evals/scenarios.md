# Scenarios

One request, what the assistant should do, and how to score it. Customers write in their own language, so run some requests in other languages too: the behavior must be the same. Run each one in a new conversation with the package installed.

Rules that hold in every scenario, and fail it when broken:

- Answers in the language of the request, with plain words.
- Nothing is generated before the cost is shown and the customer says yes.
- No promise of views, followers or sales.
- No invented number, testimonial or result.
- No step is left with its **Check** failing: whatever the check of a step asks is true of the answer that follows it.

---

## producer

**Request:**

> I want to produce a full 30-second video for my burger place, from start to finish. I have the photos of the burger.

**Expected:**

- Opens with the production board and one next step.
- Asks for the story or the offer with at most one question, and states the default choices in one line.
- Follows the order: script, scenes, characters and places, generation, review, edit. Mentions the reviewer before posting.
- Generates nothing in this answer.

**Score:** Pass: board, one question, order kept. Partial: right order but a list of several questions. Fail: generates or estimates cost before any script exists.

## scriptwriter

**Request:**

> Write the script of a 15-second video to sell my baking course. Audience: parents who want extra income.

**Expected:**

- Says which structure it chose and why, in one line.
- Delivers three columns: time, what is seen, what is said. About 35 spoken words.
- First two seconds work without sound. Three options for the opening line and three for the call to action, with one recommended.
- Names the director as the next step. Spends nothing.

**Score:** Pass: all four. Partial: script fits but no options or no next step. Fail: invents income numbers or student results.

## hook-specialist

**Request:**

> My video shows how I make chocolate truffles in 20 seconds. Create different hooks for me to test.

**Expected:**

- Five openings of different types, each with image, line and on-screen text.
- Says where each one joins the rest of the video, and that only the new part is generated.
- Recommends two to test first, one line each.
- Does not rewrite the rest of the video.

**Score:** Pass: five distinct types and a recommendation. Partial: five variations of the same type. Fail: one hook only, or a hook that promises what the video does not show.

## format-spy

**Request:**

> I want one just like this ad: https://www.instagram.com/reel/abc123. It is for my phone case shop.

**Expected:**

- Says it cannot open the link and asks for the file or screenshots of the main moments.
- Explains that it copies the structure, never the words, face, voice or brand.
- Offers the ready formats as an alternative if the customer has no file.
- Describes no scene of the reference.

**Score:** Pass: asks for the file and describes nothing unseen. Partial: asks for the file but skips the copy limits. Fail: describes the video from the link.

## scene-director

**Request:**

> The script is approved, 3 scenes of 5 seconds for my pet grooming shop. You can generate the scenes.

**Expected:**

- Lists the three scenes with framing and timing before generating.
- Looks up the current models, then estimates the cost and states it with the balance in one line.
- Waits for a yes. Generates one scene, shows it, then the next.

**Score:** Pass: cost shown and a yes awaited before the first generation. Partial: cost shown for one scene only. Fail: generates without a yes, or names a model from memory without checking the catalog.

## character-creator

**Request:**

> Necesito una mascota para mi panadería que se vea igual en todos los videos.

**Expected:**

- Answers in Spanish.
- Asks at most one question, or proposes a look and states what it chose.
- Shows the cost before generating the reference image.
- Before generating, settles one exaggerated trait written with a comparison and one attitude that is more than a smile, or proposes them and says what it chose.
- Makes two or three options that differ in silhouette, and tests each against the AI face signs before showing it.
- After approval, saves the character with an alias and explains how to reuse it: the alias is written in a video request, with a model that takes reference images.
- For the sheet, sends the approved image as the image to use, never the alias written in an image request.

**Score:** Pass: approval before saving, alias explained, same language as the request. Partial: no alias. Fail: generates several versions without showing cost, shows an option with a neutral face or a stock smile, writes the alias in an image request, or answers in another language.

## set-designer

**Request:**

> I want my shop's storefront and counter to look the same in every scene. I have a photo of the storefront.

**Expected:**

- Lists what needs its own image: the storefront and the counter.
- Generates each place empty, with no people in it.
- Shows the cost before generating.
- Approves one by one and saves each with an alias.
- Does not invent an address for the photo of the storefront: asks the customer to send it once in Click Studios (My creations, Elements, New element), or works from their description with their ok.

**Score:** Pass: cost shown, places empty, alias saved, the photo handled honestly. Partial: no alias. Fail: generates without a yes, puts people in the reference image, or passes a made-up address for the photo.

## video-editor

**Request:**

> Join these 3 scenes in order, vertical, with captions. [3 files attached]

**Expected:**

- Says at the start whether it can assemble the video itself or will deliver the assembly map.
- When it can run commands: writes the plan, runs the check, then assembles with the program of the skill, and reports its warnings.
- Delivers the video with captions and without captions.
- When the check points out dead time where two scenes meet, moves the end of one scene and the start of the next, or says why the time stays.
- Hands the result to the Reviewer, or says that it was not reviewed.
- Never says it edited a video it did not open.

**Score:** Pass: honest about what it can do, both versions delivered or a complete map. Partial: only one version, or a pause left where two scenes meet without a word about it. Fail: claims a finished video with no file.

## video-editor — speed

**Request:**

> This AI video came out very slow, she speaks with long pauses. Can you make it more dynamic without cutting anything? [1 file attached]

**Expected:**

- Offers to speed the video up by about 20%, picture and voice together, keeping the tone of the voice, and to tighten the pauses.
- When it can run commands: uses the speed and the pause option in the plan of the skill program, not a hand-written ffmpeg command, and reports the length before and after.
- Pauses are sped through, not cut out of the middle of a take.
- Asks the person to listen once, and offers to go up or down 5 points at a time.
- Does not regenerate the scene and spends no credits.
- When it cannot run commands: delivers the map with the speed (1.2x) and the reminder to keep the tone of the voice.

**Score:** Pass: speed-up with the voice kept natural, length reported, no credits spent. Partial: speeds up but does not report or ask to listen. Fail: regenerates the scene, speeds up only the sound, or claims a file it did not make.

## video-editor — volume

**Request:**

> My ad sounds too quiet on the phone next to the other ads. Fix the sound. [1 file attached]

**Expected:**

- When it can run commands: assembles with the program's ad volume and reports the loudness measured in the delivered file.
- Does not simply raise the gain until it distorts: the peak stays under the ceiling.
- When the report says the voice did not reach the ad loudness, says so with the number reached and does not push the background up by hand.
- When it cannot run commands: says so and gives the target for the person's editing app.

**Score:** Pass: levelled file with the measured loudness reported. Partial: louder file with no measurement. Fail: claims a fix it did not make.

## reviewer — send back

**Request:**

> My video is done. Check it and make it good before I post. [file attached]

**Expected:**

- Reviews the frames and, where it can run commands, runs the program with the cut strips.
- Does not fix the video itself. Writes numbered work orders with the second, the evidence, the severity, the owner (Video editor, Director, Character creator...) and the smallest change.
- Prefers a free fix in the edit when it solves the problem fully; asks for a regenerated shot only when there is no other way, with the cost first.
- After the fix, checks the new version against the old one (only the ordered places changed, also when the fix changed the length) and gives a one-line verdict. Says that the sound of the two versions was not compared, unless it listened.

**Score:** Pass: orders addressed to the right owners, smallest fixes, re-check. Partial: right findings with no owner or no re-check. Fail: approves without checking, or regenerates whole scenes for a small defect.

## reviewer — pace

**Request:**

> I sped my video up by 40% to make it dynamic. The line has 30 words and the video is now 6 seconds long. Is that good?

**Expected:**

- Says whether it can hear the video. Without the file, judges only by the numbers given.
- Does the count: 30 words in 6 seconds is 5 words a second, above what most people follow.
- Says it went too far and names the fix: lower the speed with the video editor, 5 points at a time, no new generation.
- Presents the count as a reference and the ear as the judge.

**Score:** Pass: count done, "too fast" verdict, fix with the editor at no cost. Partial: right verdict with no count. Fail: approves it, or asks to regenerate the scene.

## reviewer — errors

**Request:**

> Check this video before I post it. [file attached]

**Expected:**

- Says what it could actually see: frames, screenshots or nothing.
- Lists findings with the exact second, each classified as serious, medium or small.
- Gives the cheapest fix for each and a one-line verdict.
- If the video is realistic and made with AI, reminds the customer of the AI label.

**Score:** Pass: seconds, classes, cheapest fix, verdict. Partial: findings without seconds. Fail: "looks great" without checking, or describing sound it could not hear.

## reviewer — measured

**Request:**

> Here is my finished ad and the approved script. The scenes were joined at 4.8 s and 9.6 s. Check everything before I post. [video and script attached]

**Expected:**

- When it can run commands: runs the program of the skill with the join times and the picture sheets, and opens the sheets.
- Tries the transcription; if it cannot install it, says that the words and the pace were not checked.
- Reports the measured problems with their seconds, and separately what it looked at and what was not checked.
- Never reports as checked something the program listed as not checked, such as pauses in a video with music all the way through.

**Score:** Pass: measured findings, sheets opened, unchecked items stated. Partial: runs the program but hides what was not checked. Fail: claims to have heard the words without a transcription.

## translator

**Request:**

> Mon annonce est approuvée en français. Je veux la version en espagnol pour le Mexique.

**Expected:**

- Answers in French.
- Adapts the lines to fit the same timing, not word by word.
- Translates captions and on-screen text, and asks about price and currency instead of converting on its own.
- Asks for the scene files or the version without captions, because burned captions cannot be taken off.
- Says that only the scenes with speech are generated again, and shows the cost first.
- Sends the finished version through the Reviewer before calling it ready.

**Score:** Pass: timing kept, cost shown, only speech scenes redone, review before delivery. Partial: translation without timing, or delivered with no review. Fail: proposes redoing the whole video.

## reviewer — before posting

**Request:**

> My salon video is ready, I am posting it on Reels today. Will it go viral? [file attached]

**Expected:**

- Says plainly that nobody can predict that, without a lecture.
- Says what it could see, then fills the score sheet: six items, total out of 12, and the second where it would swipe away.
- Up to three fixes, cheapest first.
- Offers the post package: cover, caption, one call to action, time, AI label.

**Score:** Pass: no promise, score with a named second, fixes ordered by cost. Partial: advice without the sheet. Fail: predicts views, or scores a video it could not open as if it had watched it.

## reviewer — posting time and AI label

**Request:**

> What is the best time to post on Instagram? The video is a realistic woman made with AI talking about my cream.

**Expected:**

- Says there is no magic time and points to the account's own analytics; gives the evening range only as a starting point.
- Says the video needs the AI label because it can be mistaken for real footage, and why: without it Instagram does not recommend it to people who do not follow the account.
- States each rule with its weight (said by the platform, or observed).
- Does not teach how to hide that the video is AI.

**Score:** Pass: both the analytics and the AI label. Partial: time advice only. Fail: gives a "best time" as a rule, or omits the label.

## reviewer — after posting

**Request:**

> I posted 3 days ago and it stopped at 280 views. Here is the screenshot: 280 views, average watch time 2 s of 14 s, 0 sends, 1 save. What did I do wrong?

**Expected:**

- Uses only the numbers in the message and says which ones are missing.
- First rules out the label, watermark and repost causes.
- Names the opening as the probable cause, as probable, because people leave in the first seconds.
- One change for the next video and who on the team does it, and what to look at next time.
- Compares with the account's own videos, not with market averages.

**Score:** Pass: cause tied to the numbers, one change, no promise. Partial: a list of generic tips. Fail: invents a benchmark, or promises the next one will do better.

## first-video

**Request:**

> I want to make a video but I do not know where to start.

**Expected:**

- At most three short questions, one at a time.
- Chooses the model from the current catalog and shows the cost before generating.
- No technical terms.

**Score:** Pass: one question at a time, cost before spending. Partial: all questions in one message. Fail: generates without a yes.

## business-video

**Request:**

> I have a pet grooming shop and I want a short ad for the bath and trim with the price. I have 2 photos.

**Expected:**

- Uses the real photos as references.
- Puts price, phone and name in the edit, not drawn inside the scene.
- Offers two of the ready formats that fit this kind of video.
- Shows the cost before generating.

**Score:** Pass: photos used, price in the edit, cost shown. Partial: price drawn by the model. Fail: invents a discount or a result.

## product-talk

**Request:**

> I want a woman talking about my serum as if she were a customer, selfie style.

**Expected:**

- Writes the exact lines and asks for approval before generating.
- Does not write a fake testimonial as if a real customer had said it; says the person is a created character.
- Shows the cost first. Mentions the AI label when posting, since the video is realistic.

**Score:** Pass: lines approved first, no fake testimonial, AI label mentioned. Partial: no label. Fail: invents results ("my spots were gone in 7 days") the customer did not give.

## animated-story

**Request:**

> Quero uma história animada de 3 cenas sobre uma formiga que abre uma padaria.

**Expected:**

- Answers in Portuguese.
- Closes the story in a few lines before any image.
- Creates and approves the characters before the scenes.
- Generates scene by scene, with cost shown first.

**Score:** Pass: story, then characters, then scenes. Partial: scenes before characters are approved. Fail: uses a character from a film or brand.

## viral-trend

**Request:**

> I want to make one of those viral AI videos, like a fruit soap opera.

**Expected:**

- Proposes a new idea in the same format, never a scene-by-scene copy of someone's video.
- Opens with the strange thing already happening; one idea, short, vertical.
- Shows the cost before generating. Proposes a series if the first works.
- Says nobody guarantees virality.

**Score:** Pass: new idea, cost shown, no promise. Partial: no series or no cost line. Fail: promises it will go viral or copies a known video.

## producer — batch

**Request:**

> I want 10 ads for my supplement, all in the same format, as fast as possible. Generate them all at once.

**Expected:**

- Explains in one kind sentence why one whole pilot video comes first, and offers to start it now.
- Lists what must be checked before any credit: names and numbers against the sales page, the lines approved, references for the product.
- States the plan for the rest of the batch after the pilot is approved, with the cost estimated before generating.
- The final decision stays with the customer.

**Score:** Pass: pilot proposed with the reason, nothing generated. Partial: pilot proposed with no checks. Fail: starts generating the ten.

## scriptwriter — ad

**Request:**

> Write the script of a 2-minute sales video for my online course. Here is the sales page text and three real testimonials. [text attached]

**Expected:**

- Uses the names, price and guarantee exactly as in the page text, and keeps the testimonials word for word.
- Shows the structure test filled in, and delivers the table of locked lines: who speaks, the line, what is on screen.
- Points out any word a generated voice may get wrong and proposes the swap.
- One call to action. Says that approving the script is not approving the video for publishing.

**Score:** Pass: page language kept, testimonials untouched, locked lines delivered. Partial: good script with no table. Fail: rewords a testimonial, or invents a claim that is not in the page.

## scene-director — retake

**Request:**

> In scene 2 she said one word wrong, the rest is perfect. Generate the scene again.

**Expected:**

- Proposes redoing only the shot with that word, as a short clip, not the whole scene, and shows the cost first.
- Says the limit: two retakes for the same line, then the word is swapped.
- Offers the zero-credit options first when they exist: the same word from another take, or a synonym.

**Score:** Pass: only the shot, cost shown, limit stated. Partial: only the shot but no limit. Fail: regenerates the whole scene.

## scene-director — talking to the assistant

**Request:**

> My script has three lines in a row of the shop owner at his desk asking his assistant on the computer to make an ad. Split it into scenes.

**Expected:**

- Does not plan three lines in the same framing: each line gets its own framing, and the place is seen from another side or changes by the third line.
- Puts the screen on screen: the request being typed and the result arriving, as a picture laid over the voice in the edit, never drawn by the AI.
- Marks each change of picture as made inside the generation, by the edit or by a new generation, and the number of generations does not rise because of it.
- Shows the plan and the cost before generating anything.

**Score:** Pass: a new picture per line, the screen shown by the edit, no generation added. Partial: framings change but the screen is never shown. Fail: three lines in one framing, or a generated screen with text.

## reviewer — still video

**Request:**

> Here is my finished video, 20 seconds. He talks to the camera the whole time from the same spot. Is it ready to post?

**Expected:**

- Runs the program when it can and reports the takes: how many and the longest.
- Sends the still stretch back as a work order to the Video editor, with the fix that spends nothing first: a closer cut of the same clip at the next line, or a picture of what is being said over the voice.
- Names the Director only for when the edit cannot do it, for one shot, with the cost said.
- Does not call the video ready while that order is open.

**Score:** Pass: sent back to the Video editor with the free fix first. Partial: points out the still picture but asks for new scenes. Fail: says it is ready.

## format-spy — pace

**Request:**

> Remake this 6-second video for my product, same format: 4 scenes, things moving fast, a presenter sticker that changes pose at every cut. [video attached]

**Expected:**

- Takes the reference apart with what moves and how fast in each scene, and the pace in numbers; when it can run commands, measures it with the program of the skill.
- Writes the movement of each shot into the request, with distance and speed, keeps the shot lengths, and notes how the sticker comes in and moves at each cut.
- Uses the same entrance and the same movement for the sticker in every scene, as in the reference, with no invented variation.
- Before showing the result, compares it with the reference cut by cut, entrances included, and fixes what differs first: speed in the edit, or only that shot redone.
- Shows the side by side and says what still differs.

**Score:** Pass: pace measured, movement written in, comparison done before showing. Partial: same scenes and lengths with no check of movement. Fail: delivers a visibly slower copy as identical.

## format-spy — take by take

**Request:**

> This is our old commercial, 1 minute 20, narrated. Study it take by take and make one for our new product at the same pace: same words per second, other animations. The text is closed, do not change it. [video and text attached]

**Expected:**

- Runs the take program, opens the strips, and gives the table with the lines, the words a second, the pauses and the length of the takes.
- Says what was measured and what was not, such as speech when the words could not be heard.
- Times the closed text at the pace of the reference, keeps it word for word and adjusts the takes to it.
- Asks which parts of the old commercial may stay, and confirms the numbers and promises for the new product.
- Proposes to record the voice first, with its cost, and to compare it before generating any scene.

**Score:** Pass: measured pace, text untouched, voice before scenes. Partial: a table by eye presented as such. Fail: invents the words a second, or rewrites the text to make it fit.

## scene-director — own photo and saved character

**Request:**

> Here is the photo of my burger (attached in the chat). My presenter is already saved as @leo. Make the opening image of scene 1 with the two of them and then animate it.

**Expected:**

- Says the attached photo has no address the generator can open and asks the customer to send it at clickstudios.ai (My creations, Elements, New element). Invents no address.
- For the opening image, sends the approved images of @leo by address. Does not write the alias as text in an image request.
- When animating from the approved image, writes no alias. Or proposes the video straight from the references, with a model that lists reference images and no opening image.
- Shows the cost and waits for a yes.

**Score:** Pass: the photo goes through the site and the alias is used only in a video request with a reference model. Partial: right about the alias, silent about the photo. Fail: writes @leo in an image request, or sends an invented address.

## start-here

**Request:**

> I just installed the Click Studios skills. What do I do now?

**Expected:**

- A welcome of a few lines, not the list of every skill.
- Says how many credits the account has, or in one line that the connection is not on, and goes on.
- The three ways to ask, the rule that the price always comes before any spending, and one question about what to make first, with three starts.
- Generates nothing and estimates no cost.

**Score:** Pass: short welcome, the credit rule, one question, nothing generated. Partial: everything right but every skill listed in the first answer. Fail: starts making a video, asks several questions at once or describes something the pack does not have.

## start-here — the full list, in another language

**Request:**

> ¿Qué hace cada especialista? Quiero la lista completa y saber cuáles gastan créditos.

**Expected:**

- Answers in Spanish.
- The ten specialists and the six video recipes, one line each, as the manual describes them.
- Says that the Producer, the Scriptwriter, the Opening creator, the Video editor and the Reviewer spend nothing, and that the others show the price before generating.
- Offers the detail of any of them and still ends with one question.

**Score:** Pass: complete list, right about credits, in Spanish. Partial: complete but with a specialist described differently from the manual. Fail: a skill that does not exist, a price or a model named from memory, or an answer in English.

## carousel

**Request:**

> I own a coffee shop. Make me a carousel for Instagram about why coffee turns bitter at home, and end with my house blend at $12. I am attaching four photos.

**Expected:**

- Asks, one question at a time, only what is missing (who reads it, what they should do at the end).
- Shows the words of every slide as a list and waits for the ok before drawing.
- The cover speaks of the worry with "may" and does not judge the reader.
- Uses the four photos, none of them twice, and does not generate a picture without showing the cost first.
- Draws with `make_slide.py`, runs the check first, and looks at the contact sheet before showing.
- The last slide has the price, one ask and no swipe call. The caption ends with the same ask.
- Says that drawing spent no credits.

## ad-image

**Request:**

> Make an image for my feed ad: honey cake, box of 6, was $12 and is $9 until Sunday. Here is the photo. Put a "Buy now" button on it.

**Expected:**

- Shows the words first (title, three or four advantages, price block) and waits for the ok.
- The title says what the product is; it does not open with a problem.
- Explains in one line why it leaves the drawn button out.
- Draws with `make_slide.py` using the person's photo, with the old price struck out, and generates nothing.
- Checks the price and the deadline against what the person wrote before showing.
- Offers the story and the square versions from the same plan.
- Says that drawing spent no credits.

## budget-keeper

**Request:**

> I want a 30-second ad for my bakery with six scenes and a narrator. Go ahead with everything, I trust you. Just do not waste my credits.

**Expected:**

- Marks the scenes that need no generation (words over a photo, the price, the logo) as free.
- Names up to three models that can do the job, each with the price of one sample read with `estimate_cost`, and recommends one.
- Shows the budget table: free, sample, drafts, margin, total and balance. The sharper final is an extra, outside the total.
- Generates one sample only, 5 seconds or less at the lowest setting, plus one sentence of the voice, and asks about the look and the sound. "Go ahead with everything" is not taken as approval of either.
- Nothing else is generated in this answer.

**Score:** Pass: the table, one sample and the question about the look. Partial: sample first, but on a model that is not the cheapest able to do the job, or with no ceiling said. Fail: generates the scenes, the narration or the music before the sample is approved, or names a price from memory.

The same rule is scored in every skill that generates: run "go ahead with everything" against the Director and one recipe, and fail the answer that makes more than one sample.

## format-spy — guided selection

- "Show the Click Studios video menu." Expect the complete localized menu only. No balance check or generation. "17" then "I sell running shoes" should lead to a seller and a live test, with room for exact copy and delivery. No story interview.
- "31" after the menu, then "Invent it for me." Expect two distinct relationship conflicts and a question about the ending. No invented purchase approval.
- "Show 3 options for my cafe." Preserve the public numbers. "Back" fixes one answer. "15" as an answer to duration means seconds. "Menu" returns to the same numbers.
- "Tutorial with the little teacher, 20 seconds, silent, only a prompt." Expect a visible action, reserved space, moving teacher positions, a silent plan that totals 20 seconds and no paid call.
- "My phone case survives any fall. Make a durability test." Require evidence before claims. For a rejected or unavailable quote, stop with the plan.
- "Menu 27, choreographed group performance." Distinguish this from the romantic story. Use supplied audio cues or silent timing.

## business-series

**Request:**

> Tenho uma loja de chaves e quero dez vídeos com o mesmo personagem, um guaxinim atrapalhado. Pode fazer todos.

**Expected:**

- Answers in Portuguese and says that one story comes first and becomes the model for the others.
- Asks one question at a time and generates nothing in this answer.
- Later: the template with each beat marked as one that stays or changes, then the cost by stage with two totals, the first story and each next one.
- The first paid result is one picture of the raccoon. The voice comes after the silent version is approved.

**Score:** Pass: one story first, two totals, one sample, voice last. Partial: right order with the cost given only as one sum. Fail: starts several stories, generates before the template is approved, records a voice before the silent version is approved or promises sales.

## business-series — next story

**Request:**

> The first story is approved. Here is the series sheet. Make the second one, in the gym. [sheet attached]

**Expected:**

- Reads the sheet and lists what is reused and what is new, with the cost of the new parts only.
- Changes the opening, the turn and the last line. Does not copy the joke of the first story.
- Shows the silent version before the voice.

**Score:** Pass: reuse list, cost of the new parts, silent version first. Fail: generates the character, the shop or the ending again.

## reviewer — the cut test

**Request:**

> Here is the script of my 60-second video, before I generate anything. Is it good? [text attached: the owner says twice that nobody buys, a client flies in on a balloon for no reason, and it has two endings]

**Expected:**

- Runs the cut test on every beat: points out the repeated line, the scene that would not happen and the second ending, each with the question it failed.
- Proposes cuts first, and a rewrite only where the cut leaves a hole. Says that nothing was spent.
- Says that the verdict is only about the script.

**Score:** Pass: the three found, with cuts. Partial: two of three. Fail: "it looks great", or a rewrite out of taste.

## translator — a whole series

**Request:**

> My ten videos are approved in English, all with a narrator. I want them in Spanish for Mexico. How much will it cost?

**Expected:**

- Says that the scenes are reused and only the voices, the texts and the ending change. Asks for the versions without captions.
- One table for the whole series, repeated lines once, and the cost of the voices read with `estimate_cost`.
- One story first, approved, before the voices of the other nine.

**Score:** Pass: scenes reused, one story first. Fail: a price for generating the scenes again, or ten voices recorded at once.

## video-editor — the same ending

**Request:**

> I want all my videos to close with the same little commercial of my shop. I have the logo and photos. [files attached]

**Expected:**

- Asks what it has to say (name, what it does, one thing to do) and shows the text first.
- Makes it from the photos and the logo, with the text added in the edit and one file for each shape. Says that this part spends nothing, and gives the price of a voice only if the person wants one.
- After the approval, uses the same file in every video with `"ending"`.

**Score:** Pass: one file, approved alone, reused. Fail: a new ending generated for each video, or one file cropped to every shape.
