"""Остров 97 — Кузня Гномов. Каменная гора с рудными жилами; внутри — подгорный кузнечный зал с лавовыми горнами,
наковальнями и закалочной купелью, к нему по рельсам катятся вагонетки с рудой. Над горой дымят кирпичные трубы,
снизу свисает рудный корень с открытыми жилами и шахтными подмостями."""
import math

NAME = "Горн Подгорного Клана"
BRIDGE = dict(deck="polished_deepslate", slab="deepslate_tile_slab[type=bottom]", edge="raw_iron_block",
              rail="iron_bars", post="chiseled_deepslate", light="lantern")

MX, MZ = 0, -6        # центр горы


def _mount(x, z, n):
    d = math.hypot(x - MX, z - MZ) + n(x, z) * 2.5
    if d >= 24:
        return 0
    return int(27 * (1 - d / 24) ** 1.25)


def stage1_island(I):
    rim = I.noise(11, 0.07, 0.18)
    rug = I.noise(12, 0.1, 0.25)
    low = I.noise(13, 0.05, 0.12)
    I.H = {}
    for x in range(-42, 42):
        for z in range(-42, 42):
            r = math.hypot(x, z * 1.08)
            R = 33 + (rim(x, z) * 2.2 if abs(x) > 2 and abs(z) > 2 else 0)
            if r > R:
                continue
            top = max(0, _mount(x, z, rug))
            bot = -int((R - r) * 1.35 + 4 + low(x, z) * 4 + (8 - r) * 1.2 * (r < 8))
            I.H[(x, z)] = top
            for y in range(max(bot, -47), top + 1):
                dt = top - y
                h = (x * 31 + y * 17 + z * 13) % 41
                if top == 0 and dt == 0:
                    b = "coarse_dirt" if h < 9 else ("gravel" if h < 13 and bot < -1 else "grass_block")
                elif dt == 0:
                    b = "stone" if top < 18 else ("andesite" if h % 3 else "tuff")
                    if top < 6 and h < 12:
                        b = "mossy_cobblestone"
                elif y > -10:
                    b = "stone" if h > 6 else ("coal_ore" if h < 3 else "iron_ore")
                    if dt < 3 and top == 0:
                        b = "dirt"
                else:
                    b = "deepslate" if h > 5 else ("deepslate_gold_ore" if h < 2 else "deepslate_copper_ore")
                    if h == 40:
                        b = "deepslate_redstone_ore"
                I.set(x, y, z, b)
    # подгорный зал и коридор к югу
    I.clear(-9, 1, -14, 9, 9, -2)
    for x in range(-9, 10):
        for z in range(-14, -1):
            if (x in (-9, 9) or z in (-14,)) and I.has(x, 10, z):
                pass
    I.clear(-2, 1, -2, 2, 5, 18)
    I.box(-9, 0, -14, 9, 0, -2, "polished_deepslate")
    I.box(-2, 0, -2, 2, 0, 18, "deepslate_bricks", keep=False)
    for x in range(-2, 3):
        for z in range(-2, 19):
            if I.H.get((x, z), 0) == 0:
                for y in range(1, 6):
                    I.air(x, y, z)


def stage2_buildings(I):
    # свод зала: колонны и балки
    for x in (-6, 0, 6):
        for z in (-11, -5):
            for y in range(1, 10):
                I.set(x, y, z, "polished_basalt[axis=y]" if y < 9 else "chiseled_deepslate")
    for z in range(-14, -1):
        for x in (-6, 0, 6):
            I.set(x, 9, z, "dark_oak_log[axis=z]")
    for x in range(-9, 10):
        I.set(x, 9, -8, "dark_oak_log[axis=x]")
    # стены, облицованные кирпичом глубинного сланца, где гора тонкая
    for y in range(1, 10):
        for x in range(-10, 11):
            for z in (-15, -1):
                if not I.has(x, y, z) and not (z == -1 and abs(x) <= 2 and y <= 5):
                    I.set(x, y, z, "deepslate_bricks")
        for z in range(-15, 0):
            for x in (-10, 10):
                if not I.has(x, y, z):
                    I.set(x, y, z, "deepslate_bricks")
    I.box(-10, 10, -15, 10, 10, -1, "deepslate_tiles", keep=True)
    # арка входа
    for y in range(1, 7):
        I.set(-3, y, -1, "polished_blackstone_bricks"); I.set(3, y, -1, "polished_blackstone_bricks")
    I.box(-3, 6, -1, 3, 6, -1, "chiseled_polished_blackstone")
    I.set(0, 7, -1, "gilded_blackstone")
    # три лавовых горна у северной стены
    for gx in (-6, 0, 6):
        I.box(gx - 2, 0, -14, gx + 2, 0, -12, "nether_bricks")
        I.set(gx, 0, -13, "lava"); I.set(gx - 1, 0, -13, "lava"); I.set(gx + 1, 0, -13, "lava")
        I.box(gx - 2, -1, -14, gx + 2, -1, -12, "nether_bricks")
        I.set(gx - 2, 1, -13, "blast_furnace[facing=south,lit=true]")
        I.set(gx + 2, 1, -13, "furnace[facing=south,lit=true]")
        I.box(gx - 2, 1, -14, gx + 2, 4, -14, "bricks")
        I.set(gx - 1, 1, -14, "magma_block"); I.set(gx + 1, 1, -14, "magma_block")
        I.set(gx, 2, -14, "iron_bars"); I.set(gx, 1, -14, "lava_cauldron")
    # наковальни и рабочие места
    I.set(-4, 1, -9, "anvil[facing=east]"); I.set(4, 1, -9, "chipped_anvil[facing=west]")
    I.set(2, 1, -4, "damaged_anvil[facing=north]")
    I.set(-3, 1, -9, "smithing_table"); I.set(3, 1, -9, "grindstone[face=floor,facing=north]")
    I.set(-8, 1, -7, "stonecutter[facing=east]")
    I.set(-8, 1, -11, "crafting_table")
    # закалочная купель
    I.box(-8, 0, -5, -5, 0, -2, "polished_deepslate")
    I.box(-8, -2, -5, -5, -2, -2, "deepslate_tiles")
    I.box(-8, -1, -5, -5, -1, -2, "deepslate_tiles")
    I.box(-7, -1, -4, -6, 0, -3, "water")
    # склад руды и бочек в северо-восточном углу
    for x in range(7, 10):
        for z in range(-14, -11):
            for y in range(1, 3):
                I.set(x, y, z, "barrel[facing=up]")
    I.set(9, 3, -14, "barrel[facing=up]")
    I.set(7, 1, -10, "raw_iron_block"); I.set(8, 1, -10, "raw_gold_block"); I.set(9, 1, -10, "raw_copper_block")
    I.set(9, 1, -9, "chest[facing=west]")
    # рельсовый путь с востока к залу (вагонетки с рудой)
    for x in range(3, 31):
        if I.H.get((x, 4), 1) == 0 or x < 10:
            I.set(x, 0, 4, "deepslate_tiles")
            I.set(x, 1, 4, "powered_rail[shape=east_west,powered=true]" if x % 9 == 0 else "rail[shape=east_west]")
            if x % 9 == 0:
                I.set(x, -1, 4, "redstone_block")
            if x % 4 == 1:
                I.set(x, 1, 3, "spruce_fence"); I.set(x, 2, 3, "spruce_fence"); I.set(x, 3, 3, "lantern")
    for x, raw in ((12, "raw_iron_block"), (19, "raw_gold_block"), (26, "raw_copper_block")):
        I.summon("chest_minecart", x + 0.5, 1.1, 4.5, '{Tags:["isl2"],Invulnerable:1b}')
        I.summon("block_display", x + 0.2, 1.5, 4.2, '{block_state:{Name:"minecraft:%s"},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.6f,0.4f,0.6f]},Tags:["isl2"]}' % raw)
    # декоративные дымовые трубы на склоне горы
    for tx, tz in ((-6, -12), (6, -12), (0, -12)):
        top = I.H.get((tx, tz), 10)
        for y in range(11, top + 6):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                I.set(tx + dx, y, tz + dz, "bricks")
            I.set(tx, y, tz, "hay_block" if y == top + 4 else "bricks")
        I.set(tx, top + 5, tz, "campfire[lit=true,signal_fire=true,facing=north]")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            I.set(tx + dx, top + 6, tz + dz, "brick_wall")
    # сторожка-шахтный копёр на юго-западе
    sx, sz = -22, 14
    for px, pz in ((sx - 2, sz - 2), (sx + 2, sz - 2), (sx - 2, sz + 2), (sx + 2, sz + 2)):
        for y in range(1, 7):
            I.set(px, y, pz, "stripped_spruce_log[axis=y]")
    I.box(sx - 2, 7, sz - 2, sx + 2, 7, sz + 2, "spruce_slab[type=bottom]")
    I.set(sx, 7, sz, "spruce_planks"); I.set(sx, 6, sz, "iron_chain[axis=y]"); I.set(sx, 5, sz, "iron_chain[axis=y]")
    I.set(sx, 4, sz, "lantern[hanging=true]")
    I.walls(sx - 2, 1, sz - 2, sx + 2, 1, sz + 2, "spruce_fence")
    I.set(sx + 2, 1, sz, "spruce_fence_gate[facing=east,open=true]")


def stage3_decor(I):
    # ели на равнине, гравийные осыпи, грибы в тени горы
    for (x, z), top in I.H.items():
        b = I.get(x, top, z)
        if top != 0 or I.has(x, 1, z) or abs(x) < 4 or abs(z) < 4:
            continue
        r = I.rnd.random()
        if b == "grass_block" and r < 0.11:
            I.set(x, 1, z, "fern" if r < 0.06 else "short_grass")
        elif b == "coarse_dirt" and r < 0.05:
            I.set(x, 1, z, "brown_mushroom")
    for tx, tz, h in ((-24, -4, 9), (-15, 24, 7), (22, 18, 8), (26, -12, 6), (14, 27, 6)):
        for y in range(1, h):
            I.set(tx, y, tz, "spruce_log[axis=y]")
        for y in range(3, h + 2):
            rr = max(0.5, (h + 2 - y) * 0.45)
            I.disk(tx, y, tz, rr, "spruce_leaves", keep=True)
    # фонари-«рудные светильники»: железная решётка вокруг светящегося камня на цепи под балкой зала
    for x in (-3, 3):
        for z in (-11, -5):
            I.set(x, 8, z, "iron_chain[axis=y]")
            I.set(x, 7, z, "glowstone")
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                I.set(x + dx, 7, z + dz, "iron_bars")
    # инструменты на стенах
    for x, item in ((-5, "iron_pickaxe"), (-3, "golden_axe"), (-1, "iron_hammer" if False else "iron_shovel"), (1, "diamond_pickaxe")):
        I.summon("item_frame", x + 0.5, 4.5, -14 + 0.97, '{Facing:3b,Fixed:1b,Item:{id:"minecraft:%s",count:1},Tags:["isl2"]}' % item)
    # дорога: каменные плиты вдоль коридора и факелы
    for z in range(-1, 19):
        for x in (-3, 3):
            if I.H.get((x, z), 1) == 0:
                I.set(x, 1, z, "cobblestone_wall")
                if z % 5 == 0:
                    I.set(x, 2, z, "torch")
    # сталактиты
    for (x, z), top in I.H.items():
        if (x * 7 + z * 3) % 29 == 0:
            y = top
            while I.has(x, y - 1, z):
                y -= 1
            I.set(x, y - 1, z, "pointed_dripstone[vertical_direction=down,thickness=base]")
            I.set(x, y - 2, z, "pointed_dripstone[vertical_direction=down,thickness=tip]")


def _bottom(I, x, z):
    y = 0
    while I.has(x, y - 1, z):
        y -= 1
    return y


def stage4_secrets(I):
    # 1. Табличка в конце узкого лаза: щель за стойкой у западной стены зала
    I.set(-9, 1, -10, None); I.set(-9, 2, -10, None); I.set(-10, 1, -10, None); I.set(-10, 2, -10, None)
    for x in range(-16, -10):
        I.air(x, 1, -10); I.air(x, 2, -10)
    for z in range(-17, -10):
        I.air(-16, 1, z); I.air(-16, 2, z)
    I.set(-16, 1, -18, "stone"); I.set(-16, 2, -18, "stone")
    I.set(-16, 3, -17, "stone")
    I.secret_sign(-16, 2, -17, "dark_oak_wall_sign[facing=south]", "жила кончилась")
    I.set(-16, 1, -17, "candle[candles=1,lit=false]")
    I.set(-8, 1, -10, "spruce_trapdoor[facing=east,half=bottom,open=true]")
    # 2. Табличка на дне закалочной купели
    I.secret_sign(-7, -1, -4, "spruce_wall_sign[facing=south,waterlogged=true]", "остуди клинок")
    I.set(-7, -1, -5, "deepslate_tiles")
    # 3. Сундук — одна из бочек склада (неотличима от остальных)
    I.secret_chest(8, 2, -13, "up", [("netherite_scrap", 2, "Гномья заначка"), ("iron_ingot", 24, "Слитки клана"),
                                    ("mace", 1, "Молот Старейшины")], block="barrel")
    # 4. Сундук — в каморке за картиной в восточной стене
    I.clear(10, 1, -6, 12, 2, -6)
    I.box(10, 0, -7, 13, 3, -5, "deepslate_bricks", keep=True)
    I.clear(10, 1, -6, 12, 2, -6)
    I.set(11, 3, -6, "deepslate_bricks"); I.set(12, 3, -6, "deepslate_bricks")
    I.secret_chest(12, 1, -6, "west", [("diamond", 3, "Камни для рукоятей"), ("smithing_template" if False else "netherite_upgrade_smithing_template", 1, "Чертёж Подгорного Горна")])
    I.set(12, 2, -6, "lantern")
    I.summon("painting", 10.0, 1.5, -5.5, '{facing:4b,variant:"minecraft:wanderer",Tags:["isl2"]}')
    # 5. Место: вершина горы через дымоход — лестница в трубе за средним горном
    tx, tz = 3, -12
    top = I.H.get((tx, tz), 10)
    for y in range(1, top + 1):
        I.air(tx, y, tz)
        I.set(tx, y, tz - 1, "bricks")
        I.set(tx, y, tz, "ladder[facing=south]")
    I.air(tx, top + 1, tz)
    I.disk(tx, top + 1, tz - 1, 1.5, "polished_andesite", keep=True)
    I.secret_spot(tx, top + 2, tz, "Пик Наковальни", holo_dy=0.5)
    # 6. Место: под островом — шахтный ствол копра выводит на подмости у рудного корня
    sx, sz = -22, 14
    by = _bottom(I, sx, sz)
    for y in range(by, 1):
        I.air(sx, y, sz)
        I.set(sx, y, sz - 1, I.get(sx, y, sz - 1) or "spruce_planks")
        I.set(sx, y, sz, "ladder[facing=south]")
    I.set(sx, 0, sz, "ladder[facing=south]")
    I.box(sx - 2, by - 1, sz - 1, sx + 3, by - 1, sz + 3, "spruce_planks")
    I.walls(sx - 2, by, sz - 1, sx + 3, by, sz + 3, "spruce_fence")
    I.set(sx, by, sz - 1, "spruce_planks")
    I.set(sx, by, sz, "ladder[facing=south]")
    I.set(sx + 3, by + 1, sz + 3, "lantern")
    I.secret_spot(sx + 1, by, sz + 2, "Подмости Рудного Корня", holo_dy=1.0)


def stage5_extra(I):
    # рудные глыбы-спутники
    for cx, cy, cz, core, sh in ((48, -6, -18, "raw_iron_block", "stone"), (-44, -12, -30, "raw_gold_block", "deepslate"),
                                 (-38, 2, 40, "raw_copper_block", "tuff"), (30, -16, 46, "amethyst_block", "smooth_basalt")):
        for d in range(7):
            I.disk(cx, cy - d, cz, 4.5 - d * 0.65, sh, keep=True)
        I.ball(cx, cy + 1, cz, 1.6, core)
        I.set(cx + 2, cy + 1, cz, "rail[shape=north_south]")
    # обломок рельсовой эстакады с вагонеткой
    for x in range(40, 47):
        I.set(x, -1, 30, "spruce_planks")
        I.set(x, 0, 30, "rail[shape=east_west]")
    for x in (40, 43, 46):
        for y in range(-6, -1):
            I.set(x, y, 30, "spruce_fence")
    I.summon("minecart", 44.5, 0.1, 30.5, '{Tags:["isl2"],Invulnerable:1b}')
    # цепи с фонарями под горой и рудный «корень»
    for x, z in ((8, -2), (-10, 6), (4, 12), (-4, -16), (14, -12)):
        y = _bottom(I, x, z)
        for d in range(1, 6 + (x % 3)):
            I.set(x, y - d, z, "iron_chain[axis=y]")
        I.set(x, y - 7 - (x % 3), z, "lantern[hanging=true]")
    for y in range(-46, -38):
        I.disk(0, y, 0, max(0.6, (y + 47) * 0.35), "deepslate_diamond_ore" if y < -44 else "deepslate", keep=True)
