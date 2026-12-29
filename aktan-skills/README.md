# AKTAN Skills

[LUNA / Nocturne](demos/luna-cinematic/README.md) · Compare two lighting passes and explore an editable Blender MCP scene.

[MIT license](LICENSE) · Applies to this directory only.

[Русский](README.ru.md) · [Before and after](examples.md) · [Contribute a test](CONTRIBUTING.md)

[LUNA · Blender short film](demos/luna/README.md) · Explore the editable 3D scene, five-second camera move and procedural sound.

A set of 14 Codex skills for creators who need a shot list, a tighter opening or a publishing check. Start with one brief. [AKTAN Director](skills/aktan-director/SKILL.md) selects the relevant instructions for that task.

> $aktan-director Turn “Today we’re making pasta” into an eight-second opening. I have a fork close-up, a plate with pooled sauce and a shot of the chef adding pasta water. Give me the edit in English. No upload.

**One possible edit** · Open on the coated fork. Cut to the problem on the plate. Label the pour once. End on the fork without text.

[![Eight-second edit timeline with fork, problem, action and proof](media/edit.png)](media/edit.mp4)

[Watch the edit walkthrough · 16 s](media/edit.mp4) · [Read the shot list](examples.md#1-a-cooking-short)

## Install

Use Python 3.9+ and Git. The installer uses only the standard library. On platforms where Python is called `python3`, substitute that command below.

```sh
git clone --single-branch --branch codex/aktan-skills https://github.com/AkamiroCooL/aktan.git
cd aktan/aktan-skills
python install.py --dry-run
python install.py
python install.py --check
```

The default destination is `$CODEX_HOME/skills`, falling back to `~/.codex/skills`. To try a separate folder, add `--dest ./sandbox` to each Python command. A sandbox only tests installation. To use the skills in Codex, install in its skills directory and start a new chat.

The installer checks SHA-256 hashes against the included manifest, ignores line-ending differences and skips matching installations. It stops before copying if a managed file differs. Back up your edits and move conflicting folders out of the destination before retrying. Review any new snapshot before installing. The manifest checks consistency, not authorship.

[![Installer confirming 14 verified skills](media/install.png)](media/install.mp4)

[Watch the installer demo · 16 s](media/install.mp4) · Animated replay of commands and output from a temporary test directory. Both demos are silent.

## Pick a starting point

| Goal | Skills |
|---|---|
| Combine several production steps | [Director](skills/aktan-director/SKILL.md) |
| Choose a viewer and test an idea | [Audience](skills/aktan-audience/SKILL.md) |
| Draft a story or compare opening shots | [Story](skills/aktan-story/SKILL.md), [Reels hook](skills/aktan-reels-hook/SKILL.md) |
| Plan cuts, overlays or lighting | [Retention](skills/aktan-retention/SKILL.md), [Cinematic realism](skills/aktan-cinematic-realism/SKILL.md) |
| Write a hypothetical history or gameplay episode | [History](skills/aktan-history/SKILL.md), [Roblox](skills/aktan-roblox/SKILL.md) |
| Plan a recipe shoot | [Shorts](skills/food-shorts/SKILL.md), [Long form](skills/food-longform/SKILL.md) |
| Finish a food video | [Picture](skills/food-picture/SKILL.md), [Sound](skills/food-sound/SKILL.md), [Transitions](skills/food-transitions/SKILL.md) |
| Check an export | [YouTube Publish](skills/youtube-publish/SKILL.md) |

The skill instructions are in Russian. Ask for the output language in your prompt. Routing is model-driven and can vary. The package combines seven skills reconstructed from ChatGPT conversations, six adapted from Claude and a new director. This snapshot does not sync with either service.

## Local checks

```sh
python -m unittest -v
```

For a video preflight, install ffprobe and save a copy of [the example](skills/youtube-publish/metadata.example.json) beside your video as `video.json`. Review audience, visibility and thumbnail settings. The sample uses public visibility. Keep the flag below for local validation.

```sh
python skills/youtube-publish/scripts/publish.py --video video.mp4 --dry-run
```

Running without that flag can upload to YouTube. [API setup](skills/youtube-publish/SETUP.md) is optional. Keep credentials out of Git. The bundled sound helper and desktop notification instructions target Windows. The installer does not run these helpers.

## Try a first contribution

[Report a reproducible issue](https://github.com/AkamiroCooL/aktan/issues/new?title=%5BAKTAN%20Skills%5D%20Install%20report) or [test an example](CONTRIBUTING.md). A report with one command, its output and the operating system is useful even without a patch.
