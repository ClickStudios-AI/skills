# Click Studios Skills

**A video team inside your assistant.** Ten specialists and five ready video recipes for [Click Studios](https://clickstudios.ai), for Claude, ChatGPT and Cursor.

[Guia em português](README.pt-BR.md) · [Catalog](docs/catalog.md) · [Release history](CHANGELOG.md) · [Privacy](https://clickstudios.ai/privacy)

The Click Studios connection gives the assistant access to image and video models. The skills teach it to work like a video team: ask little, show the cost before spending and deliver scene by scene. The skill instructions are written in Portuguese and reply in the user's language.

## The specialists

| Skill | What it does |
|---|---|
| [Producer](skills/producer/SKILL.md) | Runs the whole production in the right order. |
| [Scriptwriter](skills/scriptwriter/SKILL.md) | Writes the script, the spoken lines and the on-screen text. |
| [Hook specialist](skills/hook-specialist/SKILL.md) | Creates several openings for the same video. |
| [Format spy](skills/format-spy/SKILL.md) | Studies a reference video and remakes its format with new content. |
| [Scene director](skills/scene-director/SKILL.md) | Turns the script into scenes and generates each one. |
| [Character creator](skills/character-creator/SKILL.md) | Creates a character that stays the same across videos. |
| [Set designer](skills/set-designer/SKILL.md) | Creates recurring places, objects, logo and screens. |
| [Video editor](skills/video-editor/SKILL.md) | Joins the scenes, adds captions and exports for each network. |
| [Reviewer](skills/reviewer/SKILL.md) | Checks face, clothes, hands, text and timing before posting. |
| [Translator](skills/translator/SKILL.md) | Takes the same video to another language. |

The producer, scriptwriter, hook specialist, reviewer and video editor generate no images or video. They spend no credits.

## Video recipes

| Skill | What it does |
|---|---|
| [My first video](skills/first-video/SKILL.md) | Three questions, the right model and the cost before spending. |
| [Video for my business](skills/business-video/SKILL.md) | Photos, price and offer become a short ad. |
| [Person talking about the product](skills/product-talk/SKILL.md) | Selfie or presenter style video with exact lines. |
| [Animated story](skills/animated-story/SKILL.md) | Animated story with recurring characters, scene by scene. |
| [Viral trend video](skills/viral-trend/SKILL.md) | Talking animals, fruit dramas, ASMR and other trending formats. |

## Install

**Claude app**

1. Open Plugins and go to Skills.
2. Choose Add marketplace.
3. Paste `ClickStudios-AI/skills` and confirm.

New skills and updates then arrive on their own.

**Claude Code**

```text
/plugin marketplace add ClickStudios-AI/skills
/plugin install click-studios@super-studios
```

See [Claude plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces).

**Codex CLI**

```sh
codex plugin marketplace add ClickStudios-AI/skills
codex plugin add click-studios@super-studios
```

**Cursor and other clients**

The repository includes a [Cursor manifest](.cursor-plugin/plugin.json). In clients that support the skills CLI, run `npx skills add ClickStudios-AI/skills`, or append `--skill scriptwriter` for a single one. If the client only accepts loose skills, copy the skill folder and connect Click Studios at `https://clickstudios.ai/mcp`.

In every case, sign in to your Click Studios account when the client asks. If you already had the connection, keep a single one active.

## First request

> I want a short video of my hair salon for Instagram. Show me the cost before generating.

## For Super Studios course students

The [seven-stage method](skills/animation-studio/SKILL.md) stays in the package. Copy the [English](docs/project-instructions-en.txt) or [Portuguese](docs/instrucoes-projeto-pt-BR.txt) instructions into the project instructions and attach your own manual. The paid course manual is not distributed here.

## Credits and scope

Installing spends no credits. Generating images or video does, and every skill shows the cost and waits for a yes first. The skills copy a format, never another person's words, face, voice or brand. Use only media you have permission to use.

## For maintainers

Use Python 3.10+ and run `python -m unittest discover -s tests -p '*.py'` from the repository root. The tests need no account and no external dependencies.
