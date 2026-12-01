"""Остров 68 — Страж. Атолл из песчаника, посреди которого опущен в бездну призмариновый храм-бассейн:
в его толще кружит Страж. Над бассейном — колоннада, на северном валу — призмариновый маяк с фонарной камерой,
к которой ведёт крытый переход-контрфорс."""
import math

NAME = "Атолл Немигающего Ока"
BRIDGE = dict(deck="prismarine_bricks", slab="prismarine_brick_slab[type=bottom]", edge="dark_prismarine",
              rail="prismarine_wall", post="prismarine", light="sea_lantern")

POOL_R = 9


def stage1_island(I):
    reef = I.noise(681, 0.06, 0.2, 6)
    dune = I.noise(682, 0.05, 0.15, 4)
    sink = I.noise(683, 0.12, 0.35, 5)

    def rad(x, z):
        a = math.atan2(z, x)
        return 30 + 3 * reef(x, z) + 2.5 * math.sin(a * 5)

    def inside(x, z):
        return math.hypot(x, z) <= rad(x, z)

    def top(x, z):
        d = math.hypot(x, z)
        dn = d / rad(x, z)
        t = 1 + 1.3 * dune(x, z)
        # вал атолла: выше на кольце r≈20
        t += 2.5 * math.exp(-((d - 20) / 4.0) ** 2)
        if dn > 0.85:
            t -= (dn - 0.85) * 20
        return round(t)

    def bottom(x, z):
        dn = math.hypot(x, z) / rad(x, z)
        return round(-(10 + 33 * (1 - dn) ** 1.5 + 6 * abs(sink(x, z))))

    def layers(x, y, z, dep):
        d = math.hypot(x, z)
        if dep == 0:
            if d > 17 and d < 23:
                return "sandstone" if dune(x * 3, z * 3) > 0.2 else "smooth_sandstone"
            return "sand"
        if dep < 3:
            return "sandstone"
        if y < -26:
            return "prismarine" if sink(x, z) > 0 else "dark_prismarine"
        if y < -14:
            return "clay" if (x + z + y) % 7 == 0 else "stone"
        return "sandstone" if dep < 6 else ("stone" if (x * y) % 5 else "diorite")

    I.landmass(inside, top, bottom, layers)
    # храм-бассейн: выдолбленная шахта, облицованная призмарином
    I.cyl(0, -10, 2, 0, POOL_R + 1.6, "prismarine_bricks")
    I.disk(0, -10, 0, POOL_R + 1, "dark_prismarine")
    I.cyl(0, -9, 0, 0, POOL_R, "water")
    for y in range(-9, 0, 3):
        I.disk(0, y, 0, POOL_R + 1.4, "prismarine", hollow=True)
    I.cyl(0, 3, 6, 0, POOL_R + 2.5, None)
    # кромка из плит на уровне 1
    I.disk(0, 1, 0, POOL_R + 1.6, "prismarine_brick_slab[type=bottom]", hollow=True)
    # приливные лужицы на валу
    for (cx, cz) in ((19, 9), (-17, -12), (8, -21)):
        t = I.top(cx, cz)
        for x in range(-2, 3):
            for z in range(-2, 3):
                if x * x + z * z <= 3:
                    I.set(cx + x, t, cz + z, "water")
                    I.set(cx + x, t - 1, cz + z, "sand")
                    I.set(cx + x, t - 2, cz + z, "sandstone")
                elif x * x + z * z <= 8:
                    I.box(cx + x, t - 2, cz + z, cx + x, t, cz + z, "smooth_sandstone")


def stage2_buildings(I):
    # затонувшая пирамида на дне бассейна
    for k, y in enumerate(range(-9, -4)):
        r = 3 - k * 0.6
        for x in range(-4, 5):
            for z in range(-4, 5):
                if max(abs(x), abs(z)) <= round(r + 1):
                    I.set(x, y, z, "dark_prismarine" if k % 2 == 0 else "prismarine_bricks")
    I.box(-1, -9, -1, 1, -7, 1, "water")
    I.box(0, -9, 2, 0, -8, 4, "water")
    I.set(0, -4, 0, "sea_lantern")
    for (x, z) in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
        I.set(x, -9, z, "sea_lantern")
    # колоннада вокруг бассейна: 12 колонн с архитравом-кольцом
    for k in range(12):
        a = k * math.pi / 6 + math.pi / 12
        x, z = round(12.5 * math.cos(a)), round(12.5 * math.sin(a))
        g = I.top(x, z) or 1
        I.box(x, g + 1, z, x, 6, z, "prismarine")
        I.set(x, g + 1, z, "dark_prismarine")
        I.set(x, 6, z, "prismarine_bricks")
    for k in range(96):
        a = k * math.pi / 48
        x, z = round(12.5 * math.cos(a)), round(12.5 * math.sin(a))
        I.set(x, 7, z, "dark_prismarine_slab[type=bottom]")
    # маяк на северном валу: призмариновая башня, наверху фонарная камера, с севера — переход-контрфорс
    sx, sy, sz = 0, 3, -19
    g = I.top(sx, sz) or 2
    I.box(sx - 1, g + 1, sz - 1, sx + 1, g + 3, sz + 1, "prismarine_bricks")
    by = g + 8
    for y in range(g + 1, by + 4):
        I.disk(sx, y, sz, 2.8 if y < by - 3 else 3.4, "prismarine_bricks" if y % 3 else "dark_prismarine", hollow=False)
    # фонарная камера (полость — тайник-место), окно на бассейн
    I.box(sx - 2, by - 2, sz - 1, sx + 2, by + 1, sz + 1, None)
    for (x, y) in ((-1, 0), (0, 0), (1, 0), (0, 1), (-1, 1), (1, 1)):
        I.set(sx + x, by + y, sz + 3, "light_blue_stained_glass")
    for k in range(5):                                                   # шатёр с фонарём
        I.disk(sx, by + 4 + k, sz, 3.6 - k * 0.8, "dark_prismarine" if k % 2 else "prismarine_bricks")
    I.set(sx, by + 9, sz, "sea_lantern"); I.set(sx, by + 10, sz, "lightning_rod[facing=up]")
    # переход-контрфорс к лестничной вышке на севере
    for k in range(1, 9):
        I.box(sx - 1, by - 3, sz - 2 - k, sx + 1, by + 2, sz - 2 - k, "prismarine_bricks")
        if k % 3 == 0:
            I.set(sx - 1, by, sz - 2 - k, "prismarine_wall"); I.set(sx + 1, by, sz - 2 - k, "prismarine_wall")
    I.box(sx - 2, by - 3, sz - 11, sx + 2, by + 2, sz - 9, "prismarine_bricks", keep=True)
    # маяк-обелиск хранителей на юге
    ox, oz = 4, 22
    g = I.top(ox, oz) or 2
    I.box(ox - 1, g + 1, oz - 1, ox + 1, g + 1, oz + 1, "dark_prismarine")
    I.box(ox, g + 2, oz, ox, g + 9, oz, "prismarine_bricks")
    I.set(ox, g + 10, oz, "sea_lantern")
    I.set(ox, g + 11, oz, "prismarine_wall")
    # ступени-уступы в воду с четырёх диагоналей
    for (dx, dz) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        for k in range(3):
            I.set(dx * (6 - k), -1 - k, dz * (6 - k), "prismarine_brick_slab[type=top,waterlogged=true]")


def stage3_decor(I):
    rnd = I.rnd
    # морская трава, ламинария и огурцы на дне бассейна
    for x in range(-POOL_R, POOL_R + 1):
        for z in range(-POOL_R, POOL_R + 1):
            if math.hypot(x, z) > POOL_R - 0.5 or max(abs(x), abs(z)) <= 4:
                continue
            r = rnd.random()
            if I.get(x, -9, z) != "water":
                continue
            if r < 0.18:
                h = 3 + rnd.randrange(4)
                for y in range(-9, -9 + h):
                    I.set(x, y, z, "kelp_plant")
                I.set(x, -9 + h, z, "kelp[age=10]")
            elif r < 0.45:
                I.set(x, -9, z, "seagrass")
            elif r < 0.5:
                I.set(x, -9, z, f"sea_pickle[pickles={1 + rnd.randrange(4)},waterlogged=true]")
    # мёртвые и живые кораллы — только под водой, в приливных лужах
    for (cx, cz) in ((19, 9), (-17, -12), (8, -21)):
        t = I.top(cx, cz, solid_only=False)
        I.set(cx, t, cz, "fire_coral[waterlogged=true]")
        I.set(cx + 1, t, cz, "tube_coral_fan[waterlogged=true]")
        I.set(cx - 1, t, cz + 1, "brain_coral[waterlogged=true]")
    # на песке: мёртвые кусты, раковины-черепашьи яйца, сухая трава
    for x in range(-34, 35):
        for z in range(-34, 35):
            if math.hypot(x, z) < POOL_R + 3:
                continue
            t = I.top(x, z)
            if t is None or I.has(x, t + 1, z):
                continue
            b = I.get(x, t, z)
            r = rnd.random()
            if b == "sand":
                if r < 0.04:
                    I.set(x, t + 1, z, "dead_bush")
                elif r < 0.07:
                    I.set(x, t + 1, z, "short_dry_grass")
                elif r < 0.075:
                    I.set(x, t + 1, z, "turtle_egg[eggs=2,hatch=0]")
            elif b in ("sandstone", "smooth_sandstone") and r < 0.03:
                I.set(x, t + 1, z, "dead_brain_coral_block")
    # фонари колоннады: морские фонари на тонкой подвеске из призмариновой стены
    for k in range(12):
        a = k * math.pi / 6
        x, z = round(11.6 * math.cos(a)), round(11.6 * math.sin(a))
        I.set(x, 6, z, "prismarine_wall")
        I.set(x, 5, z, "sea_lantern")
    # обломки призмариновых плит, разбросанные по валу
    for (x, z) in ((15, -6), (-12, 16), (-22, 3), (21, -12), (-6, -17), (14, 18)):
        t = I.top(x, z)
        if t is not None:
            I.set(x, t + 1, z, "prismarine_slab[type=bottom,waterlogged=false]")
            I.set(x + 1, t + 1, z, "dark_prismarine_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]")
    # губки, «выброшенные приливом»
    for (x, z) in ((-24, -8), (23, 4), (-3, 26)):
        t = I.top(x, z)
        if t is not None:
            I.set(x, t + 1, z, "wet_sponge")


def stage4_secrets(I):
    I.set_biome("warm_ocean")
    I.set_biome("deep_lukewarm_ocean", -12, -12, -12, 12, 4, 12)
    I.mob_spawn(6, -5, 1)
    # табличка — в затопленной келье внутри пирамиды на дне (вплыть через низкий проход с юга)
    # Утопленная табличка перенесена с центральной плиты в боковую нишу восточного прохода.
    I.set(5, -9, 0, "dark_prismarine")
    I.secret_sign(5, -9, -1, "oak_wall_sign[facing=south,waterlogged=true]", "Око не спит")
    # место 1 — фонарная камера маяка: лестница в северной вышке и лаз сквозь переход-контрфорс
    sz = -19
    by = (I.top(0, sz, ymax=4) or 2) + 8
    g = I.top(0, sz - 10, ymax=by - 3) or 1
    for k in range(2, 10):
        I.box(0, by - 1, sz - k, 0, by, sz - k, None)
        I.set(0, by - 2, sz - k, "prismarine_bricks")
    for y in range(g + 1, by + 1):
        I.set(0, y, sz - 11, "prismarine_bricks", keep=True)
    for y in range(g + 1, by):
        I.set(0, y, sz - 10, "ladder[facing=south,waterlogged=false]")
    I.set(1, by - 2, sz, "sea_pickle[pickles=3,waterlogged=false]")
    I.secret_spot(0, by - 2, sz + 1, "Фонарная камера маяка", holo_dy=1.0)
    # место 2 — балкон под краем острова: вниз по лестнице внутри обломка колонны, затем лаз наружу
    bx, bz = -22, 12
    t = I.top(bx, bz) or 0
    I.walls(bx - 1, t + 1, bz - 1, bx + 1, t + 2, bz + 1, "dark_prismarine")
    I.clear(bx, t + 1, bz, bx + 1, t + 2, bz)
    I.set(bx, t + 3, bz - 1, "prismarine_slab[type=bottom,waterlogged=false]")
    for y in range(-12, t + 1):
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            I.set(bx + dx, y, bz + dz, "prismarine_bricks", keep=True)
        I.set(bx, y, bz, None)
    I.set(bx, -12, bz, "dark_prismarine")
    for y in range(-11, t + 1):
        I.set(bx, y, bz, "ladder[facing=east,waterlogged=false]")
    I.set(bx - 1, -11, bz, "prismarine_bricks")
    x = bx
    while True:
        x -= 1
        if x != bx - 1:
            I.clear(x, -11, bz, x, -10, bz)
        else:
            I.set(bx - 1, -11, bz, "prismarine_bricks")
        I.set(x, -12, bz, "prismarine_bricks")
        if not any(I.has(x - 1, y, bz) for y in range(-11, -7)) or x < -40:
            break
    I.clear(bx - 1, -10, bz, bx - 1, -9, bz)
    I.set(bx - 1, -11, bz, "prismarine_brick_slab[type=bottom,waterlogged=false]")
    px = x - 1
    I.box(px - 3, -12, bz - 2, px, -12, bz + 2, "dark_prismarine")
    for xx in range(px - 3, px + 1):
        I.set(xx, -11, bz - 2, "prismarine_wall"); I.set(xx, -11, bz + 2, "prismarine_wall")
    I.box(px - 3, -11, bz - 2, px - 3, -11, bz + 2, "prismarine_wall")
    I.set(px - 3, -10, bz, "sea_lantern")
    I.secret_spot(px - 1, -11, bz, "Балкон над Бездной Прилива", holo_dy=1.0)
    # место 3 — крошечный спутник-риф, путь — тонущие ступени-обломки с востока
    I.secret_spot(43, 4, -12, "Коралловая Чаша", holo_dy=1.2)


def stage5_extra(I):
    # спутник-риф с коралловой чашей
    cx, cy, cz = 43, 3, -12
    for y in range(8):
        I.disk(cx, cy - y, cz, 5.0 * (1 - y / 8.0) + 0.4, "sandstone" if y < 3 else "prismarine")
    I.disk(cx, cy, cz, 2.2, "prismarine_bricks")
    I.disk(cx, cy, cz, 1.3, "water")
    I.set(cx, cy - 1, cz, "sand")
    I.set(cx, cy, cz, "horn_coral[waterlogged=true]")
    I.set(cx + 1, cy - 1, cz, "sand"); I.set(cx - 1, cy - 1, cz, "sand")
    I.set(cx, cy - 1, cz + 1, "sand"); I.set(cx, cy - 1, cz - 1, "sand")
    I.set(cx + 3, cy + 1, cz + 2, "sea_lantern")
    # ступени-обломки к рифу от края главного острова
    for k, (x, y, z) in enumerate(((31, 1, -9), (34, 2, -10), (37, 2, -12), (40, 3, -11))):
        I.box(x, y - 1, z, x + 1, y - 1, z + 1, "prismarine_bricks")
        I.set(x, y - 2, z, "dark_prismarine")
    # призмариновые сталактиты под островом и «водоросли» из лиан
    for k in range(34):
        a = k * 2.1
        r = 4 + (k * 13) % 25
        x, z = round(r * math.cos(a)), round(r * math.sin(a))
        y0 = next((y for y in range(-48, 0) if I.has(x, y, z)), None)
        if y0 is None:
            continue
        n = 2 + (k * 7) % 8
        for y in range(y0 - n, y0):
            I.set(x, y, z, "prismarine" if (y + k) % 3 else "dark_prismarine")
        I.set(x, y0 - n - 1, z, "prismarine_wall")
        if k % 4 == 0:
            I.set(x, y0 - n - 2, z, "sea_lantern")
    # витые раковины-спутники: улитки из песчаника
    for (cx, cy, cz) in ((-50, -4, -20), (-10, 8, 48), (30, -10, 44)):
        for t in range(28):
            a = t * 0.45
            r = 0.5 + t * 0.12
            I.ball(cx + r * math.cos(a), cy + t * 0.18, cz + r * math.sin(a), 1.2 + t * 0.04,
                   "smooth_sandstone" if t % 4 else "cut_sandstone")
        I.set(cx, cy + 6, cz, "sea_lantern")
    # пенные облака
    for (cx, cy, cz) in ((-36, 26, 34), (38, 30, 28), (-30, 34, -40)):
        for i in range(-6, 7):
            for j in range(-3, 4):
                if i * i / 36 + j * j / 9 <= 1:
                    I.set(cx + i, cy, cz + j, "white_concrete" if (i + j) % 5 else "light_blue_wool")
