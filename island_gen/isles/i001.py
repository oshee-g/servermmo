"""Остров 1 — Нерестовые пороги. Вытянутый с запада на восток остров-склон: высокое плато с родником и
медвежьей горой, по склону вниз лестницей каменных порогов бежит холодная река, внизу — нерестовая яма
(логово лосося), рыбацкая коптильня, сушила для рыбы, медведь-рыболов на валуне и дуплистая ель."""
import math

NAME = "Нерестовые пороги"
BRIDGE = dict(deck="stripped_spruce_wood", slab="mossy_cobblestone_slab[type=bottom]", edge="mossy_stone_bricks",
              rail="mossy_cobblestone_wall", post="stripped_spruce_wood", light="shroomlight")

RX, RZ = 36, 25
SPRING = (-27, 8, 4.5)      # родник-исток: x, z, радиус
POOL = (22, 8, 6.2)         # нерестовая яма


def base(x):
    """Ступени рельефа без шума: плато -> склон порогов -> нижняя терраса -> склон -> восточный берег."""
    if x <= -24:
        return 15
    if x <= -13:
        return 15 - (x + 24)
    if x <= 8:
        return 4
    if x <= 12:
        return 4 - (x - 8)
    return 0


def zc(x):
    return round(7 + 3 * math.sin(x / 8))


def rw(x):
    return 2 if -6 <= x <= 3 else 1


def river_cells():
    for x in range(SPRING[0], POOL[0] + 1):
        for z in range(zc(x) - rw(x), zc(x) + rw(x) + 1):
            yield x, z


def near_water(x, z):
    if SPRING[0] <= x <= POOL[0] and abs(z - zc(x)) <= rw(x) + 2:
        return True
    if math.hypot(x - SPRING[0], z - SPRING[1]) <= SPRING[2] + 2.5:
        return True
    return math.hypot(x - POOL[0], z - POOL[1]) <= POOL[2] + 2.5


def mountain(x, z):
    return max(0.0, 9.5 - math.hypot(x + 26, z + 11) * 0.95)


def stage1_island(I):
    n1, n2, n3 = I.noise(1), I.noise(2, 0.08, 0.25), I.noise(3, 0.1, 0.3)

    def d_of(x, z):
        return (x / RX) ** 2 + (z / RZ) ** 2 + 0.16 * n1(x, z)

    def inside(x, z):
        return d_of(x, z) < 1

    def top_y(x, z):
        b = base(x)
        if near_water(x, z):
            return b
        t = b + round(n2(x, z) * 1.3) + round(mountain(x, z))
        d = d_of(x, z)
        if d > 0.8:
            t -= round((d - 0.8) * 22)
        return t

    def bottom_y(x, z):
        d = max(0.0, d_of(x, z))
        return -int(5 + 36 * (1 - d) ** 1.7 + 3 * n3(x, z))

    def layers(x, y, z, dep):
        m = mountain(x, z)
        if m > 3 and dep < 2:
            return "stone" if (x + y) % 3 else "andesite"
        if dep == 0:
            return "grass_block"
        if dep <= 2:
            return "coarse_dirt" if (x * 7 + z * 3) % 11 == 0 else "dirt"
        if y < -22:
            return "cobbled_deepslate" if (x + z) % 4 else "deepslate"
        if y % 9 == 0:
            return "tuff"
        if (y + 2) % 9 == 0 or (y + 3) % 9 == 0:
            return "andesite"
        return "stone"

    I.landmass(inside, top_y, bottom_y, layers)

    # --- река лестницей порогов ---
    for x, z in river_cells():
        s = base(x) - 1
        I.clear(x, s + 1, z, x, s + 12, z)
        I.box(x, s - 2, z, x, s, z, "water")
        I.set(x, s - 3, z, "gravel" if (x + z) % 3 else "clay")
    for x in range(SPRING[0], POOL[0]):
        s0, s1 = base(x) - 1, base(x + 1) - 1
        if s1 < s0:                                  # порог: каменная гряда поперёк русла
            for z in range(zc(x + 1) - rw(x + 1), zc(x + 1) + rw(x + 1) + 1):
                I.set(x + 1, s0, z, ("mossy_cobblestone", "cobblestone", "mossy_cobblestone_wall")[(x + z) % 3])
    # родник на плато
    sx, sz, sr = SPRING
    for x in range(-34, -23):
        for z in range(0, 16):
            if math.hypot(x - sx, z - sz) <= sr:
                I.clear(x, 15, z, x, 30, z)
                I.box(x, 11, z, x, 14, z, "water")
                I.set(x, 10, z, "mossy_cobblestone" if (x + z) % 2 else "gravel")
    # нерестовая яма
    px, pz, pr = POOL
    for x in range(14, 31):
        for z in range(0, 17):
            dd = math.hypot(x - px, z - pz)
            if dd <= pr:
                deep = -6 if dd < pr - 1.5 else -4
                I.clear(x, 0, z, x, 8, z)
                I.box(x, deep, z, x, -1, z, "water")
                I.set(x, deep - 1, z, ("gravel", "clay", "gravel", "sand")[(x * 3 + z) % 4])
                I.set(x, deep - 2, z, "stone")
    I.set_biome("taiga")
    I.set_biome("river", -28, -20, 0, 30, 20, 17)


def stage2_buildings(I):
    # ---- коптильня: каменный цоколь, еловый сруб, двускатная крыша, труба с дымом ----
    x1, x2, z1, z2 = -11, -4, -14, -8
    I.box(x1, 4, z1, x2, 4, z2, "cobblestone")
    I.box(x1 + 1, 4, z1 + 1, x2 - 1, 4, z2 - 1, "spruce_planks")
    for y in range(5, 9):
        for x in range(x1, x2 + 1):
            for z in (z1, z2):
                I.set(x, y, z, "spruce_log[axis=y]" if x in (x1, x2) else ("stripped_spruce_log[axis=x]" if y in (5, 8) else "spruce_planks"))
        for z in range(z1 + 1, z2):
            for x in (x1, x2):
                I.set(x, y, z, "stripped_spruce_log[axis=z]" if y in (5, 8) else "spruce_planks")
    I.clear(x1 + 1, 5, z1 + 1, x2 - 1, 8, z2 - 1)
    I.set(-7, 5, z2, "spruce_door[facing=south,half=lower,hinge=left]")
    I.set(-7, 6, z2, "spruce_door[facing=south,half=upper,hinge=left]")
    for wx in (-10, -5):
        I.set(wx, 6, z2, "spruce_trapdoor[facing=south,half=bottom,open=true]")
        I.set(wx, 6, z1, "spruce_trapdoor[facing=north,half=bottom,open=true]")
    # крыша по оси X
    for k in range(0, 5):
        for x in range(x1 - 1, x2 + 2):
            I.set(x, 9 + k, z1 - 1 + k, "dark_oak_stairs[facing=south]")
            I.set(x, 9 + k, z2 + 1 - k, "dark_oak_stairs[facing=north]")
        if z1 - 1 + k >= z2 + 1 - k:
            break
    for x in range(x1 - 1, x2 + 2):
        I.set(x, 12, -11, "dark_oak_slab[type=bottom]")
    for k in range(0, 3):
        for z in range(z1 + k, z2 - k + 1):
            I.set(x1, 9 + k, z, "spruce_planks"); I.set(x2, 9 + k, z, "spruce_planks")
    # труба (дым из кострища наверху)
    for y in range(5, 15):
        I.set(-5, y, -13, "stone_bricks" if y % 3 else "mossy_stone_bricks")
    I.set(-5, 15, -13, "campfire[lit=true,signal_fire=false,facing=north]")
    I.set(-5, 5, -12, "smoker[facing=south,lit=true]")
    I.set(-6, 5, -13, "smoker[facing=south,lit=true]")
    # внутри: жерди с рыбой, бочки, стол
    for x in range(-10, -6):
        I.set(x, 8, -12, "spruce_fence")
        I.set(x, 8, -10, "spruce_fence")
    I.set(-10, 5, -9, "barrel[facing=up]"); I.set(-10, 6, -9, "barrel[facing=up]")
    I.set(-9, 5, -9, "barrel[facing=north]")
    I.set(-8, 5, -11, "crafting_table")
    I.set(-10, 5, -13, "composter")
    I.set(-7, 8, -11, "lantern[hanging=true]")

    # ---- сушила для рыбы (вешала) у коптильни ----
    for zz, xx in ((-6, -14), (-3, -14)):
        for x in (xx, xx + 5):
            I.box(x, 5, zz, x, 7, zz, "spruce_fence")
        for x in range(xx, xx + 6):
            I.set(x, 8, zz, "stripped_spruce_log[axis=x]")
        for x in range(xx + 1, xx + 5):
            I.set(x, 7, zz, "iron_chain[axis=y]")

    # ---- пешеходный мостик через реку на оси x=0 ----
    for z in range(3, 12):
        for x in (-1, 0, 1):
            if I.get(x, 3, z) == "water" or I.get(x, 4, z) is None:
                I.set(x, 4, z, "spruce_slab[type=top]")
        for x in (-2, 2):
            I.set(x, 5, z, "spruce_fence")
    for x in (-2, 2):
        for z in (3, 11):
            I.set(x, 5, z, "stripped_spruce_log[axis=y]")
            I.set(x, 6, z, "lantern")

    # ---- рыболовная запруда-ловушка: частокол в русле на нижней террасе ----
    for z in range(zc(6) - 1, zc(6) + 2):
        if (6 + z) % 2 == 0:
            I.set(6, 2, z, "spruce_fence[waterlogged=true]")
            I.set(6, 1, z, "spruce_fence[waterlogged=true]")

    # ---- медведь-рыболов на валуне у порогов ----
    bx, bz = -16, 1
    I.ball(bx, 10, bz, 2.2, "mossy_cobblestone", squash=0.7)
    I.box(bx - 1, 11, bz - 1, bx + 1, 11, bz + 1, "mossy_cobblestone")
    I.box(bx - 1, 12, bz - 1, bx + 1, 15, bz, "brown_terracotta")          # туловище
    I.box(bx - 1, 12, bz - 1, bx - 1, 13, bz - 1, "brown_wool")             # лапы
    I.box(bx + 1, 12, bz - 1, bx + 1, 13, bz - 1, "brown_wool")
    I.box(bx - 1, 16, bz - 1, bx + 1, 17, bz + 1, "brown_terracotta")       # голова
    I.set(bx, 16, bz + 2, "light_gray_terracotta")                          # морда
    I.set(bx, 15, bz + 2, "red_terracotta")                                 # лосось в пасти
    I.set(bx + 1, 15, bz + 2, "pink_terracotta"); I.set(bx - 1, 15, bz + 2, "pink_terracotta")
    I.set(bx - 1, 18, bz, "brown_wool"); I.set(bx + 1, 18, bz, "brown_wool")   # уши
    I.set(bx - 1, 17, bz + 2, "black_concrete"); I.set(bx + 1, 17, bz + 2, "black_concrete")
    I.set(bx - 2, 14, bz + 1, "brown_wool"); I.set(bx + 2, 14, bz + 1, "brown_wool")   # передние лапы вперёд

    # ---- вышка рыбнадзора у родника ----
    tx, tz = -30, -1
    for dx in (0, 3):
        for dz in (0, 3):
            I.box(tx + dx, 16, tz + dz, tx + dx, 22, tz + dz, "spruce_log[axis=y]")
    I.box(tx - 1, 23, tz - 1, tx + 4, 23, tz + 4, "spruce_planks")
    for x in range(tx - 1, tx + 5):
        for z in range(tz - 1, tz + 5):
            if x in (tx - 1, tx + 4) or z in (tz - 1, tz + 4):
                I.set(x, 24, z, "spruce_fence")
    for y in range(16, 23):
        I.set(tx + 1, y, tz - 1, "ladder[facing=north]")
    I.air(tx + 1, 24, tz - 1)
    I.set(tx + 1, 23, tz - 1, "spruce_trapdoor[facing=south,half=top]")
    for dx in (0, 3):
        for dz in (0, 3):
            I.set(tx + dx, 25, tz + dz, "spruce_fence"); I.set(tx + dx, 26, tz + dz, "spruce_fence")
    for x in range(tx - 1, tx + 5):
        for z in range(tz - 1, tz + 5):
            I.set(x, 27, z, "spruce_slab[type=bottom]")
    I.set(tx + 1, 28, tz + 1, "spruce_slab[type=bottom]"); I.set(tx + 2, 28, tz + 2, "spruce_slab[type=bottom]")
    I.set(tx + 1, 28, tz + 2, "spruce_slab[type=bottom]"); I.set(tx + 2, 28, tz + 1, "spruce_slab[type=bottom]")
    I.set(tx + 2, 26, tz + 2, "lantern[hanging=true]")

    # ---- каменная тропа вдоль склона порогов ----
    for x in range(-27, 14):
        z = -3 + round(math.sin(x / 5))
        t = I.top(x, z)
        if t is not None and I.get(x, t, z) == "grass_block":
            I.set(x, t, z, "dirt_path" if x % 4 else "mossy_cobblestone")


def spruce(I, x, z, h, lean=0):
    """Ель нерестовых порогов: ярусы-юбки, верхушка-копьё, подстил из подзола."""
    t = I.top(x, z)
    if t is None:
        return
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if I.get(x + dx, t, z + dz) == "grass_block":
                I.set(x + dx, t, z + dz, "podzol")
    I.conifer(x, t + 1, z, "spruce_log", "spruce_leaves", height=h + 2, trunk=2 if h >= 10 else 1, seed=10 + x * 3 + z,
              snow=t >= 14)


def stage3_decor(I):
    for (x, z, h) in ((-33, -8, 9), (-21, -15, 11), (-18, 13, 8), (-31, 13, 7), (-4, -19, 10), (10, -14, 9),
                      (13, 18, 7), (-9, 17, 8), (28, -6, 8), (31, 15, 6), (-14, -19, 9), (2, -21, 6), (19, -12, 7)):
        spruce(I, x, z, h)
    # ягодники (медвежья еда), папоротники, валуны на берегах
    r = I.rnd
    for x in range(-35, 36):
        for z in range(-25, 26):
            t = I.top(x, z)
            if t is None or I.get(x, t, z) not in ("grass_block", "podzol") or I.has(x, t + 1, z):
                continue
            q = r.random()
            if q < 0.035:
                I.set(x, t + 1, z, "sweet_berry_bush[age=3]")
            elif q < 0.11:
                I.set(x, t + 1, z, "fern")
            elif q < 0.14:
                I.set(x, t + 1, z, "large_fern[half=lower]"); I.set(x, t + 2, z, "large_fern[half=upper]")
            elif q < 0.26:
                I.set(x, t + 1, z, "short_grass")
            elif q < 0.27:
                I.set(x, t + 1, z, "lily_of_the_valley")
    # снежные шапки на медвежьей горе
    for x in range(-36, -15):
        for z in range(-22, 0):
            t = I.top(x, z)
            if t is not None and t >= 21 and not I.has(x, t + 1, z):
                I.set(x, t + 1, z, "snow[layers=2]" if t >= 23 else "snow[layers=1]")
    # водоросли и камыш в яме и роднике
    for (x, z) in ((20, 6), (24, 10), (19, 10), (25, 6), (22, 12), (-28, 6), (-25, 9), (-29, 10)):
        t = I.top(x, z, ymax=14)
        if t is not None:
            for y in range(t + 1, t + 4):
                if I.get(x, y, z) == "water" and I.get(x, y + 1, z) == "water":
                    I.set(x, y, z, "kelp_plant")
            if I.get(x, t + 1, z) == "kelp_plant":
                yy = t + 1
                while I.get(x, yy + 1, z) == "kelp_plant":
                    yy += 1
                I.set(x, yy, z, "kelp")
    for (x, z) in ((18, 4), (27, 9), (16, 11), (23, 3)):
        t = I.top(x, z, ymax=-2)
        if t is not None and I.get(x, t + 1, z) == "water":
            I.set(x, t + 1, z, "seagrass")
    # валуны вдоль реки
    for (x, z) in ((-20, 2), (-8, 11), (5, 12), (11, 4), (15, 14), (-24, 12)):
        t = I.top(x, z)
        if t is not None:
            I.set(x, t + 1, z, "mossy_cobblestone"); I.set(x + 1, t + 1, z, "cobblestone_slab[type=bottom]")
    # лососи на сушилах (предметы-декор)
    for xx, zz in ((-14, -6), (-14, -3)):
        for x in range(xx + 1, xx + 5):
            I.summon("item_display", x + 0.5, 6.7, zz + 0.5,
                     '{item:{id:"minecraft:salmon",count:1},transformation:{left_rotation:[0f,0f,0.7071f,0.7071f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.7f,0.7f,0.7f]}}')
    # фонарь-«поплавок» на столбах у ямы: красно-белый буй
    for (x, z) in ((15, 1), (29, 14)):
        t = I.top(x, z)
        if t is not None:
            I.set(x, t + 1, z, "stripped_spruce_log[axis=y]"); I.set(x, t + 2, z, "red_wool")
            I.set(x, t + 3, z, "white_wool"); I.set(x, t + 4, z, "lantern")


def stage4_secrets(I):
    # Табличка — на дне родника, в подводной нише под каменным козырьком
    sx, sz = SPRING[0], SPRING[1] - 5
    I.box(sx, 11, sz, sx, 12, sz + 1, "water")
    I.box(sx - 1, 10, sz - 1, sx + 1, 10, sz + 1, "stone")
    I.set(sx - 1, 11, sz, "stone"); I.set(sx + 1, 11, sz, "stone"); I.set(sx - 1, 12, sz, "stone"); I.set(sx + 1, 12, sz, "stone")
    I.set(sx, 11, sz - 1, "stone"); I.set(sx, 12, sz - 1, "stone")
    I.set(sx, 13, sz, "mossy_cobblestone"); I.set(sx, 13, sz + 1, "mossy_cobblestone")
    I.set(sx, 11, sz, "spruce_wall_sign[facing=south,waterlogged=true]")
    I.secret_sign(sx, 11, sz, "spruce_wall_sign[facing=south,waterlogged=true]", "Исток помнит")

    # Сундук 1 — под полом коптильни, под люком
    I.air(-9, 4, -12)
    I.box(-9, 2, -12, -9, 3, -12, None)
    I.set(-9, 1, -12, "cobblestone"); I.set(-8, 1, -11, "cobblestone")
    I.air(-8, 3, -12)
    I.set(-8, 1, -12, "stone")
    I.set(-9, 4, -12, "spruce_trapdoor[facing=north,half=top,open=false]")
    I.secret_chest(-8, 2, -12, "west", [("salmon", 16, "Копчёный лосось"), ("campfire", 1, "Угли коптильни"),
                                        ("fishing_rod", 1, "Удочка старого коптильщика")])

    # Сундук 2 — на крошечном островке за цепочкой камней-ступенек от южного берега
    ex = 14
    ez = min(z for z in range(-30, 0) if I.has(ex, 0, z) or I.top(ex, z) is not None)
    ey = I.top(ex, ez)
    z = ez
    for k in range(5):
        z -= 2
        sx2 = ex + (k % 2)
        I.set(sx2, ey, z, "mossy_cobblestone")
        I.set(sx2, ey - 1, z, "cobblestone"); I.set(sx2, ey - 2, z, "cobblestone_wall")
    cz = z - 4
    for x in range(ex - 4, ex + 5):
        for zz in range(cz - 4, cz + 5):
            dd = math.hypot(x - ex, zz - cz)
            if dd <= 3.6:
                depth = int(5 - dd * 1.2)
                I.box(x, ey - 1 - depth, zz, x, ey - 1, zz, "stone")
                I.set(x, ey, zz, "grass_block" if dd > 1 else "podzol")
    # шалаш из лапника над бочкой
    I.set(ex, ey + 1, cz, "spruce_planks")
    I.secret_chest(ex, ey + 1, cz - 1, "south", [("salmon_bucket", 1, "Лосось на развод"), ("bone_meal", 8),
                                                ("sweet_berries", 12, "Медвежья ягода")], block="barrel")
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 0), (1, 0), (-1, -2), (1, -2), (0, -2)):
        I.set(ex + dx, ey + 1, cz + dz, "spruce_leaves")
        I.set(ex + dx, ey + 2, cz + dz, "spruce_leaves")
    I.set(ex, ey + 2, cz - 1, "spruce_leaves"); I.set(ex, ey + 2, cz, "spruce_leaves")
    I.set(ex, ey + 3, cz - 1, "spruce_leaves")

    # Место — дуплистая ель, внутри лестница вниз сквозь остров на балкон под днищем
    hx, hz = 6, -16
    for y in range(-12, 15):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx or dz) and y >= 4:
                    I.set(hx + dx, y, hz + dz, "spruce_wood" if y < 13 else "stripped_spruce_wood")
    I.disk(hx, 15, hz, 3.5, "spruce_leaves"); I.disk(hx, 16, hz, 2.5, "spruce_leaves"); I.disk(hx, 17, hz, 1.2, "spruce_leaves")
    I.set(hx, 14, hz, "spruce_wood")
    I.air(hx + 1, 5, hz); I.air(hx + 1, 6, hz)          # щель-дупло с востока
    for y in range(-12, 14):
        I.set(hx, y, hz, "ladder[facing=north]" if y <= 6 else None)
        if y <= 4:
            I.set(hx, y, hz + 1, "stone")
    z = hz - 1
    while z > hz - 30:
        I.clear(hx, -12, z, hx, -11, z)
        I.set(hx, -13, z, I.get(hx, -13, z) or "stripped_spruce_wood")
        if not I.has(hx, -10, z) and not I.has(hx, -14, z):
            break
        z -= 1
    for zz in (z - 1, z - 2):
        I.box(hx - 1, -13, zz, hx + 1, -13, zz, "stripped_spruce_wood")
    for zz in (z, z - 1, z - 2):
        I.set(hx - 2, -12, zz, "spruce_fence"); I.set(hx + 2, -12, zz, "spruce_fence")
    I.box(hx - 1, -12, z - 3, hx + 1, -12, z - 3, "spruce_fence")
    I.set(hx - 2, -11, z - 3, "spruce_fence"); I.set(hx - 2, -10, z - 3, "lantern")
    I.secret_spot(hx, -12, z - 2, "Балкон под корнями дуплистой ели", holo_dy=1.2)

    # Лосось — в нерестовой яме
    I.mob_spawn(POOL[0], -4, POOL[1])


def stage5_extra(I):
    # корни и каменные «сосульки» под днищем
    for (x, z, ln) in ((-22, -4, 9), (-6, 4, 12), (8, -4, 10), (-15, 10, 7), (18, 2, 8), (-28, -10, 6), (3, 12, 6)):
        b = min(y for y in range(-48, 20) if I.has(x, y, z))
        for k in range(1, ln):
            r = max(0.4, 1.6 * (1 - k / ln))
            I.disk(x, b - k, z, r, "stone" if k < ln // 2 else "cobblestone", keep=True)
        I.set(x, b - ln, z, "pointed_dripstone[vertical_direction=down,thickness=tip]")
    for x in range(-34, 35, 3):
        for z in range(-24, 25, 3):
            if I.rnd.random() < 0.3:
                ys = [y for y in range(-48, 20) if I.has(x, y, z)]
                if ys and not I.has(x, min(ys) - 1, z):
                    for k in range(1, 1 + I.rnd.randint(1, 3)):
                        I.set(x, min(ys) - k, z, "hanging_roots")
    # островок-«икринка» с маленьким прудом на севере
    cx, cz = -12, 38
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7):
            dd = math.hypot(x - cx, (z - cz) * 1.2)
            if dd <= 5.5:
                I.box(x, -2 - int(6 - dd), z, x, -2, z, "stone")
                I.set(x, -1, z, "grass_block")
    I.box(cx - 1, -2, cz - 1, cx + 1, -1, cz + 1, "water")
    I.set(cx + 3, 0, cz, "fern"); I.set(cx - 3, 0, cz + 1, "sweet_berry_bush[age=2]")
    # островок-валун с одинокой елью на западе
    for x in range(-52, -43):
        for z in range(-20, -11):
            dd = math.hypot(x + 48, z + 16)
            if dd <= 4:
                I.box(x, 6 - int(7 - dd * 1.5), z, x, 6, z, "andesite" if (x + z) % 2 else "stone")
                I.set(x, 7, z, "moss_block")
    for y in range(8, 14):
        I.set(-48, y, -16, "spruce_log[axis=y]")
    for y, r in ((11, 2.2), (12, 1.6), (13, 2.0), (14, 1.0), (15, 0.5)):
        I.disk(-48, y, -16, r, "spruce_leaves", keep=True)
    # облака
    for (x, y, z, a, b) in ((40, -10, -30, 7, 3), (-45, -16, 26, 9, 4), (46, 4, 30, 5, 3)):
        for dx in range(-a, a + 1):
            for dz in range(-b, b + 1):
                if (dx / a) ** 2 + (dz / b) ** 2 <= 1:
                    I.set(x + dx, y, z + dz, "white_wool")
                    if abs(dx) < a - 2 and abs(dz) < b - 1:
                        I.set(x + dx, y + 1, z + dz, "white_wool")
    # низ: срезаем отвесную «стену» в рваный конус (русло реки защищено), мшистые сталактиты, лианы с кромки
    I.taper(R=33, depth=40, keep=3, power=1.1, wobble=3, only={"stone", "andesite", "tuff", "dirt", "gravel"}, seed=1)
    I.underside(rock=("stone", "andesite", "mossy_cobblestone"), wall="mossy_cobblestone_wall", tip="hanging_roots",
                hang=("hanging_roots", "vine[east=false,north=true,south=false,up=false,west=false]"),
                light="sea_lantern", density=0.05, maxlen=7, edge_vines="vine", seed=1)
    I.pebbles(14, ("stone", "mossy_cobblestone", "andesite", "moss_block"), rmin=42, rmax=66, seed=1)
    I.prop_falling()
