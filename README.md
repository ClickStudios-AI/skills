# Click Studios Skills

**A video team inside your assistant.** Ten specialists, six ready video recipes and two recipes for carousels and pictures, for [Click Studios](https://clickstudios.ai), for Claude, ChatGPT and Cursor.

[Manual](skills/start-here/references/manual.md) · [Catalog](docs/catalog.md) · [Release history](CHANGELOG.md) · [Privacy](https://clickstudios.ai/privacy)

The Click Studios connection gives the assistant access to image and video models. The skills teach it to work like a video team: ask little, show the cost before spending and deliver scene by scene. Write to your assistant in your own language: it answers in the language you use.

## Start here

After installing, say this to your assistant, in your own language:

> I just installed Click Studios. Show me the guide.

[Start here](skills/start-here/SKILL.md) welcomes you, shows what the team does and asks what you want to make first. It answers from the pack's [manual](skills/start-here/references/manual.md): what each specialist does, what to bring, what comes back, what spends credits and what to do when something goes wrong. It spends no credits.

## Spend less

> Budget keeper, what is the cheapest way to make this video?

The [Budget keeper](skills/budget-keeper/SKILL.md) reads today's prices, picks the cheapest model that does the job, shows a budget with a ceiling and makes one cheap sample before anything long. Every skill that generates follows the same rule: a sample before the series, drafts at the lowest sharpness, a sharper final only of what was approved. Ask "where did my credits go?" at any time.

## Choose a video format

> Show me the Click Studios video menu.

Pick a number from the [48 formats](skills/format-spy/references/menu.md) or describe your idea in your language. Try **17** for a live seller, **20** for a little teacher showing each step or **31** for a romantic drama. The assistant asks one relevant question at a time. Say "suggest two ideas" if stuck, "back" to revise or "menu" to choose again. Ask for just the prompt to stop before generation.

## The specialists

| Skill | What it does |
|---|---|
| [Producer](skills/producer/SKILL.md) | Runs the whole production in the right order. |
| [Scriptwriter](skills/scriptwriter/SKILL.md) | Writes the script, the spoken lines and the on-screen text. |
| [Opening creator](skills/hook-specialist/SKILL.md) | Creates several openings for the same video. |
| [Ad spy](skills/format-spy/SKILL.md) | Studies a reference video take by take and remakes its format, at the same pace, with new content. |
| [Director](skills/scene-director/SKILL.md) | Turns the script into scenes and generates each one. |
| [Character creator](skills/character-creator/SKILL.md) | Creates a character that stays the same across videos. |
| [Set creator](skills/set-designer/SKILL.md) | Creates recurring places, objects, logo and screens. |
| [Video editor](skills/video-editor/SKILL.md) | Joins the scenes, sets pace and volume, adds captions and exports for each network. |
| [Translator](skills/translator/SKILL.md) | Takes the same video to another language. |
| [Reviewer](skills/reviewer/SKILL.md) | Checks the video frame by frame, sends each fix back to the right specialist until it passes, says whether it holds attention and prepares the post. |

The producer, scriptwriter, opening creator, reviewer and video editor generate no images or video. They spend no credits.

## Video recipes

| Skill | What it does |
|---|---|
| [My first video](skills/first-video/SKILL.md) | Three questions, the right model and the cost before spending. |
| [Business video](skills/business-video/SKILL.md) | Photos, price and offer become a short ad. |
| [Product talk](skills/product-talk/SKILL.md) | Selfie or presenter style video with exact lines. |
| [Animated story](skills/animated-story/SKILL.md) | Animated story with recurring characters, scene by scene. |
| [Business series](skills/business-series/SKILL.md) | One approved story becomes the template of a whole series with the same character; repeated scenes are reused and the voice comes last. |
| [Viral trend](skills/viral-trend/SKILL.md) | Talking animals, fruit dramas, ASMR and other trending formats. |

## Carousel and picture recipes

| Recipe | What it does |
|---|---|
| [Carousel](skills/carousel/SKILL.md) | A post people swipe: the story slide by slide and the finished pictures, with the words drawn by a program that spends no credits. |
| [Ad image](skills/ad-image/SKILL.md) | One picture that sells: the product large, what it is, what the buyer gets and the price, for the feed, a story or a chat message. |

## Install

**Claude app**

1. Open Plugins and go to Skills.
2. Choose Add marketplace.
3. Paste `ClickStudios-AI/skills` and confirm.

**Claude Code**

```text
/plugin marketplace add ClickStudios-AI/skills
/plugin install click-studios@click-studios
```

To receive later versions, turn on auto-update for the marketplace in `/plugin`, or run `/plugin marketplace update click-studios`.

See [Claude plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces).

**Codex CLI**

```sh
codex plugin marketplace add ClickStudios-AI/skills
codex plugin add click-studios@click-studios
```

**Cursor and other clients**

The repository includes a [Cursor manifest](.cursor-plugin/plugin.json). In clients that support the skills CLI, run `npx skills add ClickStudios-AI/skills`, or append `--skill scriptwriter` for a single one. If the client only accepts loose skills, copy the skill folder and connect Click Studios at `https://clickstudios.ai/mcp`.

In every case, sign in to your Click Studios account when the client asks. If you already had the connection, keep a single one active.

**Coming from a version before 2.2.0?** The marketplace was renamed. Remove the old one and add `ClickStudios-AI/skills` again.

## Ready requests

Copy one, change the details and send it to your assistant, in any language.

> I want a short video of my hair salon for Instagram. Show me the cost before generating.

> Here is the script of my video. Give me five different openings and tell me which two you would test first.

> I want a series of videos for my key shop, with the same character in every story. Start with one and tell me what each stage costs.

> I saw an ad I liked. Here are six screenshots of it. Make one in the same format for my smoothie bar, with my own words.

> Join these three scenes in order, vertical, with yellow captions. The speech is slow: speed it up and tighten the pauses.

> My video is ready. Measure it and score it before I post, and write the caption, the call to action and the cover text for Reels.

> I posted this two days ago. Here is a screenshot of the numbers. Why did it stop at 300 views and what do I change in the next one?

## Credits and scope

Installing spends no credits. Generating images or video does, and every skill shows the cost and waits for a yes first. The skills copy a format, never another person's words, face, voice or brand. Use only media you have permission to use.

## For maintainers

Use Python 3.10+ and run `python -m unittest discover -s tests -p '*.py'` from the repository root. The tests need no account and no external dependencies; the tests that render a video are skipped when ffmpeg is not installed, and the ones that draw a slide when Pillow is not. Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing a skill, and run the [behavior scenarios](evals/README.md) after changing what a skill does.
