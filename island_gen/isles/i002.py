"""Остров 2 — Пеструшкино гнездо. Остров — гигантское гнездо из переплетённых прутьев и соломы, а снизу
его держит Великое Яйцо (кремовая скорлупа в крапинку, внутри — пещера с золотым желтком). В чаше гнезда —
курятник-терем на сваях с соломенной крышей, мельница-ветряк, пшеничное поле с канавой, загон-курятник
с кормушками и петушиный флюгер в центре."""
import math

NAME = "Пеструшкино гнездо"
BRIDGE = dict(deck="hay_block", slab="birch_slab[type=bottom]", edge="stripped_oak_wood",
              rail="birch_fence", post="oak_wood", light="ochre_froglight")

R_OUT = 33
EGG_C = -14  # центр Великого Яйца по y


def rim_h(r, ang):
    """Высота борта гнезда; у осей мостов — пологие проходы."""
    da = min(abs(((ang + 45) % 90) - 45), 90)
    gap = da < 7
    if r < 24:
        return 0
    if gap:
        return 0 if r < 31 else -1
    if r < 28:
        return round((r - 24) * 1.6)
    if r < 31:
        return 6
    return round(6 - (r - 31) * 1.8)


def twig(x, y, z, ang):
    """Плетёнка борта: прутья чередуются по направлению и породе."""
    k = (int(ang / 9) + y) % 6
    ax = "x" if (y + int(ang / 9)) % 2 else "z"
    return (f"stripped_oak_log[axis={ax}]", f"oak_log[axis={ax}]", "hay_block[axis=y]",
            f"dark_oak_log[axis={ax}]", f"spruce_log[axis={ax}]", "hay_block[axis=y]")[k]


def egg_inside(x, y, z, s=1.0):
    rr = math.hypot(x, z) / (24 * s)
    dy = (y - EGG_C) / ((16 if y >= EGG_C else 32) * s)
    return rr * rr + dy * dy <= 1


def stage1_island(I):
    n1 = I.noise(1, 0.05, 0.14)
    for x in range(-36, 37):
        for z in range(-36, 37):
            r = math.hypot(x, z) + 1.2 * n1(x, z)
            if r > R_OUT + 1:
                continue
            ang = math.degrees(math.atan2(z, x)) % 360
            t = rim_h(r, ang)
            bot = -7 if r < 28 else -3 - round((r - 28) * 0.4)
            for y in range(bot, t + 1):
                dep = t - y
                if r >= 24 and rim_h(r, ang) > 0:
                    b = twig(x, y, z, ang)
                elif dep == 0:
                    b = "grass_block"
                elif dep < 3:
                    b = "dirt"
                elif y > -5:
                    b = "rooted_dirt" if (x + z) % 5 == 0 else "packed_mud"
                else:
                    b = twig(x, y, z, ang)       # прутья в основании гнезда видны снизу
                I.set(x, y, z, b)
    # Великое Яйцо
    for x in range(-25, 26):
        for z in range(-25, 26):
            for y in range(-47, -2):
                if egg_inside(x, y, z) and not I.has(x, y, z):
                    q = (x * 73 + y * 31 + z * 19) % 23
                    b = "brown_terracotta" if q == 0 else ("calcite" if q in (3, 7, 11) else "white_terracotta")
                    I.set(x, y, z, b)
    # пещера внутри
    for x in range(-20, 21):
        for z in range(-20, 21):
            for y in range(-40, -8):
                if egg_inside(x, y, z, 0.8):
                    I.air(x, y, z)
    # желток
    for x in range(-20, 21):
        for z in range(-20, 21):
            for y in range(-40, -29):
                if egg_inside(x, y, z, 0.8):
                    I.set(x, y, z, "honeycomb_block" if y == -30 and (x * x + z * z) % 7 else "yellow_concrete")
    I.set_biome("plains")


def stage2_buildings(I):
    # ---- курятник-терем на сваях ----
    x1, x2, z1, z2 = -18, -11, -16, -10
    for x in (x1, x2):
        for z in (z1, z2):
            I.box(x, 1, z, x, 2, z, "stripped_dark_oak_log[axis=y]")
    I.box(x1, 3, z1, x2, 3, z2, "oak_planks")
    for y in range(4, 7):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                if x in (x1, x2) or z in (z1, z2):
                    corner = x in (x1, x2) and z in (z1, z2)
                    I.set(x, y, z, "stripped_dark_oak_log[axis=y]" if corner else ("white_terracotta" if y == 5 else "red_terracotta"))
    # окошки и лаз для кур с пандусом
    for x in (-16, -13):
        I.set(x, 5, z2, "glass_pane"); I.set(x, 5, z1, "glass_pane")
    I.air(-14, 4, z2); I.air(-15, 4, z2)
    I.set(-15, 4, z2, "oak_door[facing=south,half=lower,hinge=left]"); I.set(-15, 5, z2, "oak_door[facing=south,half=upper,hinge=left]")
    I.air(-14, 5, z2); I.set(-14, 5, z2, "red_terracotta")
    for k in range(3):
        I.set(-15, 3 - k, z2 + 1 + k, "oak_slab[type=bottom]" if k % 2 else "oak_stairs[facing=north]")
        I.set(-14, 3 - k, z2 + 1 + k, "oak_slab[type=bottom]" if k % 2 else "oak_stairs[facing=north]")
    # насесты и гнёзда внутри
    for x in range(-17, -11):
        I.set(x, 4, -15, "hay_block[axis=x]" if x % 2 else "barrel[facing=up]")
    I.box(-17, 5, -12, -12, 5, -12, "birch_fence")
    I.set(-12, 4, -11, "composter")
    # соломенная крыша (по оси X)
    for k in range(5):
        for x in range(x1 - 1, x2 + 2):
            z_a, z_b = z1 - 1 + k, z2 + 1 - k
            if z_a > z_b:
                break
            I.set(x, 7 + k, z_a, "hay_block[axis=x]")
            I.set(x, 7 + k, z_b, "hay_block[axis=x]")
            if z_a == z_b or z_a + 1 == z_b:
                I.set(x, 8 + k, z_a, "hay_block[axis=x]")
    for k in range(4):
        for z in range(z1 + k, z2 - k + 1):
            I.set(x1, 7 + k, z, "white_terracotta"); I.set(x2, 7 + k, z, "white_terracotta")
    I.set(-15, 9, z2 - 3, "lantern[hanging=true]")
    # резной конёк-петушок на фронтоне
    I.set(x1 - 1, 11, -13, "red_wool"); I.set(x2 + 1, 11, -13, "red_wool")

    # ---- мельница-ветряк ----
    mx, mz = 15, -13
    for y in range(0, 15):
        r = 3.6 - y * 0.08
        b = "cobblestone" if y < 4 else ("white_terracotta" if y % 4 else "stripped_birch_wood")
        I.disk(mx, y, mz, r, b, hollow=y > 0)
    I.disk(mx, 0, mz, 3.0, "spruce_planks")
    for k in range(5):
        I.disk(mx, 15 + k, mz, 3.6 - k * 0.8, "dark_oak_planks" if k % 2 else "spruce_planks", hollow=k < 3)
    I.disk(mx, 15, mz, 2.4, "spruce_planks")
    I.set(mx, 1, mz + 3, None); I.set(mx, 2, mz + 3, None)
    I.set(mx, 1, mz + 3, "spruce_door[facing=south,half=lower,hinge=right]")
    I.set(mx, 2, mz + 3, "spruce_door[facing=south,half=upper,hinge=right]")
    for y in range(1, 15):
        I.set(mx, y, mz - 2, "ladder[facing=south]")
    I.air(mx, 15, mz - 2)
    for x in (mx - 1, mx + 1):
        for y in (6, 10):
            pass
    I.set(mx - 3, 8, mz, "glass_pane"); I.set(mx + 3, 8, mz, "glass_pane")
    # жернова и мешки
    I.set(mx + 1, 1, mz, "grindstone[face=floor,facing=north]")
    I.set(mx - 1, 1, mz + 1, "hay_block[axis=y]"); I.set(mx - 2, 1, mz, "barrel[facing=up]")
    # ось и крылья на северной стороне (к краю острова не выступают)
    hub = (mx, 13, mz + 4)
    I.set(mx, 13, mz + 3, "stripped_spruce_log[axis=z]"); I.set(*hub, "stripped_spruce_log[axis=z]")
    for k in range(1, 8):
        for (dx, dy) in ((k, k), (-k, -k), (k, -k), (-k, k)):
            x, y = hub[0] + dx, hub[1] + dy
            if y < 2:
                continue
            I.set(x, y, hub[2], "spruce_fence")
            if k >= 3:
                sx = 1 if dx > 0 else -1
                I.set(x - sx, y, hub[2], "white_wool")
    # погреб под мельницей и тайный ход к яйцу
    I.box(12, -5, -16, 18, -5, -10, "spruce_planks")
    I.clear(12, -4, -16, 18, -2, -10)
    I.box(12, -1, -16, 18, -1, -10, "spruce_planks")
    I.disk(mx, 0, mz, 3.0, "spruce_planks")
    for y in range(-4, 1):
        I.set(mx + 2, y, mz - 1, "ladder[facing=west]")
    I.set(mx + 3, -4, mz - 1, "stone")
    for (x, z) in ((12, -16), (13, -16), (12, -15), (18, -16), (18, -10)):
        I.set(x, -4, z, "barrel[facing=up]")
    I.set(17, -4, -16, "hay_block[axis=y]"); I.set(17, -3, -16, "hay_block[axis=y]")
    I.set(15, -2, -13, "lantern[hanging=true]")
    for k in range(7):
        x = 11 - k
        I.clear(x, -5 - k, -11, x, -3 - k, -11)
        I.set(x, -6 - k, -11, "spruce_stairs[facing=east]")
        I.set(x, -2 - k, -11, "spruce_planks", keep=True)

    # ---- пшеничное поле с оросительной канавой ----
    for x in range(3, 15):
        for z in range(5, 16):
            if z == 10:
                I.set(x, 0, z, "water")
            else:
                I.set(x, 0, z, "farmland[moisture=7]")
                I.set(x, 1, z, "wheat[age=7]" if (x + z) % 5 else "wheat[age=5]")
    for x in range(2, 16):
        for z in (4, 16):
            I.set(x, 1, z, "oak_fence")
    for z in range(4, 17):
        for x in (2, 15):
            I.set(x, 1, z, "oak_fence")
    I.air(2, 1, 10); I.set(2, 1, 10, "oak_fence_gate[facing=west]")
    # пугало
    I.set(11, 1, 7, "oak_fence"); I.set(11, 2, 7, "hay_block[axis=y]"); I.set(11, 3, 7, "carved_pumpkin[facing=south]")
    I.set(10, 2, 7, "oak_fence"); I.set(12, 2, 7, "oak_fence"); I.set(11, 4, 7, "brown_carpet")

    # ---- загон-курятник ----
    px, pz = -12, 11
    for x in range(px - 8, px + 9):
        for z in range(pz - 8, pz + 9):
            d = math.hypot(x - px, z - pz)
            if 6.5 <= d < 7.5:
                I.set(x, 1, z, "birch_fence")
            elif d < 6.5 and (x * 5 + z * 3) % 7 == 0:
                I.set(x, 0, z, "coarse_dirt")
    I.set(px + 7, 1, pz, "birch_fence_gate[facing=east]")
    I.box(px - 3, 1, pz - 4, px + 1, 1, pz - 4, "spruce_slab[type=bottom]")   # кормушка-корыто
    I.set(px + 3, 1, pz + 3, "water_cauldron[level=3]")
    for (x, z) in ((px - 4, pz + 2), (px - 3, pz + 4)):
        I.set(x, 1, z, "hay_block[axis=y]")
    # навес-насест в загоне
    for (x, z) in ((px - 5, pz - 2), (px - 5, pz + 1)):
        I.box(x, 1, z, x, 3, z, "birch_fence")
    I.box(px - 6, 4, pz - 3, px - 4, 4, pz + 2, "birch_slab[type=bottom]")

    # ---- петушиный флюгер в центре ----
    I.box(-1, 1, -1, 1, 1, 1, "smooth_stone")
    I.set(0, 1, 0, "chiseled_stone_bricks")
    for y in range(2, 10):
        I.set(0, y, 0, "stripped_dark_oak_log[axis=y]" if y < 6 else "lightning_rod[facing=up]" if y == 9 else "iron_bars")
    for (dx, dy, dz, b) in ((0, 10, 0, "red_wool"), (1, 10, 0, "red_wool"), (-1, 10, 0, "orange_wool"),
                             (1, 11, 0, "red_wool"), (2, 11, 0, "yellow_wool"), (-2, 10, 0, "orange_wool"),
                             (-2, 11, 0, "green_wool"), (-3, 11, 0, "black_wool"), (1, 12, 0, "red_concrete")):
        I.set(dx, dy, dz, b)
    for (dx, dz) in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        I.set(dx, 1, dz, "birch_slab[type=bottom]")


def stage3_decor(I):
    r = I.rnd
    for x in range(-30, 31):
        for z in range(-30, 31):
            if I.get(x, 0, z) != "grass_block" or I.has(x, 1, z):
                continue
            q = r.random()
            if q < 0.18:
                I.set(x, 1, z, "short_grass")
            elif q < 0.22:
                I.set(x, 1, z, ("dandelion", "oxeye_daisy", "cornflower", "poppy")[int(q * 1000) % 4])
            elif q < 0.235:
                I.set(x, 1, z, "pink_petals[flower_amount=3,facing=north]")
    # подсолнухи вдоль поля
    for x in range(3, 15, 2):
        I.set(x, 1, 3, "sunflower[half=lower]"); I.set(x, 2, 3, "sunflower[half=upper]")
    # птичьи яйца-«булыжники» по краю чаши, крупные перья на борту
    for (x, z) in ((5, -20), (-6, 21), (20, 4), (-21, -2), (12, 19), (-3, -22)):
        t = I.top(x, z)
        if t is not None:
            I.set(x, t + 1, z, "turtle_egg[eggs=3,hatch=0]" if (x + z) % 2 else "sniffer_egg[hatch=0]")
    for a in range(0, 360, 23):
        rr = 30
        x, z = round(rr * math.cos(math.radians(a))), round(rr * math.sin(math.radians(a)))
        t = I.top(x, z)
        if t is not None and t >= 3:
            I.set(x, t + 1, z, "white_wool" if a % 2 else "white_carpet")
            if a % 3 == 0:
                I.set(x, t + 2, z, "white_wool")
    # фонари-скворечники на столбиках
    for (x, z) in ((-5, -6), (6, -5), (-6, 5), (17, 0), (-2, 18)):
        I.set(x, 1, z, "birch_fence"); I.set(x, 2, z, "birch_fence")
        I.set(x, 3, z, "birch_planks"); I.set(x, 4, z, "birch_slab[type=bottom]")
        I.set(x, 3, z + 1, "lantern[hanging=false]") if False else I.set(x, 2, z + 1, "lantern[hanging=true]") if False else None
        I.set(x + 1, 3, z, "oak_trapdoor[facing=east,half=top,open=true]")
    # мешки зерна и горшки у мельницы
    for (x, z) in ((19, -9), (20, -10), (11, -9)):
        I.set(x, 1, z, "decorated_pot[facing=north]")
    I.set(19, 1, -11, "hay_block[axis=x]"); I.set(20, 1, -11, "hay_block[axis=x]"); I.set(19, 2, -11, "hay_block[axis=z]")
    # огоньки внутри яйца
    for (x, y, z) in ((15, -20, 4), (-14, -18, -6), (5, -26, -16), (-8, -24, 15), (0, -12, 12), (16, -28, -6)):
        while I.has(x, y, z) and abs(x) + abs(z) > 0:
            x += -1 if x > 0 else (1 if x < 0 else 0)
            z += -1 if z > 0 else (1 if z < 0 else 0)
        nx, nz = x + (1 if x > 0 else -1), z + (1 if z > 0 else -1)
        I.set(nx, y, nz, "ochre_froglight")
    # перья-свисающие корни под гнездом
    for a in range(0, 360, 11):
        x, z = round(29 * math.cos(math.radians(a))), round(29 * math.sin(math.radians(a)))
        b = min((y for y in range(-20, 8) if I.has(x, y, z)), default=None)
        if b is not None:
            for k in range(1, 3 + (a % 4)):
                I.set(x, b - k, z, "mangrove_roots")


def stage4_secrets(I):
    # Табличка 1 — в оросительной канаве под мостком
    I.set(8, 1, 9, "oak_slab[type=bottom]"); I.set(8, 1, 10, "oak_slab[type=bottom]"); I.set(8, 1, 11, "oak_slab[type=bottom]")
    I.secret_sign(8, 0, 10, "oak_wall_sign[facing=south,waterlogged=true]", "Цып-цып!")
    # Табличка 2 — в конце лаза сквозь плетёный борт гнезда, вход за кустами пионов
    a = math.radians(150)
    cells = []
    for k in range(0, 50):
        rr = 25 + k * 0.1
        c = (round(rr * math.cos(a)), round(rr * math.sin(a)))
        if c not in cells:
            cells.append(c)
    for (x, z) in cells:
        I.clear(x, 1, z, x, 2, z)
        I.set(x, 0, z, "hay_block[axis=y]")
    ex, ez = cells[-1]
    I.secret_sign(ex, 1, ez, "birch_wall_sign[facing=east]", "Тут несутся")
    fx, fz = cells[0]
    I.set(fx + 1, 1, fz, "peony[half=lower]"); I.set(fx + 1, 2, fz, "peony[half=upper]")
    I.set(fx + 1, 1, fz - 1, "rose_bush[half=lower]"); I.set(fx + 1, 2, fz - 1, "rose_bush[half=upper]")
    I.set(fx + 1, 1, fz + 1, "lilac[half=lower]"); I.set(fx + 1, 2, fz + 1, "lilac[half=upper]")
    # Сундук 1 — внутри стога под курятником, лаз со стороны борта
    sx, sz = -15, -13
    for x in range(sx - 1, sx + 2):
        for z in range(sz - 1, sz + 2):
            I.box(x, 1, z, x, 2, z, "hay_block[axis=y]")
    I.air(sx, 2, sz); I.air(sx, 1, sz - 1); I.air(sx, 2, sz - 1)
    I.secret_chest(sx, 1, sz, "north", [("egg", 16, "Яйца Пеструшки"), ("feather", 8, "Петушиное перо"),
                                        ("wheat_seeds", 32)])
    # Сундук 2 — под шатром мельницы, у оси крыльев
    I.secret_chest(15, 16, -12, "south", [("bread", 6, "Каравай с мельницы"), ("hay_block", 4), ("golden_carrot", 2, "Корм для Рябы")])
    I.air(15, 17, -12)
    # Место — внутри Великого Яйца: балкон над желтком, ход из погреба мельницы
    I.box(2, -13, -13, 4, -13, -9, "spruce_planks")
    I.box(5, -13, -13, 5, -13, -9, "spruce_planks")
    for z in range(-13, -8):
        I.set(1, -12, z, "spruce_fence")
    for x in range(1, 5):
        I.set(x, -12, -14, "spruce_fence"); I.set(x, -12, -8, "spruce_fence")
    I.set(1, -11, -11, "spruce_fence"); I.set(1, -10, -11, "lantern")
    # трещина-окно в скорлупе
    for y in range(-20, -15):
        for z in (-23, -22, -21, -20, -19):
            if abs(y + 18) + abs(z + 21) <= 2:
                I.air(-2 + (y % 2), y, z) if False else None
    for (x, y, z) in ((0, -18, -20), (0, -17, -21), (1, -18, -21), (0, -19, -21), (1, -17, -22), (0, -18, -22), (1, -19, -22), (0, -16, -22), (1, -18, -23), (0, -17, -23), (0, -18, -24)):
        I.air(x, y, z)
    I.secret_spot(3, -12, -11, "Скорлупа изнутри: золотой желток", holo_dy=1.3)
    # Курица — в загоне
    I.mob_spawn(-12, 1, 11)


def stage5_extra(I):
    # маленькие яйца-спутники, одно треснувшее с цыплёнком
    for (cx, cy, cz, s) in ((44, -6, 30, 4), (-46, 4, -28, 3), (36, 12, -44, 2.5), (-38, -18, 42, 3.5)):
        for x in range(-6, 7):
            for z in range(-6, 7):
                for y in range(-12, 8):
                    rr = math.hypot(x, z) / s
                    dy = y / (s * (1.3 if y >= 0 else 1.7))
                    if rr * rr + dy * dy <= 1:
                        I.set(cx + x, cy + y, cz + z, "white_terracotta" if (x + y + z) % 5 else "brown_terracotta")
    # треснувшее яйцо: верхушка снята, внутри цыплёнок
    cx, cy, cz = 44, -6, 30
    I.clear(cx - 4, cy + 2, cz - 4, cx + 4, cy + 7, cz + 4)
    I.disk(cx, cy + 1, cz, 2.4, "yellow_wool")
    I.set(cx, cy + 2, cz, "yellow_wool"); I.set(cx, cy + 3, cz, "yellow_wool")
    I.set(cx + 1, cy + 3, cz, "orange_terracotta"); I.set(cx, cy + 4, cz, "yellow_wool")
    I.set(cx + 1, cy + 4, cz - 1, "black_wool"); I.set(cx + 1, cy + 4, cz + 1, "black_wool")
    # скорлупки вокруг
    for (x, y, z) in ((cx + 5, cy + 1, cz), (cx - 4, cy + 1, cz + 3)):
        I.set(x, y, z, "white_terracotta")
    # гнёздышко-спутник из прутьев
    for a in range(0, 360, 15):
        for rr in (3, 4):
            x, z = round(-30 + rr * math.cos(math.radians(a))), round(48 + rr * math.sin(math.radians(a)))
            I.set(x, 2, z, "stripped_oak_log[axis=x]" if a % 30 else "hay_block[axis=y]")
            if rr == 4:
                I.set(x, 3, z, "oak_log[axis=z]")
    I.disk(-30, 1, 48, 3.0, "hay_block[axis=y]")
    I.disk(-30, 0, 48, 2.0, "dark_oak_log[axis=y]")
    I.set(-30, 3, 48, "white_terracotta"); I.set(-29, 3, 48, "white_terracotta")
    # облака-пух
    for (x, y, z, a, b) in ((-50, -12, 10, 6, 4), (50, 8, -10, 8, 3), (0, -30, -52, 7, 4)):
        for dx in range(-a, a + 1):
            for dz in range(-b, b + 1):
                if (dx / a) ** 2 + (dz / b) ** 2 <= 1:
                    I.set(x + dx, y, z + dz, "white_wool")
                    if (dx / a) ** 2 + (dz / b) ** 2 <= 0.4:
                        I.set(x + dx, y + 1, z + dz, "white_wool")
    # «пёрышки» и соломинки, разлетевшиеся из гнезда (камешки по правилу дрейфа)
    I.pebbles(18, ("white_wool", "hay_block[axis=x]", "white_wool", "stripped_oak_log[axis=z]"), rmin=40, rmax=66, ymin=-20, ymax=24, seed=2)
