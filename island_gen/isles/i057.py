"""Остров 57 — Лама торговца. Горный перевал, по которому ходят караваны странствующих торговцев:
двугорбый хребет с седловиной, где разбит стан — синие с золотом шатры, загон для лам, повозка,
каменные туры-вехи вдоль тропы, родник; под островом — слоистый «каменный язык» с выступами."""
import math

NAME = "Караванный Перевал Синих Шатров"
BRIDGE = dict(deck="packed_mud", slab="mud_brick_slab[type=bottom]", edge="blue_terracotta",
              rail="mud_brick_wall", post="stripped_spruce_log[axis=y]", light="lantern[hanging=false]")

PEAKS = ((-17, -13, 17), (18, 14, 14))   # две вершины хребта (x, z, высота)


def _h(I, x, z, n):
    h = 0.0
    for (px, pz, ph) in PEAKS:
        d = math.hypot(x - px, z - pz)
        h = max(h, ph * math.exp(-(d / 10.5) ** 2))
    return h + 1.2 * n(x, z)


def stage1_island(I):
    n1 = I.noise(11, 0.05, 0.12)
    n2 = I.noise(12, 0.1, 0.25)
    def rad(x, z):
        # вытянут вдоль диагонали хребта
        u = (x + z) / 1.41; v = (x - z) / 1.41
        return math.hypot(u / 1.25, v / 0.85)
    def inside(x, z):
        return rad(x, z) < 28 + 3 * n1(x, z)
    def top(x, z):
        return round(_h(I, x, z, n2))
    def bot(x, z):
        e = min(1.0, rad(x, z) / 28)
        stepped = (1 - e) ** 1.3 * 34
        return round(-5 - stepped - (stepped // 6) * 0.5 - 3 * n1(z, x))
    def layers(x, y, z, dep):
        t = top(x, z)
        k = (x * 11 + y * 3 + z * 7) % 19
        if dep == 0:
            if t >= 12:
                return "snow_block" if t >= 15 else ("stone" if k % 3 else "andesite")
            if t >= 6:
                return "coarse_dirt" if k % 4 == 0 else ("stone" if k % 5 == 0 else "grass_block")
            return "grass_block" if k % 7 else "coarse_dirt"
        if dep < 3 and t < 12:
            return "dirt"
        # слоистые осадочные полосы
        band = (y + 60) % 7
        return ("stone", "andesite", "stone", "tuff", "stone", "packed_mud", "calcite")[band] if k else "iron_ore"
    I.landmass(inside, top, bot, layers)
    # родник в седловине: чаша с водой
    for x in range(-4, 2):
        for z in range(5, 11):
            if math.hypot(x + 1, z - 8) < 2.6:
                I.set(x, -1, z, "mossy_cobblestone")
                I.set(x, 0, z, "water")
                I.air(x, 1, z); I.air(x, 2, z)
    for x in range(-5, 3):
        for z in range(4, 12):
            d = math.hypot(x + 1, z - 8)
            if 2.6 <= d < 3.8:
                I.set(x, 0, z, "mossy_cobblestone")
                I.set(x, -1, z, "cobblestone")
                I.air(x, 1, z)
    I.set_biome("windswept_savanna", -40, -48, -40, 40, 60, 40)


def stage2_buildings(I):
    # тропа каравана: dirt_path змейкой через седловину с запада на восток
    path = []
    for x in range(-30, 31):
        z = round(3 * math.sin(x / 7.0))
        path.append((x, z))
    for (x, z) in path:
        for dz in (-1, 0, 1):
            t = I.top(x, z + dz)
            if t is not None and t <= 4:
                if I.get(x, t, z + dz) in ("grass_block", "coarse_dirt"):
                    I.set(x, t, z + dz, "dirt_path")
    # ШАТРЫ — три синих шатра с золотыми полосами, у каждого своя форма
    def tent(cx, cz, w, l, h, col, stripe, door):
        y0 = 1
        for y in range(h):
            half = w - y * w / h
            for dx in range(-int(w), int(w) + 1):
                if abs(dx) > half:
                    continue
                for dz in range(-l, l + 1):
                    edge = abs(dx) > half - 1 or abs(dz) == l
                    if not edge:
                        continue
                    b = stripe if (dz + y) % 4 == 0 and abs(dz) != l else col
                    I.set(cx + dx, y0 + y, cz + dz, b)
        for dz in range(-l - 1, l + 2):
            I.set(cx, y0 + h, cz + dz, "stripped_spruce_log[axis=z]")
        for dz in (-l - 1, l + 1):
            for y in range(y0, y0 + h):
                I.set(cx, y, cz + dz, "spruce_fence")
        for dx in range(-int(w) + 1, int(w)):
            for dz in range(-l + 1, l):
                I.set(cx + dx, 0, cz + dz, "spruce_planks")
        I.clear(cx, 1, cz + door * l, cx, 2, cz + door * l)
    tent(-6, -3, 4, 4, 5, "blue_wool", "yellow_wool", 1)
    tent(7, -5, 3, 3, 4, "light_blue_wool", "orange_wool", 1)
    tent(10, 9, 3, 5, 4, "blue_wool", "white_wool", -1)
    # убранство главного шатра
    I.set(-7, 1, -5, "loom[facing=south]")
    I.set(-5, 1, -5, "cartography_table")
    I.set(-8, 1, -3, "blue_bed[facing=south,part=head]"); I.set(-8, 1, -2, "blue_bed[facing=south,part=foot]")
    I.set(-4, 1, -2, "barrel[facing=up]"); I.set(-4, 2, -2, "flower_pot")
    I.set(-6, 1, -4, "blue_carpet"); I.set(-6, 1, -3, "yellow_carpet"); I.set(-6, 1, -2, "blue_carpet")
    # загон лам: ограда из еловых заборов вокруг ровной площадки к юго-востоку
    for x in range(-12, -1):
        for z in range(12, 21):
            I.set(x, 0, z, "coarse_dirt" if (x + z) % 3 else "rooted_dirt")
            for y in range(1, 6):
                I.air(x, y, z)
            I.set(x, -1, z, "dirt")
    for x in range(-12, -1):
        I.set(x, 1, 12, "spruce_fence"); I.set(x, 1, 20, "spruce_fence")
    for z in range(12, 21):
        I.set(-12, 1, z, "spruce_fence"); I.set(-2, 1, z, "spruce_fence")
    I.set(-2, 1, 16, "spruce_fence_gate[facing=east,open=false]")
    for (x, z) in ((-12, 12), (-2, 12), (-12, 20), (-2, 20)):
        I.set(x, 2, z, "stripped_spruce_log[axis=y]")
        I.set(x, 3, z, "lantern[hanging=false]")
    # кормушка-ясли и навес
    for x in range(-11, -7):
        I.set(x, 1, 19, "hay_block[axis=x]")
        I.set(x, 4, 19, "spruce_slab[type=bottom]"); I.set(x, 4, 18, "spruce_slab[type=bottom]")
    for (x, z) in ((-11, 18), (-8, 18)):
        for y in (1, 2, 3):
            I.set(x, y, z, "spruce_fence")
    I.set(-10, 2, 19, "hay_block[axis=x]")
    I.set(-6, 1, 19, "composter[level=3]")
    I.set(-5, 1, 19, "water_cauldron[level=3]")
    # повозка торговца: колёса из ступеней, кузов из досок, тент из синего ковра на дугах
    wx, wz = 14, -1
    for dx in range(-2, 3):
        for dz in (-1, 0, 1):
            I.set(wx + dx, 2, wz + dz, "spruce_slab[type=top]" if abs(dx) < 2 else "stripped_spruce_wood[axis=x]")
    for (dx, dz) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        I.set(wx + dx, 1, wz + dz, "spruce_trapdoor[facing=%s,half=bottom,open=true]" % ("north" if dz < 0 else "south"))
    for dx in (-1, 1):
        I.set(wx + dx, 3, wz - 1, "spruce_fence"); I.set(wx + dx, 3, wz + 1, "spruce_fence")
        for dz in (-1, 0, 1):
            I.set(wx + dx, 4, wz + dz, "blue_wool")
    I.set(wx, 4, wz, "yellow_wool")
    I.set(wx, 3, wz, "barrel[facing=up]")
    # туры-вехи вдоль тропы — каждый своей формы
    for (x, z, kind) in ((-26, 1, 0), (-15, -2, 1), (22, 2, 2), (27, -1, 3)):
        t = (I.top(x, z) or 0) + 1
        if kind == 0:
            I.set(x, t, z, "cobblestone"); I.set(x, t + 1, z, "cobblestone_wall"); I.set(x, t + 2, z, "blue_banner[rotation=4]")
        elif kind == 1:
            I.set(x, t, z, "mossy_cobblestone"); I.set(x, t + 1, z, "andesite"); I.set(x, t + 2, z, "andesite_slab[type=bottom]")
        elif kind == 2:
            I.set(x, t, z, "tuff_bricks"); I.set(x, t + 1, z, "chiseled_tuff"); I.set(x, t + 2, z, "lantern[hanging=false]")
        else:
            I.set(x, t, z, "stone_bricks"); I.set(x, t + 1, z, "mossy_stone_brick_wall"); I.set(x, t + 2, z, "yellow_banner[rotation=12]")


def stage3_decor(I):
    # низкие акации у подножий и можжевеловые кусты
    def acacia(x, z, h, lean):
        y = (I.top(x, z) or 0) + 1
        cx = x
        for i in range(h):
            if i == h // 2:
                cx += lean
            I.set(cx, y + i, z, "acacia_log[axis=y]")
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if abs(dx) + abs(dz) <= 4:
                    I.set(cx + dx, y + h, z + dz, "acacia_leaves", keep=True)
                if abs(dx) + abs(dz) <= 2:
                    I.set(cx + dx, y + h + 1, z + dz, "acacia_leaves", keep=True)
    acacia(20, -12, 5, 1); acacia(-22, 12, 4, -1); acacia(4, 20, 6, 1)
    for x in range(-34, 35):
        for z in range(-34, 35):
            t = I.top(x, z)
            if t is None or I.has(x, t + 1, z):
                continue
            b = I.get(x, t, z); r = I.rnd.random()
            if b == "grass_block":
                if r < 0.25:
                    I.set(x, t + 1, z, "short_grass")
                elif r < 0.262:
                    I.set(x, t + 1, z, "sweet_berry_bush[age=2]")
                elif r < 0.31:
                    I.set(x, t + 1, z, "cornflower")
            elif b == "snow_block" and r < 0.5:
                I.set(x, t + 1, z, "snow[layers=2]")
            elif b == "coarse_dirt" and r < 0.05:
                I.set(x, t + 1, z, "dead_bush")
    # вязанки тюков и мешки поклажи у шатров
    for (x, y, z, b) in ((-2, 1, -6, "hay_block[axis=z]"), (-2, 1, -7, "hay_block[axis=z]"), (-2, 2, -6, "brown_wool"),
                         (3, 1, -8, "barrel[facing=north]"), (4, 1, -8, "barrel[facing=up]"), (3, 2, -8, "blue_carpet"),
                         (13, 1, 4, "brown_wool"), (14, 1, 4, "yellow_wool"), (13, 2, 4, "brown_carpet")):
        I.set(x, y, z, b)
    # костёр стана на камнях
    I.set(2, 0, 2, "cobblestone"); I.set(2, 1, 2, "campfire[lit=true]")
    for (dx, dz) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        I.set(2 + dx, 1, 2 + dz, "spruce_slab[type=bottom]" if dx else "stone_slab[type=bottom]")
    # молитвенные флажки между вершинами — гирлянда шерсти на цепи
    for i in range(0, 21):
        t = i / 20
        x = round(-17 + 35 * t); z = round(-13 + 27 * t)
        y = round(19 - 20 * math.sin(math.pi * t) * 0.55 + (1 - t) * -2)
        if not I.has(x, y, z):
            I.set(x, y, z, ("blue_wool", "yellow_wool", "white_wool", "light_blue_wool")[i % 4])
    # стойка с вьючным седлом (декор)
    I.summon("item_frame", 7.5, 2.5, -2.03, '{Facing:3b,Item:{id:"minecraft:blue_carpet",count:1}}')


def stage4_secrets(I):
    # мох-грот за родником: табличка в нише под мшистым карнизом у западного склона чаши
    I.air(-5, 1, 8); I.air(-6, 1, 8)
    I.set(-6, 0, 8, "mossy_cobblestone"); I.set(-7, 1, 8, "mossy_cobblestone")
    I.set(-6, 2, 8, "mossy_cobblestone"); I.set(-5, 2, 8, "mossy_cobblestone")
    I.secret_sign(-6, 1, 8, "spruce_wall_sign[facing=east]", "Глоток дороги")
    # табличка в тайном нутре тура на северной вершине: узкий лаз за валуном
    px, pz = -17, -13
    t = I.top(px, pz)
    for y in range(t - 3, t - 1):
        I.air(px + 3, y, pz); I.air(px + 2, y, pz); I.air(px + 1, y, pz); I.air(px + 4, y, pz)
    I.set(px, t - 3, pz, "andesite")
    I.set(px + 1, t - 2, pz, "lantern")
    # сундук: пещера контрабанды в южной вершине, вход прикрыт кустами ягод и полотнищем
    sx, sz = 18, 6
    t = I.top(sx, sz)
    for z in range(sz - 4, sz + 6):
        I.air(sx, 1, z); I.air(sx, 2, z); I.air(sx, 3, z)
        I.set(sx, 0, z, "packed_mud")
    I.secret_chest(sx, 1, sz + 5, "north", items=[("blue_carpet", 3, "Попона ламы торговца"), ("emerald", 7, "Изумруды каравана"),
                                                 ("lead", 2, "Поводок погонщика")])
    # секретное место 1: карниз под краем острова — спуск по лестнице в расщелине у южного обрыва
    ex, ez = -16, 21
    t = I.top(ex, ez) or 0
    for y in range(t, -10, -1):
        I.air(ex, y, ez)
        I.set(ex, y, ez, "ladder[facing=south]") if I.has(ex, y, ez - 1) else I.set(ex, y, ez - 1, "stone")
    for dx in range(-2, 3):
        for dz in range(1, 3):
            I.set(ex + dx, -10, ez + dz, "mud_bricks")
        I.set(ex + dx, -9, ez + 3, "mud_brick_wall")
    I.set(ex, -10, ez, "mud_bricks")
    I.secret_spot(ex, -9, ez + 1, "Карниз погонщиков над бездной", holo_dy=1.0)
    # секретное место 2: тайный уступ на южной вершине за кольцом валунов
    # моб: лама в загоне
    I.mob_spawn(-7, 1, 16)


def stage5_extra(I):
    # «каменный язык» снизу: ступенчатые выступы-полки
    for (x, z, ln) in ((0, 0, 9), (-10, -8, 7), (9, 8, 8), (-4, 10, 6), (12, -6, 5)):
        b = min(y for y in range(-48, 20) if I.has(x, y, z))
        ln = min(ln, b + 47)
        for i in range(ln):
            r = 3 - i * 0.3
            I.disk(x, b - i, z, max(0.5, r), ("tuff", "packed_mud", "calcite")[i % 3])
    # островки-спутники: брошенный груз караванов
    for (cx, cy, cz, r, crate) in ((-44, 2, -26, 4, "barrel[facing=up]"), (40, -4, 34, 3.5, "hay_block[axis=y]"),
                                   (-36, 8, 38, 3, "chest[facing=south]"), (46, 6, -20, 3, "loom[facing=north]")):
        for dy in range(0, 5):
            I.disk(cx, cy - dy, cz, r * (1 - dy / 5), "grass_block" if dy == 0 else "stone")
        I.set(cx, cy + 1, cz, crate)
        I.set(cx + 1, cy + 1, cz, "short_grass")
    # облака у вершин
    for (x, y, z, w) in ((-24, 26, -20, 6), (26, 22, 22, 5), (0, 30, -36, 7)):
        for dx in range(-w, w + 1):
            for dz in range(-w // 2, w // 2 + 1):
                if (dx / w) ** 2 + (dz / (w / 2 + 0.1)) ** 2 <= 1:
                    I.set(x + dx, y, z + dz, "white_wool")
                    if abs(dx) < w / 2:
                        I.set(x + dx, y + 1, z + dz, "white_wool")
    # низ: известняково-глиняные сталактиты, корни; камешки
    I.underside(rock=("stone", "calcite", "packed_mud"), wall="mud_brick_wall", tip="pointed_dripstone[vertical_direction=down,thickness=tip]",
                hang=("hanging_roots",), light=None, density=0.05, maxlen=6, edge_vines="vine", seed=57)
    I.pebbles(12, ("stone", "packed_mud", "calcite", "andesite"), rmin=40, rmax=64, seed=57)
