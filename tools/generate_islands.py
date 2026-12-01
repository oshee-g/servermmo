#!/usr/bin/env python3
"""Generate a 90-island Minecraft Java datapack from procedural voxel terrain.

Only the Python standard library is required. Output structures are written as
compressed vanilla NBT; Python is a build-time generator, not a server runtime.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import random
import shutil
import struct
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
MOB_STATS = ROOT / "tools" / "mobs_stats.txt"
MOB_LIST = ROOT / "Список_кастомных_мобов.txt"  # fallback for this standalone starter checkout
PACK_FORMAT_DEFAULT = (121, 0)  # Paper/Java 26.3, matching the project server.
DATA_VERSION_DEFAULT = 5023  # Java 26.3 structure NBT; override for another release.
WIDTH = 108
HEIGHT = 88
CENTER = WIDTH // 2
RADIUS = 47.0
NAMESPACE = "servermmo"

# The building blocks are deliberately varied, while each island receives its
# own deterministic palette combination and its own noise/architecture seed.
PALETTES = [
    ("minecraft:stone_bricks", "minecraft:cracked_stone_bricks", "minecraft:andesite", "minecraft:mossy_stone_bricks", "minecraft:oak_planks", "minecraft:dark_oak_log", "minecraft:oak_leaves", "minecraft:grass_block", "minecraft:coarse_dirt", "minecraft:cobblestone"),
    ("minecraft:deepslate_bricks", "minecraft:cracked_deepslate_bricks", "minecraft:polished_deepslate", "minecraft:blackstone", "minecraft:spruce_planks", "minecraft:spruce_log", "minecraft:spruce_leaves", "minecraft:podzol", "minecraft:coarse_dirt", "minecraft:stone"),
    ("minecraft:sandstone", "minecraft:cut_sandstone", "minecraft:smooth_sandstone", "minecraft:orange_terracotta", "minecraft:acacia_planks", "minecraft:acacia_log", "minecraft:acacia_leaves", "minecraft:sand", "minecraft:red_sand", "minecraft:stone"),
    ("minecraft:prismarine_bricks", "minecraft:dark_prismarine", "minecraft:prismarine", "minecraft:sea_lantern", "minecraft:birch_planks", "minecraft:birch_log", "minecraft:azalea_leaves", "minecraft:moss_block", "minecraft:clay", "minecraft:stone"),
    ("minecraft:purpur_block", "minecraft:purpur_pillar", "minecraft:amethyst_block", "minecraft:obsidian", "minecraft:crimson_planks", "minecraft:crimson_stem", "minecraft:warped_wart_block", "minecraft:crimson_nylium", "minecraft:netherrack", "minecraft:stone"),
    ("minecraft:bricks", "minecraft:mud_bricks", "minecraft:packed_mud", "minecraft:terracotta", "minecraft:jungle_planks", "minecraft:jungle_log", "minecraft:jungle_leaves", "minecraft:moss_block", "minecraft:rooted_dirt", "minecraft:stone"),
    ("minecraft:polished_tuff", "minecraft:tuff_bricks", "minecraft:chiseled_tuff_bricks", "minecraft:calcite", "minecraft:cherry_planks", "minecraft:cherry_log", "minecraft:cherry_leaves", "minecraft:pink_petals", "minecraft:clay", "minecraft:stone"),
    ("minecraft:oxidized_copper", "minecraft:cut_copper", "minecraft:exposed_copper", "minecraft:copper_block", "minecraft:dark_oak_planks", "minecraft:dark_oak_log", "minecraft:dark_oak_leaves", "minecraft:moss_block", "minecraft:rooted_dirt", "minecraft:stone"),
    ("minecraft:prismarine", "minecraft:stone_bricks", "minecraft:calcite", "minecraft:sea_lantern", "minecraft:mangrove_planks", "minecraft:mangrove_log", "minecraft:mangrove_leaves", "minecraft:mud", "minecraft:mud_bricks", "minecraft:stone"),
    ("minecraft:basalt", "minecraft:polished_basalt", "minecraft:blackstone_bricks", "minecraft:magma_block", "minecraft:crimson_planks", "minecraft:crimson_stem", "minecraft:shroomlight", "minecraft:crimson_nylium", "minecraft:netherrack", "minecraft:stone"),
    ("minecraft:quartz_bricks", "minecraft:chiseled_quartz_block", "minecraft:smooth_quartz", "minecraft:calcite", "minecraft:birch_planks", "minecraft:birch_log", "minecraft:birch_leaves", "minecraft:snow_block", "minecraft:packed_ice", "minecraft:stone"),
    ("minecraft:iron_block", "minecraft:chain", "minecraft:anvil", "minecraft:lightning_rod", "minecraft:oak_planks", "minecraft:iron_block", "minecraft:azalea_leaves", "minecraft:grass_block", "minecraft:coarse_dirt", "minecraft:stone"),
]

# biome/settlement families alter climate, topsoil, decor and building form.
BIOMES = (
    "temperate", "alpine", "arid", "tidepool", "fungal", "overgrown",
    "crystal", "copper", "marsh", "volcanic", "glacial", "ruined",
)
PALETTE_ACCENTS = (
    "minecraft:amethyst_block", "minecraft:sea_lantern", "minecraft:glowstone",
    "minecraft:shroomlight", "minecraft:ochre_froglight", "minecraft:verdant_froglight",
    "minecraft:pearlescent_froglight", "minecraft:sculk",
)


def read_mob_names() -> list[str]:
    names = []
    if MOB_STATS.exists():
        # The canonical repository table is whitespace-aligned: level, name, then 4 numeric columns.
        for line in MOB_STATS.read_text(encoding="utf-8").splitlines():
            columns = line.split()
            if columns and columns[0].isdigit():
                names.append(" ".join(columns[1:-4]))
        source = MOB_STATS
    else:
        # Keep this generator runnable in a standalone workspace before the full repo is present.
        for line in MOB_LIST.read_text(encoding="utf-8").splitlines():
            if ". " in line and line.split(". ", 1)[0].isdigit():
                names.append(line.split(". ", 1)[1].strip())
        source = MOB_LIST
    if len(names) != 90 or len(set(names)) != 90:
        raise ValueError(f"Expected exactly 90 unique names in {source}, got {len(names)}")
    return names


def mix32(seed: int, x: int, z: int, salt: int = 0) -> float:
    """Stable lattice hash, independent of Python's randomized hash()."""
    n = (seed ^ (x * 0x9E3779B1) ^ (z * 0x85EBCA77) ^ (salt * 0xC2B2AE3D)) & 0xFFFFFFFF
    n ^= n >> 16
    n = (n * 0x7FEB352D) & 0xFFFFFFFF
    n ^= n >> 15
    n = (n * 0x846CA68B) & 0xFFFFFFFF
    n ^= n >> 16
    return n / 0xFFFFFFFF * 2.0 - 1.0


def smooth(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def value_noise(seed: int, x: float, z: float, salt: int = 0) -> float:
    ix, iz = math.floor(x), math.floor(z)
    fx, fz = smooth(x - ix), smooth(z - iz)
    a = mix32(seed, ix, iz, salt)
    b = mix32(seed, ix + 1, iz, salt)
    c = mix32(seed, ix, iz + 1, salt)
    d = mix32(seed, ix + 1, iz + 1, salt)
    return (a * (1 - fx) + b * fx) * (1 - fz) + (c * (1 - fx) + d * fx) * fz


def fbm(seed: int, x: float, z: float, octaves: int = 4, salt: int = 0) -> float:
    total = amplitude = norm = 0.0
    frequency = 1.0
    for octave in range(octaves):
        amp = 0.56 ** octave
        total += value_noise(seed, x * frequency, z * frequency, salt + octave * 17) * amp
        norm += amp
        frequency *= 2.07
    return total / norm if norm else 0.0


def thermal_erosion(heightmap: list[list[float]], seed: int, passes: int = 4) -> None:
    """Talus-angle relaxation with a deterministic, asymmetric material flux."""
    n = len(heightmap)
    for pass_no in range(passes):
        delta = [[0.0] * n for _ in range(n)]
        for x in range(1, n - 1):
            for z in range(1, n - 1):
                h = heightmap[x][z]
                candidates = []
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                    nx, nz = x + dx, z + dz
                    slope = h - heightmap[nx][nz] - (1.1 if dx and dz else 0.8)
                    if slope > 0:
                        candidates.append((nx, nz, slope))
                if candidates:
                    # Erosion is fractional and localized; the underlying island profile remains recognizable.
                    nx, nz, slope = max(candidates, key=lambda item: (item[2], mix32(seed, item[0], item[1], pass_no)))
                    flux = min(0.42, slope * (0.045 + 0.025 * (pass_no + 1)))
                    delta[x][z] -= flux
                    delta[nx][nz] += flux * 0.82
        for x in range(1, n - 1):
            for z in range(1, n - 1):
                heightmap[x][z] += delta[x][z]


@dataclass
class IslandSpec:
    index: int
    name: str
    seed: int
    biome: str
    palette: tuple[str, ...]
    structure: dict[tuple[int, int, int], str]
    heights: list[list[int]]
    mask: list[list[bool]]
    decorations: dict[tuple[int, int, int], str] = field(default_factory=dict)
    bridges: dict[tuple[int, int, int], str] = field(default_factory=dict)
    active_layer: str = "structure"

    def put(self, x: int, y: int, z: int, block: str) -> None:
        if not (0 <= x < WIDTH and 0 <= z < WIDTH and 0 <= y < HEIGHT):
            return
        target = self.structure if self.active_layer == "structure" else self.decorations if self.active_layer == "decorations" else self.bridges
        target[(x, y, z)] = block

    def top(self, x: int, z: int) -> int:
        x = max(0, min(WIDTH - 1, int(x)))
        z = max(0, min(WIDTH - 1, int(z)))
        return self.heights[x][z] if self.mask[x][z] else 40


def make_heightfield(seed: int) -> tuple[list[list[int]], list[list[bool]]]:
    raw = [[0.0] * WIDTH for _ in range(WIDTH)]
    mask = [[False] * WIDTH for _ in range(WIDTH)]
    phase = (seed % 1000003) / 1000003.0 * math.tau
    exponent = 1.55 + (seed % 137) / 260.0
    for x in range(WIDTH):
        for z in range(WIDTH):
            dx, dz = (x - CENTER) / RADIUS, (z - CENTER) / RADIUS
            # Domain warp, superellipse distance, and a multi-frequency shoreline field.
            warp_x = fbm(seed, x / 24.0, z / 24.0, 3, 71) * 0.12
            warp_z = fbm(seed, x / 27.0, z / 27.0, 3, 113) * 0.12
            wx, wz = dx + warp_x, dz + warp_z
            angle = math.atan2(wz, wx)
            radial = (abs(wx) ** exponent + abs(wz) ** exponent) ** (1.0 / exponent)
            radial *= 1.0 + 0.105 * math.sin(3.0 * angle + phase) + 0.062 * math.sin(7.0 * angle - phase * 0.7)
            radial = max(0.0, radial + 0.055 * fbm(seed, x / 13.0, z / 13.0, 3, 211))
            if radial >= 1.0:
                continue
            mask[x][z] = True
            uplift = max(0.0, 1.0 - radial ** (1.48 + 0.12 * math.sin(phase)))
            ridge = fbm(seed, x / 18.0, z / 18.0, 5, 307)
            contour = fbm(seed, x / 7.7, z / 7.7, 3, 401)
            terracing = math.sin((uplift * 10.5 + ridge * 1.8 + phase) * math.pi) * 0.75
            raw[x][z] = 34.0 + 19.0 * uplift + 7.3 * ridge + 2.0 * contour + terracing
    thermal_erosion(raw, seed)
    heights = [[0] * WIDTH for _ in range(WIDTH)]
    for x in range(WIDTH):
        for z in range(WIDTH):
            if mask[x][z]:
                heights[x][z] = max(26, min(59, round(raw[x][z])))
    return heights, mask


def carve_terrain(spec: IslandSpec) -> None:
    rng = random.Random(spec.seed ^ 0x1A51A7D)
    palette = spec.palette
    rock, rock2, rock3 = palette[0], palette[1], palette[2]
    soil = palette[8]
    top = palette[7]
    for x in range(WIDTH):
        for z in range(WIDTH):
            if not spec.mask[x][z]:
                continue
            h = spec.heights[x][z]
            radial = math.hypot((x - CENTER) / RADIUS, (z - CENTER) / RADIUS)
            irregularity = fbm(spec.seed, x / 10.0, z / 10.0, 2, 509)
            thickness = max(5, int(4 + 19 * max(0.0, 1.0 - radial) ** 1.18 + irregularity * 2.5))
            bottom = max(3, h - thickness)
            for y in range(bottom, h + 1):
                depth = h - y
                if depth == 0:
                    block = top
                elif depth <= 2:
                    block = soil
                elif y < bottom + 3:
                    block = rock3 if (x * 7 + z * 13 + y * 3 + spec.index) % 11 == 0 else rock
                else:
                    block = rock2 if (x * 3 + z * 5 + y + spec.index) % 9 == 0 else rock
                spec.put(x, y, z, block)

    # A pair of winding, widening caverns beneath the central settlement, with exposed mineral seams.
    for tunnel in range(2):
        phase = rng.random() * math.tau
        x, z = CENTER + rng.randint(-10, 10), CENTER + rng.randint(-10, 10)
        for step in range(76):
            angle = phase + step * (0.085 + tunnel * 0.018) + math.sin(step * 0.13 + phase) * 0.44
            x += math.cos(angle) * (0.75 + 0.32 * math.sin(step * 0.11))
            z += math.sin(angle) * (0.75 + 0.32 * math.cos(step * 0.09))
            cx, cz = int(round(x)), int(round(z))
            if not (8 < cx < WIDTH - 8 and 8 < cz < WIDTH - 8):
                break
            floor = max(3, spec.top(cx, cz) - rng.randint(7, 15))
            radius = 1.5 + 1.2 * (0.5 + 0.5 * math.sin(step * 0.22 + phase))
            for bx in range(cx - 3, cx + 4):
                for bz in range(cz - 3, cz + 4):
                    for by in range(floor - 2, floor + 3):
                        if (bx - cx) ** 2 + (bz - cz) ** 2 + ((by - floor) * 1.35) ** 2 <= radius ** 2:
                            spec.structure.pop((bx, by, bz), None)
            if step % 9 == 0:
                spec.put(cx, floor - 1, cz, "minecraft:glow_lichen")
                spec.put(cx + 1, floor - 1, cz, palette[3])


def add_cliffs_and_water(spec: IslandSpec) -> None:
    previous_layer = spec.active_layer
    spec.active_layer = "decorations"
    # Hanging roots, mineral needles and narrow waterfalls create a recognizable underside silhouette.
    rng = random.Random(spec.seed ^ 0xC11FF)
    for _ in range(34):
        theta = rng.random() * math.tau
        radial = rng.uniform(0.48, 0.94)
        x = round(CENTER + math.cos(theta) * radial * RADIUS)
        z = round(CENTER + math.sin(theta) * radial * RADIUS)
        h = spec.top(x, z)
        length = rng.randint(3, 13)
        material = spec.palette[9] if rng.random() < 0.72 else spec.palette[2]
        for d in range(1, length + 1):
            taper = max(0.4, 1.0 - d / (length + 2))
            spread = max(0, round(taper * 2.1))
            for dx in range(-spread, spread + 1):
                for dz in range(-spread, spread + 1):
                    if dx * dx + dz * dz <= spread * spread + 1:
                        spec.put(x + dx, h - d, z + dz, material)
        if rng.random() < 0.22:
            for d in range(2, min(length, 8)):
                spec.put(x, h - d, z, "minecraft:glow_lichen")

    # Small, seed-specific cascades are channels rather than broad fill strips.
    for _ in range(5):
        x, z = rng.randint(18, 89), rng.randint(18, 89)
        if not spec.mask[x][z]:
            continue
        h = spec.top(x, z)
        if h < 38:
            continue
        dx, dz = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
        for fall in range(5, min(23, h - 8)):
            xx, zz = x + dx * fall // 3, z + dz * fall // 3
            spec.put(xx, h - fall, zz, "minecraft:water")
            if fall % 5 == 0:
                spec.put(xx + dz, h - fall, zz - dx, "minecraft:stone")
    spec.active_layer = previous_layer


def add_bridge(spec: IslandSpec, direction: str, style: int) -> None:
    """Build an arched, railed causeway to the adjacent 108-block grid cell."""
    previous_layer = spec.active_layer
    spec.active_layer = "bridges"
    base_y = 46
    accent = spec.palette[3]
    deck = spec.palette[4]
    support = spec.palette[0]
    rail_blocks = ("minecraft:oak_fence", "minecraft:spruce_fence", "minecraft:iron_bars", "minecraft:dark_oak_fence", "minecraft:birch_fence")
    rail = rail_blocks[(style + spec.index) % len(rail_blocks)]
    # Three bridge morphologies; the island-specific phase changes post/lantern spacing.
    # Coprime permutation gives every one of the 90 islands a distinct arch rise.
    arch = 1.0 + ((spec.index * 37) % 90) * 0.065
    for t in range(34):
        if direction == "east":
            x, z = CENTER + 20 + t, CENTER
        elif direction == "west":
            x, z = CENTER - 21 - t, CENTER
        elif direction == "south":
            x, z = CENTER, CENTER + 20 + t
        else:
            x, z = CENTER, CENTER - 21 - t
        if not (0 <= x < WIDTH and 0 <= z < WIDTH):
            continue
        u = t / 32.0
        y = base_y - round(3.0 * (1.0 - u)) + round(arch * math.sin(math.pi * u))
        half_width = 2 if style % 4 else (2 + (1 if t % 7 in (0, 1) else 0))
        for lateral in range(-half_width, half_width + 1):
            xx, zz = (x, z + lateral) if direction in ("east", "west") else (x + lateral, z)
            spec.put(xx, y, zz, deck)
            if lateral in (-half_width, half_width):
                spec.put(xx, y + 1, zz, rail)
                if t % (4 + style % 3) == (spec.index % (4 + style % 3)):
                    spec.put(xx, y + 2, zz, rail)
            if lateral == 0:
                spec.put(xx, y - 1, zz, support)
        if t % (8 + style % 5) == (spec.index % (8 + style % 5)):
            spec.put(x, y + 1, z, "minecraft:lantern")
        # Suspended or masonry arch ribs distinguish the bridge families.
        if t % 4 == 0:
            drop = 2 + round(arch * math.sin(math.pi * u))
            spec.put(x, y - drop, z, accent)
    # The four cardinal links are made as compatible modular ends. Only bridges to neighbours are emitted.
    spec.active_layer = previous_layer


def add_path(spec: IslandSpec, x0: int, z0: int, x1: int, z1: int, block: str) -> None:
    steps = max(abs(x1 - x0), abs(z1 - z0), 1)
    for i in range(steps + 1):
        t = i / steps
        x, z = round(x0 + (x1 - x0) * t), round(z0 + (z1 - z0) * t)
        h = spec.top(x, z)
        for w in (-1, 0, 1):
            if abs(x1 - x0) >= abs(z1 - z0):
                spec.put(x, h + 1, z + w, block)
            else:
                spec.put(x + w, h + 1, z, block)


def add_building(spec: IslandSpec, rng: random.Random, x: int, z: int, radius: int, style: int, palette: tuple[str, ...]) -> None:
    """Create one of six structural grammars with randomized plans and roof profiles."""
    h = spec.top(x, z)
    wall, roof, trim, wood = palette[0], palette[1], palette[2], palette[4]
    floor = palette[4]
    height = rng.randint(4, 8) + style % 3
    shape = style % 6
    # Enclosed footprint; clipped circular/octagonal footprints avoid repeated box silhouettes.
    for dx in range(-radius, radius + 1):
        for dz in range(-radius, radius + 1):
            corner = max(abs(dx), abs(dz)) + 0.34 * min(abs(dx), abs(dz))
            if corner > radius + (0.2 if shape in (1, 4) else -0.15):
                continue
            if shape == 2 and (abs(dx) > radius - 1 and abs(dz) > radius - 1):
                continue
            for yoff in range(1, height + 1):
                edge = corner >= radius - 0.9
                block = wall if edge else (floor if yoff == 1 and rng.random() < 0.35 else "minecraft:air")
                if shape == 3 and yoff in (2, height - 1) and edge:
                    block = trim
                if yoff == 1 and not edge:
                    block = floor
                if block != "minecraft:air":
                    spec.put(x + dx, h + yoff, z + dz, block)
            # High narrow windows with visible lintels, varied by deterministic architecture phase.
            if (shape + dx * 3 + dz * 5 + spec.index) % 7 == 0 and abs(dx) + abs(dz) == radius:
                spec.put(x + dx, h + max(2, height // 2), z + dz, "minecraft:glass_pane")
                spec.put(x + dx, h + max(2, height // 2) + 1, z + dz, trim)
    # Swept roofs: each layer contracts differently to form domes, gables, terraces or pagodas.
    roof_height = 3 + shape % 3
    for layer in range(roof_height):
        inset = layer if shape in (0, 2, 4) else max(0, (layer + 1) // 2)
        for dx in range(-radius - 1, radius + 2):
            for dz in range(-radius - 1, radius + 2):
                d = max(abs(dx), abs(dz)) + (0.24 * min(abs(dx), abs(dz)) if shape in (1, 5) else 0)
                if radius + 0.5 - inset <= d <= radius + 1.35 - inset:
                    spec.put(x + dx, h + height + layer, z + dz, trim if layer == 0 else roof)
        if shape == 5 and layer % 2 == 0:
            spec.put(x, h + height + layer, z, trim)
    # Interior hearth, shelves, worktables and hanging lights make the structures feel occupied.
    spec.put(x, h + 2, z, "minecraft:crafting_table" if style % 2 else "minecraft:barrel")
    spec.put(x, h + height - 1, z, "minecraft:lantern")
    if shape in (1, 3, 5):
        for cardinal in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            spec.put(x + cardinal[0] * radius, h + 1, z + cardinal[1] * radius, wood)


def add_settlement(spec: IslandSpec) -> None:
    rng = random.Random(spec.seed ^ 0xB017D1)
    palette = spec.palette
    road = palette[1] if spec.index % 3 else "minecraft:gravel"
    # Radial star roads follow the actual eroded height field, not a flat grid.
    spokes = 5 + spec.index % 4
    offset = rng.random() * math.tau
    for i in range(spokes):
        angle = offset + math.tau * i / spokes
        reach = rng.randint(21, 30)
        x1, z1 = round(CENTER + math.cos(angle) * reach), round(CENTER + math.sin(angle) * reach)
        add_path(spec, CENTER, CENTER, x1, z1, road)
        # Each settlement has a different arcane/industrial plaza geometry.
        if i % 2 == 0:
            radius = 3 + (i + spec.index) % 3
            for deg in range(0, 360, 7 + spec.index % 5):
                a = math.radians(deg) + offset / 3
                x, z = round(CENTER + radius * math.cos(a)), round(CENTER + radius * math.sin(a))
                spec.put(x, spec.top(x, z) + 1, z, palette[3])

    # Seeded Poisson-like building sites with minimum separation.
    sites: list[tuple[int, int, int]] = []
    attempts = 0
    while len(sites) < 11 and attempts < 160:
        attempts += 1
        angle, radial = rng.random() * math.tau, rng.uniform(10, 35)
        x, z = round(CENTER + math.cos(angle) * radial), round(CENTER + math.sin(angle) * radial)
        if not (6 <= x < WIDTH - 6 and 6 <= z < WIDTH - 6 and spec.mask[x][z]):
            continue
        radius = rng.randint(3, 5)
        if all((x - px) ** 2 + (z - pz) ** 2 > (radius + pr + 4) ** 2 for px, pz, pr in sites):
            sites.append((x, z, radius))
    for n, (x, z, radius) in enumerate(sites):
        add_building(spec, rng, x, z, radius, (spec.index * 11 + n * 7 + rng.randrange(97)) % 18, palette)
        # Terraced gardens, crop beds and water cisterns are individually placed around each home.
        if n % 3 == 0:
            gx, gz = x + rng.randint(-8, 8), z + rng.randint(-8, 8)
            ground = spec.top(gx, gz)
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    spec.put(gx + dx, ground + 1, gz + dz, "minecraft:farmland" if abs(dx) < 2 and abs(dz) < 2 else palette[3])
                    if abs(dx) < 2 and abs(dz) < 2 and rng.random() > 0.35:
                        spec.put(gx + dx, ground + 2, gz + dz, "minecraft:wheat")
        if n % 4 == 1:
            cx, cz = x + rng.randint(-7, 7), z + rng.randint(-7, 7)
            ch = spec.top(cx, cz)
            for deg in range(0, 360, 30):
                a = math.radians(deg)
                spec.put(cx + round(3 * math.cos(a)), ch + 1, cz + round(3 * math.sin(a)), palette[2])
            spec.put(cx, ch + 1, cz, "minecraft:water")

    # Unique landmark taxonomy, not a generic tower copied across the archipelago.
    landmark_style = spec.index % 9
    x = CENTER + round(5 * math.sin(spec.index * 1.73))
    z = CENTER + round(5 * math.cos(spec.index * 1.29))
    h = spec.top(x, z)
    rng2 = random.Random(spec.seed ^ 0x1A4D)
    if landmark_style in (0, 5):  # spiral watchtower / bell spire
        levels = 13 + spec.index % 11
        for y in range(1, levels + 1):
            a = y * (0.49 + (spec.index % 5) * 0.035)
            xx, zz = round(x + 3 * math.cos(a)), round(z + 3 * math.sin(a))
            for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                spec.put(x + dx * 3, h + y, z + dz * 3, palette[0])
            spec.put(xx, h + y, zz, palette[4] if y % 4 else palette[2])
            if y % 5 == 0:
                spec.put(x, h + y, z, "minecraft:lantern")
        spec.put(x, h + levels + 1, z, "minecraft:lightning_rod")
    elif landmark_style in (1, 6):  # radial observatory / armillary ring
        radius, layers = 9 + spec.index % 5, 7 + spec.index % 4
        for y in range(1, layers + 1):
            for deg in range(0, 360, 4):
                angle = math.radians(deg) + y * 0.085
                rr = radius * (0.78 + 0.22 * math.sin(3 * angle + spec.index))
                xx, zz = round(x + rr * math.cos(angle)), round(z + rr * math.sin(angle))
                if y == 1 or y == layers or deg % 20 == 0:
                    spec.put(xx, h + y, zz, palette[2] if y % 2 else palette[0])
        spec.put(x, h + layers, z, "minecraft:beacon")
    elif landmark_style in (2, 7):  # giant living tree / branching canopy
        trunk_height = 18 + spec.index % 10
        for y in range(1, trunk_height + 1):
            offset = round(0.10 * y * math.sin(y * 0.42 + spec.index))
            spec.put(x + offset, h + y, z, palette[5])
            if y % 4 == 0:
                spec.put(x + offset + 1, h + y, z, palette[5])
        for branch in range(7 + spec.index % 5):
            a = branch * math.tau / (7 + spec.index % 5) + spec.index
            start_y = h + trunk_height * (0.42 + 0.05 * (branch % 4))
            for d in range(2, 12):
                xx, zz = round(x + math.cos(a) * d), round(z + math.sin(a) * d)
                yy = round(start_y + d * 0.46 + math.sin(d * 0.6 + branch) * 1.5)
                spec.put(xx, yy, zz, palette[5])
                if d > 5:
                    for dx in range(-2, 3):
                        for dz in range(-2, 3):
                            if dx * dx + dz * dz <= 5:
                                spec.put(xx + dx, yy + 1 + (d % 2), zz + dz, palette[6])
    elif landmark_style in (3, 8):  # stepped amphitheatre / monumental ring
        for ring in range(2, 13):
            yy = h + 1 + ring // 2
            for deg in range(0, 360, max(3, 14 - ring // 2)):
                a = math.radians(deg) + spec.index * 0.11
                rr = ring + 0.18 * math.sin(5 * a + spec.index)
                xx, zz = round(x + rr * math.cos(a)), round(z + rr * math.sin(a))
                spec.put(xx, yy, zz, palette[(ring + spec.index) % 4])
        spec.put(x, h + 8, z, "minecraft:bell")
    else:  # floating crystal cluster with math-rotated ribs
        for arm in range(7):
            a = arm * math.tau / 7 + spec.index * 0.17
            length = 7 + arm % 4
            for d in range(length):
                xx, zz = round(x + math.cos(a) * d), round(z + math.sin(a) * d)
                yy = h + 2 + d + round(2 * math.sin(d * 0.75 + arm))
                spec.put(xx, yy, zz, palette[2] if d % 3 else palette[3])
                if d % 3 == 0:
                    spec.put(xx, yy + 1, zz, "minecraft:glowstone")
    # Staggered marker stones and a mob-themed habitat centerpiece.
    for i in range(7 + spec.index % 6):
        a = i * math.tau / (7 + spec.index % 6) + rng2.random() * 0.25
        rr = rng2.randint(30, 40)
        xx, zz = round(CENTER + rr * math.cos(a)), round(CENTER + rr * math.sin(a))
        if spec.mask[xx][zz]:
            yy = spec.top(xx, zz)
            for d in range(1, 3 + (i + spec.index) % 4):
                spec.put(xx, yy + d, zz, palette[(i + spec.index) % 4])
            if i % 2:
                spec.put(xx, yy + 3, zz, "minecraft:lantern")


def add_biome_decor(spec: IslandSpec) -> None:
    previous_layer = spec.active_layer
    spec.active_layer = "decorations"
    rng = random.Random(spec.seed ^ 0xDEC0)
    tree_count = 6 + spec.index % 13
    for tree in range(tree_count):
        angle = rng.random() * math.tau
        radial = rng.uniform(9, 39)
        x, z = round(CENTER + math.cos(angle) * radial), round(CENTER + math.sin(angle) * radial)
        if not spec.mask[x][z]:
            continue
        h = spec.top(x, z)
        trunk = rng.randint(4, 10)
        twist = rng.random() * math.tau
        for y in range(1, trunk + 1):
            xx = x + round(math.sin(y * 0.32 + twist) * (0.25 if tree % 2 else 0.55))
            spec.put(xx, h + y, z, spec.palette[5])
        canopy_radius = rng.randint(2, 4)
        crown_y = h + trunk
        for dx in range(-canopy_radius, canopy_radius + 1):
            for dz in range(-canopy_radius, canopy_radius + 1):
                for dy in range(-2, 3):
                    q = dx * dx + dz * dz + (dy * 1.45) ** 2
                    if q <= canopy_radius * canopy_radius + 1 and rng.random() > 0.04:
                        spec.put(x + dx, crown_y + dy, z + dz, spec.palette[6])
    # Rock gardens, flowers, mushrooms, reeds and lit habitat details use Poisson-like spacing.
    clutter: set[tuple[int, int]] = set()
    for i in range(210 + spec.index % 73):
        x, z = rng.randrange(8, WIDTH - 8), rng.randrange(8, WIDTH - 8)
        if not spec.mask[x][z] or any((x - px) ** 2 + (z - pz) ** 2 < 5 for px, pz in clutter):
            continue
        clutter.add((x, z))
        h = spec.top(x, z)
        roll = rng.random()
        if roll < 0.18:
            spec.put(x, h + 1, z, rng.choice(("minecraft:fern", "minecraft:large_fern", "minecraft:dead_bush", "minecraft:short_grass")))
        elif roll < 0.31:
            spec.put(x, h + 1, z, rng.choice(("minecraft:poppy", "minecraft:azure_bluet", "minecraft:cornflower", "minecraft:oxeye_daisy", "minecraft:blue_orchid")))
        elif roll < 0.41:
            spec.put(x, h + 1, z, rng.choice(("minecraft:brown_mushroom", "minecraft:red_mushroom", "minecraft:crimson_fungus", "minecraft:warped_fungus")))
        elif roll < 0.50:
            for y in range(1, rng.randint(2, 5)):
                spec.put(x, h + y, z, "minecraft:bamboo")
        elif roll < 0.62:
            spec.put(x, h + 1, z, spec.palette[3])
            if rng.random() < 0.22:
                spec.put(x, h + 2, z, "minecraft:lantern")
        elif roll < 0.72:
            # Relief-coupled boulder with a mineral/surface highlight.
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if abs(dx) + abs(dz) <= 2:
                        spec.put(x + dx, h + 1 + (abs(dx) + abs(dz) == 0), z + dz, spec.palette[rng.randrange(3)])
        elif roll < 0.78:
            spec.put(x, h + 1, z, "minecraft:campfire" if rng.random() < 0.5 else "minecraft:lantern")
    spec.active_layer = previous_layer


def build_island(index: int, name: str, global_seed: int, grid_x: int, grid_z: int) -> IslandSpec:
    seed = (global_seed + index * 0x9E3779B97F4A7C15) & 0xFFFFFFFF
    # Every island gets a unique palette tuple: one of 12 construction families
    # crossed with an island-exclusive light/mineral accent (12 x 8 combinations).
    palette_index = (index - 1) % len(PALETTES)
    accent_index = (index - 1) // len(PALETTES)
    palette_base = PALETTES[palette_index]
    palette = palette_base[:3] + (PALETTE_ACCENTS[accent_index],) + palette_base[4:]
    # The habitat descriptor is also per-mob unique, not a repeated biome label.
    species_key = name.casefold().replace(" ", "_").replace("-", "_")
    biome = f"{BIOMES[(index - 1) % len(BIOMES)]}_{species_key}"
    heights, mask = make_heightfield(seed)
    spec = IslandSpec(index=index, name=name, seed=seed, biome=biome, palette=palette, structure={}, heights=heights, mask=mask)
    carve_terrain(spec)
    add_cliffs_and_water(spec)
    add_settlement(spec)
    add_biome_decor(spec)
    # The per-mob glyph is a decorative-layer feature, not part of the island mass.
    spec.active_layer = "decorations"
    flag_x, flag_z = CENTER + 2, CENTER - 4
    flag_y = spec.top(flag_x, flag_z) + 7 + (index % 8)
    spec.put(flag_x, flag_y, flag_z, "minecraft:oak_fence")
    for j, char in enumerate(name[:7]):
        # Codepoint parity maps each letter into a unique 3x3 woven banner motif.
        code = ord(char)
        for bit in range(9):
            if (code >> (bit % 7)) & 1:
                spec.put(flag_x + (bit % 3) - 1, flag_y + 1 + j * 2 + bit // 3, flag_z, palette[(j + bit + index) % 4])
    spec.active_layer = "structure"
    # Adjacent cells receive compatible bridge endpoints; network is a connected 10x9 grid.
    for direction, allowed in (
        ("east", grid_x < 9), ("west", grid_x > 0),
        ("south", grid_z < 8), ("north", grid_z > 0),
    ):
        if allowed:
            add_bridge(spec, direction, (index * 5 + seed % 7) % 9)
    return spec


# ---------------------------- Minimal NBT encoder ----------------------------
TAG_END, TAG_BYTE, TAG_INT, TAG_STRING, TAG_LIST, TAG_COMPOUND, TAG_INT_ARRAY = 0, 1, 3, 8, 9, 10, 11


def nbt_name(name: str) -> bytes:
    encoded = name.encode("utf-8")
    return struct.pack(">H", len(encoded)) + encoded


def tag(tag_type: int, name: str, payload: bytes) -> bytes:
    return bytes((tag_type,)) + nbt_name(name) + payload


def nbt_string(value: str) -> bytes:
    encoded = value.encode("utf-8")
    return struct.pack(">H", len(encoded)) + encoded


def compound_payload(entries: Iterable[bytes]) -> bytes:
    return b"".join(entries) + bytes((TAG_END,))


def int_list(values: Iterable[int]) -> bytes:
    values = tuple(values)
    return bytes((TAG_LIST,)) + bytes((TAG_INT,)) + struct.pack(">i", len(values)) + b"".join(struct.pack(">i", value) for value in values)


def write_structure(path: Path, blocks: dict[tuple[int, int, int], str], data_version: int) -> str:
    if not blocks:
        raise ValueError(f"Refusing to write an empty structure at {path}")
    palette_names = sorted(set(blocks.values()))
    palette_ids = {name: i for i, name in enumerate(palette_names)}
    palette_payload = bytes((TAG_COMPOUND,)) + struct.pack(">i", len(palette_names)) + b"".join(
        compound_payload((tag(TAG_STRING, "Name", nbt_string(name)),)) for name in palette_names
    )
    ordered = sorted(blocks.items(), key=lambda item: (item[0][1], item[0][2], item[0][0]))
    block_payload = bytes((TAG_COMPOUND,)) + struct.pack(">i", len(ordered))
    block_payload += b"".join(
        compound_payload((
            tag(TAG_LIST, "pos", int_list(pos)[1:]),
            tag(TAG_INT, "state", struct.pack(">i", palette_ids[block])),
        )) for pos, block in ordered
    )
    root = compound_payload((
        tag(TAG_INT, "DataVersion", struct.pack(">i", data_version)),
        tag(TAG_STRING, "author", nbt_string("ServerMMO procedural island generator")),
        tag(TAG_LIST, "size", int_list((WIDTH, HEIGHT, WIDTH))[1:]),
        tag(TAG_LIST, "palette", palette_payload),
        tag(TAG_LIST, "blocks", block_payload),
        tag(TAG_LIST, "entities", bytes((TAG_COMPOUND,)) + struct.pack(">i", 0)),
    ))
    payload = bytes((TAG_COMPOUND,)) + nbt_name("") + root
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", compresslevel=9, mtime=0) as gz:
            gz.write(payload)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mcfunction_template_call(index: int, x: int, z: int) -> str:
    return f"place template {NAMESPACE}:islands/island_{index:02d} ~{x} ~ ~{z}"


def make_datapack(out_dir: Path, names: list[str], seed: int, pack_format: tuple[int, int], data_version: int) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    structures_dir = out_dir / "data" / NAMESPACE / "structure" / "islands"
    functions = out_dir / "data" / NAMESPACE / "function"
    tags = out_dir / "data" / "minecraft" / "tags" / "function"
    structures_dir.mkdir(parents=True)
    functions.mkdir(parents=True)
    tags.mkdir(parents=True)
    teleport = functions / "teleport"
    teleport.mkdir()

    specs = []
    hashes = set()
    unique_palettes = set()
    unique_habitats = set()
    for i, name in enumerate(names, 1):
        gx, gz = (i - 1) % 10, (i - 1) // 10
        spec = build_island(i, name, seed, gx, gz)
        palette_signature = tuple(spec.palette)
        if palette_signature in unique_palettes or spec.biome in unique_habitats:
            raise RuntimeError(f"Repeated palette or habitat on island {i}")
        unique_palettes.add(palette_signature)
        unique_habitats.add(spec.biome)
        layer_data = (
            ("base", spec.structure),
            ("decor", spec.decorations),
            ("bridges", spec.bridges),
        )
        layer_manifest = {}
        for layer_name, blocks in layer_data:
            path = structures_dir / f"{layer_name}_{i:02d}.nbt"
            digest = write_structure(path, blocks, data_version)
            if digest in hashes:
                raise RuntimeError(f"Non-unique {layer_name} template generated for island {i}")
            hashes.add(digest)
            layer_manifest[layer_name] = {"blocks": len(blocks), "sha256": digest}
        specs.append({
            "id": i, "name": name, "biome_style": spec.biome,
            "teleport_y": spec.top(CENTER, CENTER) + 2,
            "palette": list(spec.palette), "layers": layer_manifest,
        })
        print(
            f"[{i:02d}/90] {name}: base {len(spec.structure):,}, "
            f"decor {len(spec.decorations):,}, bridges {len(spec.bridges):,} blocks"
        )
        del spec

    description = "ServerMMO — 90 уникальных процедурных небесных островов, связанных мостами"
    # 26.3+ uses format ranges; older releases use the legacy integer pack_format key.
    pack_meta = {
        "pack": (
            {"min_format": list(pack_format), "max_format": list(pack_format), "description": description}
            if pack_format[0] >= 100
            else {"pack_format": pack_format[0], "description": description}
        )
    }
    (out_dir / "pack.mcmeta").write_text(json.dumps(pack_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (tags / "load.json").write_text(json.dumps({"values": [f"{NAMESPACE}:load"]}, indent=2) + "\n", encoding="utf-8")
    (tags / "tick.json").write_text(json.dumps({"values": [f"{NAMESPACE}:tick"]}, indent=2) + "\n", encoding="utf-8")
    (functions / "load.mcfunction").write_text(
        "# Scoreboards used by the look-direction ray and per-player build request.\n"
        "scoreboard objectives add sm_island trigger\n"
        "scoreboard objectives add sm_island_tp trigger\n"
        "scoreboard objectives add sm_ray dummy\n"
        "scoreboard objectives add sm_steps dummy\n"
        "scoreboard objectives add sm_choice dummy\n"
        "scoreboard objectives add sm_job dummy\n"
        "scoreboard players set #busy sm_job 0\n"
        "scoreboard players set #index sm_job 0\n"
        "scoreboard players set #end sm_job 0\n"
        "scoreboard players set #choice sm_job 0\n"
        "scoreboard players set #phase sm_job 0\n"
        "kill @e[type=minecraft:marker,tag=servermmo.island_builder]\n"
        "scoreboard players enable @a sm_island\n"
        "scoreboard players enable @a sm_island_tp\n"
        "tellraw @a {\"text\":\"ServerMMO Islands загружен. Постройка: /function servermmo:build/all; один остров: /function servermmo:build/island_01. Телепорт: /function servermmo:teleport/island_01 (номера 01..90).\",\"color\":\"gold\"}\n",
        encoding="utf-8",
    )
    (functions / "tick.mcfunction").write_text(
        "scoreboard players enable @a sm_island\n"
        "scoreboard players enable @a sm_island_tp\n"
        "execute as @a[scores={sm_island=1..91}] at @s run function servermmo:build/start\n"
        "execute as @a[scores={sm_island_tp=1..90}] if score #busy sm_job matches 1 run function servermmo:teleport/building\n"
        "execute as @a[scores={sm_island_tp=1..90}] unless score #busy sm_job matches 1 unless entity @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] run function servermmo:teleport/no_islands\n"
        "execute as @a[scores={sm_island_tp=1..90}] unless score #busy sm_job matches 1 at @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] run function servermmo:teleport/dispatch\n",
        encoding="utf-8",
    )
    (teleport / "no_islands.mcfunction").write_text(
        'tellraw @s {"text":"Острова ещё не построены: выполни /function servermmo:build/all.","color":"red"}\n'
        "scoreboard players set @s sm_island_tp 0\n",
        encoding="utf-8",
    )
    (teleport / "building.mcfunction").write_text(
        'tellraw @s {"text":"Острова ещё строятся — телепорт будет доступен после завершения.","color":"yellow"}\n'
        "scoreboard players set @s sm_island_tp 0\n",
        encoding="utf-8",
    )
    (teleport / "clear_origin.mcfunction").write_text(
        "execute as @e[type=minecraft:marker,tag=servermmo.island_origin] at @s run forceload remove ~ ~\n"
        "kill @e[type=minecraft:marker,tag=servermmo.island_origin]\n",
        encoding="utf-8",
    )
    (teleport / "dispatch.mcfunction").write_text(
        "execute if score @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] sm_choice matches 91 run function servermmo:teleport/dispatch_full\n"
        "execute unless score @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] sm_choice matches 91 if score @s sm_island_tp = @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] sm_choice run function servermmo:teleport/dispatch_single\n"
        "execute unless score @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] sm_choice matches 91 unless score @s sm_island_tp = @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] sm_choice run function servermmo:teleport/not_built\n",
        encoding="utf-8",
    )
    (teleport / "dispatch_full.mcfunction").write_text(
        "\n".join(
            f"execute if score @s sm_island_tp matches {index} run function servermmo:teleport/target_{index:02d}"
            for index in range(1, 91)
        ) + "\n",
        encoding="utf-8",
    )
    (teleport / "dispatch_single.mcfunction").write_text(
        "\n".join(
            f"execute if score @s sm_island_tp matches {index} run function servermmo:teleport/target_{index:02d}"
            for index in range(1, 91)
        ) + "\n",
        encoding="utf-8",
    )
    for index, island in enumerate(specs, 1):
        gx, gz = (index - 1) % 10, (index - 1) // 10
        full_x = gx * WIDTH - 5 * WIDTH + CENTER
        full_z = gz * WIDTH - 4 * WIDTH - CENTER + CENTER
        teleport_label = json.dumps(
            {"text": f"Телепорт: остров {index} — {island['name']}", "color": "green"},
            ensure_ascii=False,
        )
        teleport_lines = [
            "scoreboard players set @s sm_island_tp 0",
            f"execute if score @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] sm_choice matches 91 run tp @s ~{full_x} ~{island['teleport_y']} ~{full_z}",
            f"execute unless score @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] sm_choice matches 91 run tp @s ~ ~{island['teleport_y']} ~",
            f"tellraw @s {teleport_label}",
        ]
        (teleport / f"target_{index:02d}.mcfunction").write_text("\n".join(teleport_lines) + "\n", encoding="utf-8")
        (teleport / f"island_{index:02d}.mcfunction").write_text(
            "\n".join((
                f"scoreboard players set @s sm_island_tp {index}",
                "execute if score #busy sm_job matches 1 run function servermmo:teleport/building",
                "execute unless score #busy sm_job matches 1 unless entity @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] run function servermmo:teleport/no_islands",
                "execute unless score #busy sm_job matches 1 at @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1] run function servermmo:teleport/dispatch",
            )) + "\n",
            encoding="utf-8",
        )
    (teleport / "not_built.mcfunction").write_text(
        'tellraw @s {"text":"Этот остров не входит в последнюю одиночную постройку. Построй всю сетку: /function servermmo:build/all.","color":"red"}\n'
        "scoreboard players set @s sm_island_tp 0\n",
        encoding="utf-8",
    )
    build = functions / "build"
    build.mkdir()
    (build / "all.mcfunction").write_text(
        "scoreboard players set @s sm_island 91\n"
        "function servermmo:build/start\n",
        encoding="utf-8",
    )
    for index in range(1, 91):
        (build / f"island_{index:02d}.mcfunction").write_text(
            f"scoreboard players set @s sm_island {index}\n"
            "function servermmo:build/start\n",
            encoding="utf-8",
        )
    (build / "start.mcfunction").write_text(
        'execute if score #busy sm_job matches 1 run tellraw @s {"text":"Уже выполняется одна генерация островов; попробуйте позже.","color":"red"}\n'
        "execute if score #busy sm_job matches 1 run scoreboard players set @s sm_island 0\n"
        "execute unless score #busy sm_job matches 1 run function servermmo:build/prepare_ray\n",
        encoding="utf-8",
    )
    (build / "prepare_ray.mcfunction").write_text(
        "scoreboard players operation @s sm_choice = @s sm_island\n"
        "scoreboard players set @s sm_island 0\n"
        "scoreboard players set #busy sm_job 1\n"
        "scoreboard players set @s sm_ray 96\n"
        "execute at @s anchored eyes positioned ^ ^ ^0.25 run function servermmo:build/ray\n",
        encoding="utf-8",
    )
    (build / "ray.mcfunction").write_text(
        "# Stop at the first non-air block; otherwise keep marching along the eye vector.\n"
        "execute unless block ~ ~ ~ #minecraft:air run return run function servermmo:build/hit\n"
        "scoreboard players remove @s sm_ray 1\n"
        "execute if score @s sm_ray matches 1.. positioned ^ ^ ^0.5 run function servermmo:build/ray\n"
        "execute if score @s sm_ray matches 0 run function servermmo:build/max_range\n",
        encoding="utf-8",
    )
    (build / "hit.mcfunction").write_text(
        "# A marker preserves the look-derived origin while templates are paced over time.\n"
        "execute positioned ~ ~25 ~ run function servermmo:build/queue\n",
        encoding="utf-8",
    )
    (build / "max_range.mcfunction").write_text(
        "# No block was hit: use the 48-block ray endpoint as the placement anchor.\n"
        "execute positioned ~ ~25 ~ run function servermmo:build/queue\n",
        encoding="utf-8",
    )
    (build / "queue.mcfunction").write_text(
        "scoreboard players operation #choice sm_job = @s sm_choice\n"
        "scoreboard players set #phase sm_job 1\n"
        'tellraw @s {"text":"Этап 1/3: размещение основы островов.","color":"gold"}\n'
        "scoreboard players set #index sm_job 1\n"
        "execute if score #choice sm_job matches 91 run scoreboard players set #end sm_job 90\n"
        "execute unless score #choice sm_job matches 91 run scoreboard players set #end sm_job 1\n"
        "function servermmo:teleport/clear_origin\n"
        'summon minecraft:marker ~ ~ ~ {Tags:["servermmo.island_origin"]}\n'
        "scoreboard players operation @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1,sort=nearest] sm_choice = #choice sm_job\n"
        "execute at @e[type=minecraft:marker,tag=servermmo.island_origin,limit=1,sort=nearest] run forceload add ~ ~\n"
        'summon minecraft:marker ~ ~ ~ {Tags:["servermmo.island_builder"]}\n'
        "schedule function servermmo:build/next 2t replace\n",
        encoding="utf-8",
    )
    (build / "next.mcfunction").write_text(
        "execute if score #index sm_job <= #end sm_job as @e[type=minecraft:marker,tag=servermmo.island_builder,limit=1] at @s run function servermmo:build/place_current\n"
        "execute if score #index sm_job > #end sm_job run function servermmo:build/advance_phase\n",
        encoding="utf-8",
    )
    phase_lines = {"base": [], "decor": [], "bridges": []}
    for i in range(1, 91):
        gx, gz = (i - 1) % 10, (i - 1) // 10
        x_all, z_all = gx * WIDTH - 5 * WIDTH, gz * WIDTH - 4 * WIDTH - CENTER
        for layer in phase_lines:
            phase_lines[layer].append(
                f"execute if score #index sm_job matches {i} if score #choice sm_job matches 91 "
                f"run place template {NAMESPACE}:islands/{layer}_{i:02d} ~{x_all} ~ ~{z_all}"
            )
            phase_lines[layer].append(
                f"execute if score #index sm_job matches {i} unless score #choice sm_job matches 91 "
                f"run place template {NAMESPACE}:islands/{layer}_{i:02d} ~-54 ~ ~-54"
            )
    for layer, lines in phase_lines.items():
        (build / f"place_{layer}.mcfunction").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (build / "place_current.mcfunction").write_text(
        "\n".join((
            "execute if score #phase sm_job matches 1 run function servermmo:build/place_base",
            "execute if score #phase sm_job matches 2 run function servermmo:build/place_decor",
            "execute if score #phase sm_job matches 3 run function servermmo:build/place_bridges",
            "scoreboard players add #index sm_job 1",
            "schedule function servermmo:build/next 2t replace",
        )) + "\n",
        encoding="utf-8",
    )
    (build / "advance_phase.mcfunction").write_text(
        'execute if score #phase sm_job matches 1 run tellraw @a {"text":"Этап 2/3: размещение декораций.","color":"gold"}\n'
        'execute if score #phase sm_job matches 2 run tellraw @a {"text":"Этап 3/3: прокладка мостов между островами.","color":"gold"}\n'
        "scoreboard players add #phase sm_job 1\n"
        "scoreboard players set #index sm_job 1\n"
        "execute if score #phase sm_job matches 2..3 run schedule function servermmo:build/next 2t replace\n"
        "execute if score #phase sm_job matches 4 as @e[type=minecraft:marker,tag=servermmo.island_builder,limit=1] at @s run function servermmo:build/finish\n",
        encoding="utf-8",
    )
    (build / "finish.mcfunction").write_text(
        "kill @s\n"
        "scoreboard players set #busy sm_job 0\n"
        'tellraw @a {"text":"Все 3 этапа генерации островов завершены.","color":"green"}\n',
        encoding="utf-8",
    )

    manifest = {
        "seed": seed,
        "island_count": len(specs),
        "grid": {"columns": 10, "rows": 9, "cell_stride_blocks": WIDTH},
        "islands": specs,
    }
    (out_dir / "islands.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "README.txt").write_text(readme_text(pack_format, seed), encoding="utf-8")


def readme_text(pack_format: tuple[int, int], seed: int) -> str:
    return f"""ServerMMO Sky-Islands datapack
================================

Сборка: 90 уникальных островов, одна точка для всего архипелага, мосты в сетке 10x9.
Размер каждого template: {WIDTH} x {HEIGHT} x {WIDTH}; шаг сетки: {WIDTH} блоков.
Seed генерации: {seed}
Целевой format: {pack_format[0]}.{pack_format[1]} (Java/Paper 26.3). Для другой версии укажите
--pack-format и --data-version при повторном запуске генератора.

Установка в репозитории
-----------------------
1. Обновите репозиторий командой git pull.
2. Запустите start-server.bat в корне репозитория: он устанавливает datapack
   из zip в каталог мира внутри server/ и запускает Paper. Для установки без
   перезапуска используйте install-islands.bat, затем выполните /reload.
3. Встаньте в Верхнем мире, наведитесь на точку размещения и введите в игровом чате:
     /function servermmo:build/all
   Это размещает все 90 островов с мостовой сетью; точка взгляда становится
   центром архипелага, остров 1 находится у северо-западного края. Сетка занимает
   примерно 1080 x 972 блоков.
4. Для отдельного острова используйте /function servermmo:build/island_01
   (замените 01 на номер от 01 до 90). Номер связан с уровнем и именем моба.
5. После завершения телепортируйтесь на нужный остров:
     /function servermmo:teleport/island_01
   Замените 01 на нужный номер от 01 до 90. Работает для последней построенной
   сетки или для острова, если последним запускали генерацию одного острова.

Генерация разделена на три последовательных этапа по всей сетке:
1. Основы 90 островов — рельеф, скалы, здания и главные ориентиры.
2. Декор — растительность, водопады, мелкие детали и символы мобов.
3. Мосты — отдельный проход, соединяющий острова по сетке.
Каждый шаблон размещается отдельно раз в 2 игровых тика; этапы не смешиваются.
Для всех островов это около 27 секунд минимального времени, плюс загрузка блоков.
Один остров (1..90) проходит все три этапа только для выбранной ячейки.
Одновременно допускается только одна генерация.

Трассировка начинается от глаз игрока и идёт в направлении взгляда до первого
не-воздушного блока (максимум 48 блоков). Если луч не попал в блок, применяется
его дальняя точка. Архипелаг размещается на 25 блоков выше найденной точки.
Постройки не очищают пространство и не проверяют свободную область: заранее
выберите пустую площадку в Верхнем мире. Всё равно сначала проверьте на копии
мира и сделайте резервную копию.

Генератор Python
----------------
В исходном репозитории:
  python3 tools/generate_islands.py --seed {seed} --output build/servermmo-islands

Только стандартная библиотека Python. Скрипт создаёт datapack и NBT templates;
сам сервер Python не запускает. Алгоритмы включают warped superellipse coastline,
фрактальный value-noise/fBm, термическую эрозию с talus flux, подземные тоннели,
пуассоновское размещение зданий и декора, несколько грамматик крыш/архитектуры,
ландмарки с математическими кривыми и мосты с арками/перилами.

Уникальность проверяется SHA-256 всего NBT каждого template; одинаковых templates
в одной сборке генератор не допускает. Материалы и неизбежные функциональные
элементы (например, мосты/фонари) могут встречаться повторно, но форма рельефа,
seed, планировка, архитектурные параметры, декор и итоговый NBT у всех 90 разные.

Гайды, на которые опирается генерация
------------------------------------
- Datapack Wiki, Raycasting: https://datapack.wiki/guide/misc/raycasts
- Ajaya Ramachandran, Procedural Terrain Generator (noise, biomes, tapering,
  erosion and voxel shading): https://github.com/AjayaRamachandran/Procedural-Terrain-Generator
- Procedurally Generating Islands (radial falloff and layered noise):
  https://plaxdev.wordpress.com/2017/05/04/procedurally-generating-islands/

Примечание: datapack templates используют ванильную команду place template.
Выберите совместимый format для установленной версии сервера до установки.
"""


def zip_pack(pack_dir: Path, zip_path: Path) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in sorted(pack_dir.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(pack_dir).as_posix())


def parse_pack_format(value: str) -> tuple[int, int]:
    try:
        parts = value.split(".", 1)
        major = int(parts[0])
        minor = int(parts[1]) if len(parts) == 2 else 0
    except ValueError as exc:
        raise argparse.ArgumentTypeError("format must be an integer or major.minor, e.g. 81 or 121.0") from exc
    if major < 1 or minor < 0:
        raise argparse.ArgumentTypeError("pack format components must be positive")
    return major, minor


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=20261004, help="World-shape seed")
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "servermmo-islands", help="Datapack directory")
    parser.add_argument("--zip", type=Path, default=ROOT / "servermmo-islands-datapack.zip", help="Output datapack zip")
    parser.add_argument("--pack-format", type=parse_pack_format, default=PACK_FORMAT_DEFAULT, help="Datapack format, e.g. 121.0 or legacy 81")
    parser.add_argument("--data-version", type=int, default=DATA_VERSION_DEFAULT)
    args = parser.parse_args()
    names = read_mob_names()
    make_datapack(args.output, names, args.seed, args.pack_format, args.data_version)
    zip_pack(args.output, args.zip)
    print(f"Datapack: {args.zip} ({args.zip.stat().st_size:,} bytes)")
    print(f"NBT templates: {len(list((args.output / 'data' / NAMESPACE / 'structure' / 'islands').glob('*.nbt')))}")


if __name__ == "__main__":
    main()
