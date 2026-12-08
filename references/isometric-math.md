# Isometric Math — 2:1 Projection, Picking, Anchors, Depth Sorting

The whole skill depends on one projection. Lock it, derive everything else
from it, and never mix in a second one.

## Projection (world → screen)

2:1 isometric: tile diamond is twice as wide as tall, edges at
`atan(1/2) = 26.565°` to horizontal. Standard sizes: **64×32** (hero assets)
or **32×16** (small sprites).

```text
screenX = originX + (worldX - worldY) * (tileW / 2)
screenY = originY + (worldX + worldY) * (tileH / 2) - worldZ * zScale
```

- `worldX`, `worldY` — tile/grid coordinates (floats allowed for movement).
- `worldZ` — height above the ground plane (roofs, stacked objects).
- `zScale` — pixels per z unit; `tileH` is a sane default, use the sprite's
  authored wall height when tiles need real elevation.
- `originX/Y` — screen position of world `(0, 0)`; center it on the map.

Diamond corners of one tile (for drawing/selection outlines):

```text
top    = (tileW/2, 0)        right  = (tileW, tileH/2)
bottom = (tileW/2, tileH)    left   = (0, tileH/2)
```

Executable version: `scripts/iso_math.py` (`world_to_screen`, `screen_to_world`,
`depth_sort_key`). Run `python3 scripts/iso_math.py` for a sanity demo.

## Picking (screen → world, for mouse hover/selection)

Invert the ground-plane transform (`worldZ = 0`):

```text
a = (screenX - originX) / (tileW / 2)     # = worldX - worldY
b = (screenY - originY) / (tileH / 2)     # = worldX + worldY
worldX = (a + b) / 2
worldY = (b - a) / 2
tile   = (floor(worldX), floor(worldY))   # when tiles are unit squares
```

Caveats:

- Pick on the **ground plane**. For clicking tall objects (roofs, lamps),
  offset the click by the object's height (`+ worldZ * zScale` on screenY)
  or test against footprint tiles instead of the sprite silhouette.
- The selection reticle is drawn on the ground diamond of the picked tile —
  white corner brackets, as in the reference scene.

## Anchors — Bottom-Center, Always

Every sprite is drawn so that its **anchor point** lands on the tile position:

```text
drawX = screenX - frameW * anchorX
drawY = screenY - frameH * anchorY
# default anchor = (0.5, 1.0)  -> bottom-center: feet/base on the tile
```

- Characters: anchor at the feet, mid-stride frames included (feet may leave
  the baseline, the *anchor* must not move).
- Terrain blocks: anchor at bottom-center of the diamond's bottom corner plus
  skirt depth — author the cell so the diamond sits in a known row band.
- Props/buildings: anchor at the center of the footprint's front (south)
  corner band. Record `footprint` (tiles occupied) beside the anchor.
- Forgetting this is the #1 cause of floating sprites and wrong overlap.

## Depth Sorting (painter's algorithm)

Draw back-to-front by ground position, never by sprite top:

```text
depthKey = worldX + worldY        # larger = nearer viewer (south-east)
draw in ascending depthKey order
```

Rules that keep tall objects correct:

1. Sort by the **footprint tile's** `worldX + worldY`, not by where the
   sprite's pixels happen to end up. A roof's pixels extend over tiles behind
   it; sorting by pixels clips them wrongly.
2. Ground tiles first (all terrain at their own depth), then objects sorted
   by depthKey. A character with a smaller depthKey than a wall stands
   *behind* it and must be drawn before it; larger = in front.
3. Tie-break equal depthKeys deterministically: terrain < props < characters <
   effects/HUD-adjacent overlays. Stable secondary key: insertion id.
4. Moving entities re-sort every frame (cheap `O(n log n)` for typical maps);
   do not cache a static order while anything walks.

## Movement on the Grid

- Walk in world space (`worldX/worldY` floats), render through the same
  projection, pick idle vs walk frames from speed, and keep the reticle on
  `floor(worldX), floor(worldY)`.
- Diagonal screen movement ≠ diagonal world movement: a straight screen-up
  walk alternates world axes. Pathfind on the tile grid (Manhattan/A*),
  animate along world-space segments.

## Common Failures

| Symptom | Cause | Fix |
|---|---|---|
| Tiles don't meet / seams step | Tile is not exactly 2:1, or a 45°/top-down asset snuck in | Re-author at 64×32 or 32×16; check `tileW == 2 * tileH` |
| Character floats above tile | Anchor recorded at center/top, or frame baseline drifts | Set anchor `(0.5, 1.0)`; align feet row in every walk frame |
| Character drawn over a wall it is behind | Sorted by screen Y or insertion order | Sort by footprint `worldX + worldY` every frame |
| Roof/lamp click selects wrong tile | Picking sprite pixels at `z=0` | Offset by object height or pick by footprint |
| Blurry tiles at 1× | Non-integer scaling or smoothing enabled | Integer upscale only; `imageSmoothingEnabled = false` (Canvas) / nearest filter (PixiJS) |
