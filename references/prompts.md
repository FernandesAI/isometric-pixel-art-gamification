# Prompt Library — Isometric Pixel Art Gamification

Reusable prompts to reproduce the 2:1 isometric pixel art town/dock world,
character sprite sheet, terrain tiles, props, architecture, and gamified
HUD/mechanics. Copy verbatim first; swap only the bracketed variables
(character traits, palette, tile size, layout) when a project differs.

**Shared style block** (already embedded in every prompt below — keep it intact):

> 2:1 isometric pixel art (26.565° isometric projection), crisp pixel art with
> dark brown-charcoal outlines, clean cel and dithered pixel shading, warm
> earthy RPG palette, no blurry anti-aliasing, crisp readable silhouettes.

---

## 1. Full Scene + Modular Asset Sheet

Use for the hero reference image: a finished scene on top, its sliced modular
parts on the bottom.

```text
2:1 isometric pixel art game scene and modular sprite sheet (26.565 degree isometric projection), crisp pixel art with dark brown-charcoal outlines, clean cel and dithered pixel shading, warm earthy RPG palette. Top section: A lively coastal town square and wooden dock beside teal-blue water. Stone plaza in the center, cobblestone roads, dirt paths, grassy embankments with small green bushes, terracotta tiled roofs, timber-framed stone walls, glowing wall torches and standing streetlamps, wooden crates, barrels, a stone well, a small wooden rowboat moored to a plank dock, and a dark flag with a white skull emblem on a small table. An adventurous young character wearing a straw hat, red open vest, blue sash, and rolled blue shorts stands in the center with a white corner selection bracket on the tile beneath their feet. Top-left minimalist pixel HUD with a red bar and blue bar. Bottom section: Cleanly separated sprite sheet on a warm off-white grid background with labels: TILES (32x32 / 64x64) 12 frames of the character in idle and walking poses, SPRITES 6 isometric terrain block tiles with side depth (stone slab, cobblestone, grass block, dirt block, water tile, grass-dirt corner tile), and ENVIRONMENT props (wooden dock, small rowboat, barrels, wooden crates, stone well, streetlamp with flame, wall sections with window/timber/torch, and angled red-terracotta roof sections). No blurry anti-aliasing, well-spaced sprites, crisp readable silhouettes.
```

## 2. Character Idle & Walk Cycle Sheet

```text
2:1 isometric pixel art character sprite sheet on a clean light grid background, 12 frames arranged in a 3x4 grid. Adventurous young explorer wearing a wide straw hat, open red shirt/vest, yellow-blue waist sash, rolled blue shorts, and sandals, dark pixel outlines, consistent head-to-body ratio across every frame. Rows show idle stance and smooth walking stride cycle with alternating arm and leg positions and subtle hat bounce. Crisp pixel art, spacing between frames, no motion blur.
```

Frame notes when slicing the result: 3 columns × 4 rows; keep the feet on the
same baseline row in every cell and record a bottom-center anchor per frame
(see `asset-manifest.md`). If the generator returns directions instead of
idle/walk rows, relabel the manifest `direction` field rather than re-rolling.

## 3. Terrain Tiles, Props & Architecture Sheet

```text
2:1 isometric pixel art tileset and environment prop sheet on a light grid background, crisp pixel art with dark outlines and soft contact shadows. Include isometric terrain blocks with side thickness (smooth stone flagstone, textured cobblestone, lush green grass, packed dirt, teal water, grass-to-dirt transition) plus modular props: plank dock, wooden rowboat, oak barrels, nailed wooden crates, stone water well with roofed winch, iron streetlamp with warm yellow light, leafy green bushes, modular stone and half-timber walls with torch, and red clay roof tiles. Evenly spaced, clean edges.
```

## 4. OpenCode Gamification Prompt

Give this to the coding agent inside the target project. It wires the generated
assets to real project activity instead of a static picture.

```text
Build a gamified 2:1 isometric pixel-art world inside this project that reacts to real project activity (tasks, builds, commits, tests, or tool runs). Create an asset manifest and sprite sheet loader supporting 2:1 isometric coordinates with bottom-center anchor points and proper depth sorting. Render a walkable town/dock map with terrain tiles, buildings, props, and an animated character with idle/walk states and a ground selection reticle. Add a top-left pixel HUD (health/stability bar and XP/progress bar) plus interactive world landmarks (dock for releases/deploys, crates/well for tasks/logs, flag/table for milestones) wired to project events.
```

Before running prompt 4, answer the stack question it depends on — HTML5
Canvas, React, PixiJS, or a terminal/web dashboard? Detect it from the project
when one already exists; ask only for greenfield projects. See
`gamification-hooks.md` for the event→world mapping and rendering rules.

---

## Negative / Guardrail Additions

Append when a generator drifts off-spec:

```text
No 45-degree square grid, no true top-down view, no perspective foreshortening, no smooth vector anti-aliasing, no photographic texture, no watermark, no text other than sheet labels, no sprites touching or overlapping each other.
```

## Variables You May Swap

| Variable | Reference value | Swap rules |
|---|---|---|
| Character | Straw hat, red open vest/shirt, blue/yellow sash, rolled blue shorts, sandals | Keep traits original or user-provided; lock them across all 12 frames |
| Tile size | 64×32 or 32×16 diamond | Width must stay exactly 2× height |
| Palette accents | Terracotta roofs, teal water, warm lamplight | Keep the warm earthy base; change accents only as a set |
| Landmark emblem | Dark flag, white skull on a small table | Swap emblem/mechanic together in the manifest + hooks, not just the art |
| Sheet background | Warm off-white / light grid | Must contrast with outlines for clean background removal |
