# Asset Manifest — Sprite Slicing Spec

The manifest is the contract between generated art and code: exact cell
coordinates, pivot/anchor points, and gameplay metadata per sprite, so a
loader can slice a sheet deterministically instead of guessing.

Worked example: **`examples/asset-manifest.example.json`** (character 12-frame
sheet, 6 terrain tiles, environment props). Validate it with:

```bash
python3 scripts/validate_manifest.py examples/asset-manifest.example.json
```

## Schema

```jsonc
{
  "name": "town-dock",                 // world/asset-set id
  "tile": { "w": 64, "h": 32 },        // 2:1 diamond; w must equal 2*h
  "sheets": [
    {
      "id": "character",               // referenced by every frame below
      "image": "assets/character.png", // path relative to the manifest
      "size": { "w": 192, "h": 256 },  // full sheet pixel dimensions
      "cell": { "w": 64, "h": 64 },    // uniform grid cell (omit if frames vary)
      "columns": 3, "rows": 4,
      "frames": [
        {
          "id": "idle_3",              // stable, unique within the set
          "sheet": "character",
          "rect": { "x": 128, "y": 0, "w": 64, "h": 64 }, // source pixels
          "anchor": [0.5, 1.0],        // bottom-center default (see below)
          "type": "character",         // character|terrain|prop|building|effect
          "state": "idle",             // animation/state tag, e.g. idle|walk
          "direction": "south",        // facing bucket, if the sheet has them
          "footprint": [[0, 0]],       // tiles occupied, relative to anchor tile
          "zHeight": 0,                // elevation in tile units (0 = ground)
          "collidable": false,         // blocks movement/pathfinding
          "tags": ["hero"]             // free-form: "landmark:dock", etc.
        }
      ]
    }
  ]
}
```

## Anchor Convention

- `anchor: [0.5, 1.0]` = bottom-center of the frame — the default for every
  character, prop, and building in this skill.
- The renderer draws a frame at `screen - (frameW*anchorX, frameH*anchorY)`
  (see `isometric-math.md`). The anchor tile is the sprite's `worldX/worldY`.
- Terrain blocks anchor at bottom-center of the lowest diamond band so the
  skirt depth lands below the ground plane correctly.
- Never record `[0.5, 0.5]` (center) for world objects — that is the bug that
  makes sprites float and depth-sort wrong.

## Slicing Rules

1. **Uniform grids when possible.** Character sheets: fixed `cell`, `columns`,
   `rows`; frame `i` rect = `((i % columns) * cell.w, (i // columns) * cell.h)`.
   Reference set: 12 frames, 3×4.
2. **Explicit rects when not.** Props of mixed sizes (dock, rowboat, well)
   get per-frame `rect`s. Rects must not overlap and must lie inside `size`.
3. **Padding.** Keep ≥2px transparent padding between sprites on the sheet
   (more for generators that bleed edges) so slicing/background removal is safe.
4. **Stable ids.** `idle_0…`, `walk_0…`, `tile_grass`, `prop_barrel`, …
   Code and game state reference ids, never raw pixel offsets.
5. **One manifest per asset set**, version it with the art. When art is
   regenerated, re-slice and re-validate rather than hand-editing the PNG.

## Gameplay Metadata

| Field | Meaning | Example |
|---|---|---|
| `footprint` | Tiles occupied relative to the anchor tile | `[[0,0],[1,0]]` for a 2-wide dock section |
| `zHeight` | Height above ground, in tile units | `1` for a roof section, `2` for a lamp head |
| `collidable` | Blocks walking/pathfinding | well, crates, walls = `true`; bushes, reticle = `false` |
| `tags` | Landmark/mechanic hooks | `landmark:dock` (releases), `landmark:well` (logs) |

## Map Layout (separate small file)

The manifest describes *sprites*; a tiny map JSON describes *where they go*:

```jsonc
{
  "tile": { "w": 64, "h": 32 },
  "grid": [                    // rows of terrain frame ids, back row first
    ["tile_water", "tile_water", "tile_grass", "tile_grass"],
    ["tile_dock",  "tile_grass", "tile_cobble", "tile_grass"]
  ],
  "objects": [
    { "frame": "prop_well",    "at": [2, 1] },
    { "frame": "prop_lamp",    "at": [1, 1] },
    { "frame": "hero_idle_0",  "at": [2, 1], "entity": "hero" }
  ]
}
```

Render order: terrain cells by `x + y`, then objects/entities sorted by the
same `depthKey` from their anchor tile (see `isometric-math.md`).

## Validation

`scripts/validate_manifest.py` checks: JSON parses, `tile.w == 2 * tile.h`,
sheet/cell arithmetic is consistent, every frame rect is inside its sheet,
anchors are within `[0, 1]`, frame ids are unique, and referenced sheets
exist. It is stdlib-only (no Pillow) so it runs anywhere:

```bash
python3 scripts/validate_manifest.py path/to/manifest.json
```
