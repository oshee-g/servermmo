"""Остров 36 — Фантом. Бессонный полумесяц: остров-серп с лезвием-килем снизу, тёмный купол-ловушка
для фантомов (тех, кто не спит), брошенные кровати, ночная обсерватория с телескопом, глядящим на
каменную луну, ночные цветы-глазоцветы и навершие-полумесяц на макушке купола."""
import math

NAME = "Бессонный Полумесяц"
BRIDGE = dict(deck="deepslate_tiles", slab="cobbled_deepslate_slab[type=bottom]", edge="crying_obsidian",
              rail="iron_bars", post="polished_blackstone_bricks", light="pearlescent_froglight[axis=y]")

R_OUT = 33
BITE = (19, -4, 19)          # центр и радиус «выкуса» серпа
DOME = (-13, 0, 12, 11)      # купол: x, пол y, z, радиус
TOWER = (9, -24)             # обсерватория на северном роге
MOON = (27, 36, -5)


def _h(x, y, z, m):
    return ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) % m


def _edge(I, x, z):
    """расстояние до края серпа (>0 внутри)"""
    n = I._n36(x, z)
    outer = R_OUT + 2.5 * n - math.hypot(x, z)
    bite = math.hypot(x - BITE[0], z - BITE[1]) - (BITE[2] + 1.5 * n)
    return min(outer, bite)


def _horn(x, z):
    north = max(0.0, (-z - 9) * 0.45) if x > -6 else 0.0
    south = max(0.0, (z - 14) * 0.22) if x > 0 else 0.0
    return north + south


def stage1_island(I):
    I._n36 = I.noise(1, 0.05, 0.14)
    tex = I.noise(2, 0.1, 0.25)
    I.set_biome("dark_forest")

    def inside(x, z):
        return _edge(I, x, z) > 0

    def top(x, z):
        return 1 + round(1.2 * tex(x, z)) + int(_horn(x, z))

    def bottom(x, z):
        e = _edge(I, x, z)
        return max(-46, -int(3 + e * 1.7 + 2 * tex(z, x)))

    def layers(x, y, z, dep):
        if dep == 0:
            if _horn(x, z) > 4.5:
                return "calcite" if _h(x, y, z, 5) else "tuff"
            return "podzol" if tex(x * 1.7, z * 1.7) > 0.55 else "grass_block"
        if dep < 4:
            return "dirt" if dep < 3 else "coarse_dirt"
        if dep < 8:
            return "tuff" if _h(x, y, z, 7) else "deepslate"
        if y > -16:
            return "cobbled_deepslate" if _h(x, y, z, 6) == 0 else "deepslate"
        if _h(x, y, z, 29) == 0:
            return "crying_obsidian"          # слёзы бессонных
        return "blackstone" if _h(x, y, z, 4) else "obsidian"

    I.landmass(inside, top, bottom, layers)

    # площадка под купол: срезаем рельеф, ровный пол
    cx, fy, cz, r = DOME
    for x in range(cx - r - 2, cx + r + 3):
        for z in range(cz - r - 2, cz + r + 3):
            d = math.hypot(x - cx, z - cz)
            if d <= r + 2.2:
                for y in range(fy + 1, fy + 8):
                    I.air(x, y, z)
                I.set(x, fy, z, "polished_blackstone" if d <= r else "gravel")
                I.set(x, fy - 1, z, "deepslate")


def stage2_buildings(I):
    cx, fy, cz, r = DOME
    # --- тёмный купол-ловушка ---
    for x in range(-r, r + 1):
        for y in range(0, r + 1):
            for z in range(-r, r + 1):
                d = math.sqrt(x * x + y * y + z * z)
                if r - 1.0 < d <= r + 0.3:
                    ang = math.degrees(math.atan2(z, x)) % 45
                    if ang < 5 or ang > 40:
                        b = "polished_blackstone_bricks"     # рёбра свода
                    elif y in (4, 5) and _h(x, y, z, 3) == 0:
                        b = "tinted_glass"                    # «закрытые глаза»
                    elif y >= r - 2:
                        b = "deepslate_tiles"
                    else:
                        b = "deepslate_bricks" if _h(x, y, z, 5) else "cracked_deepslate_bricks"
                    I.set(cx + x, fy + y, cz + z, b)
    # дверной проём на восток (к выкусу), арка
    for z in range(cz - 1, cz + 2):
        for y in range(fy + 1, fy + 4):
            for x in range(cx + r - 2, cx + r + 1):
                I.air(x, y, z)
    for z in (cz - 2, cz + 2):
        for y in range(fy + 1, fy + 5):
            I.set(cx + r - 1, y, z, "chiseled_polished_blackstone")
    I.set(cx + r - 1, fy + 4, cz, "crying_obsidian")
    I.set(cx + r - 1, fy + 4, cz - 1, "polished_blackstone_stairs[facing=west,half=top]")
    I.set(cx + r - 1, fy + 4, cz + 1, "polished_blackstone_stairs[facing=west,half=top]")
    # мозаика пола: циферблат бессонницы
    for a in range(12):
        t = a * math.pi / 6
        for k in range(5, 9):
            I.set(cx + round(math.cos(t) * k), fy, cz + round(math.sin(t) * k),
                  "chiseled_polished_blackstone" if k == 8 else "gray_glazed_terracotta")
    I.disk(cx, fy, cz, 2, "lodestone")
    I.disk(cx, fy, cz, 3.2, "polished_basalt[axis=y]", hollow=True)
    # стрелки часов — 3:00 ночи
    for k in range(1, 6):
        I.set(cx + k, fy, cz, "black_glazed_terracotta")
    for k in range(1, 4):
        I.set(cx, fy, cz - k, "black_glazed_terracotta")
    # брошенные кровати по кругу (головой к стене)
    beds = [(cx - 7, cz - 4, "west", "red"), (cx - 4, cz + 7, "south", "blue"), (cx + 3, cz - 7, "north", "gray"),
            (cx - 8, cz + 3, "west", "white")]
    for bx, bz, f, col in beds:
        dx, dz = {"west": (-1, 0), "east": (1, 0), "north": (0, -1), "south": (0, 1)}[f]
        I.set(bx, fy + 1, bz, f"{col}_bed[facing={f},part=foot]")
        I.set(bx + dx, fy + 1, bz + dz, f"{col}_bed[facing={f},part=head]")
        I.set(bx + 2 * dx, fy + 1, bz + 2 * dz, "dark_oak_planks")
        I.set(bx + 2 * dx, fy + 2, bz + 2 * dz, "dark_oak_fence")
    # --- обсерватория на северном роге ---
    tx, tz = TOWER
    base = I.top(tx, tz)
    I._tbase = base
    for y in range(base - 1, base + 13):
        I.disk(tx, y, tz, 3.4, "calcite" if y % 4 else "polished_diorite", hollow=True)
    I.disk(tx, base, tz, 2.5, "spruce_planks")
    for y in range(base + 1, base + 13):
        I.disk(tx, y, tz, 2.4, None)
    I.disk(tx, base + 8, tz, 2.4, "spruce_planks")
    I.air(tx - 2, base + 8, tz)
    # винтовая лестница внутри: лесенки по западной стене
    for y in range(base + 1, base + 13):
        I.set(tx - 2, y, tz, "ladder[facing=east]")
    # медный купол-крыша
    for y in range(0, 4):
        I.disk(tx, base + 13 + y, tz, 3.6 - y * 1.1, "weathered_cut_copper" if y < 2 else "oxidized_cut_copper")
    I.disk(tx, base + 13, tz, 2.3, None)
    I.disk(tx, base + 14, tz, 1.3, None)
    I.disk(tx, base + 12, tz, 2.4, "spruce_planks")
    I.air(tx - 2, base + 12, tz)
    # дверь
    for y in (base + 1, base + 2):
        I.air(tx + 3, y, tz)
    I.set(tx + 3, base + 1, tz, "spruce_door[facing=west,half=lower,hinge=left]")
    I.set(tx + 3, base + 2, tz, "spruce_door[facing=west,half=upper,hinge=left]")
    # телескоп: медная труба, глядящая на луну
    sx, sy, sz = tx + 2, base + 10, tz + 1
    mx, my, mz = MOON
    L = 9
    vx, vy, vz = mx - sx, my - sy, mz - sz
    n = math.sqrt(vx * vx + vy * vy + vz * vz)
    for i in range(L):
        px, py, pz = sx + vx / n * i, sy + vy / n * i, sz + vz / n * i
        I.set(px, py, pz, "cut_copper" if i < L - 2 else "exposed_copper")
        if i == L - 1:
            I.set(px, py + 1, pz, "glass")
    I.set(sx, sy - 1, sz, "lightning_rod[facing=up]")
    # стеллажи и звёздные карты на первом этаже
    for (x, z) in ((tx + 1, tz - 2), (tx - 1, tz - 2), (tx + 1, tz + 2)):
        I.set(x, base + 1, z, "bookshelf")
        I.set(x, base + 2, z, "chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=false]")
    I.set(tx, base + 9, tz + 1, "cartography_table")
    I.set(tx + 1, base + 9, tz - 1, "lectern[facing=west,has_book=true,powered=false]")
    # --- ловец снов на южном роге ---
    dx0, dz0 = 15, 19
    dy0 = I.top(dx0, dz0) + 1
    I._dream = (dx0, dy0, dz0)
    for k in range(0, 2):
        I.set(dx0 - 5, dy0 + k, dz0, "stripped_birch_log[axis=y]")
        I.set(dx0 + 5, dy0 + k, dz0, "stripped_birch_log[axis=y]")
    cyy = dy0 + 6
    for a in range(40):
        t = a * math.tau / 40
        I.set(dx0 + round(math.cos(t) * 5), cyy + round(math.sin(t) * 5), dz0, "stripped_birch_wood")
    for a in range(6):
        t = a * math.tau / 6 + 0.3
        for k in range(1, 5):
            I.set(dx0 + round(math.cos(t) * k), cyy + round(math.sin(t) * k), dz0, "cobweb", keep=True)
    I.set(dx0, cyy, dz0, "pearlescent_froglight[axis=z]")


def stage3_decor(I):
    rn = I.rnd
    cols = I.columns()
    cx, fy, cz, r = DOME
    # ночные цветы и травы на поверхности
    for (x, z) in sorted(cols):
        t = I.top(x, z)
        if t is None:
            continue
        b = I.get(x, t, z)
        if b not in ("grass_block", "podzol") or I.has(x, t + 1, z):
            continue
        if math.hypot(x - cx, z - cz) < r + 3:
            continue
        v = rn.random()
        if v < 0.05:
            I.set(x, t + 1, z, "closed_eyeblossom")
        elif v < 0.08:
            I.set(x, t + 1, z, "open_eyeblossom")
        elif v < 0.10:
            I.set(x, t + 1, z, "firefly_bush")
        elif v < 0.24:
            I.set(x, t + 1, z, "short_grass")
        elif v < 0.27 and b == "podzol":
            I.set(x, t + 1, z, "fern")
    # фонари-«сонные кивающие»: кривой кронштейн с цепью и душевным фонарём
    for (x, z, f) in ((-24, -6, 1), (-6, -22, -1), (2, 24, 1), (-28, 10, -1), (8, -12, 1)):
        t = I.top(x, z)
        if t is None:
            continue
        for k in range(1, 5):
            I.set(x, t + k, z, "deepslate_brick_wall")
        I.set(x + f, t + 5, z, "deepslate_brick_slab[type=top]")
        I.set(x, t + 5, z, "deepslate_bricks")
        I.set(x + f, t + 4, z, "iron_chain[axis=y]")
        I.set(x + f, t + 3, z, "soul_lantern[hanging=true]")
    # навершие-полумесяц на макушке купола: тонкий серп из кальцита на шпиле, внутри серпа — звезда-стержень
    py = fy + r + 1
    I.box(cx, py, cz, cx, py + 2, cz, "polished_blackstone_wall")
    for k in range(-5, 6):
        a = k / 5 * 1.25
        x = cx + round(3.2 * math.sin(a))
        y = py + 5 + round(3.2 * math.cos(a)) - 3
        I.set(x, y, cz, "calcite")
        if abs(k) < 4:
            I.set(x + (1 if k > 0 else -1 if k < 0 else 0), y, cz, "calcite")
    I.set(cx - 1, py + 5, cz, "end_rod[facing=up]")
    # свечи на изголовьях брошенных кроватей и паутина под сводом
    for (x, z) in ((cx - 9, cz - 4), (cx - 4, cz + 9), (cx + 3, cz - 9), (cx - 10, cz + 3)):
        I.set(x, fy + 3, z, "white_candle[candles=3,lit=true]")
    for (x, y, z) in ((cx - 6, 8, cz - 5), (cx + 4, 9, cz + 3), (cx - 2, 9, cz + 6), (cx + 6, 7, cz - 4)):
        I.set(x, fy + y, z, "cobweb")
    # подвешенные перепонки фантомов (серые знамёна) на рёбрах купола
    for (x, z, f) in ((cx - 10, cz, "east"), (cx, cz + 10, "north"), (cx, cz - 10, "south")):
        I.set(x, fy + 4, z, f"light_gray_wall_banner[facing={f}]")
    # у обсерватории — табурет, ковёр звёзд, свечи
    tx, tz = TOWER
    b = I._tbase
    I.set(tx, b + 1, tz, "blue_carpet")
    I.set(tx - 1, b + 9, tz - 1, "blue_candle[candles=2,lit=true]")
    I.set(tx, b + 13, tz, "end_rod[facing=down]")
    # перья вокруг ловца снов
    dx0, dy0, dz0 = I._dream
    for k in (-3, 0, 3):
        I.set(dx0 + k, dy0, dz0, "white_wool")
        I.set(dx0 + k, dy0 + 1, dz0, "iron_chain[axis=y]")
    for k in (-4, -1, 2, 4):
        I.set(dx0 + k, dy0 - 0, dz0 + 1, "white_carpet", keep=True)


def stage4_secrets(I):
    cx, fy, cz, r = DOME
    # моб — в центре тёмного купола, над головой свод (тень)
    I.mob_spawn(cx, fy + 1, cz)
    # 1) потайной люк под стеллажом обсерватории -> шахта в рог -> карниз под рогом
    tx, tz = TOWER
    b = I._tbase
    hx, hz = tx - 1, tz + 1
    I.set(hx, b, hz, "spruce_trapdoor[facing=north,half=top,open=false]")
    bot = b - 1
    while I.has(hx, bot - 1, hz) and bot > b - 30:
        bot -= 1
    depth = min(b - 4, bot + 3)
    for y in range(depth, b):
        I.set(hx, y, hz, "ladder[facing=south]")
        I.set(hx, y, hz - 1, "calcite", keep=True)
    # карниз
    for x in range(hx - 1, hx + 3):
        for z in range(hz, hz + 3):
            I.air(x, depth, z); I.air(x, depth + 1, z); I.air(x, depth + 2, z)
            I.set(x, depth - 1, z, "polished_tuff")
    # открыть окно наружу к выкусу (на юг-восток) вырезая до края
    for k in range(3, 12):
        for y in (depth, depth + 1):
            if I.has(hx + 1, y, hz + k):
                I.air(hx + 1, y, hz + k)
        I.set(hx + 1, depth - 1, hz + k, "polished_tuff", keep=True)
    I.set(hx + 2, depth, hz, "soul_campfire[lit=true,facing=west]")
    I.secret_spot(hx + 1, depth, hz + 1, "Подлунный карниз под рогом", holo_dy=1.0)
    # 2) за картиной в стене купола -> лестница вниз сквозь пол -> балкон на лезвии киля
    wx, wz = cx - r + 1, cz + 3     # западная стена изнутри
    for y in (fy + 1, fy + 2):
        I.air(wx - 1, y, wz); I.air(wx, y, wz)
    I.summon("painting", wx + 0.5, fy + 1.5, wz + 0.5, '{variant:"minecraft:graham",facing:3b}')
    sx = wx - 2
    I.air(sx, fy + 1, wz); I.air(sx, fy + 2, wz)
    by = fy - 10
    for yy in range(by, fy + 1):
        I.air(sx, yy, wz)
        I.set(sx + 1, yy, wz, "deepslate_bricks") if yy < fy + 1 else None
        I.set(sx, yy, wz, "ladder[facing=west]")
    I.set(sx + 1, fy + 1, wz, None)
    # балкон: ниша, выходящая наружу на запад сквозь склон киля
    for x in range(sx - 14, sx + 1):
        for z in range(wz - 1, wz + 2):
            if x >= sx - 3 or I.has(x, by, z) or I.has(x, by + 1, z):
                for yy in (by, by + 1, by + 2):
                    if not (x == sx and z == wz):
                        I.air(x, yy, z)
                I.set(x, by - 1, z, "polished_blackstone")
    I.set(sx - 2, by, wz - 1, "crying_obsidian")
    I.secret_spot(sx - 2, by, wz, "Гнездо фантома в лезвии серпа", holo_dy=1.0)


def stage5_extra(I):
    # каменная луна с кратерами
    mx, my, mz = MOON
    for x in range(-6, 7):
        for y in range(-6, 7):
            for z in range(-6, 7):
                d = math.sqrt(x * x + y * y + z * z)
                if d <= 6.2:
                    crater = math.hypot(x - 3, y - 2) < 2 and z < -3 or math.hypot(y + 2, z - 1) < 1.6 and x > 4
                    b = "white_concrete" if d < 5.2 else ("light_gray_concrete" if crater else "end_stone")
                    if d > 5.2 and not crater and _h(x, y, z, 5) == 0:
                        b = "diorite"
                    I.set(mx + x, my + y, mz + z, b)
    # звёзды: стержни Края с облачками
    stars = [(-40, 30, -30), (-52, 26, 18), (40, 40, 40), (-20, 44, 44), (50, 22, -40), (-60, 38, -6),
             (12, 48, -50), (55, 34, 12), (-35, 52, -45), (30, 28, 58)]
    for (x, y, z) in stars:
        I.set(x, y, z, "end_rod[facing=up]")
        I.set(x, y - 1, z, "white_stained_glass")
        I.set(x + 1, y - 1, z, "end_rod[facing=east]")
        I.set(x - 1, y - 1, z, "end_rod[facing=west]")
    # облака-подушки (сон) под островом
    clouds = [(-30, -20, 20, 7), (25, -26, -30, 6), (-10, -34, -28, 5), (35, -15, 35, 5)]
    for (x, y, z, rr) in clouds:
        for i in range(-rr, rr + 1):
            for j in range(-rr // 2, rr // 2 + 1):
                if (i / rr) ** 2 + (j / (rr / 2)) ** 2 <= 1:
                    I.set(x + i, y, z + j, "white_wool")
                    if abs(i) < rr - 2 and abs(j) < rr // 2:
                        I.set(x + i, y + 1, z + j, "white_wool")
    # обсидиановые шипы-слёзы под лезвием
    for (x, z, L) in ((-20, 5, 9), (-12, -10, 7), (-25, -2, 6), (-4, 22, 6), (6, -27, 5), (-18, 20, 8)):
        b = None
        for y in range(-46, 3):
            if I.has(x, y, z):
                b = y; break
        if b is None:
            continue
        for k in range(1, L + 1):
            I.set(x, b - k, z, "obsidian" if k < L - 1 else "crying_obsidian")
            if k < L // 2:
                I.set(x + 1, b - k, z, "blackstone")
    # два серпика-спутника
    for (ox, oy, oz, rr, flip) in ((-50, -4, -40, 6, 1), (48, 6, 30, 5, -1)):
        for x in range(-rr, rr + 1):
            for z in range(-rr, rr + 1):
                if math.hypot(x, z) <= rr and math.hypot(x - 3 * flip, z) > rr * 0.7:
                    I.set(ox + x, oy, oz + z, "grass_block")
                    dep = int((rr - math.hypot(x, z)) * 1.4) + 1
                    for k in range(1, dep + 1):
                        I.set(ox + x, oy - k, oz + z, "deepslate" if k > 1 else "dirt")
        I.set(ox - 2 * flip, oy + 1, oz, "closed_eyeblossom")
        I.set(ox - 3 * flip, oy + 1, oz + 1, "open_eyeblossom")
    # низ «лезвия-киля»: сланцевые сталактиты разной длины, паутина, редкие огоньки душ; камешки вокруг
    I.underside(rock=("deepslate", "tuff", "cobbled_deepslate"), wall="cobbled_deepslate_wall",
                tip="pointed_dripstone[vertical_direction=down,thickness=tip]", hang=("hanging_roots", "cobweb"),
                light=None, density=0.05, maxlen=6, seed=36)
    I.pebbles(14, ("deepslate", "tuff", "blackstone", "cobbled_deepslate"), rmin=40, rmax=64, seed=36)
