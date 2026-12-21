# Click Studios Skills

**From a story to a finished film.** A collection of 18 creative workflows for [Click Studios](https://clickstudios.ai), including the Super Studios production method, an offline character registry and a bilingual production board.

[Guia em português](README.pt-BR.md) · [All 18 skills](docs/catalog.md) · [Reference files and model limits](skills/animation-studio/references/connector.md) · [Worked scene](skills/animation-studio/references/shot.md)

[Download the latest release](https://github.com/ClickStudios-AI/skills/releases/latest) · [Release history](CHANGELOG.md) · [Privacy](https://clickstudios.ai/privacy)

## Start here

| I want to… | Start with |
|---|---|
| Turn a voice note into an animated film | [animation-studio](skills/animation-studio/SKILL.md) |
| Shape the hook, conflict and visual payoff | [viral-story](skills/viral-story/SKILL.md) |
| Reuse a character across scenes | [character-consistency](skills/character-consistency/SKILL.md) |
| Rebuild a reference shot by shot | [ad-remake](skills/ad-remake/SKILL.md) |
| Produce variations without changing the control | [creative-factory](skills/creative-factory/SKILL.md) |
| Find flicker, changing props or mistimed captions | [continuity-review](skills/continuity-review/SKILL.md) |

## Install

**Claude Code** · Run inside Claude Code. For a local checkout replace the first argument after `add` with the path to this folder.

```text
/plugin marketplace add ClickStudios-AI/skills
/plugin install click-studios@super-studios
```

Restart or reload plugins as needed. In the host's MCP settings verify the server and sign in to Click Studios. If you already connected the same server, keep one active connection. Try `/click-studios:animation-studio`. See [Claude plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces).

**Codex CLI** · Run these commands from your terminal. Sign in to Click Studios in the client if prompted.

```sh
codex plugin marketplace add ClickStudios-AI/skills
codex plugin add click-studios@super-studios
codex plugin list --marketplace super-studios --json
```

**Cursor** · The repository includes a [Cursor manifest](.cursor-plugin/plugin.json). Use a client that can import a plugin from a repository. If your build only supports skills, install the skill directories and configure the MCP server separately. This is a repository install, independent of store publication.

**Skills-compatible agents** · Connect the Click Studios MCP endpoint `https://clickstudios.ai/mcp` in a compatible client. If the client supports the skills CLI, review the package before running:

```sh
npx skills add ClickStudios-AI/skills
```

For a single workflow append `--skill character-consistency`. Alternatively copy its entire directory from [skills](skills) to your agent's skills folder. This repository also includes a [Codex compatibility manifest](.codex-plugin/plugin.json). Plugin availability and authentication depend on the client. This repository does not register an official app in any store.

**ChatGPT or Claude chat** · If the client exposes Click Studios tools but does not install repository skills, supply the relevant SKILL.md and its required references as project instructions/files. Connect the service separately and request a read-only model check first. The paid course manual is not distributed here.

### Use the studio in each course project

Copy the [English instructions](docs/project-instructions-en.txt) or [Portuguese instructions](docs/instrucoes-projeto-pt-BR.txt) into the project instructions in ChatGPT or Claude. Attach your own manual. Install and enable the workflow in the client first. An MCP connection alone supplies tools. A project instruction can request the skill every time but cannot install it or guarantee selection. If needed, explicitly select `animation-studio` in the current chat. Keep approved references with the project.

## Try a no-charge brief

> Use animation-studio. A mechanic hears a bicycle bell she last heard as a child. Give me three possible endings in Brazilian Portuguese. Stop before generation.

> Use character-consistency. Save Iris with copper glasses and a blue work coat. Explain which files the video model can actually accept. Do not spend credits.

**Seven steps** · Story → segment map → cast → sets and props → video prompts → generation and review → final edit. Each film keeps a single project file. The director approves the script and visual identities before rendering. Short films move one segment at a time. Longer films use batches of up to three. Every retry is budgeted.

## Named references in practice

1. Open [painel.html](skills/animation-studio/assets/painel.html) in a browser from your downloaded copy. Load [workshop.json](examples/workshop.json). Switch to English with **EN**.
2. Look at the references, then the eight-second segment. The example contains fictional URLs and cannot spend credits. Save JSON to continue in another session. Local previews can contain private images.
3. Use the optional offline resolver with Python 3.10+. It maps aliases to actual options and returns a draft. It never contacts a provider.

```sh
python skills/animation-studio/scripts/resolve.py examples/workshop.json examples/catalog.json image iris bench
python skills/animation-studio/scripts/resolve.py examples/workshop.json examples/catalog.json frame iris_workshop
python tests/check.py
```

Use a fresh structured model catalog and approved URLs for production. An alias like `@iris` lives in the project. A first frame determines the initial composition. An independent reference set needs an explicit model input. Never substitute an expression sheet for a first frame. [See the decision guide](docs/reference-workflow.md).

## Costs and scope

Planning and offline tools make no generation calls. Connected generation can use credits. Check live availability, quote the exact inputs and respect the authorized limit. Never include secrets, private asset URLs or student files in commits. Use media you have permission to use. Music is sourced from authorized recordings, never generated. Final assembly requires an editor or local media tools.

The workflow names for common advertising formats follow the ecosystem exemplified by [OpenArt Skills](https://github.com/OpenArt-AI/skills). The instructions, examples, project board and resolver here were written for Click Studios. No OpenArt account is required.
