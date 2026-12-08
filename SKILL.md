---
name: isometric-pixel-art-gamification
description: Generate consistent 2:1 isometric pixel art sprite sheets, terrain tiles, architectural pieces, world props, and gamification systems for game or interactive projects. Use when creating isometric pixel art assets, character walk cycles, towns or coastal docks, tilesets, or gamifying an app or codebase with sprites and HUD elements.
---

# Isometric Pixel Art Gamification

## Summary

Produce cohesive 2:1 isometric pixel art sprite sheets and world assets matching a
hand-shaded RPG aesthetic, then wire them into a gamified interactive layer or project.
Focus on strict projection geometry, consistent linework and shading, clean sprite
sheet layout, and practical game-loop integration.

## When to Use

- Generating character spritesheets (idle and walk cycles) in 2:1 isometric projection
- Creating terrain tiles, paths, water, docks, buildings, walls, roofs, and props
  (barrels, crates, wells, lamps, bushes, flags)
- Building or gamifying a project (such as an OpenCode workspace, dashboard, or
  interactive app) with HP/XP bars, selection reticles, interactive world props, or quests
- Exporting structured asset manifests, sprite slicing specs, or game state hooks

## Step 1 — Lock Visual & Projection Specs

Standardize on one projection for the whole project before generating anything:

- **2:1 isometric grid** — 26.565° angle (`atan(1/2)`), tile diamond twice as wide
  as tall (64×32, 32×16, …). Never mix with true top-down or 45° square grids.
- **Outlines** — crisp dark brown-charcoal outlines, clean cel + dithered pixel
  shading, no blurry anti-aliased seams.
- **Palette** — warm earthy RPG palette with vibrant accents: terracotta roofs,
  stone pavers, grass green, teal-blue water, wood planks, warm lamplight.
- **Grounding** — soft contact shadows under characters and props.
- **Anchors** — every sprite pivots at bottom-center (foot/base). This is the
  single most important rule for depth sorting; see `references/isometric-math.md`.

Full math (world↔screen transforms, mouse picking, depth-sort key):

```text
screenX = (worldX - worldY) * (tileW / 2)
screenY = (worldX + worldY) * (tileH / 2) - worldZ
depthKey = worldX + worldY        # draw ascending; larger = closer to viewer
```

## Step 2 — Generate Modular Sprite Sheets

Separate art into clean, non-overlapping sheet sections on a light grid or solid
background, well-spaced so automated slicing/background removal never bleeds:

- **Character sheet** — multi-direction idle and walk frames with consistent
  proportions, silhouette anchors (e.g. straw hat), and limb-swing phases.
  Reference layout: 12 frames in a 3×4 grid (idle + walk cycle).
- **Terrain tiles** — diamond isometric blocks with depth skirts/sides:
  smooth stone flagstone, cobblestone, grass block, packed dirt, water tile,
  grass↔dirt transition/corner tile.
- **Environment props & architecture** — plank dock, small rowboat, oak barrels,
  nailed wooden crates, stone well with roofed winch, iron streetlamp with warm
  flame, leafy bushes, banners/flags (e.g. dark flag with white skull emblem on a
  small table), modular stone/half-timber wall sections with window + torch,
  angled red-terracotta roof sections.

Use the copy-paste prompts in **`references/prompts.md`** — full scene + modular
sheet, character cycle, tileset/props, and the OpenCode gamification prompt.
Reuse them verbatim before paraphrasing; swap only bracketed variables
(character traits, palette, tile size, sheet layout).

## Step 3 — Slice and Normalize Assets

- Define exact cell coordinates per frame — never slice by eye alone.
- Pivot points at bottom-center foot/base anchor; record them in the manifest.
- Transparent PNG padding around every sprite so sheets depth-sort cleanly
  and neighbours never bleed into each other when sliced.
- Emit an **asset manifest** (schema + worked JSON example:
  `references/asset-manifest.md`, `examples/asset-manifest.example.json`).
- Validate the manifest before wiring it into code:

```bash
python3 scripts/validate_manifest.py examples/asset-manifest.example.json
python3 scripts/iso_math.py   # world<->screen + depth-sort sanity demo
```

## Step 4 — Design Gamification Mechanics

Map real project or user events to game mechanics (details:
`references/gamification-hooks.md`):

- **Top-left pixel HUD** — health/stability bar (red) and XP/progress or mana
  bar (blue), updated by task status, test health, or activity.
- **Selection cursor/reticle** — white corner brackets on the tile beneath the
  active character or selected entity.
- **Interactive world zones** — dock = releases/deploys, crates/well =
  tasks/logs, flag/table = milestones, streetlamps = status indicators.
  Walkable town square / stone plaza + cobblestone roads + dirt paths + grassy
  embankments + teal water edge is the reference map.

## Step 5 — Integrate Into the Target Project

Scaffold clean data models, tile/entity renderers, sprite-atlas loaders, and
event-to-game-state bindings tailored to the user's stack. Detect the existing
stack from the project first (package.json, HTML entry, framework config);
only ask when the project is greenfield/ambiguous — e.g. *"Would you like to
target a specific UI or game stack (HTML5 Canvas, React, PixiJS, or a
terminal/web dashboard)?"*

Stack notes:

- **HTML5 Canvas / PixiJS** — painter's-algorithm draw order by `depthKey`,
  bottom-center sprite anchors, integer-scaled rendering (`imageSmoothingEnabled = false`).
- **React** — keep the game loop/canvas imperative; use React state only for
  HUD and settings, not per-frame positions.
- **Terminal / web dashboard** — same world model and event hooks, rendered
  with the stack's native primitives; keep the manifest and depth math identical.

## QA Checklist

- [ ] Every tile is true 2:1 (width = 2 × height); seams line up edge-to-edge
- [ ] One light direction and one outline color across all sheets
- [ ] Character proportions identical across all 12 frames; feet stay planted
      on the anchor row in every frame
- [ ] Terrain blocks have side depth; flat diamonds only where depth is zero
- [ ] Sprites well-spaced on the sheet; no two sprites touch
- [ ] Manifest validates; every frame rect is inside the sheet bounds
- [ ] Depth-sorted render: character walks *behind* a north wall and *in front
      of* a south wall without clipping glitches
- [ ] HUD bars move in response to real events (not hardcoded numbers)
- [ ] No blurry anti-aliasing at 1×; upscale preview uses integer scaling only

## Gotchas

- Mixing perspective angles (true top-down or 45-degree square grids with 2:1
  isometric) breaks tile alignment and building seams.
- Crowding sprites too closely on a sheet causes bleed during automated slicing
  or background removal.
- Forgetting bottom-center anchor offsets causes characters and props to float
  or sort behind tiles they should stand in front of.
- Over-specifying copyrighted characters unless explicitly requested; use
  original character traits or explicit user-provided character references cleanly.

## Knowledge Routing

| Task | Read |
|---|---|
| Reproduce the town/dock scene, character sheet, tileset, or gamification layer from prompts | `references/prompts.md` |
| Projection, picking, anchors, depth-sorting math | `references/isometric-math.md` |
| Sprite slicing specs, cell coordinates, manifest schema | `references/asset-manifest.md` + `examples/asset-manifest.example.json` |
| Event→world mapping, HUD, landmarks, stack integration | `references/gamification-hooks.md` |
| Validate a manifest / sanity-check the math | `scripts/validate_manifest.py`, `scripts/iso_math.py` |

## Test It

Ask in your project or OpenCode session:

> "Use the isometric pixel art gamification skill to plan the sprite sheet
> slicing manifest, depth-sorting math, and event hooks for my project."
