"""Остров 25 — Гниль Обитателей Камня. Чешуйница (silverfish) живёт в стенах и туннелях
камня; остров из истёртого ила, заросший мхом и грибами, с закулисьем под днищем —
никаких буквальных чешуйниц на рельефе, только среда обитания: старые камни, паутина,
скудный свет, узкие лазы."""
import math

NAME = "Гниль Обитателей Камня"
BRIDGE = dict(deck="cobbled_deepslate", slab="cobbled_deepslate_slab[type=bottom]",
              edge="deepslate_bricks", rail="deepslate_brick_wall",
              post="deepslate_bricks", light="lantern[hanging=true]")

RX, RZ = 30, 26


def stage1_island(I):
    n1, n2 = I.noise(1), I.noise(2, 0.1, 0.28)

    def d_of(x, z):
        return (x / RX) ** 2 + (z / RZ) ** 2 + 0.12 * n1(x, z)

    def inside(x, z):
        return d_of(x, z) < 1

    def top_y(x, z):
        t = round(8 + n2(x, z) * 2)
        d = d_of(x, z)
        if d > 0.7:
            t -= round((d - 0.7) * 22)
        return t

    def bottom_y(x, z):
        d = max(0.0, d_of(x, z))
        return max(-46, -int(8 + 44 * (1 - d) ** 1.9))

    def layers(x, y, z, dep):
        if dep == 0:
            return "moss_block" if (x * 3 + z) % 13 == 0 else "stone"
        if dep <= 3:
            return "cobblestone" if (x * 7 + z * 5) % 11 else "stone"
        if y < -20:
            return "cobbled_deepslate" if (x + z) % 5 else "deepslate"
        if y % 7 == 0:
            return "tuff"
        if (y + 2) % 7 == 0:
            return "andesite"
        return "stone"

    I.landmass(inside, top_y, bottom_y, layers)

    # туннели и норы под поверхностью — среда обитания чешуйницы
    for (cx, cz, r, depth) in ((-12, -6, 5, 6), (14, 8, 4, 5), (-4, 16, 6, 7), (18, -12, 5, 6), (-22, 4, 4, 5)):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                dd = math.hypot(dx, dz)
                if dd <= r:
                    for y in range(I.top(cx + dx, cz + dz) - 1, I.top(cx + dx, cz + dz) - depth, -1):
                        if I.has(cx + dx, y, cz + dz):
                            b = I.get(cx + dx, y, cz + dz)
                            if block_ok(b):
                                I.set(cx + dx, y, cz + dz, "cracked_stone_bricks")
    # штольня на севере
    sx, sz = -24, -4
    for x in range(sx - 4, sx + 5):
        for z in range(sz - 3, sz + 4):
            I.box(x, -4, z, x, 2, z, "cracked_stone_bricks")
    I.clear(sx - 2, 1, sz - 2, sx + 2, 3, sz + 2)

    I.set_biome("stony_peaks")


def block_ok(b):
    return b is not None and b.split("[")[0] not in ("water", "lava", "air")


def stage2_buildings(I):
    # застава исследователей: каменная башня с лестницей внутри и навесом-беседкой
    tx, tz = 16, 6
    for y in range(4, 14):
        I.set(tx, y, tz, "deepslate_bricks")
        I.set(tx + 1, y, tz, "deepslate_bricks")
        I.set(tx, y, tz + 1, "deepslate_bricks")
        I.set(tx + 1, y, tz + 1, "deepslate_bricks")
    for x in range(tx - 1, tx + 3):
        for z in range(tz - 1, tz + 3):
            if x == tx - 1 or x == tx + 2 or z == tz - 1 or z == tz + 2:
                I.set(x, 14, z, "deepslate_bricks")
    for x in range(tx - 2, tx + 4):
        for z in range(tz - 2, tz + 4):
            if x == tx - 2 or x == tx + 3 or z == tz - 2 or z == tz + 3:
                I.set(x, 15, z, "deepslate_bricks")
    # лестница внутри башни
    for y in range(4, 14):
        I.set(tx, y, tz, "ladder[facing=north]")
    # навес-беседка у подножия башни
    for dx in (-3, 3):
        for dz in (-3, 3):
            I.set(tx + dx, 4, tz + dz, "deepslate_bricks")
            I.set(tx + dx, 5, tz + dz, "deepslate_bricks")
    for x in range(tx - 3, tx + 4):
        I.set(x, 6, tz - 3, "dark_oak_stairs[facing=north]")
        I.set(x, 6, tz + 3, "dark_oak_stairs[facing=south]")
    for z in range(tz - 3, tz + 4):
        I.set(tx - 3, 6, z, "dark_oak_stairs[facing=west]")
        I.set(tx + 3, 6, z, "dark_oak_stairs[facing=east]")
    for x in range(tx - 2, tx + 3):
        for z in range(tz - 2, tz + 3):
            I.set(x, 7, z, "spruce_planks")

    # кайма — лавки-скамьи у туннелей
    for (bx, bz) in ((-10, -4), (12, 10), (-2, 14)):
        t = I.top(bx, bz)
        if t is not None:
            I.set(bx, t + 1, bz, "oak_stairs[facing=north]")
            I.set(bx + 1, t + 1, bz, "oak_stairs[facing=north]")
            I.set(bx, t + 2, bz, "oak_fence")
            I.set(bx + 1, t + 2, bz, "oak_fence")

    # Обогатительная мастерская у северной штольни: каменный настил,
    # подпёртые стены, кровля из тёмного сланца и открытые рабочие пролёты.
    x1, x2, z1, z2 = -16, -4, -20, -10
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            I.set(x, 9, z, "spruce_planks" if (x + z) % 3 else "polished_deepslate")
    for y in range(10, 14):
        for x in range(x1, x2 + 1):
            for z in (z1, z2):
                if y in (11, 12) and x not in (x1, x2) and x % 3 != 0:
                    I.set(x, y, z, "iron_bars")
                else:
                    I.set(x, y, z, "deepslate_bricks")
        for z in range(z1 + 1, z2):
            for x in (x1, x2):
                if y in (11, 12) and z % 3 != 0:
                    I.set(x, y, z, "iron_bars")
                else:
                    I.set(x, y, z, "deepslate_bricks")
    for x in (x1, x1 + 6, x2):
        for z in (z1, z2):
            for y in range(10, 15):
                I.set(x, y, z, "stripped_dark_oak_log[axis=y]")
    for x in range(x1 - 1, x2 + 2):
        for z in range(z1 - 1, z2 + 2):
            if x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1):
                I.set(x, 14, z, "deepslate_tile_slab[type=bottom]")
    for x in range(x1 + 1, x2, 2):
        I.set(x, 15, z1 + 1, "dark_oak_log[axis=z]")
        I.set(x, 15, z2 - 1, "dark_oak_log[axis=z]")
    # Верстаки, сортировочные лотки, бочки и рельсовая тележка внутри.
    for x in range(x1 + 2, x2 - 1, 3):
        I.set(x, 10, z1 + 2, "crafting_table")
        I.set(x, 10, z1 + 3, "barrel[facing=up]")
        I.set(x, 10, z2 - 2, "blast_furnace[facing=north]")
        I.set(x, 11, z2 - 2, "iron_chain")
    for x in range(x1 + 2, x2 - 1):
        I.set(x, 10, z1 + 5, "deepslate_brick_slab[type=top]")
        I.set(x, 10, z1 + 6, "rail[shape=east_west]")
        I.set(x, 11, z1 + 6, "cobweb" if x % 2 else "iron_bars")
    for x in (x1 + 1, x2 - 1):
        for z in (z1 + 2, z1 + 8):
            I.set(x, 10, z, "lantern")
            I.set(x, 11, z, "iron_chain")
    # Наружная подъёмная рама, ведущая к заваленному стволу.
    for x in (-19, -17):
        for y in range(10, 17):
            I.set(x, y, -5, "stripped_dark_oak_log[axis=y]")
    for y in range(10, 17):
        I.set(-21, y, -5, "cobblestone_wall")
    for x in range(-19, -16):
        I.set(x, 16, -5, "stripped_dark_oak_log[axis=x]")
    for y in range(12, 16):
        I.set(-18, y, -5, "iron_chain")
    I.set(-18, 11, -5, "hopper")
    I.set(-18, 10, -5, "barrel[facing=up]")


def stage3_decor(I):
    r = I.rnd
    # мхи, лишайники, паутина в тёмных углах камня
    for x in range(-RX + 4, RX - 4):
        for z in range(-RZ + 4, RZ - 4):
            t = I.top(x, z)
            if t is None or I.get(x, t, z) not in ("stone", "moss_block") or I.has(x, t + 1, z):
                continue
            q = r.random()
            if q < 0.05:
                I.set(x, t + 1, z, "moss_carpet")
            elif q < 0.08:
                I.set(x, t + 1, z, "glow_lichen")
            elif q < 0.10:
                I.set(x, t + 1, z, "cobweb")
            elif q < 0.12:
                I.set(x, t + 1, z, "short_grass")
            elif q < 0.13:
                I.set(x, t + 1, z, "fern")
    # каменные колонны и сломанные арки на краю острова
    for (cx, cz) in ((-26, 8), (26, -10), (-14, -22), (20, 20)):
        for y in range(4, 9):
            I.set(cx, y, cz, "cobblestone")
        I.set(cx, 9, cz, "cobblestone_stairs[facing=north]")
        I.set(cx, 9, cz + 1, "cobblestone_stairs[facing=south]")
    # тёмный подземный грот с грибами под днищем острова
    for x in range(-8, 9):
        for z in range(-8, 9):
            dd = math.hypot(x, z)
            if dd <= 7:
                I.box(x, -12, z, x, -8, z, "moss_block")
                if dd <= 3 and (x + z) % 3 == 0:
                    I.set(x, -7, z, "brown_mushroom")
                    I.set(x, -7, z, "red_mushroom" if (x * z) % 2 else "brown_mushroom")
    I.set_biome("stony_peaks")


def stage4_secrets(I):
    # Сундук — в боковом кармане заброшенной штольни; пол и потолок шахты его скрывают.
    I.secret_chest(-24, 1, -4, "north",
                   [("amethyst_shard", 4, "Осколки жилы"), ("iron_nugget", 12, "Рудная пыль")],
                   block="chest")

    # Секретная площадка — в верхней камере дозорной башни.
    I.secret_spot(16, 14, 6, "Тихая ниша над старой штольней", holo_dy=0.0)

    # Точка моба — чешуйница в лазе под башней.
    I.air(16, 3, 6)
    I.set(15, 3, 6, "cobblestone"); I.set(17, 3, 6, "cobblestone")
    I.set(15, 4, 6, "cobblestone"); I.set(17, 4, 6, "cobblestone")
    I.mob_spawn(16, 3, 6)


def stage5_extra(I):
    I.taper(R=28, depth=38, keep=3, power=1.3, wobble=3,
            only={"stone", "andesite", "tuff", "cobblestone", "deepslate"}, seed=3)
    I.underside(rock=("deepslate", "cobbled_deepslate", "cobblestone"),
                wall="deepslate_brick_wall", tip="hanging_roots",
                hang=("hanging_roots",), light="sea_lantern",
                density=0.06, maxlen=7, edge_vines="vine", seed=3)
    # островок-спутник: старый колодец в ruin-стиле
    cx, cz = 40, 20
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            dd = math.hypot(x - cx, z - cz)
            if dd <= 4:
                I.box(x, 0, z, x, 2, z, "cobblestone")
    I.set(cx, 3, cz, "oak_fence")
    I.set(cx, 4, cz, "oak_fence")
    I.set(cx, 3, cz, "campfire[lit=true]")
    I.pebbles(10, ("cobblestone", "deepslate", "cobbled_deepslate"), rmin=38, rmax=62, seed=3)
    I.prop_falling()
