"""Остров 7 — Попугай. Холмистый кусок джунглей с исполинским деревом-сейбой: смотровое кольцо попугаев
в кроне, древний замшелый зиккурат-кормушка, хижины сборщиков фруктов на верёвочных мостах и водопад в чашу."""
import math

NAME = "Пернатый Ярус"
BRIDGE = dict(deck="jungle_planks", slab="mossy_cobblestone_slab[type=bottom]", edge="mossy_stone_bricks",
              rail="jungle_fence", post="jungle_log[axis=y]", light="ochre_froglight")

TREE = (6, -4)
ZIG = (-14, -9)
POND = (-12, 13)


def stage1_island(I):
    sh = I.noise(11, 0.04, 0.12)
    hill = I.noise(12, 0.06, 0.18)
    rt = I.noise(13, 0.12, 0.35)

    def R(x, z):
        return 30 + sh(x, z) * 6

    def inside(x, z):
        return math.hypot(x / 1.12, z / 0.92) <= R(x, z)

    def top(x, z):
        d = math.hypot(x / 1.12, z / 0.92)
        edge = R(x, z) - d
        h = 2 + hill(x, z) * 3 + min(edge, 8) * 0.35
        h += 7 * math.exp(-((x - TREE[0]) ** 2 + (z - TREE[1]) ** 2) / 90)
        if math.hypot(x - POND[0], z - POND[1]) < 5.5:
            h = min(h, 1)
        if abs(x) < 2 or abs(z) < 2:
            h = min(h, 1 + edge * 0.5)
        return int(h) if edge > 1.5 else 0

    def bottom(x, z):
        d = math.hypot(x / 1.12, z / 0.92) / R(x, z)
        spike = max(0, rt(x, z)) * 10
        return int(-6 - (1 - d) ** 1.3 * 30 - spike)

    def layers(x, y, z, dep):
        if dep == 0:
            return "grass_block"
        if dep < 3:
            return "dirt" if (x + z) % 5 else "rooted_dirt"
        if y > -10:
            return ("stone", "mossy_cobblestone", "andesite", "stone", "tuff")[(x * 7 + y * 3 + z) % 5 if (x + y) % 4 else 1]
        return "mossy_cobblestone" if (x + y * 2 + z) % 6 == 0 else "cobbled_deepslate" if y < -26 else "stone"

    I.landmass(inside, top, bottom, layers)
    # чаша под водопадом
    px, pz = POND
    for x in range(px - 6, px + 7):
        for z in range(pz - 6, pz + 7):
            d = math.hypot(x - px, z - pz)
            if d <= 4.5:
                fl = -3 if d < 3 else -2
                for y in range(fl + 1, 3):
                    I.air(x, y, z)
                I.set(x, fl, z, "clay" if d < 2 else "mud")
                for y in range(fl + 1, 1):
                    I.set(x, y, z, "water")
    I.set_biome("jungle")


def _hut(I, cx, cy, cz, roof, wall):
    """Хижина сборщика фруктов на сваях-стволах."""
    for dx in (-2, 2):
        for dz in (-2, 2):
            base = I.top(cx + dx, cz + dz, ymax=cy - 1) or 0
            for y in range(base + 1, cy):
                I.set(cx + dx, y, cz + dz, "jungle_log[axis=y]")
    I.box(cx - 2, cy, cz - 2, cx + 2, cy, cz + 2, "jungle_planks")
    for y in (cy + 1, cy + 2):
        for dx in range(-2, 3):
            for dz in (-2, 2):
                I.set(cx + dx, y, cz + dz, wall if abs(dx) < 2 else "stripped_jungle_log[axis=y]")
        for dz in range(-1, 2):
            I.set(cx - 2, y, cz + dz, wall); I.set(cx + 2, y, cz + dz, wall)
    for k in range(3):
        I.box(cx - 3 + k, cy + 3 + k, cz - 3 + k, cx + 3 - k, cy + 3 + k, cz + 3 - k, roof)
    I.box(cx - 2, cy + 3, cz - 2, cx + 2, cy + 3, cz + 2, roof)


def stage2_buildings(I):
    tx, tz = TREE
    g = I.top(tx, tz)
    # исполинская сейба: ствол r=2.3 с контрфорсами
    for y in range(g - 3, g + 30):
        I.disk(tx, y, tz, 2.3 if y < g + 22 else 1.5, "jungle_log[axis=y]")
    for a in range(6):
        ang = a * math.pi / 3 + 0.3
        for s in range(3, 8):
            x = tx + round(math.cos(ang) * s); z = tz + round(math.sin(ang) * s)
            h = max(0, 5 - s)
            t = I.top(x, z, ymax=g + 2) or 0
            for y in range(t - 1, t + h + 1):
                I.set(x, y, z, "jungle_wood[axis=y]")
    # смотровое кольцо попугаев на высоте g+12
    ry = g + 12
    I.disk(tx, ry, tz, 6, "jungle_planks")
    I.disk(tx, ry, tz, 6, "stripped_jungle_wood[axis=y]", hollow=True)
    for a in range(0, 360, 15):
        x = tx + round(math.cos(math.radians(a)) * 6.4); z = tz + round(math.sin(math.radians(a)) * 6.4)
        I.set(x, ry + 1, z, "jungle_fence")
    # лестница на кольцо по стволу (с юга)
    for y in range(g + 1, ry + 1):
        I.set(tx, y, tz + 3, "ladder[facing=south]")
    I.set(tx, ry, tz + 3, "ladder[facing=south]")
    I.air(tx, ry + 1, tz + 3)
    # насесты-перекладины в цветах ары
    for (dx, dz, col) in ((5, 0, "red_wool"), (-5, 1, "blue_wool"), (0, -5, "yellow_wool")):
        I.set(tx + dx, ry + 1, tz + dz, "jungle_fence"); I.set(tx + dx, ry + 2, tz + dz, "jungle_fence")
        I.set(tx + dx, ry + 3, tz + dz, col)
    # зиккурат-кормушка
    zx, zz = ZIG
    zb = 0
    for k in range(5):
        r = 6 - k
        y0 = zb + k * 2
        I.box(zx - r, y0, zz - r, zx + r, y0 + 1, zz + r, "mossy_stone_bricks" if k % 2 == 0 else "cracked_stone_bricks")
        for dx in (-r, r):
            for dz in range(-r, r + 1, 2):
                I.set(zx + dx, y0 + 1, zz + dz, "chiseled_stone_bricks")
        I.box(zx - r, zb - 6, zz - r, zx + r, y0 - 1, zz + r, "stone_bricks", keep=True) if k == 0 else None
    for y in range(-5, 0):
        I.box(zx - 6, y, zz - 6, zx + 6, y, zz + 6, "mossy_stone_bricks", keep=True)
    # лестница по южному фасу
    for k in range(10):
        I.set(zx, zb + k, zz + 7 - (k // 2) if k < 10 else zz, "stone_brick_stairs[facing=north]")
        I.set(zx - 1, zb + k, zz + 7 - (k // 2), "mossy_stone_brick_stairs[facing=north]")
    # святилище на вершине
    top_y = zb + 10
    for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for y in range(top_y, top_y + 3):
            I.set(zx + dx * 2, y, zz + dz * 2, "mossy_stone_brick_wall")
        I.set(zx + dx * 2, top_y + 3, zz + dz * 2, "chiseled_stone_bricks")
    I.box(zx - 2, top_y + 4, zz - 2, zx + 2, top_y + 4, zz + 2, "mossy_stone_brick_slab[type=bottom]")
    I.set(zx, top_y + 4, zz, "ochre_froglight")
    # хижины сборщиков фруктов и верёвочный мост
    _hut(I, 18, 8, 12, "bamboo_mosaic", "stripped_bamboo_block[axis=y]")
    _hut(I, 22, 7, -12, "acacia_planks", "jungle_planks")
    for z in range(-9, 10):
        y = 8 if abs(z) > 6 else 7
        I.set(20, y, z, "jungle_slab[type=bottom]" if z % 2 else "jungle_planks")
        I.set(19, y + 1, z, "iron_chain[axis=z]" if z % 3 else "jungle_fence")
        I.set(21, y + 1, z, "iron_chain[axis=z]" if z % 3 else "jungle_fence")
    # лестница к хижинам
    for y in range(1, 8):
        I.set(16, y, 12, "ladder[facing=west]")


def stage3_decor(I):
    rnd = I.rnd
    # кроны сейбы — ярусы
    tx, tz = TREE
    g = I.top(tx, tz, ymax=20)
    g = 9 if g is None else g
    base = I.top(tx + 3, tz + 3) or 5
    gt = 0
    for y in range(40, 0, -1):
        if I.get(tx, y, tz) and "jungle_log" in I.get(tx, y, tz):
            gt = y; break
    for (dy, r) in ((-8, 7), (-3, 9), (0, 6), (2, 3)):
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                d = math.hypot(x, z)
                if d <= r and rnd.random() < 0.92 - d / r * 0.3:
                    I.set(tx + x, gt + dy, tz + z, "jungle_leaves", keep=True)
                    if d > r - 1.5 and rnd.random() < 0.25:
                        I.set(tx + x, gt + dy - 1, tz + z, "vine[north=true]" if z < 0 else "vine[south=true]", keep=True)
    # обычные деревья джунглей, кусты, папоротники
    for (x, z, h) in ((-22, 4, 9), (-4, 20, 8), (12, 22, 10), (-24, -18, 7), (24, 2, 8), (2, -22, 9), (-6, 8, 6)):
        t = I.top(x, z)
        if t is None:
            continue
        # дерево джунглей: доскообразные корни-контрфорсы, наклон, крона облачками; какао и лианы
        tips = I.organic_tree(x, t + 1, z, "jungle_log", "jungle_leaves", height=h, trunk=2 if h >= 9 else 1,
                              lean=((x % 3) - 1, (z % 3) - 1), seed=70 + x + z, root_floor=("moss_block", "rooted_dirt"),
                              crown=0.75)
        I.set(x - 1, t + 3, z, "cocoa[age=2,facing=east]", keep=True)
        I.set(x, t + 4, z - 1, "cocoa[age=1,facing=south]", keep=True)
        for (ex, ey, ez) in tips[::2]:
            for k in range(1, 4 + (ex + ez) % 3):
                if I.has(ex + 2, ey - k, ez):
                    break
                I.set(ex + 2, ey - k, ez, "vine[east=false,north=false,south=false,up=false,west=true]")
    for i in range(320):
        x = rnd.randint(-32, 32); z = rnd.randint(-28, 28)
        t = I.top(x, z)
        if t is None or I.get(x, t, z) != "grass_block" or I.has(x, t + 1, z):
            continue
        r = rnd.random()
        if r < 0.35:
            I.set(x, t + 1, z, "short_grass")
        elif r < 0.55:
            I.set(x, t + 1, z, "fern")
        elif r < 0.65:
            I.set(x, t + 1, z, "large_fern[half=lower]"); I.set(x, t + 2, z, "large_fern[half=upper]")
        elif r < 0.75:
            I.set(x, t + 1, z, "jungle_leaves")
        elif r < 0.8:
            I.set(x, t + 1, z, "melon")
        elif r < 0.86:
            I.set(x, t + 1, z, ("blue_orchid", "red_tulip", "dandelion")[i % 3])
        elif r < 0.9:
            I.set(x, t + 1, z, "bamboo[age=0,leaves=small,stage=0]")
    # кормушки на зиккурате — плошки с семенами
    zx, zz = ZIG
    for (dx, dz) in ((-5, -5), (5, -5), (-5, 5), (5, 5)):
        I.set(zx + dx, 2, zz + dz, "composter[level=7]")
    for (dx, dz) in ((-3, 0), (3, 0), (0, -3)):
        I.set(zx + dx, 6, zz + dz, "flower_pot") if False else I.set(zx + dx, 6, zz + dz, "potted_blue_orchid")
    # водопад со склона холма в чашу
    px, pz = POND
    for y in range(1, 7):
        I.set(px + 5, y, pz - 3, "mossy_cobblestone")
        I.set(px + 6, y, pz - 3, "mossy_cobblestone")
    I.set(px + 4, 1, pz - 3, "mossy_cobblestone_wall")
    for (dx, dz) in ((3, 2), (-2, 3), (0, -3)):
        I.set(px + dx, 1, pz + dz, "lily_pad")
    I.set(px - 1, 0, pz, "seagrass")
    I.set(px, -1, pz + 1, "seagrass")
    # цветные «перья» — флаги на шестах
    for (x, z, c) in ((-26, -6, "red"), (8, 26, "blue"), (27, -20, "yellow"), (-20, 20, "lime")):
        t = I.top(x, z)
        if t is None:
            continue
        for y in range(t + 1, t + 5):
            I.set(x, y, z, "bamboo_fence")
        I.set(x, t + 5, z, f"{c}_banner[rotation={(x + z) % 16}]")


def stage4_secrets(I):
    tx, tz = TREE
    g = I.top(tx, tz, ymax=20)
    ry = None
    for y in range(40, -10, -1):
        if I.get(tx + 4, y, tz) == "jungle_planks":
            ry = y; break
    # Табличка — в дупле сейбы: проход в ствол со смотрового кольца прикрыт свисающими лианами
    I.box(tx - 1, ry + 1, tz - 1, tx + 1, ry + 3, tz + 1, None)
    I.box(tx - 1, ry, tz - 1, tx + 1, ry, tz + 1, "stripped_jungle_wood[axis=y]")
    I.air(tx - 2, ry + 1, tz); I.air(tx - 2, ry + 2, tz)
    I.set(tx - 2, ry + 2, tz, "vine[up=true]") if False else None
    I.set(tx - 3, ry + 2, tz, "vine[east=true]") if not I.has(tx - 3, ry + 2, tz) else None
    I.secret_sign(tx + 1, ry + 2, tz, "jungle_wall_sign[facing=west]", "Кто тут? Попка!")
    I.set(tx, ry + 1, tz + 1, "red_carpet")
    I.set(tx, ry + 1, tz - 1, "wheat_seeds") if False else I.set(tx, ry + 1, tz - 1, "yellow_carpet")
    # Попугай — на смотровом кольце
    I.mob_spawn(tx + 4, ry + 1, tz - 2)
    # Сундук — в тайнике под зиккуратом: люк под циновкой на 4-м ярусе, лаз вниз
    zx, zz = ZIG
    I.box(zx - 2, 1, zz - 2, zx + 2, 3, zz + 2, None)
    I.box(zx - 2, 0, zz - 2, zx + 2, 0, zz + 2, "chiseled_stone_bricks")
    for y in range(4, 8):
        I.air(zx + 3, y, zz + 3)
    for y in range(1, 8):
        I.set(zx + 3, y, zz + 3, "ladder[facing=north]") if y > 3 else I.air(zx + 3, y, zz + 3)
    I.box(zx + 3, 1, zz + 2, zx + 3, 3, zz + 2, None)
    I.set(zx + 3, 7, zz + 3, "jungle_trapdoor[facing=north,half=top,open=false]")
    I.set(zx + 3, 4, zz + 4, "mossy_stone_bricks")
    for y in range(4, 7):
        I.set(zx + 3, y, zz + 4, "mossy_stone_bricks"); I.set(zx + 4, y, zz + 3, "mossy_stone_bricks"); I.set(zx + 2, y, zz + 3, "mossy_stone_bricks")
    I.set(zx + 3, 3, zz + 3, "mossy_stone_bricks")
    I.set(zx + 3, 1, zz + 3, "mossy_stone_bricks")
    I.set(zx + 3, 2, zz + 3, "ladder[facing=north]")
    I.set(zx + 3, 3, zz + 3, "ladder[facing=north]")
    I.set(zx + 3, 3, zz + 4, "mossy_stone_bricks"); I.set(zx + 3, 2, zz + 4, "mossy_stone_bricks")
    I.secret_chest(zx - 1, 1, zz - 1, "south", items=[("cookie", 0 + 3, "Запретное печенье"), ("cocoa_beans", 16),
                                                     ("feather", 12, "Перо ары"), ("music_disc_pigstep", 1)])
    I.set(zx + 1, 1, zz - 1, "jungle_slab[type=bottom]"); I.set(zx + 1, 2, zz - 1, "potted_bamboo")
    # Красивое место — гнездовье под обрывом: колодец в папоротниках у юго-западного края
    sx, sz = -18, 21
    t = I.top(sx, sz)
    ny = -4
    for y in range(ny, t + 1):
        I.air(sx, y, sz)
        I.set(sx, y, sz - 1, I.get(sx, y, sz - 1) or "mossy_cobblestone")
        if y < t + 1:
            I.set(sx, y, sz, "ladder[facing=south]")
    # ниша наружу
    for k in range(0, 8):
        if not I.has(sx, ny, sz + k + 1) and k > 1:
            break
        I.box(sx - 1, ny, sz + k, sx + 1, ny + 2, sz + k, None)
        I.box(sx - 1, ny - 1, sz + k, sx + 1, ny - 1, sz + k, "jungle_planks")
    I.set(sx - 1, ny, sz + 1, "hay_block[axis=x]")
    I.secret_spot(sx, ny + 1, sz + 2, "Гнездовье под обрывом")
    for dx in (-1, 1):
        if not I.has(sx + dx, t + 1, sz):
            I.set(sx + dx, t + 1, sz, "large_fern[half=lower]"); I.set(sx + dx, t + 2, sz, "large_fern[half=upper]")


def stage5_extra(I):
    rnd = I.rnd
    # висячие корни и лианы под островом
    for i in range(90):
        x = rnd.randint(-30, 30); z = rnd.randint(-26, 26)
        low = None
        for y in range(-48, 5):
            if I.has(x, y, z):
                low = y; break
        if low is None or low > -3:
            continue
        ln = 1 + i % 6
        for k in range(1, ln + 1):
            I.set(x, low - k, z, "jungle_wood[axis=y]" if i % 3 == 0 and k < 3 else "hanging_roots" if k == ln else "mangrove_roots")
    # летающие «кормушки» — островки-спутники с фруктовым деревцем
    for (cx, cy, cz, r) in ((-46, 6, -26, 4), (40, -4, 38, 3.5), (52, 10, -8, 3), (-10, 16, -50, 3.5)):
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                d = math.hypot(dx, dz)
                if d <= r:
                    dep = int((r - d) * 2) + 1
                    for k in range(dep):
                        I.set(cx + dx, cy - k, cz + dz, "grass_block" if k == 0 else "dirt" if k < 2 else "mossy_cobblestone")
        for y in range(1, 5):
            I.set(cx, cy + y, cz, "jungle_log[axis=y]")
        I.ball(cx, cy + 5, cz, 2.2, "jungle_leaves", keep=True)
        I.set(cx + 1, cy + 3, cz, "cocoa[age=2,facing=west]")
        I.set(cx - 2, cy + 1, cz, "melon")
    # дымка-облака из белого стекла
    for (cx, cy, cz) in ((30, 22, 30), (-40, 26, 10)):
        for dx in range(-5, 6):
            for dz in range(-3, 4):
                if abs(dx) / 5 + abs(dz) / 3 <= 1:
                    I.set(cx + dx, cy, cz + dz, "white_stained_glass")
    # низ: срезаем «барабан», затем мшистые сталактиты, лианы с кромки, светоягоды в нишах
    I.taper(R=34, depth=38, keep=3, power=1.2, wobble=3,
            only={"stone", "mossy_cobblestone", "tuff", "andesite", "cobbled_deepslate"}, seed=7)
    I.underside(rock=("mossy_cobblestone", "stone", "tuff"), wall="mossy_cobblestone_wall", tip="hanging_roots",
                hang=("hanging_roots", "cave_vines[berries=true]"), light="ochre_froglight", density=0.06,
                maxlen=7, edge_vines="vine", seed=7)
    I.pebbles(14, ("mossy_cobblestone", "moss_block", "stone", "jungle_leaves"), rmin=40, rmax=64, seed=7)
