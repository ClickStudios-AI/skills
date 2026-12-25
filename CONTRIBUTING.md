# Contributing

Rules for anyone, person or assistant, who changes this package. The tests enforce the ones marked (test).

## Before you change a skill

1. Read the skill and its neighbors. Most wrong behavior comes from two skills claiming the same request.
2. Write or update the scenario in [evals/scenarios.md](evals/scenarios.md) first, then change the skill.
3. Run `python -m unittest discover -s tests -p '*.py'` and a round of the scenarios you touched.

## How a skill is written

- **Folder and name match** (test). Lowercase letters, numbers and hyphens.
- **The description decides when the skill loads.** It says what the skill does, then `Use for` with the words customers really type, then `Not for` naming the skill to use instead (test). Up to 1,024 characters (test).
- **The body is short.** Under 300 lines (test). It holds what the assistant needs on every turn: the steps, the judgment calls and the limits. If removing a section would not change what the assistant does next, it belongs in `references/`.
- **A step that carries a rule ends with a check** (test). One `   - **Check:**` line closing the step, with the yes-or-no questions the assistant answers before moving on: the rules of that step that are easiest to skip, nothing else. Short, and never a second copy of the step. A new step with a rule gets its check and its number in `STEP_CHECKS` in `tests/check.py`.
- **Depth goes in `references/`, sheets to fill in go in `assets/`, work a program does better goes in `scripts/`.** Every file is linked from that skill's `SKILL.md`, with a line saying when to read it (test). A reference longer than 100 lines opens with a `## Contents` list (test).
- **Each skill folder stands alone.** No link leaves the folder (test). A customer may install a single skill.
- **A program two skills use lives in both folders, as the same file** (test): `make_slide.py` in the Carousel and in the Ad image. Change one and copy it to the other.
- **Every new file is listed in `EXTRA` in `scripts/package.py`** (test). Only reviewed files are published.
- **Skills are written in English with plain words** (test) and answer in the customer's language, whatever it is. No technical terms the customer did not use first.
- **Nothing is tied to one country.** Customers are anywhere. No country, local currency, local product or single language as the default, in a skill, an example or the code. Anything about language (pronunciation, pace, captions) has to work for the customer's own language; when an example needs a language, name more than one.
- **Only real tools.** A skill names only tools the Click Studios connection has (test).

## Rules that protect the customer

- A skill that can generate shows the cost and waits for a yes. A skill that cannot generate says it spends nothing (test).
- A skill that can generate carries the four spending rules, word for word the same in every skill (test): a sample before the series, the cheapest model that does the job, drafts cheap and the final once, a ceiling for the whole job. Change them in the Budget keeper and copy them to the others.
- A skill that plans, generates, joins or reviews a video with lines carries the five "Keep it moving" rules, word for word the same (test). Change them in the Director and copy them to the others. A change of picture never adds a generation to a plan.
- No promise of views, followers or sales. Nobody predicts virality.
- No invented number, study, creator, testimonial or result.
- Formats are copied. Words, faces, voices, brands and music are not.
- Realistic AI video is labeled as AI when posted. A skill never teaches how to hide it.

## Where examples and platform rules come from

- Formats and hooks come from ads that ran for months, studied in the Meta Ad Library. Not from imagination.
- A platform rule is written with its weight: said by the platform (with the date), observed, or custom. See `skills/reviewer/references/networks.md`. Check the source again before changing it, and update the "checked in" date.
- Never embed the model catalog or prices in a skill. The assistant reads them live.

## Releasing

- **Bump the version in every manifest on every change that customers should receive**, and write the entry in `CHANGELOG.md` under that version (test). Installed copies only update when the version string changes. The version lives in the four `plugin.json` files; the Claude marketplace entry does not repeat it (test).
- Publishing is a merge to `main`. It needs the owner's explicit approval.
- **Update the guide in the same change.** `skills/start-here/references/manual.md` has an entry for every skill, says whether each one spends credits and states the current version under "This version", with what is new in plain words (test). A new skill, a renamed one or a change in what a skill asks for or hands back is written there too.
- A tag `vX.Y.Z` builds the downloadable archives.

## Decisions already made

Do not reopen these without new evidence.

- The package is a video team: specialists by role, plus recipes by kind of video. Since 2.6.0 it also holds recipes for what the same business posts between videos: the carousel and the single picture. No copywriter or general marketing skills.
- The package holds the video team only. No other product is named or bundled here.
- No skill per ad format. Formats live in the ad spy's library.
- One guide, Start here. It explains the pack and never generates. Its first answer is short; the full manual is given when asked.
- Posting time gets one honest paragraph, not a table of magic hours.
- The video editor assembles with the program when it can run commands, and falls back to an assembly map when it cannot.
- The reviewer measures with its program when it can run commands, and always says what was not checked. The thresholds are starting points set on ads that performed; the ear and the eye decide.
- Output is 1080 pixels on the short side at 60 frames a second, and the standard caption sits at about two thirds of the height.
- A pause inside a take is sped through, never cut out.
- Each step is checked by the assistant itself before the next one, and the Reviewer still reviews the finished video last. The checks do not replace it.
- The Budget keeper is a guide beside the team, not an eleventh specialist: the pack is still ten specialists. Its rules live in every skill that generates, so the customer is protected without calling it.
- A yes to the budget is never a yes to the look. One sample is shown first, whatever the person said about going ahead.
- A series for a business is a recipe, not an eleventh specialist. The voice is recorded only after the silent version is approved, and what repeats is reused. No story model is presented as proven to sell.
- The cut test lives in the Reviewer and in the Business series, which can be installed alone.
- Keep it moving is a rule inside the Scriptwriter, the Director, the Video editor, the Reviewer and the Animated story, not a new specialist. The edit makes the change of picture before any generation does, and the Reviewer sends a still video back.
- Copying a format includes its pace. The ad spy measures cuts and movement against the reference before showing a copy.
