# isometric-pixel-art-gamification

Generate consistent **2:1 isometric pixel art** sprite sheets, terrain tiles,
architectural pieces, world props, and gamification systems for game or
interactive projects — then wire them into a gamified layer that reacts to
real project activity (tasks, builds, commits, tests, tool runs).

An [Agent Skill](https://agentskills.io) (`SKILL.md`) with a reusable prompt
library (`references/prompts.md`) to reproduce the hand-shaded RPG look:
coastal town/dock world, character sprite sheet, terrain tiles, props,
architecture, and a top-left pixel HUD with HP/XP bars.

## What's Inside

| Piece | What it does |
|---|---|
| `SKILL.md` | The skill: lock the 2:1 projection, generate modular sheets, slice + manifest, design mechanics, integrate into the target stack |
| `references/prompts.md` | Copy-paste prompt library: (1) full scene + modular sheet, (2) character idle/walk sheet, (3) tileset/props/architecture, (4) OpenCode gamification build prompt — plus negative/guardrail additions and swappable variables |
| `references/isometric-math.md` | World↔screen transforms, mouse picking, bottom-center anchors, depth-sorting math, common failures |
| `references/asset-manifest.md` | Sprite slicing spec + manifest schema (cell coordinates, anchors, footprint, landmarks) |
| `references/gamification-hooks.md` | Event→world mapping (dock = releases, well/crates = tasks/logs, flag = milestones), HUD design, stack-agnostic state model, Canvas/PixiJS/React/terminal notes |
| `examples/asset-manifest.example.json` | Worked manifest: 12-frame character (idle/walk), 6 terrain tiles, dock/boat/well/lamp/crates/walls/roof props |
| `scripts/iso_math.py` | Pure-stdlib 2:1 projection helpers (`world_to_screen`, `screen_to_world`, `depth_sort_key`) with a self-check demo |
| `scripts/validate_manifest.py` | Pure-stdlib manifest validator (2:1 tile, rect bounds/overlap, unique ids, anchors) |

## Install

Clone this repo into your skills directory so `SKILL.md` and `references/`
stay together:

```bash
git clone https://github.com/FernandesAI/isometric-pixel-art-gamification.git
cp -r isometric-pixel-art-gamification ~/.config/opencode/skills/   # OpenCode (global)
# or, per-project:  cp -r isometric-pixel-art-gamification <project>/.opencode/skills/
# or Claude Code:   cp -r isometric-pixel-art-gamification ~/.claude/skills/
```

No dependencies: the helper scripts are Python 3 stdlib only.

## Use

Ask your agent, in your project or OpenCode session:

> "Use the isometric pixel art gamification skill to plan the sprite sheet
> slicing manifest, depth-sorting math, and event hooks for my project."

Or generate art directly with the prompts in
[`references/prompts.md`](references/prompts.md) — start with prompt 1
(full scene + modular sheet) for the reference look, then prompts 2–3 for
clean sliceable sheets, then prompt 4 to build the live gamified world.

Validate any manifest before wiring it into code:

```bash
python3 scripts/validate_manifest.py examples/asset-manifest.example.json
python3 scripts/iso_math.py
```

## Reference Scene

2:1 isometric (26.565°) coastal town square and wooden dock beside teal-blue
water: stone plaza, cobblestone roads, dirt paths, grassy embankments with
bushes, terracotta roofs, timber-framed stone walls, glowing torches and
streetlamps, crates, barrels, a stone well, a rowboat moored to the plank
dock, and a dark flag with a white skull emblem on a small table. The hero —
straw hat, red open vest, blue sash, rolled blue shorts — stands center-frame
with a white corner selection bracket on the tile beneath their feet, and a
minimalist pixel HUD (red bar + blue bar) sits top-left.

## License

MIT © [FernandesAI](https://github.com/FernandesAI)
