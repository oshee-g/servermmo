"""Остров 46 — Мул. Горный вьючный перевал: два скалистых пика и седловина между ними, по которой
вьётся караванная тропа. На тропе — каменные туры-указатели, у подножия — конюшня погонщиков, перевалочный
склад с тюками, загон для мулов, водопойная колода и арка-ворота перевала. Снизу остров висит двумя
сталактитовыми «копытами» под пиками."""
import math

NAME = "Вьючный перевал"
BRIDGE = dict(deck="coarse_dirt", slab="spruce_slab[type=bottom]", edge="packed_mud", rail="spruce_fence",
              post="stripped_spruce_log[axis=y]", light="lantern")

PEAK_E = (19, -7)   # восточный пик (с пещерой)
PEAK_W = (-20, 8)   # западный пик (с туром на вершине)
PADDOCK = (-2, 13)


def _peaks(x, z):
    e = 15 * math.exp(-((x - PEAK_E[0]) ** 2 + (z - PEAK_E[1]) ** 2) / 70.0)
    w = 12 * math.exp(-((x - PEAK_W[0]) ** 2 + (z - PEAK_W[1]) ** 2) / 60.0)
    return e + w


def _rx(z):
    return 35.0


def stage1_island(I):
    nz = I.noise(1, 0.06, 0.2)
    nb = I.noise(2, 0.05, 0.14)
    def inside(x, z):
        return (x / 35.0) ** 2 + (z / 25.0) ** 2 < 1.0 + 0.09 * nz(x, z)
    def top(x, z):
        d = math.sqrt((x / 35.0) ** 2 + (z / 25.0) ** 2)
        rim = -2.5 * max(0.0, d - 0.8) / 0.2
        return round(_peaks(x, z) + rim + 1.2 * nz(x, z) * 0.7)
    def bottom(x, z):
        d = min(1.0, math.sqrt((x / 35.0) ** 2 + (z / 25.0) ** 2))
        base = -6 - 18 * (1 - d) ** 1.4
        # два «копыта» под пиками
        for (px, pz), dep in ((PEAK_E, 22), (PEAK_W, 19)):
            r = math.hypot(x - px, z - pz)
            if r < 9:
                base -= dep * (1 - r / 9) ** 1.6
        return round(base + 2 * nb(x, z))
    def layers(x, y, z, dep):
        t = top(x, z)
        if dep == 0:
            if t >= 9:
                return "snow_block" if t >= 13 else ("stone" if (x + z) % 3 else "andesite")
            if t >= 6:
                return "coarse_dirt" if (x * 7 + z) % 4 else "gravel"
            return "grass_block"
        if dep <= 2 and t < 9:
            return "dirt"
        band = (y + (x // 5)) % 7
        if band == 0:
            return "granite"
        if band == 3:
            return "andesite"
        if y < -18:
            return "tuff" if (x + y) % 5 else "calcite"
        return "stone"
    I.landmass(inside, top, bottom, layers)
    # снег не висит: под снегом всегда камень (landmass кладёт сверху вниз, всё ок)
    # пещера в восточном пике: «Окно в облака»
    I.ball(PEAK_E[0], 4, PEAK_E[1], 4.2, None, squash=0.75)
    for k in range(6):       # узкий лаз к пещере с северо-западного склона
        I.box(PEAK_E[0] - 9 + k, 2 + (k // 2), PEAK_E[1] - 1, PEAK_E[0] - 9 + k, 3 + (k // 2), PEAK_E[1] - 1, None)
    I.box(PEAK_E[0] + 3, 4, PEAK_E[1] - 1, PEAK_E[0] + 5, 6, PEAK_E[1] + 1, None)   # окно наружу на восток
    I.box(PEAK_E[0] - 3, 1, PEAK_E[1] - 3, PEAK_E[0] + 3, 1, PEAK_E[1] + 3, "packed_mud", keep=False)
    I.ball(PEAK_E[0], 4, PEAK_E[1], 4.2, None, squash=0.75)
    I.box(PEAK_E[0] - 3, 1, PEAK_E[1] - 2, PEAK_E[0] + 2, 1, PEAK_E[1] + 2, "packed_mud")
    # караванная тропа: петля через седловину по обеим осям
    for x in range(-34, 35):
        for z in range(-25, 26):
            on_x = abs(z - round(3 * math.sin(x / 7.0))) <= 1 and abs(x) > 3
            on_z = abs(x - round(2 * math.sin(z / 5.0))) <= 1
            if on_x or on_z:
                t = I.top(x, z, ymax=4, ymin=-4)
                if t is not None and I.get(x, t, z) in ("grass_block", "coarse_dirt", "gravel"):
                    I.set(x, t, z, "dirt_path" if (x + z) % 5 else "coarse_dirt")


def _pad(I, x1, z1, x2, z2, y, surf="coarse_dirt"):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            I.clear(x, y + 1, z, x, y + 16, z)
            t = I.top(x, z, ymax=y) or (y - 6)
            I.box(x, t, z, x, y - 1, z, "dirt")
            I.set(x, y, z, surf)


def stage2_buildings(I):
    # --- Конюшня погонщиков (запад-юг) ---
    gx1, gz1, gx2, gz2, g = -17, -17, -8, -9, 1
    _pad(I, gx1 - 1, gz1 - 1, gx2 + 1, gz2 + 1, g, "packed_mud")
    I.box(gx1, g, gz1, gx2, g, gz2, "spruce_planks")
    for x in range(gx1, gx2 + 1):
        for z in range(gz1, gz2 + 1):
            edge = x in (gx1, gx2) or z in (gz1, gz2)
            if not edge:
                continue
            corner = x in (gx1, gx2) and z in (gz1, gz2)
            for y in range(g + 1, g + 5):
                if corner or (x in (gx1, gx2) and z == -13):
                    I.set(x, y, z, "stripped_spruce_log[axis=y]")
                elif y == g + 1:
                    I.set(x, y, z, "mud_bricks")
                elif y == g + 4:
                    I.set(x, y, z, "spruce_log[axis=x]" if z in (gz1, gz2) else "spruce_log[axis=z]")
                else:
                    I.set(x, y, z, "packed_mud" if (x + y) % 4 else "mud_brick_wall")
    # вход (широкий, мул проходит) — на восток
    I.clear(gx2, g + 1, -14, gx2, g + 3, -12)
    I.set(gx2, g + 4, -14, "spruce_log[axis=z]"); I.set(gx2, g + 4, -12, "spruce_log[axis=z]")
    # окна-щели
    for z in (-15, -11):
        I.set(gx1, g + 3, z, "spruce_trapdoor[facing=west,half=top,open=true]")
    # двускатная крыша вдоль x
    for k in range(6):
        za, zb = gz1 - 1 + k, gz2 + 1 - k
        for x in range(gx1 - 1, gx2 + 2):
            if za < zb:
                I.set(x, g + 5 + k, za, "spruce_stairs[facing=south,half=bottom,shape=straight]")
                I.set(x, g + 5 + k, zb, "spruce_stairs[facing=north,half=bottom,shape=straight]")
            elif za == zb:
                I.set(x, g + 5 + k, za, "dark_oak_slab[type=bottom]")
        if za >= zb:
            break
    for x in (gx1, gx2):    # фронтоны
        for k in range(1, 5):
            I.box(x, g + 4 + k, gz1 + k, x, g + 4 + k, gz2 - k, "stripped_spruce_wood[axis=y]" if x == gx1 else "spruce_planks")
    # стойла: перегородки, ясли, сено
    for z in (-15, -11):
        I.box(gx1 + 1, g + 1, z, gx1 + 4, g + 1, z, "spruce_fence")
    for z in (-16, -14, -12, -10):
        I.set(gx1 + 1, g + 1, z, "composter[level=7]" if z % 4 == 0 else "hay_block[axis=x]")
    I.set(gx1 + 2, g + 1, -10, "cauldron")
    I.set(gx1 + 2, g + 1, -16, "water_cauldron[level=3]")
    # сеновал на балках
    I.box(gx1 + 5, g + 4, gz1 + 1, gx2 - 1, g + 4, gz1 + 3, "spruce_slab[type=top]")
    I.box(gx1 + 5, g + 5, gz1 + 1, gx2 - 2, g + 5, gz1 + 2, "hay_block[axis=z]")
    I.set(gx2 - 1, g + 1, gz1 + 3, "ladder[facing=north]"); I.set(gx2 - 1, g + 2, gz1 + 3, "ladder[facing=north]")
    I.set(gx2 - 1, g + 3, gz1 + 3, "ladder[facing=north]")
    I.set(gx2 - 1, g + 3, gz2 - 1, "lantern[hanging=true]")
    I.set(gx2 - 1, g + 4, gz2 - 1, "spruce_slab[type=top]")

    # --- Перевалочный склад: навес на столбах со штабелями тюков (восток-юг, у подножия пика) ---
    sx1, sz1, sx2, sz2, s = 7, 9, 15, 15, 1
    _pad(I, sx1 - 1, sz1 - 1, sx2 + 1, sz2 + 1, s, "gravel")
    I.box(sx1, s, sz1, sx2, s, sz2, "stripped_oak_wood[axis=y]")
    for x, z in ((sx1, sz1), (sx2, sz1), (sx1, sz2), (sx2, sz2), (11, sz1), (11, sz2)):
        I.box(x, s + 1, z, x, s + 4, z, "oak_log[axis=y]")
    for x in range(sx1 - 1, sx2 + 2):
        for z in range(sz1 - 1, sz2 + 2):
            I.set(x, s + 5, z, "brown_terracotta" if (x + z) % 2 else "orange_terracotta")
    I.box(sx1, s + 6, 12, sx2, s + 6, 12, "terracotta")
    # штабеля: бочки, «тюки» из шерсти и сена, весы (наковальня), канаты
    for x, z, b in ((8, 10, "barrel[facing=up]"), (9, 10, "barrel[facing=north]"), (8, 11, "barrel[facing=up]"),
                    (8, 10 + 0, None), (14, 10, "brown_wool"), (14, 11, "brown_wool"), (13, 10, "light_gray_wool"),
                    (14, 14, "hay_block[axis=z]"), (13, 14, "hay_block[axis=x]"), (8, 14, "chest[facing=east]"),
                    (12, 10, "fletching_table"), (10, 14, "smithing_table")):
        if b:
            I.set(x, s + 1, z, b)
    I.set(8, s + 2, 10, "barrel[facing=up]"); I.set(9, s + 2, 10, "barrel[facing=east]"); I.set(8, s + 3, 10, "barrel[facing=up]")
    I.set(14, s + 2, 10, "brown_wool"); I.set(14, s + 2, 11, "white_wool"); I.set(14, s + 3, 10, "brown_carpet")
    I.set(14, s + 2, 14, "hay_block[axis=x]")
    I.set(11, s + 1, 12, "anvil[facing=north]")
    I.set(10, s + 1, 12, "loom[facing=south]")
    I.set(11, s + 4, 12, "iron_chain[axis=y]"); I.set(11, s + 3, 12, "lantern[hanging=true]")

    # --- Загон для мулов: изгородь из жердей, кормушка ---
    px, pz = PADDOCK
    _pad(I, px - 7, pz - 6, px + 7, pz + 6, 0, "grass_block")
    for x in range(px - 7, px + 8):
        for z in range(pz - 6, pz + 7):
            if x in (px - 7, px + 7) or z in (pz - 6, pz + 6):
                I.set(x, 1, z, "spruce_fence")
                if (x + z) % 4 == 0:
                    I.set(x, 1, z, "stripped_spruce_log[axis=y]")
                    I.set(x, 2, z, "spruce_fence")
    I.set(px, 1, pz - 6, "spruce_fence_gate[facing=north,open=false]")
    I.set(px + 1, 1, pz - 6, "spruce_fence_gate[facing=north,open=false]")
    # водопойная колода — выдолбленное бревно
    for x in range(px - 3, px + 2):
        I.set(x, 1, pz + 4, "stripped_spruce_wood[axis=x]")
        I.set(x, 1, pz + 5, "stripped_spruce_wood[axis=x]")
    I.box(px - 2, 1, pz + 4, px, 1, pz + 4, "water")
    I.box(px - 2, 0, pz + 4, px, 0, pz + 4, "packed_mud")
    I.set(px - 3, 1, pz + 3, "stripped_spruce_wood[axis=x]"); I.set(px + 1, 1, pz + 3, "stripped_spruce_wood[axis=x]")
    I.box(px - 2, 1, pz + 3, px, 1, pz + 3, "stripped_spruce_wood[axis=x]")
    I.set(px + 5, 1, pz - 3, "hay_block[axis=y]"); I.set(px + 5, 1, pz - 4, "hay_block[axis=z]")

    # --- Арка ворот перевала над тропой на седловине ---
    ax = 0
    for z in (-9, -5):
        for y in range(1, 7):
            I.set(-2 if y < 7 else 0, y, z, "cobblestone" if y % 2 else "mossy_cobblestone")
            I.set(2, y, z, "cobblestone" if y % 2 == 0 else "mossy_cobblestone")
    for z in range(-9, -4):
        for x in (-2, -1, 0, 1, 2):
            I.set(x, 7, z, "cobblestone_slab[type=bottom]" if z in (-9, -5) else "stone_bricks")
        I.set(-3, 7, z, "cobblestone_wall"); I.set(3, 7, z, "cobblestone_wall")
    for x in (-2, 2):
        I.box(x, 1, -8, x, 6, -6, "cobblestone")
    I.box(-1, 6, -8, 1, 6, -6, "stone_brick_stairs[facing=north,half=top,shape=straight]")
    I.set(0, 6, -7, "chiseled_stone_bricks")
    I.set(0, 5, -7, "bell[attachment=ceiling,facing=north]")
    I.box(-2, 8, -7, -2, 8, -7, "lantern")
    I.set(2, 8, -7, "lantern")


def _cairn(I, x, z, h, cap):
    y0 = I.top(x, z)
    for k in range(h):
        I.set(x, y0 + 1 + k, z, ("cobblestone", "mossy_cobblestone", "andesite", "stone")[(x + k) % 4])
    for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        if (dx + dz + x) % 2:
            I.set(x + dx, y0 + 1, z + dz, "cobblestone_slab[type=bottom]")
    I.set(x, y0 + h + 1, z, cap)


def _fir(I, x, z, h):
    y0 = I.top(x, z)
    I.box(x, y0 + 1, z, x, y0 + h, z, "spruce_log[axis=y]")
    for k in range(2, h + 1):
        r = max(0.6, (h - k) * 0.45) if k % 2 == 0 else max(0.4, (h - k) * 0.3)
        I.disk(x, y0 + k, z, r, "spruce_leaves", keep=True)
    I.set(x, y0 + h + 1, z, "spruce_leaves")


def stage3_decor(I):
    # туры-указатели вдоль тропы с фонарями
    for x, z, h in ((-30, 1, 3), (-12, 3, 2), (24, -1, 3), (31, 2, 2), (2, -21, 3), (-2, 22, 2)):
        _cairn(I, x, z, h, "lantern")
    # ели на склонах (по одной вручную)
    for x, z, h in ((-25, 13, 7), (-14, 17, 6), (-26, 0, 5), (24, -15, 8), (13, -13, 6), (26, 3, 5), (-6, -20, 5), (17, 19, 6)):
        if I.top(x, z) is not None:
            _fir(I, x, z, h)
    # цветы и травы у тропы
    for _ in range(260):
        x, z = I.rnd.randint(-33, 33), I.rnd.randint(-23, 23)
        t = I.top(x, z)
        if t is not None and I.get(x, t, z) == "grass_block" and not I.has(x, t + 1, z):
            I.set(x, t + 1, z, I.rnd.choice(("short_grass", "short_grass", "fern", "cornflower", "dandelion", "short_grass", "oxeye_daisy")))
    # кусты ягод у загона
    for x, z in ((-11, 10), (-11, 14), (5, 20), (7, 6)):
        t = I.top(x, z)
        if t is not None and I.get(x, t, z) == "grass_block":
            I.set(x, t + 1, z, "sweet_berry_bush[age=3]")
    # коновязь у конюшни: столбы и цепи
    for z in (-15, -11):
        I.set(-6, 2, z, "spruce_fence"); I.set(-6, 3, z, "spruce_fence"); I.set(-6, 4, z, "lantern")
        I.set(-6, 1, z, "spruce_fence")
    # брошенная вьючная поклажа у тропы: бочонок, седло-манекен
    I.summon("armor_stand", -4.5, 2.0, -12.5, '{Invisible:1b,NoGravity:1b,Small:1b,ArmorItems:[{},{},{},{id:"minecraft:leather_helmet",count:1}],Tags:["isl2"]}')
    I.summon("item_frame", 7.5, 3.5, 12.5, '{Facing:4b,Item:{id:"minecraft:saddle",count:1},Tags:["isl2"]}')
    # каменистые осыпи на пиках
    for (cx, cz) in (PEAK_E, PEAK_W):
        for a in range(0, 360, 40):
            x = cx + round(6 * math.cos(math.radians(a))); z = cz + round(6 * math.sin(math.radians(a)))
            t = I.top(x, z)
            if t is not None:
                I.set(x, t + 1, z, "cobblestone_slab[type=bottom]" if a % 80 else "stone_button[face=floor,facing=north]")
    # снежный слой на макушке
    for x in range(-34, 35):
        for z in range(-25, 26):
            t = I.top(x, z)
            if t is not None and t >= 12 and I.get(x, t, z) in ("snow_block", "stone", "andesite") and not I.has(x, t + 1, z):
                I.set(x, t + 1, z, "snow[layers=2]")


def stage4_secrets(I):
    px, pz = PADDOCK
    I.mob_spawn(px + 1, 1, pz)
    # 1) пещера в пике: тайник за узким лазом
    ex, ez = PEAK_E
    I.secret_chest(ex - 3, 2, ez + 2, "east", [("leather_horse_armor", 1, "Попона старого мула"), ("lead", 2, "Повод погонщика"),
                                                ("golden_carrot", 6, "Сладкая морковь для упрямца")])
    I.secret_spot(ex + 3, 4, ez, "Окно в облака", holo_dy=0.6)
    I.set(ex - 3, 2, ez - 2, "candle[candles=3,lit=false]")
    # 2) бочка в штабеле склада: средняя, не на виду
    I.secret_chest(9, 3, 10, "up", [("saddle", 1, "Вьючное седло"), ("bundle", 1, "Перемётная сума"), ("emerald", 5)], block="barrel")
    # 3) табличка внутри тура на вершине западного пика (полый тур, щель с севера)
    wx, wz = PEAK_W
    t = I.top(wx, wz)
    for y in range(t + 1, t + 4):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                I.set(wx + dx, y, wz + dz, "cobblestone" if (dx + dz + y) % 3 else "mossy_cobblestone")
    I.set(wx, t + 4, wz, "stone_brick_wall"); I.set(wx, t + 5, wz, "lantern")
    I.set(wx, t + 1, wz, None)
    I.set(wx, t + 1, wz - 1, "spruce_trapdoor[facing=north,half=bottom,open=true]")
    I.secret_sign(wx, t + 1, wz, "spruce_wall_sign[facing=north]", "Тут шёл караван")
    # 4) карниз под южным краем: люк в конюшне -> лестница вниз сквозь толщу
    I.set(-16, 1, -16, "spruce_trapdoor[facing=south,half=top,open=false]")
    for y in range(-8, 1):
        I.set(-16, y, -16, None)
    for y in range(-8, 1):
        I.set(-16, y, -15, "ladder[facing=north]")
    I.clear(-16, -9, -16, -16, -7, -24)
    for z in range(-24, -15):
        I.set(-16, -10, z, "spruce_planks")
    I.box(-18, -10, -27, -14, -10, -24, "spruce_planks")
    for x in (-18, -14):
        I.set(x, -9, -27, "spruce_fence"); I.set(x, -9, -24, "spruce_fence")
    I.box(-17, -9, -27, -15, -9, -27, "spruce_fence")
    I.set(-18, -8, -27, "lantern")
    I.secret_spot(-16, -9, -25, "Карниз погонщика", holo_dy=0.8)
    # 5) спутник «Последняя стоянка» — висит под западным пиком, спуск по свисающим лианам из ниши
    I.secret_spot(-31, -7, 17, "Стоянка над бездной", holo_dy=0.8)


def stage5_extra(I):
    # спутник со стоянкой: маленькая площадка, костёр-кострище (не горит), спальник
    cx, cy, cz = -31, -8, 17
    I.disk(cx, cy, cz, 3.3, "coarse_dirt")
    for k in range(1, 6):
        I.disk(cx, cy - k, cz, 3.3 - k * 0.6, "stone" if k % 2 else "granite")
    I.set(cx + 1, cy + 1, cz + 1, "campfire[lit=false,facing=north]")
    I.set(cx - 1, cy + 1, cz, "brown_carpet"); I.set(cx - 1, cy + 1, cz - 1, "brown_carpet")
    I.set(cx + 2, cy + 1, cz - 1, "barrel[facing=up]")
    # верёвочная лестница (лианы на подпорке) от края острова к стоянке
    for y in range(cy + 1, 1):
        I.set(cx + 2, y, cz + 3, "spruce_fence" if y < -1 else "spruce_fence")
    # обломок тропы-уступы к стоянке: ступени из плит
    for i, (x, y, z) in enumerate(((-29, -1, 19), (-30, -3, 20), (-31, -5, 20), (-32, -6, 19))):
        I.box(x, y, z, x, y, z, "spruce_planks")
        I.set(x, y - 1, z, "spruce_fence")
    # свисающие «вьючные верёвки» с мешками под седловиной
    for x, z, ln in ((-4, 4, 6), (5, -3, 8), (1, 18, 5), (-9, -4, 7), (12, 4, 6)):
        b = I.top(x, z, ymax=0)
        yb = min(y for y in range(-30, 1) if I.has(x, y, z)) if any(I.has(x, y, z) for y in range(-30, 1)) else None
        if yb is None:
            continue
        for k in range(1, ln):
            I.set(x, yb - k, z, "iron_chain[axis=y]")
        I.set(x, yb - ln, z, "brown_wool" if x % 2 else "barrel[facing=down]")
    # каменные обломки-спутники, отколовшиеся с пиков
    for cx2, cy2, cz2, r in ((44, -4, -12, 3.5), (38, -14, 20, 2.5), (-46, 2, -10, 3.0), (6, -18, -40, 2.8), (-10, -6, 41, 3.2)):
        I.ball(cx2, cy2, cz2, r, "stone", squash=0.6)
        I.ball(cx2, cy2 - 2, cz2, r * 0.6, "andesite", squash=0.9)
        I.disk(cx2, cy2 + round(r * 0.6), cz2, r * 0.7, "coarse_dirt")
        I.set(cx2, cy2 + round(r * 0.6) + 1, cz2, "dead_bush")
    # потерянная повозка на спутнике
    I.box(44, -1, -13, 45, -1, -11, "spruce_planks")
    I.set(43, -1, -13, "spruce_trapdoor[facing=west,half=bottom,open=true]")
    I.set(43, -1, -11, "spruce_trapdoor[facing=west,half=bottom,open=true]")
    I.set(45, 0, -12, "hay_block[axis=x]"); I.set(44, 0, -12, "barrel[facing=up]")
    # облака-туманы у пиков
    for cx3, cy3, cz3, ln in ((22, 18, -14, 9), (-28, 15, 16, 7), (30, 20, 10, 6)):
        for k in range(ln):
            I.set(cx3 + k, cy3, cz3 + (k % 3) - 1, "white_wool")
            I.set(cx3 + k, cy3, cz3 + (k % 3), "white_wool")
            if 1 < k < ln - 2:
                I.set(cx3 + k, cy3 + 1, cz3 + (k % 2), "white_wool")
    # низ: срезаем «барабан», конус из гранита и камня, сталактиты, корни; камешки
    I.taper(R=33, depth=40, keep=2, power=1.05, wobble=3, only={"stone", "granite", "andesite", "dirt"}, seed=46)
    I.deepen(R=30, depth=36, keep=2, power=1.05, wobble=5, palette=("dirt", "stone", "granite", "andesite", "stone"), seed=46)
    I.underside(rock=("stone", "granite", "andesite"), wall="cobblestone_wall", tip="pointed_dripstone[vertical_direction=down,thickness=tip]",
                hang=("hanging_roots",), light=None, density=0.05, maxlen=6, edge_vines="vine", seed=46)
    I.pebbles(12, ("stone", "granite", "coarse_dirt", "andesite"), rmin=40, rmax=64, seed=46)
