# molecular-blender

[日本語](README.md)

An agent skill for building scaled research figures, Blender assets, and gliding animations of microtubule–kinesin systems and DNA with a coding agent. It searches and fetches experimental structures from the PDB and predictions from AlphaFold DB, selects chains, runs ColabFold predictions, generates peptide conformations, and builds surfaces in nanometres. One Blender unit is 1 nm.

For custom DNA, uv installs the coordinate generator’s Open Babel dependency on first use. The skill supports experimental 1BNA geometry, canonical sequence-specific duplexes and two separate 5′-tethered receptors paired to a continuous linker. [Model selection and physical assumptions](skills/molecular-blender/references/realism.md).

## Requirements

- Coordinate processing: `uv` and `curl`
- Assets and rendering: the Blender CLI (scripts tested with Blender 5.3)
- Video examples: `ffmpeg`

## Install

```bash
# skills CLI (installs into several agents at once)
npx skills add yama662607/molecular-blender -g -a claude-code -a codex -a antigravity
```

```
# Claude Code plugin
/plugin marketplace add yama662607/molecular-blender
/plugin install molecular-blender@molecular-blender
```

```bash
# Codex plugin
codex plugin marketplace add https://github.com/yama662607/molecular-blender
codex plugin add molecular-blender@molecular-blender

# Antigravity plugin
agy plugin install https://github.com/yama662607/molecular-blender

# Grok plugin (--trust confirms that you trust this plugin)
grok plugin install https://github.com/yama662607/molecular-blender --trust

# agent-config-manager (acm)
acm skill install https://github.com/yama662607/molecular-blender/tree/main/skills/molecular-blender
```

## Layout

```
skills/molecular-blender/
  SKILL.md        workflow (in Japanese)
  references/     fetching, predicting, and turning structures into Blender assets
  scripts/        coordinate processing (uv run) and Blender scripts
```

See [CHANGELOG.md](CHANGELOG.md) for changes. Licensed under MIT. Follow the terms of the PDB and AlphaFold DB for the structure data you fetch.

This skill was previously published in [yama662607/agent-tools](https://github.com/yama662607/agent-tools); its history was carried over to this repository.
