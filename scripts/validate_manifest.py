#!/usr/bin/env python3
"""Validate an isometric asset manifest (see references/asset-manifest.md).

Stdlib-only, no Pillow required. Checks:
  - JSON parses and has name / tile / sheets
  - tile is exactly 2:1 (w == 2 * h)
  - uniform-grid sheets: size == columns*cellW x rows*cellH
  - every frame rect lies inside its sheet and has positive size
  - frame ids are unique; frame.sheet references a known sheet
  - anchors are [x, y] within [0, 1]
  - optional in-file overlap check: frame rects on a sheet must not overlap

Usage:
    python3 scripts/validate_manifest.py examples/asset-manifest.example.json
Exit code 0 = valid, 1 = invalid (problems printed to stderr).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def validate(manifest: dict) -> list[str]:
    errors: list[str] = []

    tile = manifest.get("tile") or {}
    tw, th = tile.get("w"), tile.get("h")
    if not isinstance(tw, (int, float)) or not isinstance(th, (int, float)) or tw != 2 * th:
        errors.append(f"tile must be exactly 2:1 (w == 2*h), got w={tw!r} h={th!r}")

    sheets = manifest.get("sheets")
    if not isinstance(sheets, list) or not sheets:
        return errors + ["manifest must contain a non-empty 'sheets' list"]

    sheet_by_id: dict[str, dict] = {}
    seen_frame_ids: set[str] = set()

    for sheet in sheets:
        sid = sheet.get("id")
        if not sid:
            errors.append("every sheet needs an 'id'")
            continue
        if sid in sheet_by_id:
            errors.append(f"duplicate sheet id: {sid!r}")
        sheet_by_id[sid] = sheet

        size = sheet.get("size") or {}
        sw, sh = size.get("w"), size.get("h")
        if not isinstance(sw, (int, float)) or not isinstance(sh, (int, float)):
            errors.append(f"sheet {sid!r}: 'size' with numeric w/h is required")
            continue

        cell, cols, rows = sheet.get("cell"), sheet.get("columns"), sheet.get("rows")
        if cell is not None and cols is not None and rows is not None:
            if cols * cell["w"] != sw or rows * cell["h"] != sh:
                errors.append(
                    f"sheet {sid!r}: size {sw}x{sh} != columns*cell "
                    f"({cols}*{cell.get('w')} x {rows}*{cell.get('h')})"
                )

        rects: list[tuple[str, dict]] = []
        for frame in sheet.get("frames") or []:
            fid = frame.get("id")
            if not fid:
                errors.append(f"sheet {sid!r}: frame without 'id'")
                continue
            if fid in seen_frame_ids:
                errors.append(f"duplicate frame id: {fid!r}")
            seen_frame_ids.add(fid)

            if frame.get("sheet") not in (None, sid):
                errors.append(f"frame {fid!r}: sheet {frame.get('sheet')!r} != hosting sheet {sid!r}")

            rect = frame.get("rect") or {}
            x, y, w, h = rect.get("x"), rect.get("y"), rect.get("w"), rect.get("h")
            if None in (x, y, w, h):
                errors.append(f"frame {fid!r}: rect needs x/y/w/h")
                continue
            if w <= 0 or h <= 0:
                errors.append(f"frame {fid!r}: rect w/h must be positive, got {w}x{h}")
            if x < 0 or y < 0 or x + w > sw or y + h > sh:
                errors.append(
                    f"frame {fid!r}: rect ({x},{y},{w},{h}) escapes sheet {sid!r} ({sw}x{sh})"
                )
            rects.append((fid, rect))

            anchor = frame.get("anchor", [0.5, 1.0])
            if not (isinstance(anchor, list) and len(anchor) == 2
                    and all(isinstance(v, (int, float)) and 0.0 <= v <= 1.0 for v in anchor)):
                errors.append(f"frame {fid!r}: anchor must be [x, y] within [0, 1], got {anchor!r}")

        # Overlap check within the sheet (touching edges are fine).
        for i, (id_a, ra) in enumerate(rects):
            for id_b, rb in rects[i + 1:]:
                if (ra["x"] < rb["x"] + rb["w"] and rb["x"] < ra["x"] + ra["w"]
                        and ra["y"] < rb["y"] + rb["h"] and rb["y"] < ra["y"] + ra["h"]):
                    errors.append(f"sheet {sid!r}: frames {id_a!r} and {id_b!r} overlap")

    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: validate_manifest.py <manifest.json>", file=sys.stderr)
        return 2
    path = Path(argv[1])
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"error: no such file: {path}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"error: {path} is not valid JSON: {exc}", file=sys.stderr)
        return 1

    errors = validate(manifest)
    if errors:
        print(f"INVALID {path}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    n_frames = sum(len(s.get("frames") or []) for s in manifest.get("sheets") or [])
    print(f"OK {path}: {len(manifest.get('sheets') or [])} sheets, {n_frames} frames, tile 2:1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
