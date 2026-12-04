#!/usr/bin/env python3
"""Flying Isle — летающая гора TITANIC-масштаба (лесной остров, река по центру).

Не плита: рваный диск радиуса ~80 с 3-слойным FBM-noise (сдвиг края 15-25),
верх с холмами/плато/каньоном реки, низ — сужающийся вниз конус-шип со
стратиграфией. Соблюдаются анти-куб, анти-ряд и анти-бедность протоколы.

Метод дерева: ствол A (остров с руслом) commitается первым, каждый слой
проверяется против предыдущих. Детерминированная генерация, stdlib only.
"""
from collections import deque
from pathlib import Path
import hashlib
import json
import math
import re
import zipfile

from generate_harbor import (
    Tree, base, full_cube, full_top, full_bottom, support_problem,
    PASSABLE, noise, commands_for, batches,
)

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'isle_prototype'
ORIGIN = (5000, 5000)          # уже не используется в пайке — island строится относительно игрока
BOUNDS = (-115, 115, 88, 190, -115, 115)
Y_OFFSET = 10 - BOUNDS[2]      # local Y = y + Y_OFFSET → остров дно на +10 выше игрока
BATCH_COMMANDS = 256
BATCH_BLOCKS = 6000
BUILD_VERSION = 1
DISPATCH_PAGE = 32

# --- Isle morphology -------------------------------------------------------
RADIUS = 80            # базовый радиус острова
FOREST_Y = 168         # уровень леса (верх острова)
WATER_LEVEL = 166      # уровень воды в русле/озере
CANYON_DEPTH = 5       # глубина каньона реки от уровня леса
RIVER_HALF = 3         # половина ширины русла (4-6 блоков)
RIVERBED_Y = FOREST_Y - CANYON_DEPTH
THICK = 75             # максимальная толщина конуса-шипа
TITAN_Z = 8            # z-позиция Дерева-Титана (развилка/изгиб реки)
BRIDGE_Z = -8          # z-позиция руин моста через каньон
POOL_Z = 18            # расширение-заводь
LAKE_Z = -65           # центр кратерного озера на севере

# Анти-куб: 3 слоя FBM для сдвига края.
def fbm(x, z, octaves=3, freq=0.03, amp=1.0):
    v = 0.0; n = 0.0; a = amp; f = freq
    for _ in range(octaves):
        cx = round(x * f); cz = round(z * f)
        v += (noise(cx, 0, cz) / 0xFFFFFFFF) * a
        n += a; a *= 0.5; f *= 2.1
    return v / n if n else 0.0


def edge_displace(x, z):
    """Ragged edge displacement: 3 FBM layers with edge shift, ±20 блоков."""
    r = math.hypot(x, z)
    if r == 0:
        return 0.0
    theta = math.atan2(z, x)
    e = 0.0
    e += 9.0 * math.sin(3 * theta + fbm(x, z, 2, 0.04))
    e += 6.0 * math.sin(5 * theta + fbm(x * 2 + 1000, z * 2, 2, 0.04))
    e += 5.0 * math.sin(7 * theta + fbm(x * 3 + 2000, z * 3, 2, 0.04))
    return e


def is_isle(x, z):
    return math.hypot(x, z) < RADIUS + edge_displace(x, z)


def river_center(z):
    """S-изгибы русла с севера (озеро) на юг (края острова)."""
    if z <= -58:
        return 0.0
    if z >= 78:
        return 7.0 * math.sin(78 * 0.06 + 1.0) + 6.0 * math.cos(78 * 0.10)
    if z < 0:
        return 9.0 * math.sin(z * 0.07) + 5.0 * math.cos(z * 0.12)
    return 7.0 * math.sin(z * 0.06 + 1.0) + 6.0 * math.cos(z * 0.10)


def canyon_half(z):
    """Половина ширины каньона; расширение-заводь в середине."""
    if abs(z - POOL_Z) < 8:
        return 4
    return RIVER_HALF


def in_canyon(x, z):
    return abs(x - round(river_center(z))) <= canyon_half(z)


def in_lake(x, z):
    return abs(x) <= 7 and -74 <= z <= -56


def lake_bed_y():
    return RIVERBED_Y


def surface_height(x, z):
    """Верх острова: холмы + 2 плато + каньон/озеро."""
    # холмы перепадом 5-10
    h = FOREST_Y + 4.5 * (fbm(x, z, 3, 0.025) - 0.5) * 2
    # два плато: северное (с озером) и восточное
    for (cx, cz, r, lift) in ((0, LAKE_Z, 20, 4.0), (42, -10, 14, 3.5)):
        d = math.hypot(x - cx, z - cz)
        if d < r:
            t = (1 - d / r)
            h = h * (1 - t) + (FOREST_Y + lift) * t
    if in_lake(x, z):
        return WATER_LEVEL
    if in_canyon(x, z):
        return WATER_LEVEL
    return round(max(h, RIVERBED_Y))


def cone_thickness(x, z):
    """Толщина конуса-шипа: сужается к краю, острый внизу.

    На границе остаётся скалистый обрыв минимальной высоты (не единичные
    плавающие блоки); нависания 3-7 блоков добавляет рваный край."""
    r = math.hypot(x, z) / (RADIUS + 18)
    t = THICK * (1.0 - r ** 1.35)
    # скалистый обрыв на границе: минимум высоты, чтобы поверхность имела поддержку
    t = max(t, 12.0)
    # рваные нависания края 3-7 блоков: край шероховат
    if r > 0.70:
        t += 5.0 * (fbm(x, z, 2, 0.06) - 0.5) * 2
    return max(12.0, t)


def strata(depth, x, y, z):
    """Стратиграфия сверху вниз."""
    if depth <= 0:
        return None
    if depth <= 3:
        return 'dirt'
    n = noise(x, y, z) % 100
    if depth <= 11:
        if n < 35: return 'dirt'
        if n < 60: return 'stone'
        if n < 80: return 'andesite'
        return 'stone'          # gravel в глубину ставит support_problem
    if depth <= 32:
        if n < 45: return 'stone'
        if n < 62: return 'diorite'
        if n < 80: return 'cobblestone'
        if n < 92: return 'coal_ore'
        return 'iron_ore'
    # самое острие
    if n % 2: return 'deepslate'
    return 'tuff'


def surface_block(x, z):
    """Палитра земли (анти-бедность x10)."""
    n = noise(x, 0, z) % 100
    if n < 40: return 'grass_block'
    if n < 55: return 'moss_block'
    if n < 67: return 'dirt'
    if n < 77: return 'coarse_dirt'
    if n < 85: return 'rooted_dirt'
    if n < 92: return 'podzol'
    return 'grass_block'


def bank_block(x, z):
    """Береговая палитра реки (3 блока вширь)."""
    n = noise(x + 500, 0, z + 500) % 100
    if n < 40: return 'sand'
    if n < 70: return 'gravel'
    if n < 90: return 'clay'
    return 'moss_block'


def blend(a, b, t):
    t = max(0, min(1, t)); t = t * t * (3 - 2 * t)
    return a * (1 - t) + b * t


class FlyingIsle:
    def __init__(self):
        self.world = {}
        self.heights = {}
        self.snapshots = {}
        self.stage = 1
        self.build_tree = Tree(self.world)
        self.tree_revisions = []
        self.stone_positions = []   # зафиксированные позиции камней (анти-ряд)
        self.swarm_cells = set()    # ячейки парящих осколков Свиты (допустимые отдельно)

    def set(self, x, y, z, block):
        pos = (int(x), int(y), int(z))
        if not (BOUNDS[0] <= pos[0] <= BOUNDS[1] and BOUNDS[2] <= pos[1] <= BOUNDS[3]
                and BOUNDS[4] <= pos[2] <= BOUNDS[5]):
            return
        self.world[pos] = block
        self.heights.setdefault((pos[0], pos[2]), pos[1])

    def box(self, x0, y0, z0, x1, y1, z1, b):
        for x in range(int(x0), int(x1) + 1):
            for y in range(int(y0), int(y1) + 1):
                for z in range(int(z0), int(z1) + 1):
                    self.set(x, y, z, b)

    def commit_layer(self, name, build_fn, is_trunk=False):
        before = dict(self.world)
        build_fn()
        writes = {}
        for pos, block in self.world.items():
            if before.get(pos) != block:
                writes[pos] = block
        for pos in before:
            if pos not in self.world:
                writes[pos] = 'air'
        return self.build_tree.commit(name, writes, is_trunk)

    # --- A: остров (ствол): диск, стратиграфия, каньон, конус-шип ---
    def island(self):
        w = self.world
        xmin, xmax, zmin, zmax = BOUNDS[0], BOUNDS[1], BOUNDS[4], BOUNDS[5]
        for x in range(xmin, xmax + 1):
            for z in range(zmin, zmax + 1):
                if not is_isle(x, z):
                    continue
                top = surface_height(x, z)
                thickness = cone_thickness(x, z)
                bottom = int(round(top - thickness))
                bottom = max(bottom, BOUNDS[2])
                if in_lake(x, z):
                    # кратерное озеро: мелковатая котловина, конус под ней
                    # сохраняется целым (не проламываем весь конус).
                    floor_y = lake_bed_y()
                    for y in range(bottom, floor_y):
                        mat = strata(floor_y - y, x, y, z)
                        if mat:
                            w[(x, y, z)] = mat
                    w[(x, floor_y, z)] = 'stone' if noise(x, floor_y, z) % 2 else 'gravel'
                    for y in range(floor_y + 1, top + 1):
                        w[(x, y, z)] = 'water' if y <= WATER_LEVEL else 'air'
                    self.heights[x, z] = floor_y
                    continue
                if in_canyon(x, z):
                    # каньон-русло: твёрдое дно на RIVERBED_Y, вода до
                    # WATER_LEVEL, страты ниже от дна.
                    for y in range(bottom, RIVERBED_Y):
                        mat = strata(RIVERBED_Y - y, x, y, z)
                        if mat:
                            w[(x, y, z)] = mat
                    w[(x, RIVERBED_Y, z)] = 'stone' if noise(x, RIVERBED_Y, z) % 2 else 'sand'
                    for y in range(RIVERBED_Y + 1, top + 1):
                        w[(x, y, z)] = 'water' if y <= WATER_LEVEL else 'air'
                    self.heights[x, z] = RIVERBED_Y
                    continue
                for y in range(bottom, top + 1):
                    depth = top - y
                    if depth == 0:
                        w[(x, y, z)] = surface_block(x, z)
                    else:
                        mat = strata(depth, x, y, z)
                        if mat:
                            w[(x, y, z)] = mat
                self.heights[x, z] = top
        # Связность: рваный край FBM-noise может создать отсоединённые
        # однокубные шпили. Оставляем только целую связную массу: BFS от
        # центральной колонки, удаляем твёрдые ячейки, не достигнутые.
        solid = {p: b for p, b in w.items() if b != 'air'}
        if solid:
            # Начнём BFS с ячейки ближе к центру (0,0), чтобы попасть в
            # главный массив, а не в отсоединённый шпиль края.
            start = min(solid, key=lambda p: p[0]*p[0] + p[2]*p[2])
            seen = {start}; queue = deque([start])
            while queue:
                x, y, z = queue.popleft()
                for p in ((x+1, y, z), (x-1, y, z), (x, y+1, z),
                          (x, y-1, z), (x, y, z+1), (x, y, z-1)):
                    if p in solid and p not in seen:
                        seen.add(p); queue.append(p)
            for pos in list(solid):
                if pos not in seen:
                    del w[pos]
        self.snapshots[1] = dict(self.world)

    # --- B: река — пороги, заводь, русло banks ---
    def river(self):
        w = self.world
        # пороги (быстрая вода): неровные каменистые перекаты в русле
        for z in range(-55, 79, 7):
            cx = round(river_center(z))
            hw = canyon_half(z)
            for dx in range(-hw, hw + 1):
                x = cx + dx
                if not is_isle(x, z):
                    continue
                # неровная каменистая перекатная струя
                for dy in range(RIVERBED_Y + 1, WATER_LEVEL + 1):
                    if noise(x, dy, z) % 4 == 0 and dy == WATER_LEVEL:
                        w[(x, dy, z)] = 'flowing_water'
                if noise(x, 0, z) % 3 == 0:
                    w[(x, RIVERBED_Y, z)] = 'stone' if noise(x, 1, z) % 2 else 'cobblestone'
        # берег реки (3 блока вширь): sand/gravel/clay/moss вместо травы
        for z in range(-58, 79):
            cx = round(river_center(z))
            for dx in range(-(RIVER_HALF + 3), RIVER_HALF + 4):
                x = cx + dx
                if not is_isle(x, z) or in_canyon(x, z):
                    continue
                d = abs(x - cx) - RIVER_HALF
                if 0 <= d <= 3:
                    top = self.heights.get((x, z))
                    if top is None:
                        continue
                    if top == RIVERBED_Y:
                        continue
                    w[(x, top, z)] = bank_block(x, z)
                    # под водой: dirt + stone, не трава (полные кубы для опоры)
                    for y in range(top - 1, max(top - 3, RIVERBED_Y - 1), -1):
                        if y >= RIVERBED_Y and y < top:
                            if not in_canyon(x, z):
                                w[(x, y, z)] = 'dirt' if noise(x, y, z) % 3 else 'stone'
        # водопад на юге: река срывается с края
        fall_z = 78
        cx = round(river_center(fall_z))
        for dx in range(-RIVER_HALF, RIVER_HALF + 1):
            x = cx + dx
            # falling water вниз на 40+ блоков
            for y in range(WATER_LEVEL - 1, WATER_LEVEL - 41, -1):
                if y >= BOUNDS[2]:
                    w[(x, y, fall_z)] = 'falling_water'
            # пара/mist из белого стекла внизу
            for y in range(WATER_LEVEL - 42, WATER_LEVEL - 46, -1):
                if y >= BOUNDS[2]:
                    w[(x, y, fall_z)] = 'white_stained_glass' if noise(x, y, z) % 2 else 'glowstone'

    # --- C: камни (анти-ряд: blue noise scatter, кластеры) ---
    def stones(self):
        w = self.world
        placed = []
        cands = []
        xmin, xmax, zmin, zmax = BOUNDS[0], BOUNDS[1], BOUNDS[4], BOUNDS[5]
        for z in range(zmin, zmax + 1, 2):
            for x in range(xmin, xmax + 1, 2):
                if not is_isle(x, z):
                    continue
                if in_canyon(x, z):
                    continue
                top = self.heights.get((x, z))
                if top is None or top < RIVERBED_Y + 1:
                    continue
                n = noise(x, 0, z) % 100
                if n < 12:  # ~12% вероятность
                    cands.append((x, z))
        # poisson-disk: дистанция минимум 4
        for (x, z) in cands:
            if any(abs(x - px) + abs(z - pz) < 4 for px, pz in placed):
                continue
            placed.append((x, z))
        # кластеры по 2-4 камня разного размера
        used = set()
        for (x, z) in placed:
            if (x, z) in used:
                continue
            cluster = [(x, z)]
            used.add((x, z))
            k = noise(x, 0, z) % 4
            for _ in range(k):
                dx = noise(x, 10, z) % 4 - 2
                dz = noise(x, 20, z) % 4 - 2
                nx, nz = x + dx, z + dz
                if is_isle(nx, nz) and not in_canyon(nx, nz):
                    cluster.append((nx, nz))
                    used.add((nx, nz))
            for (cx, cz) in cluster:
                top = self.heights.get((cx, cz))
                if top is None:
                    continue
                size = 1 + noise(cx, 30, cz) % 3
                scale = 0.7 + (noise(cx, 40, cz) / 0xFFFFFFFF) * 0.9
                mat = ['stone', 'andesite', 'mossy_cobblestone', 'stone'][noise(cx, 50, cz) % 4]
                for dy in range(int(top - size * scale), int(top) + 1):
                    w[(cx, dy, cz)] = mat
                self.stone_positions.append((cx, cz))

    # --- D: растительный покров (анти-бедность) ---
    def groundcover(self):
        w = self.world
        xmin, xmax, zmin, zmax = BOUNDS[0], BOUNDS[1], BOUNDS[4], BOUNDS[5]
        for z in range(zmin, zmax + 1, 2):
            for x in range(xmin, xmax + 1, 2):
                if not is_isle(x, z) or in_canyon(x, z):
                    continue
                top = self.heights.get((x, z))
                if top is None or top < RIVERBED_Y + 1:
                    continue
                below = base(w.get((x, top - 1, z), 'air'))
                is_full_soil = below in {'grass_block', 'dirt'}
                if below not in {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'moss_block'}:
                    continue
                n = noise(x, 0, z) % 100
                if n < 60:
                    flower = ['tall_grass', 'fern', 'tall_grass', 'oxeye_daisy'][noise(x, 2, z) % 4]
                    if flower in ('tall_grass', 'fern') and noise(x, 3, z) % 3 == 0:
                        w[(x, top, z)] = flower
                        w[(x, top + 1, z)] = 'tall_grass' if flower == 'tall_grass' else 'fern'
                    else:
                        w[(x, top, z)] = flower
                else:
                    flower = [None, 'poppy', 'dandelion', 'cornflower', 'azure_bluet',
                              'oxeye_daisy'][noise(x, 5, z) % 6]
                    if flower and is_full_soil:
                        w[(x, top, z)] = flower
        # опалившая листва, грибы, мох под деревьями оставлены на этапе леса

    # --- E: лес ---
    def forest(self):
        w = self.world
        trees = []
        xmin, xmax, zmin, zmax = BOUNDS[0], BOUNDS[1], BOUNDS[4], BOUNDS[5]
        for z in range(zmin, zmax + 1, 3):
            for x in range(xmin, xmax + 1, 3):
                if not is_isle(x, z) or in_canyon(x, z) or in_lake(x, z):
                    continue
                top = self.heights.get((x, z))
                if top is None or top < RIVERBED_Y + 2:
                    continue
                # редкий участок без дерева
                if noise(x, 0, z) % 100 < 12:
                    continue
                r = noise(x, 1, z) % 100
                if r < 5:
                    trees.append((x, z, 'mutant_birch'))
                elif r < 25:
                    trees.append((x, z, 'oak'))
                else:
                    trees.append((x, z, 'birch'))
        for (x, z, kind) in trees:
            top = self.heights.get((x, z))
            if top is None:
                continue
            if kind == 'mutant_birch':
                h = 12 + noise(x, 6, z) % 3
            elif kind == 'oak':
                h = 7 + noise(x, 7, z) % 3
            else:
                h = 6 + noise(x, 8, z) % 4
            log = 'birch_log' if kind != 'oak' else 'oak_log'
            for y in range(top + 1, top + 1 + h):
                w[(x, y, z)] = f'{log}[axis=y]'
            # рваная пышная крона 5-7 в диаметре (не ванильный шар).
            # Сплошная заливка внутри радиуса гарантирует связность с стволом.
            crown_r = 3 if kind == 'mutant_birch' else 2 + (noise(x, 9, z) % 2)
            leaf = 'birch_leaves' if kind != 'oak' else 'oak_leaves'
            for dy in range(h, h + 3):
                rr = crown_r - (dy - h)          # сужается кверху -> рваный верх
                for dx in range(-rr - 1, rr + 2):
                    for dz in range(-rr - 1, rr + 2):
                        if dx * dx + dz * dz > rr * rr + 1:
                            continue
                        w[(x + dx, top + 1 + dy, z + dz)] = leaf
            # под деревьями: опавшая листва, грибы, мох
            leaf = 'birch_leaves' if kind != 'oak' else 'oak_leaves'
            if noise(x, 20, z) % 3 == 0:
                w[(x, top, z)] = leaf
                w[(x, top - 1, z)] = leaf
            if noise(x, 21, z) % 5 == 0:
                w[(x, top + 1, z + 1)] = 'red_mushroom'
            if noise(x, 22, z) % 6 == 0:
                # мох на поверхности соседней колонки, но если над ней стоит
                # растение, требующее full-cube floor, пропускаем (не ломать опору)
                above = w.get((x, top + 1, z - 1), 'air')
                if above not in {'poppy', 'dandelion', 'short_grass', 'moss_carpet'}:
                    w[(x, top, z - 1)] = 'moss_block'
            # кусты (10%)
            if noise(x, 23, z) % 10 < 3:
                bush = ['oak_leaves', 'azalea_leaves', 'flowering_azalea'][noise(x, 24, z) % 3]
                # основа прямо под кустом (кустик на top+1, куб под ним — top)
                bx, bz = x, z + 1
                w[(bx, top, bz)] = 'dirt'
                w[(bx, top + 1, bz)] = bush

    # --- F: фичи (Дерево-Титан, мост, Нижний Шип, Свита, микро, корни) ---
    def titan_tree(self):
        w = self.world
        x, z = 0, TITAN_Z
        # Убежимся, что позицию свободной от реки
        while in_canyon(x, z) or in_lake(x, z):
            x += 3
        top = self.heights.get((x, z))
        if top is None:
            return
        h = 26
        # ствол 3x3
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for y in range(top + 1, top + 1 + h):
                    w[(x + dx, y, z + dz)] = 'birch_log[axis=y]'
        # огромные ветви + лианы + ульи
        for (bx, bz, by) in [(-2, 0, h - 6), (2, 0, h - 5), (0, 2, h - 4), (0, -2, h - 7)]:
            if bx != 0:
                axis, sx, sz = 'x', 1 if bx > 0 else -1, 0
            else:
                axis, sx, sz = 'z', 0, 1 if bz > 0 else -1
            for k in range(4):
                cx = x + bx + sx * k
                cz = z + bz + sz * k
                w[(cx, top + 1 + by, cz)] = f'birch_log[axis={axis}]'
                w[(cx, top + 1 + by - 1, cz)] = 'birch_leaves'
        # кронный шатер
        for dy in range(h - 4, h + 2):
            for dx in range(-4, 5):
                for dz in range(-4, 5):
                    if dx * dx + dz * dz > 18:
                        continue
                    if noise(x + dx, dy, z + dz) % 100 < 85:
                        w[(x + dx, top + 1 + dy, z + dz)] = 'birch_leaves'
        # лианы на ствол (вне ствола 3x3, чтобы не нарушать связь axis=y)
        for dx in (-2, 2):
            for y in range(top + 3, top + 1 + h):
                if noise(x + dx, y, z) % 4 == 0 and w.get((x + dx, y, z)) == 'air':
                    w[(x + dx, y, z + 1)] = 'vine'
        # ульи
        for (hx, hz) in [(-2, 1), (2, -1), (0, 2)]:
            if noise(x + hx, 30, z + hz) % 2:
                w[(x + hx, top + 1 + h - 2, z + hz)] = 'beehive[facing=north]'

    def bridge_ruins(self):
        w = self.world
        z = BRIDGE_Z
        cx = round(river_center(z))
        # разбитый каменный мост через каньон
        for dx in range(-RIVER_HALF - 3, RIVER_HALF + 4):
            x = cx + dx
            if not is_isle(x, z):
                continue
            top = self.heights.get((x, z), WATER_LEVEL + 1)
            y = max(top, WATER_LEVEL + 1)
            mat = ['stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks'][abs(dx) % 3]
            w[(x, y, z)] = mat
            if noise(x, 0, z) % 3:
                w[(x, y + 1, z)] = 'stone_bricks'
        # арка над руслом (разрушенная половина)
        for dx in range(-RIVER_HALF - 1, RIVER_HALF + 2):
            x = cx + dx
            if not is_isle(x, z):
                continue
            if noise(x, 5, z) % 3 == 0:  # разрушили часть
                continue
            y = WATER_LEVEL + 2
            w[(x, y, z)] = 'stone_bricks' if noise(x, 6, z) % 2 else 'mossy_stone_bricks'

    def lower_spike(self):
        w = self.world
        # острие конуса — центр острова, самая нижняя точка массива
        x0, z0 = 0, 0
        # самая нижняя твердая точка под центром (конус-шип сужается вниз)
        bottom = BOUNDS[2]
        for y in range(BOUNDS[2], BOUNDS[3]):
            if w.get((x0, y, z0), 'air') != 'air':
                bottom = y
                break
        # ядро аметиста в острии
        for dy in range(0, 4):
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    w[(x0 + dx, bottom + dy, z0 + dz)] = 'amethyst_block'
        for dx in (-2, 2):
            for dz in (-2, 2):
                w[(x0 + dx, bottom + 2, z0 + dz)] = 'budding_amethyst'
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if abs(dx) + abs(dz) == 3 and noise(dx, 0, dz) % 2:
                    w[(x0 + dx, bottom + 3, z0 + dz)] = 'glow_lichen'
        # кольцо сталагнатов вокруг ядра
        for ang in range(0, 360, 24):
            a = math.radians(ang)
            sx = round(3 * math.cos(a)); sz = round(3 * math.sin(a))
            length = 5 + noise(sx, 0, sz) % 8
            for y in range(bottom + 4, bottom + 4 + length):
                w[(x0 + sx, y, z0 + sz)] = 'pointed_dripstone'

    def swarm(self):
        w = self.world
        # 9-12 малых парящих осколков вокруг главного острова (строго ВНЕ
        # острова, чтобы не накладываться на его рваный край).
        placed = []
        for ang in range(0, 360, 30):
            a = math.radians(ang)
            dist = 108 + noise(round(108 * math.cos(a)), 0, round(108 * math.sin(a))) % 22
            fx = round(dist * math.cos(a))
            fz = round(dist * math.sin(a))
            if not (BOUNDS[0] <= fx <= BOUNDS[1] and BOUNDS[4] <= fz <= BOUNDS[5]):
                continue
            if is_isle(fx, fz):      # не накладываться на главный остров
                continue
            frag_r = 5 + noise(fx, 0, fz) % 8
            # высота осколка: -10 / -25 относительно верх острова
            base_y = FOREST_Y + (-10 if noise(fx, 1, fz) % 2 else -25)
            placed.append((fx, fz, frag_r, base_y))
        for (fx, fz, fr, by) in placed:
            # малый диск камня
            for dx in range(-fr, fr + 1):
                for dz in range(-fr, fr + 1):
                    if dx * dx + dz * dz > fr * fr:
                        continue
                    top = by + 4
                    for dy in range(by, top + 1):
                        pos = (fx + dx, dy, fz + dz)
                        w[pos] = 'stone' if noise(fx + dx, dy, fz + dz) % 3 else 'andesite'
                        self.swarm_cells.add(pos)
                    self.heights.setdefault((fx + dx, fz + dz), top)
                    # поверхность трава
                    pos_top = (fx + dx, top, fz + dz)
                    w[pos_top] = 'grass_block' if noise(fx + dx, 0, fz + dz) % 2 else 'moss_block'
                    self.swarm_cells.add(pos_top)
                    # крошка камня внизу под осколком (cobblestone — полный куб)
                    pos_crumb = (fx + dx, by - 1, fz + dz)
                    w[pos_crumb] = 'cobblestone' if noise(fx + dx, 9, fz + dz) % 2 else 'stone'
                    self.swarm_cells.add(pos_crumb)
            # деревья на осколках
            if noise(fx, 3, fz) % 2:
                tx = fx; tz = fz
                top = by + 4
                for y in range(top + 1, top + 1 + 5):
                    pos = (tx, y, tz)
                    w[pos] = 'birch_log[axis=y]'
                    self.swarm_cells.add(pos)
                for dy in range(5, 7):
                    for dx in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            if noise(tx + dx, dy, tz + dz) % 100 < 80:
                                pos = (tx + dx, top + 1 + dy, tz + dz)
                                w[pos] = 'birch_leaves'
                                self.swarm_cells.add(pos)
            # мини-водопад с осколка
            if noise(fx, 4, fz) % 2:
                for y in range(by + 4, by - 5, -1):
                    if y >= BOUNDS[2]:
                        pos = (fx + fr, y, fz)
                        w[pos] = 'falling_water'
                        self.swarm_cells.add(pos)
            # висячие корни снизу
            for dx in (-1, 0, 1):
                length = 6 + noise(fx + dx, 5, fz) % 6
                for y in range(by - 1, by - 1 - length, -1):
                    if y >= BOUNDS[2]:
                        pos = (fx + dx, y, fz)
                        w[pos] = 'weeping_vines'
                        self.swarm_cells.add(pos)

    def micro_stories(self):
        w = self.world
        # упавшие бревна поперек
        for (x, z) in [(-20, 30), (25, -15), (-30, -20)]:
            if not is_isle(x, z):
                continue
            top = self.heights.get((x, z))
            if top is None:
                continue
            log = 'birch_log' if noise(x, 0, z) % 2 else 'oak_log'
            for dx in range(-3, 4):
                if is_isle(x + dx, z):
                    w[(x + dx, top + 1, z)] = f'{log}[axis=x]'
        # пеньки
        for (x, z) in [(-12, 15), (18, 25), (5, -25)]:
            if not is_isle(x, z):
                continue
            top = self.heights.get((x, z))
            if top is None:
                continue
            w[(x, top + 1, z)] = 'stripped_birch_log[axis=y]'
            w[(x, top + 2, z)] = 'birch_leaves'
        # кострище с палаткой у заводи
        px, pz = round(river_center(POOL_Z)) + 5, POOL_Z
        if is_isle(px, pz):
            top = self.heights.get((px, pz))
            if top:
                w[(px, top, pz)] = 'stone'        # твёрдая основа под костром
                w[(px, top + 1, pz)] = 'campfire'
                w[(px + 1, top + 1, pz + 1)] = 'white_stained_wool'
                for dy in range(top + 2, top + 4):
                    w[(px + 1, dy, pz + 1)] = 'white_stained_wool'
        # 3 пчелиных гнезда
        for (x, z) in [(-8, 40), (20, 5), (-25, 45)]:
            if not is_isle(x, z):
                continue
            top = self.heights.get((x, z))
            if top is None:
                continue
            w[(x, top + 2, z)] = 'beehive[facing=south]'
        # светлячки (клубочки света)
        for (x, z) in [(-15, 35), (15, -20), (30, 20), (-28, -30)]:
            if not is_isle(x, z):
                continue
            top = self.heights.get((x, z))
            if top:
                w[(x, top + 1, z)] = 'glowstone'

    def hanging_roots(self):
        w = self.world
        # висячие корни/лианы по всему низу острова
        xmin, xmax, zmin, zmax = BOUNDS[0], BOUNDS[1], BOUNDS[4], BOUNDS[5]
        for z in range(zmin, zmax + 1, 4):
            for x in range(xmin, xmax + 1, 4):
                if not is_isle(x, z):
                    continue
                top = self.heights.get((x, z))
                if top is None:
                    continue
                if noise(x, 0, z) % 5:
                    continue
                # Найдём самую НИЖНЮЮ твёрдую точку массива: спускаемся от
                # top, пока блок solid; bottom — последняя solid ячейка.
                bottom = top
                while bottom > BOUNDS[2] and w.get((x, bottom, z), 'air') != 'air':
                    bottom -= 1
                bottom += 1  # вернуться на первую solid (последнюю найденную)
                length = 10 + noise(x, 1, z) % 11
                kind = ['weeping_vines', 'cave_vines', 'mangrove_roots'][noise(x, 2, z) % 3]
                for y in range(bottom - 1, bottom - 1 - length, -1):
                    if y >= BOUNDS[2]:
                        w[(x, y, z)] = kind
                # glow_berries на cave_vines
                if kind == 'cave_vines' and noise(x, 3, z) % 2:
                    by = bottom - 1 - length + 1
                    if by >= BOUNDS[2]:
                        w[(x, by, z)] = 'cave_vines[berries=true]'

    def build(self):
        def layer(name, fn, is_trunk=False):
            revs = self.commit_layer(name, fn, is_trunk=is_trunk)
            self.tree_revisions.extend((name, *r) for r in revs)

        layer('A_island', self.island, is_trunk=True)
        layer('B_river', self.river)
        layer('C_stones', self.stones)
        layer('D_groundcover', self.groundcover)
        layer('E_forest', self.forest)
        layer('F_titan', self.titan_tree)
        layer('F_bridge', self.bridge_ruins)
        layer('F_spike', self.lower_spike)
        layer('F_swarm', self.swarm)
        layer('F_micro', self.micro_stories)
        layer('F_roots', self.hanging_roots)
        # Фичи пишут прямо в world; удаляем вышедшие за границы ячейки.
        xmin, xmax, ymin, ymax, zmin, zmax = BOUNDS
        self.world = {p: b for p, b in self.world.items()
                      if xmin <= p[0] <= xmax and ymin <= p[1] <= ymax and zmin <= p[2] <= zmax}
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
                above = w.get((x, y + 1, z), 'air')
                below = w.get((x, y - 1, z), 'air')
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
                        u2 = w.get((x, y + 2, z), 'air'); d2 = w.get((x, y - 2, z), 'air')
                        t = 'top' if full_cube(u2) else 'bottom'
                w[(x, y, z)] = f'{b}[type={t}]'
            elif name.endswith('_trapdoor') and 'half=' not in b:
                above = w.get((x, y + 1, z), 'air')
                below = w.get((x, y - 1, z), 'air')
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
                above = base(w.get((x, y + 1, z), 'air'))
                below = base(w.get((x, y - 1, z), 'air'))
                if name in (above, below):
                    w[(x, y, z)] = f'{b}[axis=y]'


def reachable_feet(h):
    """Two-block clearance walk; water is not floor."""
    world = h.world
    def free(x, y, z): return base(world.get((x, y, z), 'air')) in PASSABLE
    def ladder(x, y, z): return base(world.get((x, y, z), 'air')) == 'ladder'
    def clear(p):
        x, y, z = p
        return free(x, y, z) and free(x, y + 1, z)
    def floor(x, y, z):
        b = base(world.get((x, y - 1, z), 'air'))
        return b not in PASSABLE and not b.endswith(('_fence', '_wall')) and b not in {'lantern', 'potted_fern', 'campfire'}
    start = (0, WATER_LEVEL + 2, -50)
    if not (clear(start) and floor(*start)):
        start = (20, FOREST_Y + 1, -20)
    if not (clear(start) and floor(*start)):
        return set()
    seen = {start}; queue = deque([start])
    while queue:
        x, y, z = queue.popleft()
        climbing = ladder(x, y, z) or ladder(x, y + 1, z)
        candidates = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (-1, 0, 1):
                p = x + dx, y + dy, z + dz
                if dy == 1 and not free(x, y + 2, z):
                    continue
                if floor(*p) or ladder(*p) or ladder(p[0], p[1] + 1, p[2]):
                    candidates.append(p)
        if climbing:
            for dy in (-1, 1):
                p = x, y + dy, z
                if floor(*p) or ladder(*p) or ladder(p[0], p[1] + 1, p[2]):
                    candidates.append(p)
        for p in candidates:
            if p not in seen and clear(p):
                seen.add(p); queue.append(p)
    return seen


def walkable_landmarks():
    """Landmarks computed from real reachable positions on the isle surface."""
    marks = {}
    for name, (x, z) in [('lake_shore', (-5, LAKE_Z + 8)),
                         ('titan', (0, TITAN_Z + 5)),
                         ('bridge', (0, BRIDGE_Z + 5)),
                         ('canyon_rim', (10, 0)),
                         ('plateau_east', (42, -10)),
                         ('waterfall', (0, 70))]:
        if is_isle(x, z) and not in_canyon(x, z) and not in_lake(x, z):
            top = surface_height(x, z)
            marks[name] = (x, top + 1, z)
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
    # Связность: главный остров должен быть ONE цельной группой. Парящие
    # оскольки Свиты — это целые небольшие острова (интенционально отдельные,
    # пользователь просил 9-12 малых парящих осколков). Поэтому компоненты,
    # полностью лежащие в swarm_cells, допустимы; отслеживаем только мелкие
    # отсоединённые куски вне осколков.
    swarm = h.swarm_cells
    seen = set()
    small = []
    for pos in solid:
        if pos in seen:
            continue
        # BFS этой компоненты
        comp = set(); queue = deque([pos]); comp.add(pos); seen.add(pos)
        while queue:
            x, y, z = queue.popleft()
            for p in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z),
                      (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if p in solid and p not in comp:
                    comp.add(p); seen.add(p); queue.append(p)
        if comp <= swarm:
            continue  # целевой парящий осколок Свиты — допустим
        if len(comp) < 20:
            small.extend(sorted(comp)[:3])
    if small:
        problems.append(f'{len(small)} tiny detached fragments; examples: {small}')
    reachable = reachable_feet(h)
    for name, pos in walkable_landmarks().items():
        if pos not in reachable:
            problems.append(f'unreachable landmark {name} {pos}')
    return problems


def scan_execute_lines():
    """Every /execute chain must end with run or an if/unless condition.
    A chain that ends on a modifier (as/at/positioned/store) is unparseable
    and silently aborts the function at that line. Regression guard for the
    store-position bug: `execute ... store position x score ...` is invalid."""
    problems = []
    fn = PACK / 'data/isle/function'
    for p in fn.rglob('*.mcfunction'):
        for i, line in enumerate(p.read_text().splitlines(), 1):
            s = line.strip()
            if not s.startswith('execute'):
                continue
            # strip trailing comment-free command; the chain must end with
            # run, or an if/unless condition that itself is the final subcommand.
            if re.search(r'\brun\b', s):
                continue
            if re.search(r'\b(if|unless)\b', s):
                continue
            problems.append(f'{p.relative_to(PACK)}:{i}: unparseable execute (no run/if/unless): {s}')
    return problems


def audit_orientations(h):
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


def commands_for_local(changes):
    """Local-coordinate version of commands_for: ~ ~ ~ relative to the player,
    with Y shifted so the island base sits Y_OFFSET above the player's feet.
    Intended to run inside `execute in minecraft:overworld at @p run function ...`
    so the execution context carries the player's position into the batch.
    """
    yoff = Y_OFFSET
    rows = {}
    for (x, y, z), b in changes.items():
        rows.setdefault((y, z, b), []).append(x)
    result = []
    for (y, z, b), xs in sorted(rows.items(), key=lambda item: (
            2 if item[0][2] == 'lantern[hanging=true]'
            else 1 if item[0][2].startswith('ladder[') else 0, item[0])):
        xs.sort()
        first = last = xs[0]
        def emit(a, c):
            if a == c:
                return (f'setblock ~{a} ~{y + yoff} ~{z} minecraft:{b}', 1)
            return (f'fill ~{a} ~{y + yoff} ~{z} ~{c} ~{y + yoff} ~{z} minecraft:{b}', c - a + 1)
        for x in xs[1:]:
            if x == last + 1:
                last = x
            else:
                result.append(emit(first, last)); first = last = x
        result.append(emit(first, last))
    return result


def write_pack(h):
    fn = PACK / 'data/isle/function'
    fn.mkdir(parents=True, exist_ok=True)
    for stale in (fn / 'build').glob('b*.mcfunction'):
        stale.unlink()

    def write(name, lines):
        p = fn / f'{name}.mcfunction'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('\n'.join(lines) + '\n')

    meta = {'pack': {'description': 'Flying Isle 0.18 — Titanic flying mountain',
                     'min_format': [121, 0], 'max_format': [121, 0]}}
    (PACK / 'pack.mcmeta').write_text(json.dumps(meta, ensure_ascii=False, indent=2) + '\n')
    tags = PACK / 'data/minecraft/tags/function'
    tags.mkdir(parents=True, exist_ok=True)
    for tag in ('load', 'tick'):
        (tags / f'{tag}.json').write_text(json.dumps({'values': [f'isle:{tag}']}) + '\n')

    def tell(text):
        return 'tellraw @a ' + json.dumps({'text': '[Остров] ' + text, 'color': 'gold'}, ensure_ascii=False)

    write('load', ['scoreboard objectives add isle_job dummy',
                   'scoreboard players add #active isle_job 0',
                   'scoreboard players add #running isle_job 0',
                   'scoreboard players add #done isle_job 0',
                   'scoreboard players add #idx isle_job 0',
                   'scoreboard players add #phase isle_job 0',
                   'scoreboard players add #total isle_job 0',
                   'scoreboard players add #px isle_job 0',
                   'scoreboard players add #py isle_job 0',
                   'scoreboard players add #pz isle_job 0',
                   f'execute if score #active isle_job matches 1 unless score #build_version isle_job matches {BUILD_VERSION} run function isle:incompatible',
                   tell('Летающий остров 0.18 загружен. Стройка — относительно игрока, дно на +10 выше. Запуск: /function isle:start | телепорт: /function isle:visit')])
    write('incompatible', ['scoreboard players set #running isle_job 0',
                           tell('Задание другой версии остановлено. /function isle:cancel, затем /function isle:start.')])
    write('start', ['execute unless score #active isle_job matches 1 unless score #done isle_job matches 1 run function isle:begin',
                    'execute if score #active isle_job matches 1 if score #running isle_job matches 0 run function isle:resume',
                    'execute if score #done isle_job matches 1 unless score #active isle_job matches 1 run ' + tell('Остров уже построен. Для ПОЛНОЙ перестройки: /function isle:rebuild')])
    write('rebuild', ['execute if score #active isle_job matches 1 run ' + tell('Сначала /function isle:cancel. Перестройка сотрёт рабочую область.'),
                      'execute unless score #active isle_job matches 1 run function isle:begin'])
    xmin, xmax, ymin, ymax, zmin, zmax = BOUNDS
    # Chunk offsets relative to the player's chunk (captured at begin).
    chunks = [(cx * 16, cz * 16) for cx in range(xmin // 16, xmax // 16 + 1)
              for cz in range(zmin // 16, zmax // 16 + 1)]
    POS = 'execute in minecraft:overworld positioned ~scores.isle_job[#px] ~scores.isle_job[#py] ~scores.isle_job[#pz]'
    acquire = []; release = []; ready = ['scoreboard players set #ready isle_job 1']
    for i, (x, z) in enumerate(chunks):
        acquire.extend([f'scoreboard players set #owned{i} isle_job 0',
                        f'{POS} store success score #chunk{i} isle_job run forceload query ~{x} ~{z}',
                        f'{POS} if score #chunk{i} isle_job matches 0 store success score #owned{i} isle_job run forceload add ~{x} ~{z}',
                        f'execute if score #chunk{i} isle_job matches 0 unless score #owned{i} isle_job matches 1 run scoreboard players set #tickets isle_job 0'])
        release.extend([f'{POS} if score #build_version isle_job matches 2.. if score #owned{i} isle_job matches 1 run forceload remove ~{x} ~{z}',
                        f'{POS} unless score #build_version isle_job matches 2.. if score #chunk{i} isle_job matches 0 run forceload remove ~{x} ~{z}'])
        ready.append(f'{POS} unless loaded ~{x} 144 ~{z} run scoreboard players set #ready isle_job 0')
    write('acquire', acquire)
    write('release', release)
    write('check_ready', ready)
    begin = ['scoreboard players set #active isle_job 1', 'scoreboard players set #running isle_job 0',
             f'scoreboard players set #build_version isle_job {BUILD_VERSION}',
             'scoreboard players set #idx isle_job 0', 'scoreboard players set #phase isle_job 0',
             'scoreboard players set #done isle_job 0', 'scoreboard players set #wait isle_job 0',
             'scoreboard players set #clock isle_job -40', 'scoreboard players set #tickets isle_job 1',
             'execute as @p store result score #px isle_job run data get entity @s Pos[0]',
             'execute as @p store result score #py isle_job run data get entity @s Pos[1]',
             'execute as @p store result score #pz isle_job run data get entity @s Pos[2]']
    write('armed', ['scoreboard players set #running isle_job 1',
                    tell('Жду готовности чанков. Область будет ЗАМЕНЕНА.')])
    write('failed', ['function isle:release', 'scoreboard players set #active isle_job 0',
                     'scoreboard players set #running isle_job 0',
                     tell('Не удалось принудительно загрузить все чанки. Стройка НЕ началась.')])
    write('pause', ['execute if score #active isle_job matches 1 run scoreboard players set #running isle_job 0',
                    tell('Пауза. Добавленные чанки остаются загружены до завершения или /function isle:cancel.')])
    write('resume', [f'execute if score #active isle_job matches 1 if score #build_version isle_job matches {BUILD_VERSION} run function isle:continue',
                     f'execute if score #active isle_job matches 1 unless score #build_version isle_job matches {BUILD_VERSION} run function isle:incompatible'])
    write('continue', ['scoreboard players set #wait isle_job 0', 'scoreboard players set #clock isle_job 0',
                       'scoreboard players set #running isle_job 1', tell('Продолжаю с проверкой чанков.')])
    write('cancel', ['execute if score #active isle_job matches 1 run function isle:abort'])
    write('abort', ['scoreboard players set #running isle_job 0', 'function isle:release',
                    'scoreboard players set #active isle_job 0', 'scoreboard players set #done isle_job 0',
                    tell('Отменено. Изменённые блоки не восстановлены.')])
    write('finish', ['scoreboard players set #running isle_job 0', 'function isle:release',
                     'scoreboard players set #active isle_job 0', 'scoreboard players set #done isle_job 1',
                     tell('Летающий остров готов. /function isle:visit')])
    write('visit', ['execute if score #active isle_job matches 1 in minecraft:overworld positioned ~scores.isle_job[#px] ~scores.isle_job[#py] ~scores.isle_job[#pz] run tp @s ~0 ~100 ~0',
                    'execute if score #done isle_job matches 1 unless score #active isle_job matches 1 in minecraft:overworld positioned ~scores.isle_job[#px] ~scores.isle_job[#py] ~scores.isle_job[#pz] run tp @s ~0 ~100 ~0',
                    'execute if score #active isle_job matches 1 if score #running isle_job matches 1 run tellraw @s '
                    + json.dumps({'text': '[Остров] Стройка в процессе — вы телепортированы к месту (остров строится +10 выше вашей стартовой позиции). /function isle:status', 'color': 'yellow'}, ensure_ascii=False),
                    'execute if score #done isle_job matches 1 unless score #active isle_job matches 1 run tellraw @s '
                    + json.dumps({'text': '[Остров] Стройка завершена — вы на вершине острова.', 'color': 'green'}, ensure_ascii=False),
                    'execute if score #done isle_job matches 0 unless score #active isle_job matches 1 run tellraw @s '
                    + json.dumps({'text': '[Остров] Стройка ещё не запускана. Запусти: /function isle:start', 'color': 'yellow'}, ensure_ascii=False)])
    status = {'text': '[Остров] ', 'color': 'gold', 'extra': []}
    for label, score in (('активно: ', '#active'), (' | работает: ', '#running'),
                         (' | этап: ', '#phase'), (' | порция: ', '#idx'),
                         (' / ', '#total'), (' | готово: ', '#done')):
        status['extra'].extend([{'text': label}, {'score': {'name': score, 'objective': 'isle_job'}}])
    write('status', ['tellraw @s ' + json.dumps(status, ensure_ascii=False)])

    yoff = Y_OFFSET
    clear = []
    for x in range(xmin, xmax + 1, 8):
        xe = min(xmax, x + 7)
        for y in range(ymin, ymax + 1, 40):
            end = min(ymax, y + 39)
            block_count = (xe - x + 1) * (end - y + 1) * (zmax - zmin + 1)
            if block_count > BATCH_BLOCKS:
                # ещё меньше: по 4 вдоль z
                for z in range(zmin, zmax + 1, 4):
                    ze = min(zmax, z + 3)
                    n = (xe - x + 1) * (end - y + 1) * (ze - z + 1)
                    clear.append((f'fill ~{x} ~{y + yoff} ~{z} ~{xe} ~{end + yoff} ~{ze} minecraft:air', n))
            else:
                clear.append((f'fill ~{x} ~{y + yoff} ~{zmin} ~{xe} ~{end + yoff} ~{zmax} minecraft:air', block_count))
    phases = [('1/3: очистка области и летающий остров', clear + commands_for_local(h.snapshots[1]))]
    for stage, label in ((2, '2/3: русло, камни, лес и фичи'), (3, '3/3: коррекция half-состояний и оси брёвен')):
        prev = h.snapshots[stage - 1]
        changes = {p: b for p, b in h.snapshots[stage].items() if prev.get(p) != b}
        phases.append((label, commands_for_local(changes)))
    leaves = []; index = 0; counts = []
    for stage, (label, commands) in enumerate(phases, 1):
        phase_batches = list(batches(commands)); counts.append(len(phase_batches))
        for j, lines in enumerate(phase_batches):
            if j == 0:
                lines = [f'scoreboard players set #phase isle_job {stage}', tell(label)] + lines
            write(f'build/b{index:04}', lines)
            leaves.append(f'execute if score #idx isle_job matches {index} in minecraft:overworld positioned ~scores.isle_job[#px] ~scores.isle_job[#py] ~scores.isle_job[#pz] run function isle:build/b{index:04}')
            index += 1
    dispatch = []
    for stale in (fn / 'dispatch').glob('p*.mcfunction'):
        stale.unlink()
    for i in range(0, index, DISPATCH_PAGE):
        name = f'dispatch/p{i // DISPATCH_PAGE:03}'
        write(name, leaves[i:i + DISPATCH_PAGE])
        dispatch.append(f'execute if score #idx isle_job matches {i}..{min(index - 1, i + DISPATCH_PAGE - 1)} run function isle:{name}')
    dispatch += ['scoreboard players add #idx isle_job 1', f'execute if score #idx isle_job matches {index}.. run function isle:finish']
    write('step', dispatch)
    write('begin', begin + [f'scoreboard players set #total isle_job {index}', 'function isle:acquire',
                            'execute if score #tickets isle_job matches 1 run function isle:armed',
                            'execute if score #tickets isle_job matches 0 run function isle:failed'])
    write('tick', [f'execute if score #active isle_job matches 1 if score #build_version isle_job matches {BUILD_VERSION} if score #running isle_job matches 1 run scoreboard players add #clock isle_job 1',
                   f'execute if score #active isle_job matches 1 if score #build_version isle_job matches {BUILD_VERSION} if score #running isle_job matches 1 if score #clock isle_job matches 4.. run function isle:advance'])
    write('advance', ['scoreboard players set #clock isle_job 0', 'function isle:check_ready',
                      'execute if score #ready isle_job matches 0 run function isle:wait',
                      'execute if score #ready isle_job matches 1 run scoreboard players set #wait isle_job 0',
                      'execute if score #ready isle_job matches 1 in minecraft:overworld run function isle:step'])
    write('wait', ['scoreboard players add #wait isle_job 4',
                   'execute if score #wait isle_job matches 200.. run function isle:timeout'])
    write('timeout', ['scoreboard players set #running isle_job 0',
                      tell('Чанки не готовы за 10 секунд ожидания. Пауза, прогресс сохранён. /function isle:resume или /function isle:cancel.')])
    archive = ROOT / 'isle_prototype.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(PACK.rglob('*')):
            if p.is_file():
                info = zipfile.ZipInfo(str(p.relative_to(PACK)), date_time=(2026, 12, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, p.read_bytes())
    return {'build_version': BUILD_VERSION, 'walkable_landmarks': len(walkable_landmarks()),
            'solid_blocks': sum(b != 'air' for b in h.world.values()), 'batches': counts,
            'min_seconds_at_20tps': math.ceil(index * 4 / 20) + 2,
            'functions': len(list(fn.rglob('*.mcfunction'))),
            'zip_bytes': archive.stat().st_size}


def main():
    h = FlyingIsle().build()
    problems = validate(h)
    if problems:
        raise SystemExit('\n'.join(problems))
    ori = audit_orientations(h)
    if ori:
        raise SystemExit('\n'.join(ori))
    stats = write_pack(h)
    exe_issues = scan_execute_lines()
    if exe_issues:
        raise SystemExit('\n'.join(exe_issues))
    report = {'checks': 'static only; no Minecraft runtime test',
              'issues': problems, 'orientation_issues': ori,
              'execute_line_issues': exe_issues,
              'tree': h.tree_report(), **stats}
    (ROOT / 'isle_validation.json').write_text(json.dumps(report, indent=2) + '\n')
    (ROOT / 'isle_orientation_audit.json').write_text(json.dumps({'issue_count': len(ori), 'issues': ori}, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
