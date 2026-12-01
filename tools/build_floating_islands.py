#!/usr/bin/env python3
"""Build the 100-island datapack ZIP from island_gen/ without touching a world."""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "island_gen" / "gen.py"
DEFAULT_OUTPUT = ROOT / "servermmo-islands-datapack.zip"


def build(output: Path) -> None:
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="floating-islands-") as temporary:
        world = Path(temporary) / "world"
        subprocess.run([sys.executable, str(GENERATOR), str(world)], check=True, cwd=ROOT)
        datapack = world / "datapacks" / "floating_islands"
        if not (datapack / "pack.mcmeta").is_file():
            raise RuntimeError(f"Generator did not create a datapack at {datapack}")
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for path in sorted(datapack.rglob("*")):
                if not path.is_file():
                    continue
                info = zipfile.ZipInfo(path.relative_to(datapack).as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, path.read_bytes())
    print(f"Wrote {output} ({output.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="Output ZIP (default: servermmo-islands-datapack.zip in the repository root)")
    args = parser.parse_args()
    build(args.output)


if __name__ == "__main__":
    main()
