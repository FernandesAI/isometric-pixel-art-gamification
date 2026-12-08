#!/usr/bin/env python3
"""2:1 isometric math helpers for the isometric-pixel-art-gamification skill.

Pure stdlib. Implements the projection locked in references/isometric-math.md:

    screenX = originX + (worldX - worldY) * (tileW / 2)
    screenY = originY + (worldX + worldY) * (tileH / 2) - worldZ * zScale
    depthKey = worldX + worldY            (draw ascending)

Run directly for a sanity demo:

    python3 scripts/iso_math.py
"""

from __future__ import annotations

import math


def world_to_screen(
    world_x: float,
    world_y: float,
    world_z: float = 0.0,
    tile_w: float = 64,
    tile_h: float = 32,
    origin_x: float = 0.0,
    origin_y: float = 0.0,
    z_scale: float | None = None,
) -> tuple[float, float]:
    """Project a world/grid position to screen pixels."""
    if z_scale is None:
        z_scale = tile_h
    screen_x = origin_x + (world_x - world_y) * (tile_w / 2)
    screen_y = origin_y + (world_x + world_y) * (tile_h / 2) - world_z * z_scale
    return screen_x, screen_y


def screen_to_world(
    screen_x: float,
    screen_y: float,
    tile_w: float = 64,
    tile_h: float = 32,
    origin_x: float = 0.0,
    origin_y: float = 0.0,
) -> tuple[float, float]:
    """Invert the ground-plane (z=0) projection; returns float grid coords."""
    a = (screen_x - origin_x) / (tile_w / 2)  # = worldX - worldY
    b = (screen_y - origin_y) / (tile_h / 2)  # = worldX + worldY
    return (a + b) / 2, (b - a) / 2


def screen_to_tile(
    screen_x: float,
    screen_y: float,
    tile_w: float = 64,
    tile_h: float = 32,
    origin_x: float = 0.0,
    origin_y: float = 0.0,
) -> tuple[int, int]:
    """Pick the ground tile under a screen point (for hover/selection)."""
    world_x, world_y = screen_to_world(screen_x, screen_y, tile_w, tile_h, origin_x, origin_y)
    return math.floor(world_x), math.floor(world_y)


def depth_sort_key(world_x: float, world_y: float) -> float:
    """Painter's-algorithm key: larger = nearer the viewer; draw ascending."""
    return world_x + world_y


def anchored_draw_pos(
    screen_x: float,
    screen_y: float,
    frame_w: float,
    frame_h: float,
    anchor: tuple[float, float] = (0.5, 1.0),
) -> tuple[float, float]:
    """Top-left draw position so the sprite's anchor lands on (screen_x, screen_y)."""
    anchor_x, anchor_y = anchor
    return screen_x - frame_w * anchor_x, screen_y - frame_h * anchor_y


def _demo() -> None:
    tile_w, tile_h = 64, 32
    origin_x, origin_y = 320, 24

    print("2:1 isometric sanity demo (tile 64x32, angle = atan(1/2) = 26.565 deg)")
    for wx, wy in [(0, 0), (1, 0), (0, 1), (1, 1), (3, 2)]:
        sx, sy = world_to_screen(wx, wy, tile_w=tile_w, tile_h=tile_h,
                                 origin_x=origin_x, origin_y=origin_y)
        px, py = screen_to_world(sx, sy, tile_w, tile_h, origin_x, origin_y)
        print(f"  world({wx},{wy}) -> screen({sx:.0f},{sy:.0f}) -> back({px:.2f},{py:.2f})"
              f"  depthKey={depth_sort_key(wx, wy)}")
        assert (round(px, 6), round(py, 6)) == (float(wx), float(wy))

    # Picking: centre of tile (2,1) must pick (2,1); a point half a tile east picks (2,0) boundary.
    cx, cy = world_to_screen(2.5, 1.5, tile_w=tile_w, tile_h=tile_h,
                             origin_x=origin_x, origin_y=origin_y)
    assert screen_to_tile(cx, cy, tile_w, tile_h, origin_x, origin_y) == (2, 1)

    # Depth order: (0,1) and (1,0) tie; (2,2) is in front of both.
    order = sorted([(0, 1), (2, 2), (1, 0)], key=lambda p: depth_sort_key(*p))
    assert order[-1] == (2, 2), order

    # Bottom-center anchor: a 64x64 hero at screen(320, 88) draws at (288, 24).
    assert anchored_draw_pos(320, 88, 64, 64) == (288.0, 24.0)

    print("  picking tile(2,1) OK; depth order OK; bottom-center anchor OK")
    print("All iso_math checks passed.")


if __name__ == "__main__":
    _demo()
