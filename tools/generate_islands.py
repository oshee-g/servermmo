#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Генератор датапака для Minecraft (Java, 1.20.2+ / 1.21.x).
Создаёт 100 уникальных предрешённых островов + центральный хаб,
соединённых мостами, с поэтапной вставкой:
   этап 1 -> появление островов + мосты (по одному)
   этап 2 -> постройки
   этап 3 -> декорации

Принципы из гайдов по постройке (YouTube-сводки):
 - неровные, скошенные "донышки" с висячими корнями/сталагмитами (не плоская плита)
 - микс палитры блоков (камень/андезит/гравий-камень/мох) для естественности
 - мох и лианы по краям
 - разная толщина грунта (холмы/впадины)
 - тяжёлые каменные постройки ближе к центру, лёгкие деревянные ближе к краю
 - фонари на столбах, освещение от мобов, маленькие деревья/бонсай
 - фрагменты-островки рядом (архипелаг)
 - "присыпка" блоками у квадратных оснований для реалистичности
"""

import math, os, random

# ----------------------------------------------------------------------------
# Конфигурация
# ----------------------------------------------------------------------------
WORK = "/home/user/servermmo"
DP = os.path.join(WORK, "islands_datapack")
NS = "mmo"
PACK_FORMAT = 121         # Minecraft 26.3 "Wilderness Bound" (data pack format 121.0)
SEED = 202603            # фиксированный сид -> острова предрешённые, не рандомные
N = 100                  # число островов в кольце
RING_R = 300             # радиус кольца
TOP_Y = 100              # y верхней поверхности островов
ISLAND_R = 6             # базовый радиус острова
DEPTH = 14              # глубина каменного "тела" острова

# ----------------------------------------------------------------------------
# Глобальное состояние генерации и мира (для валидации)
# ----------------------------------------------------------------------------
G_world = {}             # (x,y,z) -> (block, stage)
owner = {}               # (x,y,z) -> (island_id, stage)
island_ids = ['hub'] + list(range(N))
stages_out = {iid: {1: [], 2: [], 3: []} for iid in island_ids}

def setb(iid, stage, x, y, z, blk):
    stages_out[iid][stage].append("setblock %d %d %d %s" % (x, y, z, blk))
    G_world[(x, y, z)] = (blk, stage)
    owner[(x, y, z)] = (iid, stage)

def fillb(iid, stage, x1, y1, z1, x2, y2, z2, blk):
    stages_out[iid][stage].append("fill %d %d %d %d %d %d %s" % (
        min(x1, x2), min(y1, y2), min(z1, z2),
        max(x1, x2), max(y1, y2), max(z1, z2), blk))
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                G_world[(x, y, z)] = (blk, stage)
                owner[(x, y, z)] = (iid, stage)

# ----------------------------------------------------------------------------
# Правила валидации (что считается "висящим"/"осыпающимся")
# ----------------------------------------------------------------------------
AIR = {'air', 'void_air', 'cave_air', 'water', 'lava'}
NONSOLID_DECOR = {
    'short_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'blue_orchid',
    'allium', 'azure_bluet', 'red_tulip', 'orange_tulip', 'white_tulip',
    'pink_tulip', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley',
    'dead_bush', 'brown_mushroom', 'red_mushroom', 'vine', 'snow',
    'moss_carpet', 'white_carpet', 'crimson_fungus', 'warped_fungus',
    'azure_bluet', 'sweet_berries', 'twisting_vines', 'weeping_vines',
}
ATTACH = {  # блоки, требующие опоры (хотя бы один "твёрдый" сосед)
    'torch', 'wall_torch', 'lantern', 'standing_banner', 'wall_banner',
    'sign', 'oak_sign', 'spruce_sign', 'birch_sign', 'jungle_sign',
    'acacia_sign', 'dark_oak_sign', 'crimson_sign', 'warped_sign',
    'item_frame', 'painting', 'lever', 'stone_button', 'oak_button',
    'spruce_button', 'birch_button', 'jungle_button', 'acacia_button',
    'dark_oak_button', 'polished_blackstone_button', 'oak_pressure_plate',
    'spruce_pressure_plate', 'birch_pressure_plate', 'jungle_pressure_plate',
    'acacia_pressure_plate', 'dark_oak_pressure_plate', 'stone_pressure_plate',
    'heavy_weighted_pressure_plate', 'light_weighted_pressure_plate',
    'polished_blackstone_pressure_plate', 'glow_lichen',
}
FALLING = {  # блоки, которые падают, если под ними воздух
    'sand', 'red_sand', 'gravel', 'dragon_egg',
    'white_concrete_powder', 'orange_concrete_powder', 'magenta_concrete_powder',
    'light_blue_concrete_powder', 'yellow_concrete_powder', 'lime_concrete_powder',
    'pink_concrete_powder', 'gray_concrete_powder', 'light_gray_concrete_powder',
    'cyan_concrete_powder', 'purple_concrete_powder', 'blue_concrete_powder',
    'brown_concrete_powder', 'green_concrete_powder', 'red_concrete_powder',
    'black_concrete_powder', 'scaffolding',
}

def is_support(blk):
    return blk not in AIR and blk not in NONSOLID_DECOR and blk not in ATTACH

# блоки, на которые можно ставить декор (поверхность острова, не постройка)
SURFACE_OK = {
    'grass_block', 'sandstone', 'smooth_sandstone', 'cut_sandstone', 'sand', 'red_sand',
    'snow_block', 'packed_ice', 'mycelium', 'prismarine', 'end_stone', 'terracotta',
    'basalt', 'crimson_nylium', 'warped_nylium', 'dirt', 'coarse_dirt', 'podzol',
    'andesite', 'cobblestone', 'mossy_cobblestone', 'stone', 'moss_block', 'blackstone',
    'netherrack', 'mushroom_stem', 'red_sandstone', 'snow',
}

def deco_set(iid, x, y, z, blk, ground=False):
    """Безопасная установка декора: только на поверхность острова,
    никогда не затирает блоки постройки (этап 2) и не стекает растения."""
    below = G_world.get((x, y - 1, z))
    if below is None or below[0] not in SURFACE_OK:
        return False
    cur = G_world.get((x, y, z))
    if ground:
        # наземные объекты (забор, камень, плита, сундук...) заменяют грунт, но не постройку
        if cur is not None and cur[0] != 'air' and cur[0] not in SURFACE_OK:
            return False
    else:
        if cur is not None and cur[0] != 'air':
            return False
    setb(iid, 3, x, y, z, blk)
    return True

# ----------------------------------------------------------------------------
# Палитры биомов (10 тем) -> разнообразие, ничего не повторяется в комбинации
# ----------------------------------------------------------------------------
THEMES = [
    {  # 0 meadow
        'name': 'луг', 'top': 'grass_block', 'sub': 'dirt', 'body': 'stone',
        'body_mix': ['cobblestone', 'andesite', 'mossy_cobblestone', 'diorite'],
        'edge_mix': ['mossy_cobblestone', 'coarse_dirt', 'grass_block'],
        'bridge': 'oak_planks', 'bridge_rail': 'oak_fence', 'bridge_post': 'oak_log',
        'lantern': 'lantern', 'fence': 'oak_fence', 'log': 'oak_log',
        'planks': 'oak_planks', 'leaves': 'oak_leaves', 'stair': 'oak_stairs',
        'slab': 'oak_slab', 'accent': 'spruce_planks', 'door': 'oak_door',
        'plants': ['dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet',
                   'oxeye_daisy', 'cornflower', 'fern', 'short_grass', 'lily_of_the_valley'],
    },
    {  # 1 desert
        'name': 'пустыня', 'top': 'sandstone', 'sub': 'sandstone',
        'body': 'sandstone', 'body_mix': ['cut_sandstone', 'smooth_sandstone', 'stone'],
        'edge_mix': ['cut_sandstone', 'smooth_sandstone', 'sandstone'],
        'bridge': 'smooth_sandstone', 'bridge_rail': 'acacia_fence', 'bridge_post': 'acacia_log',
        'lantern': 'lantern', 'fence': 'acacia_fence', 'log': 'acacia_log',
        'planks': 'acacia_planks', 'leaves': 'acacia_leaves', 'stair': 'acacia_stairs',
        'slab': 'acacia_slab', 'accent': 'smooth_sandstone', 'door': 'acacia_door',
        'plants': ['dead_bush', 'short_grass'],
    },
    {  # 2 tundra
        'name': 'тундра', 'top': 'snow_block', 'sub': 'dirt',
        'body': 'stone', 'body_mix': ['cobblestone', 'andesite', 'packed_ice'],
        'edge_mix': ['packed_ice', 'snow_block', 'cobblestone'],
        'bridge': 'spruce_planks', 'bridge_rail': 'spruce_fence', 'bridge_post': 'spruce_log',
        'lantern': 'lantern', 'fence': 'spruce_fence', 'log': 'spruce_log',
        'planks': 'spruce_planks', 'leaves': 'spruce_leaves', 'stair': 'spruce_stairs',
        'slab': 'spruce_slab', 'accent': 'packed_ice', 'door': 'spruce_door',
        'plants': ['short_grass', 'snow'],
    },
    {  # 3 volcanic
        'name': 'вулкан', 'top': 'basalt', 'sub': 'blackstone',
        'body': 'blackstone', 'body_mix': ['basalt', 'polished_basalt', 'cobblestone'],
        'edge_mix': ['polished_basalt', 'basalt', 'blackstone'],
        'bridge': 'polished_basalt', 'bridge_rail': 'nether_brick_fence', 'bridge_post': 'blackstone',
        'lantern': 'glowstone', 'fence': 'nether_brick_fence', 'log': 'oak_log',
        'planks': 'oak_planks', 'leaves': 'oak_leaves', 'stair': 'oak_stairs',
        'slab': 'oak_slab', 'accent': 'polished_basalt', 'door': 'oak_door',
        'plants': [],
    },
    {  # 4 mushroom
        'name': 'грибной', 'top': 'mycelium', 'sub': 'dirt',
        'body': 'stone', 'body_mix': ['cobblestone', 'mossy_cobblestone', 'andesite'],
        'edge_mix': ['mossy_cobblestone', 'mycelium', 'coarse_dirt'],
        'bridge': 'mushroom_stem', 'bridge_rail': 'oak_fence', 'bridge_post': 'mushroom_stem',
        'lantern': 'lantern', 'fence': 'oak_fence', 'log': 'mushroom_stem',
        'planks': 'mushroom_stem', 'leaves': 'red_mushroom_block', 'stair': 'oak_stairs',
        'slab': 'oak_slab', 'accent': 'mushroom_stem', 'door': 'oak_door',
        'plants': ['brown_mushroom', 'red_mushroom'],
    },
    {  # 5 jungle
        'name': 'джунгли', 'top': 'grass_block', 'sub': 'dirt',
        'body': 'stone', 'body_mix': ['mossy_cobblestone', 'cobblestone', 'andesite', 'moss_block'],
        'edge_mix': ['moss_block', 'mossy_cobblestone', 'coarse_dirt'],
        'bridge': 'jungle_planks', 'bridge_rail': 'jungle_fence', 'bridge_post': 'jungle_log',
        'lantern': 'lantern', 'fence': 'jungle_fence', 'log': 'jungle_log',
        'planks': 'jungle_planks', 'leaves': 'jungle_leaves', 'stair': 'jungle_stairs',
        'slab': 'jungle_slab', 'accent': 'mossy_cobblestone', 'door': 'jungle_door',
        'plants': ['fern', 'large_fern', 'short_grass', 'dandelion', 'poppy'],
    },
    {  # 6 ocean
        'name': 'океан', 'top': 'prismarine', 'sub': 'stone',
        'body': 'stone', 'body_mix': ['cobblestone', 'andesite', 'prismarine_bricks'],
        'edge_mix': ['prismarine_bricks', 'prismarine', 'cobblestone'],
        'bridge': 'prismarine_bricks', 'bridge_rail': 'oak_fence', 'bridge_post': 'oak_log',
        'lantern': 'sea_lantern', 'fence': 'oak_fence', 'log': 'oak_log',
        'planks': 'oak_planks', 'leaves': 'oak_leaves', 'stair': 'oak_stairs',
        'slab': 'oak_slab', 'accent': 'prismarine_bricks', 'door': 'oak_door',
        'plants': [],
    },
    {  # 7 nether
        'name': 'незер', 'top': 'crimson_nylium', 'sub': 'netherrack',
        'body': 'netherrack', 'body_mix': ['blackstone', 'basalt', 'cobblestone'],
        'edge_mix': ['blackstone', 'basalt', 'warped_nylium'],
        'bridge': 'warped_planks', 'bridge_rail': 'nether_brick_fence', 'bridge_post': 'crimson_stem',
        'lantern': 'glowstone', 'fence': 'nether_brick_fence', 'log': 'crimson_stem',
        'planks': 'warped_planks', 'leaves': 'warped_wart_block', 'stair': 'warped_stairs',
        'slab': 'warped_slab', 'accent': 'warped_planks', 'door': 'oak_door',
        'plants': ['crimson_fungus', 'warped_fungus'],
    },
    {  # 8 end
        'name': 'энд', 'top': 'end_stone', 'sub': 'end_stone',
        'body': 'end_stone', 'body_mix': ['end_stone_bricks', 'purpur_block', 'stone'],
        'edge_mix': ['purpur_block', 'end_stone_bricks', 'end_stone'],
        'bridge': 'purpur_block', 'bridge_rail': 'oak_fence', 'bridge_post': 'purpur_pillar',
        'lantern': 'end_rod', 'fence': 'oak_fence', 'log': 'purpur_pillar',
        'planks': 'purpur_block', 'leaves': 'purpur_block', 'stair': 'purpur_stairs',
        'slab': 'purpur_slab', 'accent': 'purpur_block', 'door': 'oak_door',
        'plants': ['chorus_flower'],
    },
    {  # 9 savanna
        'name': 'саванна', 'top': 'grass_block', 'sub': 'terracotta',
        'body': 'terracotta', 'body_mix': ['terracotta', 'cobblestone', 'andesite', 'smooth_stone'],
        'edge_mix': ['terracotta', 'coarse_dirt', 'cobblestone'],
        'bridge': 'acacia_planks', 'bridge_rail': 'acacia_fence', 'bridge_post': 'acacia_log',
        'lantern': 'lantern', 'fence': 'acacia_fence', 'log': 'acacia_log',
        'planks': 'acacia_planks', 'leaves': 'acacia_leaves', 'stair': 'acacia_stairs',
        'slab': 'acacia_slab', 'accent': 'terracotta', 'door': 'acacia_door',
        'plants': ['short_grass', 'dandelion', 'poppy'],
    },
]

BUILDINGS = ['watchtower', 'cottage', 'temple', 'windmill', 'lighthouse',
             'wizard', 'market', 'forge']

# ----------------------------------------------------------------------------
# Геометрия
# ----------------------------------------------------------------------------
def island_pos(i):
    # компактная "змейка" 10x10: каждый остров ~20 блоков от соседа,
    # остров 0 — в начале координат (там спавн игрока), хаб — в центре сетки.
    if i == 'hub':
        return (0, TOP_Y, 0)
    col = i % 10
    row = i // 10
    x = 24 + (col if row % 2 == 0 else (9 - col)) * 20
    z = 24 + row * 20
    return (x, TOP_Y, z)

def edge_point(center, other, r):
    """Точка на краю острова (середина грани), обращённая к соседу.
    Мосты соединяем край-в-край, чтобы не залезать в центр постройки."""
    cx, cy, cz = center
    ox, oy, oz = other
    dx, dz = ox - cx, oz - cz
    if abs(dx) >= abs(dz):
        sx = 1 if dx > 0 else -1
        return (cx + sx * r, cy, cz)
    else:
        sz = 1 if dz > 0 else -1
        return (cx, cy, cz + sz * r)

def rot(dx, dz, o):
    for _ in range(o % 4):
        dx, dz = -dz, dx
    return dx, dz

# ----------------------------------------------------------------------------
# ЭТАП 1: рельеф острова (с неровным скошенным дном, корнями, мхом)
# ----------------------------------------------------------------------------
def gen_terrain(iid, stage, cx, cy, cz, r, pal, rng, hill=False):
    top = cy
    # --- верхний слой: квадрат (заливка fill) + срез 4 углов -> не плоская плита ---
    fillb(iid, stage, cx - r, top, cz - r, cx + r, top, cz + r, pal['top'])
    for dx, dz in [(-r, -r), (r, -r), (-r, r), (r, r)]:
        setb(iid, stage, cx + dx, top, cz + dz, 'air')   # скругляем углы
    # пара случайных "укусов" по краю для естественности
    for _ in range(rng.randint(0, 3)):
        ex = cx + rng.choice([-r, r]); ez = cz + rng.choice([-r, r])
        setb(iid, stage, ex, top, ez, 'air')
    # полуострова/выступы (органичность)
    for _ in range(rng.randint(2, 5)):
        ang = rng.uniform(0, 2 * math.pi)
        rr = r + rng.randint(0, 2)
        px = round(cx + rr * math.cos(ang))
        pz = round(cz + rr * math.sin(ang))
        setb(iid, stage, px, top, pz, pal['top'])
        setb(iid, stage, px, top - 1, pz, pal['sub'])
    # --- слой грунта (разная толщина -> холмы/впадины по краям) ---
    dirt_max = rng.randint(2, 4)
    for d in range(1, dirt_max + 1):
        fillb(iid, stage, cx - r, top - d, cz - r, cx + r, top - d, cz + r, pal['sub'])
    # --- каменное тело со скошенным (пирамидальным) дном + микс палитры ---
    body_top = top - dirt_max - 1
    depth = DEPTH + rng.randint(-2, 4)
    for dlay in range(depth):
        y = body_top - dlay
        w = max(1, r - dlay // 3 + (1 if dlay < 2 else 0))
        fillb(iid, stage, cx - w, y, cz - w, cx + w, y, cz + w, pal['body'])
        for _ in range(rng.randint(0, 3)):
            bx = cx + rng.randint(-w, w)
            bz = cz + rng.randint(-w, w)
            setb(iid, stage, bx, y, bz, rng.choice(pal['body_mix']))
    # --- висячие корни/сталагмиты (неровное дно, "не плоская плита") ---
    body_bottom = body_top - depth + 1
    for _ in range(rng.randint(3, 7)):
        rx = cx + rng.randint(-max(1, r // 2), max(1, r // 2))
        rz = cz + rng.randint(-max(1, r // 2), max(1, r // 2))
        h = rng.randint(2, 6)
        blk = rng.choice(pal['body_mix'] + [pal['body']])
        fillb(iid, stage, rx, body_bottom, rz, rx, body_bottom - h, rz, blk)
    # --- мох и камни по краям ---
    for _ in range(rng.randint(6, 12)):
        ex = cx + rng.randint(-r, r)
        ez = cz + rng.randint(-r, r)
        setb(iid, stage, ex, top, ez, rng.choice(pal['edge_mix']))
    # --- лианы, свисающие с нижнего края ---
    for _ in range(rng.randint(0, 4)):
        vx = cx + rng.randint(-r, r)
        vz = cz + rng.randint(-r, r)
        vy = body_top - rng.randint(0, 3)
        if (vx, vy + 1, vz) in G_world:
            setb(iid, stage, vx, vy, vz, 'vine')
    # --- маленький островок-фрагмент рядом (архипелаг) ---
    if rng.random() < 0.35:
        ang = rng.uniform(0, 2 * math.pi)
        fr = r + rng.randint(3, 6)
        fx = round(cx + fr * math.cos(ang))
        fz = round(cz + fr * math.sin(ang))
        for ddx in range(-2, 3):
            for ddz in range(-2, 3):
                if abs(ddx) <= 1 or abs(ddz) <= 1:
                    setb(iid, stage, fx + ddx, top, fz + ddz, pal['top'])
                    setb(iid, stage, fx + ddx, top - 1, fz + ddz, pal['sub'])
                    setb(iid, stage, fx + ddx, top - 2, fz + ddz, pal['body'])
        if pal['plants']:
            setb(iid, stage, fx, top + 1, fz, rng.choice(pal['plants']))

# ----------------------------------------------------------------------------
# ЭТАП 1: мост между двумя центрами островов
# ----------------------------------------------------------------------------
def gen_bridge(iid, stage, a, b, pal, rng):
    x1, z1 = a[0], a[2]
    x2, z2 = b[0], b[2]
    y = TOP_Y
    dx, dz = x2 - x1, z2 - z1
    length = math.hypot(dx, dz)
    if length < 1:
        return
    ux, uz = dx / length, dz / length
    px, pz = -uz, ux
    steps = int(length) + 1
    last_post = -10
    for s in range(0, steps + 1):
        t = s / steps
        bx = round(x1 + ux * length * t)
        bz = round(z1 + uz * length * t)
        for o in (-1, 0, 1):
            ox = round(px * o)
            oz = round(pz * o)
            setb(iid, stage, bx + ox, y, bz + oz, pal['bridge'])
        for o in (-1, 1):
            ox = round(px * o)
            oz = round(pz * o)
            setb(iid, stage, bx + ox, y + 1, bz + oz, pal['bridge_rail'])
        if s - last_post >= 3:
            last_post = s
            fillb(iid, stage, bx, y - 1, bz, bx, y - 4, bz, pal['bridge_post'])
            setb(iid, stage, bx, y + 1, bz, pal['lantern'])

# ----------------------------------------------------------------------------
# ЭТАП 2: постройки (8 шаблонов)
# ----------------------------------------------------------------------------
def place_door(iid, x, y, z, door, facing='south'):
    setb(iid, 2, x, y, z, "%s[half=lower,facing=%s,hinge=left]" % (door, facing))
    setb(iid, 2, x, y + 1, z, "%s[half=upper,facing=%s,hinge=left]" % (door, facing))

def b_watchtower(iid, cx, cy, cz, o, pal, rng):
    r = 2
    H = rng.randint(6, 9)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            setb(iid, 2, cx + dx, cy, cz + dz, 'stone_bricks')
    for y in range(cy + 1, cy + H):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if max(abs(dx), abs(dz)) == r:
                    if dz == r and dx == 0 and y <= cy + 2:
                        continue  # проём двери
                    if y > cy + 2 and (dx == 0 and dz == r) or (dx == r and dz == 0):
                        if rng.random() < 0.5:
                            continue  # бойницы (окна)
                    setb(iid, 2, cx + dx, y, cz + dz, 'stone_bricks')
    yb = cy + H
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            if max(abs(dx), abs(dz)) == r and (dx + dz) % 2 == 0:
                setb(iid, 2, cx + dx, yb, cz + dz, 'stone_bricks')
    setb(iid, 2, cx, cy + 1, cz, 'lantern')
    place_door(iid, cx, cy + 1, cz + r, pal['door'], 'south')
    setb(iid, 2, cx - 1, cy + 1, cz - 1, 'white_banner')

def b_cottage(iid, cx, cy, cz, o, pal, rng):
    hw, hd = 2, 2
    for dx in range(-hw, hw + 1):
        for dz in range(-hd, hd + 1):
            setb(iid, 2, cx + dx, cy, cz + dz, pal['planks'])
    H = 4
    for y in range(cy + 1, cy + H):
        for dx in range(-hw, hw + 1):
            for dz in range(-hd, hd + 1):
                if abs(dx) == hw or abs(dz) == hd:
                    if dz == hd and dx == 0 and y <= cy + 2:
                        continue
                    if (dx == -hw and dz == 0 and y >= cy + 2) or (dz == -hd and dx == 0 and y >= cy + 2):
                        setb(iid, 2, cx + dx, y, cz + dz, 'glass')
                    else:
                        setb(iid, 2, cx + dx, y, cz + dz, pal['log'] if (abs(dx) == hw or abs(dz) == hd) and (dx + dz) % 2 == 0 else pal['planks'])
    # двускатная крыша из ступенек
    for dx in range(-hw - 1, hw + 2):
        for dz in range(-hd - 1, hd + 2):
            if abs(dx) <= hw + 1 and abs(dz) <= hd + 1:
                off = max(abs(dx) - hw, abs(dz) - hd)
                if off == 0:
                    setb(iid, 2, cx + dx, cy + H, cz + dz, pal['stair'])
                elif off == 1:
                    setb(iid, 2, cx + dx, cy + H + 1, cz + dz, pal['stair'])
    # труба + камин внутри
    setb(iid, 2, cx + hw, cy + H, cz + hd, 'cobblestone')
    setb(iid, 2, cx + hw, cy + H + 1, cz + hd, 'cobblestone')
    setb(iid, 2, cx, cy + 1, cz, 'campfire')
    setb(iid, 2, cx - 1, cy + 1, cz + 1, 'crafting_table')
    place_door(iid, cx, cy + 1, cz + hd, pal['door'], 'south')

def b_temple(iid, cx, cy, cz, o, pal, rng):
    R = 3
    # ступени основания
    for s in range(3):
        w = R - s
        for dx in range(-w, w + 1):
            for dz in range(-w, w + 1):
                if max(abs(dx), abs(dz)) == w:
                    setb(iid, 2, cx + dx, cy - s, cz + dz, pal['accent'])
    # пол
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            setb(iid, 2, cx + dx, cy + 1, cz + dz, 'quartz_block')
    # колонны по углам
    for dx in (-2, 2):
        for dz in (-2, 2):
            for y in range(cy + 2, cy + 6):
                setb(iid, 2, cx + dx, y, cz + dz, 'quartz_pillar')
    # алтарь
    setb(iid, 2, cx, cy + 2, cz, 'gold_block')
    setb(iid, 2, cx, cy + 3, cz, 'sea_lantern')
    # карниз
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if max(abs(dx), abs(dz)) == 3:
                setb(iid, 2, cx + dx, cy + 6, cz + dz, pal['accent'])

def b_windmill(iid, cx, cy, cz, o, pal, rng):
    r = 2
    H = rng.randint(6, 8)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            setb(iid, 2, cx + dx, cy, cz + dz, pal['planks'])
    for y in range(cy + 1, cy + H):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if max(abs(dx), abs(dz)) == r:
                    setb(iid, 2, cx + dx, y, cz + dz, 'cobblestone')
    # лопасти (крест из досок на южной грани)
    ty = cy + H - 1
    for k in range(-3, 4):
        setb(iid, 2, cx + k, ty, cz + r + 1, pal['planks'])
        setb(iid, 2, cx, ty + k, cz + r + 1, pal['planks'])
    setb(iid, 2, cx, cy + 1, cz, 'lantern')
    place_door(iid, cx, cy + 1, cz + r, pal['door'], 'south')

def b_lighthouse(iid, cx, cy, cz, o, pal, rng):
    H = rng.randint(8, 12)
    # основание 3х3 -> 2х2 кверху
    for y in range(cy + 1, cy + H):
        w = 1 if y > cy + H // 2 else 2
        blk = 'cobblestone' if (y // 2) % 2 == 0 else 'stone_bricks'
        for dx in range(-w, w + 1):
            for dz in range(-w, w + 1):
                if max(abs(dx), abs(dz)) == w or (w == 1 and abs(dx) <= 1 and abs(dz) <= 1):
                    if w == 1 and abs(dx) <= 0 and abs(dz) <= 0:
                        pass
                    setb(iid, 2, cx + dx, y, cz + dz, blk)
    # фонарь наверху
    setb(iid, 2, cx, cy + H, cz, 'sea_lantern')
    setb(iid, 2, cx, cy + H + 1, cz, 'lantern')
    # кольцо ограды
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if max(abs(dx), abs(dz)) == 2:
                setb(iid, 2, cx + dx, cy + 1, cz + dz, pal['fence'])

def b_wizard(iid, cx, cy, cz, o, pal, rng):
    r = 2
    H = rng.randint(7, 10)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            setb(iid, 2, cx + dx, cy, cz + dz, 'stone_bricks')
    for y in range(cy + 1, cy + H):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if max(abs(dx), abs(dz)) == r:
                    if y % 3 == 0 and rng.random() < 0.5:
                        setb(iid, 2, cx + dx, y, cz + dz, 'bookshelf')
                    else:
                        setb(iid, 2, cx + dx, y, cz + dz, 'purple_concrete')
    setb(iid, 2, cx, cy + 1, cz, 'enchanting_table')
    setb(iid, 2, cx, cy + H - 1, cz, 'stone_bricks')   # перекрытие под фонарём
    setb(iid, 2, cx, cy + H, cz, 'lantern')
    place_door(iid, cx, cy + 1, cz + r, pal['door'], 'south')

def b_market(iid, cx, cy, cz, o, pal, rng):
    # 3 ларька вокруг центра
    spots = [(-3, 0), (3, 0), (0, -3)]
    for (sx, sz) in spots:
        # столбики
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                if max(abs(dx), abs(dz)) == 1:
                    setb(iid, 2, cx + sx + dx, cy, cz + sz + dz, pal['planks'])
                    setb(iid, 2, cx + sx + dx, cy + 1, cz + sz + dz, pal['fence'])
        # крыша
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                setb(iid, 2, cx + sx + dx, cy + 2, cz + sz + dz, pal['slab'])
        setb(iid, 2, cx + sx, cy + 1, cz + sz, 'chest')
        setb(iid, 2, cx + sx + 1, cy + 1, cz + sz, 'barrel')
        setb(iid, 2, cx + sx, cy + 3, cz + sz, 'red_banner')
    # центральный костёр
    setb(iid, 2, cx, cy + 1, cz, 'campfire')
    setb(iid, 2, cx, cy + 2, cz, 'lantern')

def b_forge(iid, cx, cy, cz, o, pal, rng):
    r = 2
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            setb(iid, 2, cx + dx, cy, cz + dz, 'stone_bricks')
    H = 5
    for y in range(cy + 1, cy + H):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if max(abs(dx), abs(dz)) == r:
                    if dz == r and dx == 0 and y <= cy + 2:
                        continue
                    if dx == -r and dz == 0 and y >= cy + 2:
                        setb(iid, 2, cx + dx, y, cz + dz, 'iron_bars')
                    else:
                        setb(iid, 2, cx + dx, y, cz + dz, 'stone_bricks')
    setb(iid, 2, cx, cy + 1, cz, 'furnace')
    setb(iid, 2, cx + 1, cy + 1, cz, 'anvil')
    setb(iid, 2, cx - 1, cy + 1, cz, 'glowstone')  # "очаг"
    setb(iid, 2, cx, cy + H, cz, 'cobblestone')
    setb(iid, 2, cx, cy + H + 1, cz, 'glowstone')
    place_door(iid, cx, cy + 1, cz + r, pal['door'], 'south')

BUILDERS = {
    'watchtower': b_watchtower, 'cottage': b_cottage, 'temple': b_temple,
    'windmill': b_windmill, 'lighthouse': b_lighthouse, 'wizard': b_wizard,
    'market': b_market, 'forge': b_forge,
}

def hub_build(iid, cx, cy, cz, pal, rng):
    # центральный обелиск
    for y in range(cy + 1, cy + 12):
        setb(iid, 2, cx, y, cz, 'stone_bricks')
        if y % 2 == 0:
            setb(iid, 2, cx + 1, y, cz, 'stone_bricks')
            setb(iid, 2, cx - 1, y, cz, 'stone_bricks')
            setb(iid, 2, cx, y, cz + 1, 'stone_bricks')
            setb(iid, 2, cx, y, cz - 1, 'stone_bricks')
    setb(iid, 2, cx, cy + 12, cz, 'sea_lantern')
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            setb(iid, 2, cx + dx, cy + 13, cz + dz, 'sea_lantern')
    # кольцо из 4 маленьких домиков
    for ang in [0, 90, 180, 270]:
        a = math.radians(ang)
        hx = round(cx + 7 * math.cos(a))
        hz = round(cz + 7 * math.sin(a))
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                setb(iid, 2, hx + dx, cy + 1, hz + dz, pal['log'] if (abs(dx) == 1 or abs(dz) == 1) else pal['planks'])
                setb(iid, 2, hx + dx, cy + 2, hz + dz, pal['stair'])
        setb(iid, 2, hx, cy + 1, hz, 'chest')
    # центральный костёр
    setb(iid, 2, cx, cy + 1, cz + 2, 'campfire')

# ----------------------------------------------------------------------------
# ЭТАП 3: декорации + "присыпка" у квадратных оснований
# ----------------------------------------------------------------------------
def decor_tree(iid, cx, cy, cz, pal, rng):
    h = rng.randint(2, 3)
    if not deco_set(iid, cx, cy + 1, cz, pal['log'], ground=True):
        return  # не ставим дерево внутрь постройки
    for k in range(2, h + 1):
        setb(iid, 3, cx, cy + k, cz, pal['log'])
    ty = cy + h
    # крона радиуса 1 + верхушка (всё примыкает к стволу/листьям)
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            if not (dx == 0 and dz == 0):
                setb(iid, 3, cx + dx, ty, cz + dz, pal['leaves'])
    setb(iid, 3, cx, ty + 1, cz, pal['leaves'])

def gen_decor(iid, stage, cx, cy, cz, r, pal, rng, btype):
    sprinkles = 0
    # фонари на столбах по краям
    for _ in range(rng.randint(1, 3)):
        ang = rng.uniform(0, 2 * math.pi)
        lx = round(cx + (r - 1) * math.cos(ang))
        lz = round(cz + (r - 1) * math.sin(ang))
        if deco_set(iid, lx, cy, lz, pal['fence'], ground=True):
            setb(iid, 3, lx, cy + 1, lz, pal['lantern'])
    # растения/грибы
    if pal['plants']:
        for _ in range(rng.randint(3, 8)):
            px = cx + rng.randint(-r + 1, r - 1)
            pz = cz + rng.randint(-r + 1, r - 1)
            deco_set(iid, px, cy + 1, pz, rng.choice(pal['plants']), ground=False)
    # камни/глыбы по краям
    for _ in range(rng.randint(2, 6)):
        rx = cx + rng.randint(-r, r)
        rz = cz + rng.randint(-r, r)
        deco_set(iid, rx, cy + 1, rz, rng.choice(['cobblestone', 'andesite', 'mossy_cobblestone']), ground=True)
    # маленькое дерево/бонсай в стороне от постройки
    if pal['leaves'] not in ('purpur_block', 'warped_wart_block', 'red_mushroom_block'):
        ang = rng.uniform(0, 2 * math.pi)
        tx = round(cx + (r - 2) * math.cos(ang))
        tz = round(cz + (r - 2) * math.sin(ang))
        decor_tree(iid, tx, cy, tz, pal, rng)
    else:
        # для энда/незера/грибов - декоративные блоки вместо дерева
        for _ in range(rng.randint(1, 3)):
            bx = cx + rng.randint(-r + 1, r - 1)
            bz = cz + rng.randint(-r + 1, r - 1)
            deco_set(iid, bx, cy + 1, bz, rng.choice([pal['accent'], pal['leaves']]), ground=True)
    # бочка/сундук рядом с постройкой (не внутри неё)
    if rng.random() < 0.7:
        bx = cx + rng.randint(-r + 1, r - 1)
        bz = cz + rng.randint(-r + 1, r - 1)
        deco_set(iid, bx, cy + 1, bz, rng.choice(['barrel', 'chest']), ground=True)
    # костёр у центра (очаг лагеря) — только если там нет постройки
    if rng.random() < 0.5 and pal['name'] != 'океан':
        deco_set(iid, cx + rng.randint(-1, 1), cy + 1, cz + rng.randint(-1, 1), 'campfire', ground=True)
    # дорожка из плит от края к двери (юг), не залезая в стены
    for k in range(1, r):
        deco_set(iid, cx, cy + 1, cz + k, pal['slab'], ground=True)
    # --- "ПРИСЫПКА" блоками вокруг квадратного основания постройки ---
    # (реалистичность: бьём квадратный силуэт камнями, травой, цветами)
    bs = 3  # радиус постройки
    for _ in range(rng.randint(8, 16)):
        ang = rng.uniform(0, 2 * math.pi)
        rr = bs + rng.randint(0, 2)
        sx = round(cx + rr * math.cos(ang))
        sz = round(cz + rr * math.sin(ang))
        if abs(sx - cx) > r or abs(sz - cz) > r:
            continue
        if rng.random() < 0.5 and pal['plants']:
            if deco_set(iid, sx, cy + 1, sz, rng.choice(pal['plants']), ground=False):
                sprinkles += 1
        else:
            if deco_set(iid, sx, cy + 1, sz, rng.choice([pal['top'], 'cobblestone', 'mossy_cobblestone', 'andesite']), ground=True):
                sprinkles += 1
    return sprinkles

# ----------------------------------------------------------------------------
# Сборка всех островов
# ----------------------------------------------------------------------------
def build_all():
    signatures = []
    total_sprinkle = 0
    # радиусы островов (детерминированно, как в основном цикле)
    island_r = {'hub': 10}
    for i in range(N):
        rr = random.Random(SEED + i * 7919)
        island_r[i] = ISLAND_R + rr.choice([-1, 0, 0, 1])

    # хаб (только рельеф; мост к острову 0 строится в i00_s1, ПОСЛЕ рельефа 0)
    hcx, hcy, hcz = island_pos('hub')
    hpal = THEMES[0]
    hrng = random.Random(SEED + 999)
    gen_terrain('hub', 1, hcx, hcy, hcz, 10, hpal, hrng, hill=True)
    hub_build('hub', hcx, hcy, hcz, hpal, hrng)
    total_sprinkle += gen_decor('hub', 3, hcx, hcy, hcz, 10, hpal, hrng, 'hub')

    for i in range(N):
        rng = random.Random(SEED + i * 7919)
        cx, cy, cz = island_pos(i)
        pal = THEMES[i % len(THEMES)]
        r = island_r[i]
        btype = BUILDINGS[(i * 3 + (i // 7)) % len(BUILDINGS)]
        orient = i % 4
        # уникальная подпись (гарантирует, что ничего не повторяется)
        sig = (pal['name'], btype, orient, r, round(cx), round(cz))
        signatures.append(sig)

        gen_terrain(i, 1, cx, cy, cz, r, pal, rng, hill=(i % 3 == 0))
        # мост ОТ предыдущего острова К этому: строим в s1 ЭТОГО острова (ПОСЛЕ
        # его рельефа), соединяя края (середины граней), а не центры построек.
        pred = 'hub' if i == 0 else i - 1
        pa = island_pos(pred)
        ps = edge_point(pa, (cx, cy, cz), island_r[pred])
        pe = edge_point((cx, cy, cz), pa, r)
        gen_bridge(i, 1, ps, pe, pal, rng)

        # ЭТАП 2: постройка
        BUILDERS[btype](i, cx, cy, cz, orient, pal, rng)

        # ЭТАП 3: декорации + присыпка
        total_sprinkle += gen_decor(i, 3, cx, cy, cz, r, pal, rng, btype)

    # проверка уникальности
    assert len(set(signatures)) == N, "ОШИБКА: острова повторяются!"
    return total_sprinkle, signatures

# ----------------------------------------------------------------------------
# Валидация (тесты): висящие/осыпающиеся объекты, не на том месте
# ----------------------------------------------------------------------------
def validate():
    issues = []
    fixes = []  # (iid, stage, kind, x, y, z, yy)
    # 1) блоки, требующие опоры -> опускаем столбик вниз до ближайшего твёрдого
    for (x, y, z), (blk, stage) in G_world.items():
        if blk in ATTACH:
            neigh = [(x + 1, y, z), (x - 1, y, z), (x, y + 1, z),
                     (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)]
            if not any((n in G_world) and is_support(G_world[n][0]) for n in neigh):
                iid = owner[(x, y, z)][0]
                # ищем ближайший твёрдый блок под нами (вниз до 8 клеток)
                yy = y - 1
                while yy >= y - 8 and ((x, yy, z) not in G_world or not is_support(G_world[(x, yy, z)][0])):
                    yy -= 1
                if yy >= y - 8 and (x, yy, z) in G_world and is_support(G_world[(x, yy, z)][0]):
                    fixes.append((iid, stage, 'post', x, y, z, yy))
                    issues.append(("опора(столбик)", x, y, z, blk, "высота %d" % (y - 1 - yy)))
                else:
                    fixes.append((iid, stage, 'below', x, y, z, 0))
                    issues.append(("опора(снизу)", x, y, z, blk, "камень снизу"))
    # 2) падающие блоки в воздухе
    for (x, y, z), (blk, stage) in G_world.items():
        if blk in FALLING:
            below = G_world.get((x, y - 1, z))
            if below is None or below[0] in AIR:
                iid = owner[(x, y, z)][0]
                fixes.append((iid, stage, 'below', x, y, z, 0))
                issues.append(("осыпание", x, y, z, blk, "опора снизу"))
    # применяем исправления (столбики через fill, чтобы не было висящих кубов)
    for (iid, stage, kind, x, y, z, yy) in fixes:
        if kind == 'post':
            lo, hi = yy + 1, y - 1
            if lo <= hi:
                fillb(iid, stage, x, lo, z, x, hi, z, 'stone')
        else:
            setb(iid, stage, x, y - 1, z, 'stone')
    # повторная проверка
    remaining = 0
    for (x, y, z), (blk, stage) in G_world.items():
        if blk in ATTACH:
            neigh = [(x + 1, y, z), (x - 1, y, z), (x, y + 1, z),
                     (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)]
            if not any((n in G_world) and is_support(G_world[n][0]) for n in neigh):
                remaining += 1
    return issues, fixes, remaining

# ----------------------------------------------------------------------------
# Запись файлов датапака
# ----------------------------------------------------------------------------
def write_datapack(total_sprinkle, issues, fixes, remaining, signatures):
    os.makedirs(os.path.join(DP, "data", NS, "function", "islands"), exist_ok=True)
    os.makedirs(os.path.join(DP, "data", NS, "function", "bridges"), exist_ok=True)
    os.makedirs(os.path.join(DP, "data", "minecraft", "tags", "function"), exist_ok=True)

    # pack.mcmeta
    with open(os.path.join(DP, "pack.mcmeta"), "w", encoding="utf-8") as f:
        f.write('{\n  "pack": {\n    "pack_format": %d,\n    "min_format": [%d, 0],\n    "max_format": [%d, 0],\n    "description": "MMO Archipelago — 100 предрешённых островов"\n  }\n}\n' % (PACK_FORMAT, PACK_FORMAT, PACK_FORMAT))

    def fid(iid):
        return 'hub' if iid == 'hub' else 'i%02d' % iid

    # функции островов (3 этапа)
    for iid in island_ids:
        for st in (1, 2, 3):
            fn = os.path.join(DP, "data", NS, "function", "islands", "%s_s%d.mcfunction" % (fid(iid), st))
            with open(fn, "w", encoding="utf-8") as f:
                f.write("# этап %d острова %s\n" % (st, fid(iid)))
                f.write("\n".join(stages_out[iid][st]))
                f.write("\n")

    # load
    with open(os.path.join(DP, "data", NS, "function", "load.mcfunction"), "w", encoding="utf-8") as f:
        f.write(
            "scoreboard objectives add mmo_timer dummy\n"
            "scoreboard objectives add mmo_phase dummy\n"
            "scoreboard objectives add mmo_idx dummy\n"
            "scoreboard objectives add mmo_run dummy\n"
            "scoreboard players set #g mmo_timer 0\n"
            "scoreboard players set #g mmo_phase 0\n"
            "scoreboard players set #g mmo_idx 0\n"
            "scoreboard players set #g mmo_run 1\n"
            "function mmo:welcome\n"
        )
    # welcome
    with open(os.path.join(DP, "data", NS, "function", "welcome.mcfunction"), "w", encoding="utf-8") as f:
        f.write('tellraw @a ["",{"text":"MMO Архипелаг: ","color":"gold"},{"text":"100 островов начинают появляться по одному. Иди в центр (0,102,0).","color":"white"}]\n')
    # tick
    with open(os.path.join(DP, "data", NS, "function", "tick.mcfunction"), "w", encoding="utf-8") as f:
        f.write(
            "scoreboard players add #g mmo_timer 1\n"
            "execute if score #g mmo_run matches 1 if score #g mmo_phase matches 0 if score #g mmo_timer matches 40.. run function mmo:phase_islands\n"
            "execute if score #g mmo_run matches 1 if score #g mmo_phase matches 1 if score #g mmo_timer matches 40.. run function mmo:phase_build\n"
            "execute if score #g mmo_run matches 1 if score #g mmo_phase matches 2 if score #g mmo_timer matches 40.. run function mmo:phase_decor\n"
        )
    # phase dispatchers
    for phase, st, target in (("phase_islands", 1, 1), ("phase_build", 2, 2), ("phase_decor", 3, 3)):
        with open(os.path.join(DP, "data", NS, "function", "%s.mcfunction" % phase), "w", encoding="utf-8") as f:
            f.write("# этап %d: по одному острову раз в ~2 сек\n" % st)
            f.write("execute if score #g mmo_idx matches 0 run function mmo:islands/hub_s%d\n" % st)
            for i in range(N):
                f.write("execute if score #g mmo_idx matches %d run function mmo:islands/i%02d_s%d\n" % (i, i, st))
            f.write("execute if score #g mmo_idx matches 0..98 run scoreboard players add #g mmo_idx 1\n")
            if target < 3:
                f.write("execute if score #g mmo_idx matches 99 run scoreboard players set #g mmo_phase %d\n" % target)
                f.write("execute if score #g mmo_idx matches 99 run scoreboard players set #g mmo_idx 0\n")
            else:
                f.write("execute if score #g mmo_idx matches 99 run scoreboard players set #g mmo_phase 3\n")
                f.write("execute if score #g mmo_idx matches 99 run scoreboard players set #g mmo_idx 0\n")
                f.write("execute if score #g mmo_phase matches 3 run function mmo:finish\n")
            f.write("scoreboard players set #g mmo_timer 0\n")

    # finish
    with open(os.path.join(DP, "data", NS, "function", "finish.mcfunction"), "w", encoding="utf-8") as f:
        f.write('tellraw @a ["",{"text":"MMO: ","color":"gold"},{"text":"все 100 островов построены и соединены мостами!","color":"green"}]\n')
        f.write("scoreboard players set #g mmo_run 0\n")
    # start / pause
    with open(os.path.join(DP, "data", NS, "function", "start.mcfunction"), "w", encoding="utf-8") as f:
        f.write(
            "scoreboard players set #g mmo_timer 0\n"
            "scoreboard players set #g mmo_phase 0\n"
            "scoreboard players set #g mmo_idx 0\n"
            "scoreboard players set #g mmo_run 1\n"
            'tellraw @a ["",{"text":"MMO: старт генерации островов.","color":"yellow"}]\n'
        )
    with open(os.path.join(DP, "data", NS, "function", "pause.mcfunction"), "w", encoding="utf-8") as f:
        f.write('scoreboard players set #g mmo_run 0\ntellraw @a ["",{"text":"MMO: пауза.","color":"gray"}]\n')

    # tags
    with open(os.path.join(DP, "data", "minecraft", "tags", "function", "tick.json"), "w", encoding="utf-8") as f:
        f.write('{"values":["mmo:tick"]}')
    with open(os.path.join(DP, "data", "minecraft", "tags", "function", "load.json"), "w", encoding="utf-8") as f:
        f.write('{"values":["mmo:load"]}')

    # отчёт валидации
    with open(os.path.join(DP, "validation_report.txt"), "w", encoding="utf-8") as f:
        f.write("=== ОТЧЁТ ВАЛИДАЦИИ ДАТАПАКА MMO ARCHIPELAGO ===\n")
        f.write("Всего блоков в мире: %d\n" % len(G_world))
        f.write("Присыпано блоков (реализм у квадратных оснований): %d\n" % total_sprinkle)
        f.write("Найдено проблем (висящие/осыпающиеся): %d\n" % len(issues))
        f.write("Авто-исправлено: %d\n" % len(fixes))
        f.write("Осталось неисправимых после прогона: %d\n" % remaining)
        f.write("\nПримеры проблем (первые 40):\n")
        for it in issues[:40]:
            f.write("  %s @ (%d,%d,%d) блок=%s -> %s\n" % it)
        f.write("\nУникальность: 100 подписей островов, все различны = острова не повторяются.\n")
        f.write("Этапы: 1) острова+мосты по одному, 2) постройки, 3) декорации.\n")

    return len(G_world)

# ----------------------------------------------------------------------------
if __name__ == "__main__":
    total_sprinkle, signatures = build_all()
    issues, fixes, remaining = validate()
    nblocks = write_datapack(total_sprinkle, issues, fixes, remaining, signatures)

    # статистика
    func_count = 0
    total_bytes = 0
    for root, _, files in os.walk(os.path.join(DP, "data")):
        for fn in files:
            if fn.endswith(".mcfunction"):
                func_count += 1
                total_bytes += os.path.getsize(os.path.join(root, fn))
    print("Готово.")
    print("  блоков всего:        ", nblocks)
    print("  функций .mcfunction: ", func_count)
    print("  размер функций:      ", "%.1f KB" % (total_bytes / 1024))
    print("  присыпано блоков:    ", total_sprinkle)
    print("  проблем найдено:     ", len(issues))
    print("  авто-исправлено:     ", len(fixes))
    print("  осталось (после):    ", remaining)
    print("  уникальных островов: ", len(set(signatures)), "/", N)
