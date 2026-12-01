"""Остров 24 — Пастбище Glockenblume. Пастушьи холмы, коровник с доильной комнатой,
сенокос, кормушки и сеновалы. Тема коровы через среду: пастбище, доение, сено, молоко —
никаких буквальных коров и рогов на рельефе."""
import math

NAME = "Пастбище Glockenblume"
BRIDGE = dict(deck="oak_planks", slab="oak_slab[type=bottom]", edge="cobblestone_wall",
              rail="oak_fence", post="oak_log[axis=y]", light="lantern[hanging=true]")

RX, RZ = 34, 28


def stage1_island(I):
    n1, n2 = I.noise(1), I.noise(2, 0.09, 0.22)

    def d_of(x, z):
        return (x / RX) ** 2 + (z / RZ) ** 2 + 0.14 * n1(x, z)

    def inside(x, z):
        return d_of(x, z) < 1

    def top_y(x, z):
        t = round(12 + n2(x, z) * 2.5)
        d = d_of(x, z)
        if d > 0.75:
            t -= round((d - 0.75) * 26)
        return t

    def bottom_y(x, z):
        d = max(0.0, d_of(x, z))
        return -int(6 + 40 * (1 - d) ** 1.8 + 3 * I.noise(3, 0.05, 0.12)(x, z))

    def layers(x, y, z, dep):
        if dep == 0:
            return "grass_block"
        if dep <= 3:
            return "dirt" if (x * 5 + z * 3) % 9 else "coarse_dirt"
        if y < -18:
            return "cobbled_deepslate" if (x + z) % 3 else "deepslate"
        if y % 8 == 0:
            return "tuff"
        if (y + 1) % 8 == 0:
            return "andesite"
        return "stone"

    I.landmass(inside, top_y, bottom_y, layers)

    # пастбищные поля — плоские луга на пологих склонах
    for x in range(-RX + 4, RX - 4):
        for z in range(-RZ + 4, RZ - 4):
            d = d_of(x, z)
            if d < 0.6:
                t = I.top(x, z)
                if t is not None and I.get(x, t, z) == "grass_block" and not I.has(x, t + 1, z):
                    I.set(x, t + 1, z, "grass_block")

    I.set_biome("plains")


def stage2_buildings(I):
    # коровник: каменный цоколь, дубовый каркас, двускатная крыша, доильная комната в эллипсе
    cx, cz = 4, -8
    I.box(cx - 9, 4, cz - 7, cx + 9, 5, cz + 7, "cobblestone")
    I.box(cx - 8, 5, cz - 6, cx + 8, 5, cz + 6, "oak_planks")
    # стены каркаса
    for x in (cx - 8, cx + 8):
        for z in range(cz - 6, cz + 7):
            I.set(x, 6, z, "oak_log[axis=y]")
            I.set(x, 7, z, "oak_log[axis=y]")
    for z in (cz - 6, cz + 6):
        for x in range(cx - 8, cx + 9):
            I.set(x, 6, z, "oak_log[axis=y]")
            I.set(x, 7, z, "oak_log[axis=y]")
    # проёмы в стенах (окна-проёмы)
    for x in range(cx - 6, cx + 7, 3):
        I.set(x, 6, cz - 6, None); I.set(x, 7, cz - 6, None)
        I.set(x, 6, cz + 6, None); I.set(x, 7, cz + 6, None)
    for z in range(cz - 5, cz + 6, 3):
        I.set(cx - 8, 6, z, None); I.set(cx - 8, 7, z, None)
        I.set(cx + 8, 6, z, None); I.set(cx + 8, 7, z, None)
    # доильная комната — эллипс пристройки на востоке
    for x in range(cx + 9, cx + 16):
        for z in range(cz - 5, cz + 6):
            dd = ((x - cx - 9) / 6) ** 2 + ((z - cz) / 5) ** 2
            if dd <= 1:
                I.box(x, 4, z, x, 5, z, "cobblestone")
                I.box(x, 5, z, x, 6, z, "spruce_planks")
    # крыша коровника — ступени, свес 1 блок
    for k in range(0, 5):
        for x in range(cx - 10 + k, cx + 11 - k):
            for z in (cz - 8 + k, cz + 8 - k):
                if cz - 8 + k <= cz + 8 - k:
                    I.set(x, 8 + k, z, "dark_oak_stairs[facing=south]" if z < cz else "dark_oak_stairs[facing=north]")
    # конёк
    for x in range(cx - 9, cx + 10):
        I.set(x, 13, cz, "oak_slab[type=top]")
    # крыша доильной комнаты
    for k in range(0, 3):
        for x in range(cx + 9 + k, cx + 16 - k):
            for z in (cz - 6 + k, cz + 6 - k):
                if cz - 6 + k <= cz + 6 - k:
                    I.set(x, 7 + k, z, "spruce_stairs[facing=south]" if z < cz else "spruce_stairs[facing=north]")
    # двери коровника
    I.set(cx - 8, 5, cz - 2, "oak_door[facing=west,half=lower,hinge=left]")
    I.set(cx - 8, 6, cz - 2, "oak_door[facing=west,half=upper,hinge=left]")
    # внутри: стойла, кормушки, доильные станки
    for x in range(cx - 7, cx + 8, 2):
        I.set(x, 5, cz - 5, "oak_fence")
        I.set(x, 5, cz + 5, "oak_fence")
    for z in range(cz - 4, cz + 5):
        I.set(cx - 7, 5, z, "oak_fence[waterlogged=true]")
        I.set(cx + 7, 5, z, "oak_fence[waterlogged=true]")
    # кормушки — сено в люках
    for x in (cx - 6, cx - 2, cx + 2, cx + 6):
        I.set(x, 5, cz - 6, "oak_trapdoor[facing=north,half=bottom,open=true]")
        I.set(x, 6, cz - 6, "hay_block")
    # доильные станки
    for x in range(cx + 10, cx + 15, 2):
        I.set(x, 5, cz, "fletching_table")
        I.set(x, 6, cz, "lantern[hanging=true]")
    # сено на сеновале (чёрдак над стойлами)
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 5, cz + 6):
            if (x + z) % 3 == 0:
                I.set(x, 7, z, "hay_block")
    # колодец у входа в коровник
    for dx, dz in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        I.set(cx + dx, 4, cz + dz, "cobblestone")
    I.cyl(cx, 4, 5, cz, 2, "cobblestone")
    I.set(cx, 6, cz, "spruce_fence")
    I.set(cx, 7, cz, "spruce_fence")
    I.set(cx, 7, cz, "campfire[lit=true,signal_fire=false]")
    I.set(cx, 8, cz, "lantern")

    # пастушья хижина на западном склоне
    hx, hz = -24, 4
    I.box(hx - 4, 6, hz - 4, hx + 4, 7, hz + 4, "cobblestone")
    I.box(hx - 3, 7, hz - 3, hx + 3, 7, hz + 3, "spruce_planks")
    for k in range(0, 4):
        for x in range(hx - 5 + k, hx + 6 - k):
            I.set(x, 8 + k, hz - 5 + k, "spruce_stairs[facing=south]")
            I.set(x, 8 + k, hz + 5 - k, "spruce_stairs[facing=north]")
    for x in range(hx - 4, hx + 5):
        I.set(x, 12, hz, "spruce_slab[type=top]")
    I.set(hx - 4, 7, hz, "oak_door[facing=east,half=lower]")
    I.set(hx - 4, 8, hz, "oak_door[facing=east,half=upper]")
    I.set(hx - 2, 7, hz - 3, "crafting_table")
    I.set(hx + 2, 7, hz - 3, "furnace[lit=true]")
    I.set(hx, 8, hz - 3, "lantern[hanging=true]")
    # сенокос у хижины
    for x in range(hx - 6, hx + 7):
        for z in range(hz - 6, hz + 7):
            dd = math.hypot(x - hx, z - hz)
            if dd <= 5:
                I.set(x, 7, z, "hay_block" if (x + z) % 4 == 0 else "grass_block")


def stage3_decor(I):
    r = I.rnd
    # цветы и траву на пастбище
    for x in range(-RX + 6, RX - 6):
        for z in range(-RZ + 6, RZ - 6):
            t = I.top(x, z)
            if t is None or I.get(x, t, z) != "grass_block" or I.has(x, t + 1, z):
                continue
            q = r.random()
            if q < 0.04:
                I.set(x, t + 1, z, "poppy")
            elif q < 0.07:
                I.set(x, t + 1, z, "dandelion")
            elif q < 0.09:
                I.set(x, t + 1, z, "oxeye_daisy")
            elif q < 0.07 + 0.02:
                I.set(x, t + 1, z, "azure_bluet")
            elif q < 0.09 + 0.02:
                I.set(x, t + 1, z, "allium")
            elif q < 0.13:
                I.set(x, t + 1, z, "short_grass")
            elif q < 0.15:
                I.set(x, t + 1, z, "tall_grass[half=lower]"); I.set(x, t + 2, z, "tall_grass[half=upper]")
    # яблони по краям пастбища
    for (x, z) in ((-26, -10), (-22, 14), (26, -8), (22, 12), (-14, -24), (16, 22), (-8, -26), (12, 24)):
        t = I.top(x, z)
        if t is not None:
            I.organic_tree(x, t + 1, z, "oak_log", "oak_leaves", height=8, trunk=1, seed=100 + x * 7 + z)
    # валуны и сенные рулоны
    for (x, z) in ((-18, 2), (18, -4), (6, 20), (-20, 18), (10, -18)):
        t = I.top(x, z)
        if t is not None:
            I.set(x, t + 1, z, "cobblestone")
            I.set(x + 1, t + 1, z, "mossy_cobblestone")
            I.set(x, t + 1, z + 1, "cobblestone_slab[type=bottom]")
    # дорога от хижины к коровнику: coarse_dirt -> dirt_path
    for k in range(-24, 16):
        x = k
        z = 4 + round(math.sin(k / 4))
        t = I.top(x, z)
        if t is not None and I.get(x, t, z) == "grass_block":
            I.set(x, t, z, "dirt_path" if k % 3 else "coarse_dirt")


def stage4_secrets(I):
    cx, cz = 4, -8
    # Сундук — под сенным навесом у хижины, под сенным кипом
    sx, sz = -24, 4
    I.set(sx - 1, 8, sz, "hay_block"); I.set(sx, 8, sz, "hay_block"); I.set(sx + 1, 8, sz, "hay_block")
    I.set(sx, 7, sz, "spruce_fence")
    I.secret_chest(-23, 7, 4, "north", [("wheat", 32, "Пасбищное сено"), ("bucket", 1, "Ведро молока"),
                                         ("apple", 8, "Яблоко с пастбища")], block="chest")
    I.set(-23, 8, 4, None)  # открываем крышку сундука

    # Место 1 — сенокос на краю луга, красивый вид на долину
    I.secret_spot(28, 6, -18, "Луг на краю острова с видом на соседей", holo_dy=0.0)

    # Место 2 — под полом доильной комнаты, тайный канал с молоком
    I.secret_spot(cx + 12, 4, cz, "Тайный канал доильной комнаты", holo_dy=0.0)

    # Место 3 — дупло в яблоне на западном краю
    I.secret_spot(-26, 14, -10, "Дупло в старой яблоне на пастбище", holo_dy=1.0)

    # Точка моба — корова на пастбище (трава, открытый воздух)
    mob_y = I.top(-6, 6)
    I.mob_spawn(-6, mob_y + 1, 6)


def stage5_extra(I):
    # корни и низ острова
    I.taper(R=30, depth=36, keep=3, power=1.2, wobble=3,
            only={"stone", "andesite", "tuff", "dirt", "coarse_dirt"}, seed=2)
    I.underside(rock=("stone", "cobblestone", "andesite"), wall="cobblestone_wall",
                tip="hanging_roots", hang=("hanging_roots",),
                light="sea_lantern", density=0.05, maxlen=6, edge_vines="vine", seed=2)
    # островки-спутники: сенокосный островок и пастуший костёр
    for (cx, cz, name) in ((-40, 14, "сено"), (42, -12, "костёр")):
        for x in range(cx - 5, cx + 6):
            for z in range(cz - 5, cz + 6):
                dd = math.hypot(x - cx, z - cz)
                if dd <= 4.5:
                    h = int(6 - dd * 1.3)
                    I.box(x, h - 3, z, x, h, z, "stone" if name == "костёр" else "moss_block")
                    if dd <= 1.5:
                        I.set(x, h + 1, z, "grass_block")
        if name == "костёр":
            I.set(cx, 7, cz, "campfire[lit=true]")
            I.set(cx, 8, cz, "oak_fence")
            I.set(cx, 9, cz, "oak_fence")
        else:
            I.set(cx, 7, cz, "hay_block")
            I.set(cx + 1, 7, cz, "hay_block")
            I.set(cx, 7, cz + 1, "hay_block")
    I.pebbles(12, ("stone", "cobblestone", "andesite"), rmin=40, rmax=64, seed=2)
    I.prop_falling()
