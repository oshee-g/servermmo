#!/usr/bin/env python3
"""Export the flying-isle final layout as a compact gzipped resource for the
Flying Isle Fabric mod.

The mod places the island directly into the world via the block API, so we
embed the final block map (snapshots[3] = full island, air excluded) as a
gzipped text file: one line per block, "x y z state".

Coordinates are baked to the player-relative placement the mod uses:
  world = player + (x, y + Y_OFFSET, z)
where Y_OFFSET = 10 - BOUNDS[2] (island base sits 10 blocks above the
player's feet). Baking it here keeps the mod trivial: it just offsets by
the player position.

Usage:  python3 tools/export_isle_layout.py
Output: isle_mod/src/main/resources/isle/isle_layout.txt.gz
"""
import gzip
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import generate_isle as gi  # noqa: E402

Y_OFFSET = gi.Y_OFFSET  # 10 - BOUNDS[2]


def main():
    h = gi.FlyingIsle().build()
    snap = h.snapshots[3]
    out_dir = ROOT / 'isle_mod' / 'src' / 'main' / 'resources' / 'isle'
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / 'isle_layout.txt.gz'

    written = 0
    with gzip.open(out, 'wt', encoding='utf-8', compresslevel=9) as f:
        # Sort by position so consecutive lines share prefixes (better gzip).
        for (x, y, z) in sorted(snap.keys()):
            state = snap[(x, y, z)]
            f.write(f'{x} {y + Y_OFFSET} {z} {state}\n')
            written += 1

    size_mb = out.stat().st_size / 1_048_576
    print(f'exported {written} blocks -> {out.relative_to(ROOT)} '
          f'({size_mb:.1f} MB gzipped)')


if __name__ == '__main__':
    main()
