#!/usr/bin/env python3
"""Salmon River habitat — речная среда обитания лосося (не буквально лосося,
а habitat: извилистое русло, пороги, плесы, каменистые перекаты, валуны,
береговая растительность, водопад и смотровая площадка).

Строится по методу дерева (tree method): ствол A (рельеф с руслом и водой)
заcommitается первым; каждый последующий слой проверяется против всех
предыдущих. Conflict branch-over-branch разрешается переделкой предыдущей
ветки. Детерминированная генерация, stdlib only, без Minecraft runtime.
"""
from collections import deque
from pathlib import Path
import hashlib
import json
import math
import zipfile

from generate_harbor import (
    Tree, base, full_cube, full_top, full_bottom, support_problem,
    PASSABLE, noise,
)

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'salmon_prototype'
ORIGIN = (2000, 2000)
BOUNDS = (-58, 58, 92, 168, -58, 58)
BATCH_COMMANDS = 256
BATCH_BLOCKS = 6000
BUILD_VERSION = 1
DISPATCH_PAGE = 32

# River bathymetry / morphology constants.
WATER_TOP = 140            # уровень воды в русле
RIVER_HALF = 4             # половина ширины русла
RIFFLE_Z = (-40, -26, -12, 2, 16, 30, 44)   # пороги (нерестовые перекаты)
POOL_Z = (-32, -18, -4, 10, 24, 38)         # плесы (глубокие участки)
WATERFALL_Z = -44          # водопад / каскад
VIEWPOINT_Z = 0            # смотровая площадка
PATH_SIDE = 1              # тропа по правому берегу (+x от русла)

# Walkable landmarks are computed in walkable_landmarks() from the actual
# path/viewpoint feet positions, so they always sit on reachable ground.


def blend(a, b, t):
    t = max(0, min(1, t)); t = t*t*(3-2*t)
    return a*(1-t)+b*t


def river_center(z):
    # Meandering channel centreline (sinusoidal wander along the flow axis).
    return 7*math.sin(z*0.075) + 3*math.cos(z*0.13) + 1


def in_river(x, z):
    return abs(x - river_center(z)) <= RIVER_HALF


def river_dist(x, z):
    return abs(x - river_center(z)) - RIVER_HALF


def riverbed_top(x, z):
    # Base bathymetry: depth ~6 below water, gentle scour variation.
    return WATER_TOP - 6 + int(2*math.sin(x*0.30+z*0.20))


def bank_surface(x, z):
    # Bank height rises away from the channel; never below the water level.
    d = max(0.0, river_dist(x, z))
    y = 143 + 2.5*(1 - math.exp(-d/8)) + 1.2*math.sin(x*0.12)*math.cos(z*0.09)
    return round(max(y, WATER_TOP + 3))


class RiverHabitat:
    def __init__(self):
        self.world = {}
        self.heights = {}
        self.snapshots = {}
        self.build_tree = Tree(self.world)
        self.stage = 1

    # --- primitive writers ---
    def set(self, x, y, z, block):
        if block == 'air':
            self.world.pop((x, y, z), None)
        else:
            self.world[(x, y, z)] = block

    def box(self, x0, y0, z0, x1, y1, z1, b):
        for x in range(min(x0, x1), max(x0, x1)+1):
            for y in range(min(y0, y1), max(y0, y1)+1):
                for z in range(min(z0, z1), max(z0, z1)+1):
                    self.set(x, y, z, b)

    def column(self, x, z, y0, y1, b):
        for y in range(min(y0, y1), max(y0, y1)+1):
            self.set(x, y, z, b)

    def commit_layer(self, name, build_fn, is_trunk=False):
        writes = build_fn() or {}
        revs = self.build_tree.commit(name, writes, is_trunk=is_trunk)
        return revs

    # --- Stem layer A: terrain, channel bed, water ---
    def terrain(self):
        xmin, xmax, zmin, zmax = BOUNDS[0], BOUNDS[1], BOUNDS[4], BOUNDS[5]
        for x in range(xmin, xmax+1):
            for z in range(zmin, zmax+1):
                if in_river(x, z):
                    # Channel: stone/andesite bed with a sand/gravel floor.
                    top = riverbed_top(x, z)
                    for y in range(92, top+1):
                        if y <= top-1:
                            n = noise(x, y, z) % 100
                            b = 'stone' if n < 70 else 'andesite'
                        else:  # top layer: sand/gravel resting on solid stone
                            n = noise(x, y, z) % 100
                            b = 'sand' if n < 40 else 'gravel'
                        self.set(x, y, z, b)
                    # Water fills from just above the bed to the water surface.
                    for y in range(top+1, WATER_TOP+1):
                        self.set(x, y, z, 'water')
                    self.heights[x, z] = top
                else:
                    # Bank: solid ground rising away from the channel.
                    top = bank_surface(x, z)
                    for y in range(92, top+1):
                        if y >= top-1:
                            b = 'grass_block' if y == top else 'dirt'
                        elif y >= top-4:
                            b = 'dirt'
                        else:
                            n = noise(x, y, z) % 100
                            b = 'stone' if n < 70 else 'andesite'
                        self.set(x, y, z, b)
                    self.heights[x, z] = top
        self.snapshots[1] = dict(self.world)
        return self.world

    # --- Bank path (branch B): continuous shoreline trail ---
    def path(self):
        writes = {}
        for z in range(-50, 49):
            cx = round(river_center(z))
            px = cx + RIVER_HALF + PATH_SIDE
            if not (BOUNDS[0] <= px <= BOUNDS[1]):
                continue
            y = bank_surface(px, z)
            n = noise(px, 0, z) % 3
            b = ['stone_bricks', 'cobblestone', 'mossy_stone_bricks'][n]
            writes[(px, y, z)] = b
            # Occasional stepping stones across the bank shoulder.
            if z % 6 == 0:
                writes[(px+1, y, z)] = 'stone_bricks'
        return writes

    # --- C: riffles (spawning gravel runs, shallow fast water) ---
    def riffles(self):
        writes = {}
        for z in RIFFLE_Z:
            for x in range(-RIVER_HALF, RIVER_HALF+1):
                rx = round(river_center(z)) + x
                if not in_river(rx, z):
                    continue
                # Shallow bed: raise the floor, lay gravel/cobble, flow on top.
                bed = WATER_TOP - 2
                # Fill the carved-out region with solid stone so the gravel
                # floor has support below it.
                for y in range(riverbed_top(rx, z)+1, bed):
                    writes[(rx, y, z)] = 'stone'
                for y in range(bed, bed+1):
                    n = noise(rx, y, z) % 2
                    writes[(rx, y, z)] = 'gravel' if n else 'stone'
                for y in range(bed+1, WATER_TOP+1):
                    writes[(rx, y, z)] = 'flowing_water'
        return writes

    # --- C: pools (deeper resting water) ---
    def pools(self):
        writes = {}
        for z in POOL_Z:
            for x in range(-RIVER_HALF, RIVER_HALF+1):
                rx = round(river_center(z)) + x
                if not in_river(rx, z):
                    continue
                bed = WATER_TOP - 10
                # Carve the bed deeper; fill with water to the surface.
                for y in range(riverbed_top(rx, z)+1, bed+1):
                    writes[(rx, y, z)] = 'air'
                for y in range(bed, bed+1):
                    n = noise(rx, y, z) % 3
                    writes[(rx, y, z)] = ['sand', 'gravel', 'stone'][n]
                for y in range(bed+1, WATER_TOP+1):
                    writes[(rx, y, z)] = 'water'
        return writes

    # --- D: boulders (river rocks and bank erratics) ---
    def boulders(self):
        writes = {}
        # Rocks standing in the channel (riffle shoals and pool edges).
        for z in RIFFLE_Z:
            for x in (-RIVER_HALF+1, RIVER_HALF-1):
                rx = round(river_center(z)) + x
                bed = WATER_TOP - 2
                for y in range(bed, bed+2):
                    writes[(rx, y, z)] = 'stone' if noise(rx, y, z) % 2 else 'cobblestone'
        for z in POOL_Z:
            for x in (-RIVER_HALF+1, RIVER_HALF-1):
                rx = round(river_center(z)) + x
                bed = WATER_TOP - 10
                for y in range(bed, bed+2):
                    writes[(rx, y, z)] = 'stone'
        # Bank erratics: scattered glacial boulders on the shoulders.
        for z in range(-50, 49, 7):
            for side in (-1, 1):
                bx = round(river_center(z)) + (RIVER_HALF + PATH_SIDE)*side + (2 if side > 0 else -2)
                if not (BOUNDS[0] <= bx <= BOUNDS[1]):
                    continue
                by = bank_surface(bx, z)
                for y in range(by, by+2):
                    writes[(bx, y, z)] = 'stone' if noise(bx, y, z) % 2 else 'cobblestone'
        return writes

    # --- C: waterfall / cascade at the head of the river ---
    def waterfall(self):
        writes = {}
        z = WATERFALL_Z
        cx = round(river_center(z))
        # Stone ledge raised above the waterline; water spills over it.
        ledge = WATER_TOP + 3
        for x in range(cx-RIVER_HALF, cx+RIVER_HALF+1):
            for y in range(WATER_TOP+1, ledge+1):
                writes[(x, y, z)] = 'stone' if noise(x, y, z) % 2 else 'andesite'
        # Falling water from the ledge down to the bed.
        for x in range(cx-RIVER_HALF, cx+RIVER_HALF+1):
            for y in range(WATER_TOP, ledge):
                writes[(x, y, z)] = 'falling_water'
        # Plunge pool below the ledge: deeper, filled with water.
        bed = WATER_TOP - 8
        for x in range(cx-RIVER_HALF, cx+RIVER_HALF+1):
            for y in range(bed+1, WATER_TOP):
                writes[(x, y, z)] = 'water'
            writes[(x, bed, z)] = 'gravel'
        return writes

    # --- D: bank vegetation (trees, shrubs, grass, flowers) ---
    def vegetation(self):
        writes = {}
        xmin, xmax, zmin, zmax = BOUNDS[0], BOUNDS[1], BOUNDS[4], BOUNDS[5]
        for z in range(-50, 49, 3):
            for x in range(xmin, xmax+1):
                d = river_dist(x, z)
                if d < 4:            # keep the immediate channel clear
                    continue
                top = bank_surface(x, z)
                n = noise(x, 0, z) % 100
                if d > 10 and n < 8:
                    # Tree: birch/oak, log column + leaves canopy.
                    h = 5
                    tree = 'birch_log' if noise(x, 1, z) % 2 else 'oak_log'
                    for y in range(top+1, top+1+h):
                        writes[(x, y, z)] = f'{tree}[axis=y]'
                    for dx in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            cx2, cz2 = x+dx, z+dz
                            if not (xmin <= cx2 <= xmax and zmin <= cz2 <= zmax):
                                continue
                            for y in range(top+h, top+h+2):
                                writes[(cx2, y, cz2)] = 'birch_leaves'
                elif n < 18:
                    # Shrubs and ferns on the mid-bank.
                    writes[(x, top+1, z)] = ['dead_bush', 'fern', 'azalea'][noise(x, 2, z) % 3]
                if n > 70:
                    writes[(x, top+1, z)] = 'short_grass'
                if noise(x, 3, z) % 5 == 0:
                    writes[(x, top+1, z)] = 'dandelion' if noise(x, 4, z) % 2 else 'poppy'
        return writes

    # --- C: viewpoint platform overlooking a riffle ---
    def viewpoint(self):
        writes = {}
        z = VIEWPOINT_Z
        cx = round(river_center(z))
        px = cx + RIVER_HALF + PATH_SIDE + 1
        base_y = bank_surface(px, z)
        deck_y = base_y          # deck flush with the bank so it is walkable
        # Deck slabs on the bank surface, railed on the water side.
        for x in range(px-1, px+2):
            for zz in range(z-1, z+2):
                writes[(x, deck_y, zz)] = 'stone_brick_slab'
        # Railing on the water-facing edge column.
        for zz in range(z-1, z+2):
            writes[(px+1, deck_y+1, zz)] = 'spruce_fence'
        # Lantern post beside the deck, lantern on top.
        for y in range(deck_y+1, deck_y+3):
            writes[(px-1, y, z-1)] = 'oak_log[axis=y]'
        writes[(px-1, deck_y+3, z-1)] = 'lantern'
        return writes

    # --- Build as a tree of ordered layers ---
    def build(self):
        self.tree_revisions = []
        def layer(name, fn, is_trunk=False):
            revs = self.commit_layer(name, fn, is_trunk=is_trunk)
            self.tree_revisions.extend((name, *r) for r in revs)

        layer('A_terrain', self.terrain, is_trunk=True)
        layer('B_path', self.path)
        layer('C_riffles', self.riffles)
        layer('C_pools', self.pools)
        layer('D_boulders', self.boulders)
        layer('C_waterfall', self.waterfall)
        layer('D_vegetation', self.vegetation)
        layer('C_viewpoint', self.viewpoint)
        self.snapshots[2] = dict(self.world)
        layer('Z_fix_half_states', self.fix_half_block_states)
        layer('Z_fix_log_axis', self.fix_log_axis)
        self.snapshots[3] = dict(self.world)
        return self

    def tree_report(self):
        t = self.build_tree
        branches = []
        for name, cells, revisions, is_trunk in t.branches:
            branches.append({'branch': name, 'trunk': is_trunk,
                             'cells': len(cells), 'revisions': len(revisions)})
        return {'branches': branches,
                'branch_count': len(branches),
                'revision_count': sum(b['revisions'] for b in branches),
                'conflicts': self.tree_revisions}

    def fix_half_block_states(self):
        w = self.world
        for (x, y, z), b in list(w.items()):
            name = base(b)
            if name.endswith('_slab') and 'type=' not in b:
                above = w.get((x, y+1, z), 'air')
                below = w.get((x, y-1, z), 'air')
                if full_cube(below) and not full_cube(above):
                    t = 'bottom'
                elif full_cube(above) and not full_cube(below):
                    t = 'top'
                elif full_cube(above) and full_cube(below):
                    t = 'bottom'
                else:
                    if base(above).endswith('_slab'):
                        t = 'top'
                    elif base(below).endswith('_slab'):
                        t = 'bottom'
                    else:
                        u2 = w.get((x, y+2, z), 'air'); d2 = w.get((x, y-2, z), 'air')
                        t = 'top' if full_cube(u2) else 'bottom'
                w[(x, y, z)] = f'{b}[type={t}]'
            elif name.endswith('_trapdoor') and 'half=' not in b:
                above = w.get((x, y+1, z), 'air')
                below = w.get((x, y-1, z), 'air')
                if base(above).endswith('_trapdoor'):
                    h = 'bottom'
                elif base(below).endswith('_trapdoor'):
                    h = 'top'
                else:
                    h = 'bottom'
                head, rest = b.split('[', 1)
                props = rest.rstrip(']').split(',')
                props.append(f'half={h}')
                w[(x, y, z)] = f'{head}[{", ".join(props)}]'

    def fix_log_axis(self):
        w = self.world
        for (x, y, z), b in list(w.items()):
            name = base(b)
            if name.endswith('_log') and 'axis=' not in b:
                above = base(w.get((x, y+1, z), 'air'))
                below = base(w.get((x, y-1, z), 'air'))
                if name in (above, below):
                    # Vertical run: declare the grain axis explicitly.
                    w[(x, y, z)] = f'{b}[axis=y]'


def commands_for(changes):
    rows = {}
    for (x, y, z), b in changes.items():
        rows.setdefault((y, z, b), []).append(x)
    result = []
    for (y, z, b), xs in sorted(rows.items(), key=lambda item: (2 if item[0][2] == 'lantern[hanging=true]' else 1 if item[0][2].startswith('ladder[') else 0, item[0])):
        xs.sort(); first = last = xs[0]
        def emit(a, c):
            ox, oz = ORIGIN
            if a == c:
                return (f'setblock {a+ox} {y} {z+oz} minecraft:{b}', 1)
            return (f'fill {a+ox} {y} {z+oz} {c+ox} {y} {z+oz} minecraft:{b}', c-a+1)
        for x in xs[1:]:
            if x == last+1:
                last = x
            else:
                result.append(emit(first, last)); first = last = x
        result.append(emit(first, last))
    return result


def batches(commands):
    batch = []; cost = 0
    for cmd, n in commands:
        if n > BATCH_BLOCKS:
            raise ValueError('command exceeds batch block budget')
        if batch and (len(batch) >= BATCH_COMMANDS or cost + n > BATCH_BLOCKS):
            yield batch; batch = []; cost = 0
        batch.append(cmd); cost += n
    if batch:
        yield batch


def reachable_feet(h):
    """Approximate two-block clearance along the bank path and viewpoint."""
    world = h.world
    def free(x, y, z):
        return base(world.get((x, y, z), 'air')) in PASSABLE
    def ladder(x, y, z):
        return base(world.get((x, y, z), 'air')) == 'ladder'
    def clear(p):
        x, y, z = p
        return free(x, y, z) and free(x, y+1, z)
    def floor(x, y, z):
        b = base(world.get((x, y-1, z), 'air'))
        return (b not in PASSABLE and b != 'water'
                and not b.endswith(('_fence', '_wall'))
                and b not in {'lantern', 'potted_fern', 'campfire'})
    cx = round(river_center(-48))
    sx = cx + RIVER_HALF + PATH_SIDE
    sy = bank_surface(sx, -48) + 1
    start = (sx, sy, -48)
    if not (clear(start) and floor(*start)):
        return set()
    seen = {start}; queue = deque([start])
    while queue:
        x, y, z = queue.popleft()
        climbing = ladder(x, y, z) or ladder(x, y+1, z)
        candidates = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (-1, 0, 1):
                p = x+dx, y+dy, z+dz
                if dy == 1 and not free(x, y+2, z):
                    continue
                if floor(*p) or ladder(*p) or ladder(p[0], p[1]+1, p[2]):
                    candidates.append(p)
        if climbing:
            for dy in (-1, 1):
                p = x, y+dy, z
                if floor(*p) or ladder(*p) or ladder(p[0], p[1]+1, p[2]):
                    candidates.append(p)
        for p in candidates:
            if p not in seen and clear(p):
                seen.add(p); queue.append(p)
    return seen


def walkable_landmarks():
    """Landmark positions computed from the actual path/viewpoint feet."""
    marks = {}
    for z in (-50, -44, -40, -32, -18, 2, 10, 38, 48):
        cx = round(river_center(z))
        px = cx + RIVER_HALF + PATH_SIDE
        py = bank_surface(px, z)
        marks[f'bank_{z}'] = (px, py+1, z)
    # Viewpoint deck feet (deck slab sits at bank_surface, feet one above).
    z = VIEWPOINT_Z
    cx = round(river_center(z))
    px = cx + RIVER_HALF + PATH_SIDE + 1
    deck_y = bank_surface(px, z)
    marks['viewpoint'] = (px, deck_y+1, z)
    return marks


def validate(h):
    problems = []
    xmin, xmax, ymin, ymax, zmin, zmax = BOUNDS
    solid = {p: b for p, b in h.world.items() if b != 'air'}
    for (x, y, z), b in solid.items():
        if not (xmin <= x <= xmax and ymin <= y <= ymax and zmin <= z <= zmax):
            problems.append(f'out of bounds {(x, y, z)}')
        problem = support_problem(h.world, (x, y, z), b)
        if problem:
            problems.append(problem)
    # Whole solid geometry must be connected (water links to its bed/banks).
    seen = set(); start = next(iter(solid)); queue = deque([start]); seen.add(start)
    while queue:
        x, y, z = queue.popleft()
        for p in ((x+1, y, z), (x-1, y, z), (x, y+1, z), (x, y-1, z), (x, y, z+1), (x, y, z-1)):
            if p in solid and p not in seen:
                seen.add(p); queue.append(p)
    detached = set(solid) - seen
    if detached:
        problems.append(f'{len(detached)} disconnected voxels; examples: {sorted(detached)[:10]}')
    reachable = reachable_feet(h)
    for name, pos in walkable_landmarks().items():
        if pos not in reachable:
            problems.append(f'unreachable landmark {name} {pos}')
    return problems


def write_pack(h):
    fn = PACK / 'data/salmon/function'; fn.mkdir(parents=True, exist_ok=True)
    for stale in (fn / 'build').glob('b*.mcfunction'):
        stale.unlink()
    def write(name, lines):
        p = fn / f'{name}.mcfunction'; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('\n'.join(lines) + '\n')
    meta = {'pack': {'description': 'Salmon River habitat 0.1 — ручной запуск',
                     'min_format': [121, 0], 'max_format': [121, 0]}}
    (PACK / 'pack.mcmeta').write_text(json.dumps(meta, ensure_ascii=False, indent=2) + '\n')
    tags = PACK / 'data/minecraft/tags/function'; tags.mkdir(parents=True, exist_ok=True)
    for tag in ('load', 'tick'):
        (tags / f'{tag}.json').write_text(json.dumps({'values': [f'salmon:{tag}']}) + '\n')
    def tell(text):
        return 'tellraw @a ' + json.dumps({'text': '[Река] ' + text, 'color': 'gold'}, ensure_ascii=False)
    write('load', ['scoreboard objectives add salmon_job dummy',
                   'scoreboard players add #active salmon_job 0',
                   'scoreboard players add #running salmon_job 0',
                   'scoreboard players add #done salmon_job 0',
                   'scoreboard players add #idx salmon_job 0', 'scoreboard players add #phase salmon_job 0',
                   'scoreboard players add #total salmon_job 0',
                   f'execute if score #active salmon_job matches 1 unless score #build_version salmon_job matches {BUILD_VERSION} run function salmon:incompatible',
                   tell('Река 0.1 загружена. Сам не строится. /function salmon:start')])
    write('incompatible', ['scoreboard players set #running salmon_job 0',
                           tell('Задание другой версии остановлено. /function salmon:cancel, затем /function salmon:start.')])
    write('start', ['execute unless score #active salmon_job matches 1 unless score #done salmon_job matches 1 run function salmon:begin',
                    'execute if score #active salmon_job matches 1 if score #running salmon_job matches 0 run function salmon:resume',
                    'execute if score #done salmon_job matches 1 unless score #active salmon_job matches 1 run ' + tell('Река уже построена. Повторный start ничего не стирает. Для ПОЛНОЙ перестройки: /function salmon:rebuild')])
    write('rebuild', ['execute if score #active salmon_job matches 1 run ' + tell('Сначала /function salmon:cancel. Перестройка сотрёт рабочую область.'),
                      'execute unless score #active salmon_job matches 1 run function salmon:begin'])
    xmin, xmax, ymin, ymax, zmin, zmax = BOUNDS; ox, oz = ORIGIN
    chunks = [(x*16, z*16) for x in range((xmin+ox)//16, (xmax+ox)//16+1) for z in range((zmin+oz)//16, (zmax+oz)//16+1)]
    acquire = []; release = []; ready = ['scoreboard players set #ready salmon_job 1']
    for i, (x, z) in enumerate(chunks):
        acquire.extend([f'scoreboard players set #owned{i} salmon_job 0',
                        f'execute store success score #chunk{i} salmon_job run forceload query {x} {z}',
                        f'execute if score #chunk{i} salmon_job matches 0 store success score #owned{i} salmon_job run forceload add {x} {z}',
                        f'execute if score #chunk{i} salmon_job matches 0 unless score #owned{i} salmon_job matches 1 run scoreboard players set #tickets salmon_job 0'])
        release.extend([f'execute if score #build_version salmon_job matches 2.. if score #owned{i} salmon_job matches 1 run forceload remove {x} {z}',
                        f'execute unless score #build_version salmon_job matches 2.. if score #chunk{i} salmon_job matches 0 run forceload remove {x} {z}'])
        ready.append(f'execute unless loaded {x} 144 {z} run scoreboard players set #ready salmon_job 0')
    write('acquire', ['execute in minecraft:overworld run ' + line for line in acquire])
    write('release', ['execute in minecraft:overworld run ' + line for line in release])
    write('check_ready', ['execute in minecraft:overworld run ' + line for line in ready])
    begin = ['scoreboard players set #active salmon_job 1', 'scoreboard players set #running salmon_job 0',
             f'scoreboard players set #build_version salmon_job {BUILD_VERSION}',
             'scoreboard players set #idx salmon_job 0', 'scoreboard players set #phase salmon_job 0',
             'scoreboard players set #done salmon_job 0', 'scoreboard players set #wait salmon_job 0',
             'scoreboard players set #clock salmon_job -40', 'scoreboard players set #tickets salmon_job 1']
    write('armed', ['scoreboard players set #running salmon_job 1',
                    tell('Жду готовности чанков. Область будет ЗАМЕНЕНА.')])
    write('failed', ['function salmon:release', 'scoreboard players set #active salmon_job 0',
                     'scoreboard players set #running salmon_job 0',
                     tell('Не удалось принудительно загрузить все чанки. Стройка НЕ началась.')])
    write('pause', ['execute if score #active salmon_job matches 1 run scoreboard players set #running salmon_job 0',
                    tell('Пауза. Добавленные чанки остаются загружены до завершения или /function salmon:cancel.')])
    write('resume', [f'execute if score #active salmon_job matches 1 if score #build_version salmon_job matches {BUILD_VERSION} run function salmon:continue',
                     f'execute if score #active salmon_job matches 1 unless score #build_version salmon_job matches {BUILD_VERSION} run function salmon:incompatible'])
    write('continue', ['scoreboard players set #wait salmon_job 0', 'scoreboard players set #clock salmon_job 0',
                       'scoreboard players set #running salmon_job 1', tell('Продолжаю с проверкой чанков.')])
    write('cancel', ['execute if score #active salmon_job matches 1 run function salmon:abort'])
    write('abort', ['scoreboard players set #running salmon_job 0', 'function salmon:release',
                    'scoreboard players set #active salmon_job 0', 'scoreboard players set #done salmon_job 0',
                    tell('Отменено. Изменённые блоки не восстановлены.')])
    write('finish', ['scoreboard players set #running salmon_job 0', 'function salmon:release',
                     'scoreboard players set #active salmon_job 0', 'scoreboard players set #done salmon_job 1',
                     tell('Река 0.1 готова. /function salmon:visit')])
    write('visit', [f'execute if score #done salmon_job matches 1 unless score #active salmon_job matches 1 in minecraft:overworld run tp @s {ORIGIN[0]+14} {148} {ORIGIN[1]+0}',
                    'execute unless score #done salmon_job matches 1 run tellraw @s {"text":"[Река] Сначала дождись завершения стройки. /function salmon:status","color":"yellow"}'])
    status = {'text': '[Река] ', 'color': 'gold', 'extra': []}
    for label, score in (('активно: ', '#active'), (' | работает: ', '#running'), (' | этап: ', '#phase'), (' | порция: ', '#idx'), (' / ', '#total'), (' | готово: ', '#done')):
        status['extra'].extend([{'text': label}, {'score': {'name': score, 'objective': 'salmon_job'}}])
    write('status', ['tellraw @s ' + json.dumps(status, ensure_ascii=False)])
    clear = []
    for x in range(xmin, xmax+1):
        for y in range(ymin, ymax+1, 40):
            end = min(ymax, y+39)
            clear.append((f'fill {x+ox} {y} {zmin+oz} {x+ox} {end} {zmax+oz} minecraft:air', (end-y+1)*(zmax-zmin+1)))
    phases = [('1/3: очистка области, рельеф и русло', clear + commands_for(h.snapshots[1]))]
    for stage, label in ((2, '2/3: тропа, пороги, плесы, валуны и водопад'), (3, '3/3: растительность и смотровая')):
        prev = h.snapshots[stage-1]
        changes = {p: b for p, b in h.snapshots[stage].items() if prev.get(p) != b}
        phases.append((label, commands_for(changes)))
    leaves = []; index = 0; counts = []
    for stage, (label, commands) in enumerate(phases, 1):
        phase_batches = list(batches(commands)); counts.append(len(phase_batches))
        for j, lines in enumerate(phase_batches):
            if j == 0:
                lines = [f'scoreboard players set #phase salmon_job {stage}', tell(label)] + lines
            write(f'build/b{index:04}', lines)
            leaves.append(f'execute if score #idx salmon_job matches {index} in minecraft:overworld run function salmon:build/b{index:04}')
            index += 1
    dispatch = []
    for stale in (fn / 'dispatch').glob('p*.mcfunction'):
        stale.unlink()
    for i in range(0, index, DISPATCH_PAGE):
        name = f'dispatch/p{i//DISPATCH_PAGE:03}'
        write(name, leaves[i:i+DISPATCH_PAGE])
        dispatch.append(f'execute if score #idx salmon_job matches {i}..{min(index-1, i+DISPATCH_PAGE-1)} run function salmon:{name}')
    dispatch += ['scoreboard players add #idx salmon_job 1', f'execute if score #idx salmon_job matches {index}.. run function salmon:finish']
    write('step', dispatch)
    write('begin', begin + [f'scoreboard players set #total salmon_job {index}', 'function salmon:acquire',
                           'execute if score #tickets salmon_job matches 1 run function salmon:armed',
                           'execute if score #tickets salmon_job matches 0 run function salmon:failed'])
    write('tick', [f'execute if score #active salmon_job matches 1 if score #build_version salmon_job matches {BUILD_VERSION} if score #running salmon_job matches 1 run scoreboard players add #clock salmon_job 1',
                   f'execute if score #active salmon_job matches 1 if score #build_version salmon_job matches {BUILD_VERSION} if score #running salmon_job matches 1 if score #clock salmon_job matches 4.. run function salmon:advance'])
    write('advance', ['scoreboard players set #clock salmon_job 0', 'function salmon:check_ready',
                      'execute if score #ready salmon_job matches 0 run function salmon:wait',
                      'execute if score #ready salmon_job matches 1 run scoreboard players set #wait salmon_job 0',
                      'execute if score #ready salmon_job matches 1 in minecraft:overworld run function salmon:step'])
    write('wait', ['scoreboard players add #wait salmon_job 4',
                   'execute if score #wait salmon_job matches 200.. run function salmon:timeout'])
    write('timeout', ['scoreboard players set #running salmon_job 0',
                      tell('Чанки не готовы за 10 секунд ожидания. Пауза, прогресс сохранён. /function salmon:resume или /function salmon:cancel.')])
    archive = ROOT / 'salmon_prototype.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(PACK.rglob('*')):
            if p.is_file():
                info = zipfile.ZipInfo(str(p.relative_to(PACK)), date_time=(2026, 12, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, p.read_bytes())
    return {'build_version': BUILD_VERSION, 'walkable_landmarks': len(walkable_landmarks()),
            'solid_blocks': sum(b != 'air' for b in h.world.values()), 'batches': counts,
            'min_seconds_at_20tps': math.ceil(index*4/20)+2,
            'functions': len(list(fn.rglob('*.mcfunction'))),
            'zip_bytes': archive.stat().st_size}


def audit_orientations(h):
    """Reuse the shared orientation checks on the salmon world."""
    from audit_orientations import (check_facing_into_wall, check_logs,
                                    check_stairs, check_slabs, check_trapdoors,
                                    check_doors, parse_props)
    world = h.world
    issues = []
    for (x, y, z), b in sorted(world.items()):
        name, props = parse_props(b)
        for check in (check_facing_into_wall, check_logs, check_stairs,
                      check_slabs, check_trapdoors, check_doors):
            issue = check(world, (x, y, z), name, props)
            if issue:
                issues.append(issue)
    return issues


def main():
    h = RiverHabitat().build()
    problems = validate(h)
    if problems:
        raise SystemExit('\n'.join(problems))
    ori = audit_orientations(h)
    if ori:
        raise SystemExit('\n'.join(ori))
    stats = write_pack(h)
    report = {'checks': 'static only; no Minecraft runtime test',
              'issues': problems, 'orientation_issues': ori,
              'tree': h.tree_report(), **stats}
    (ROOT / 'salmon_validation.json').write_text(json.dumps(report, indent=2) + '\n')
    (ROOT / 'salmon_orientation_audit.json').write_text(json.dumps({'issue_count': len(ori), 'issues': ori}, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
