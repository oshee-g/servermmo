"""Остров 19 — Иглобрюх. «Фугу-рёкан»: японская рыбацкая бухточка на скале из песчаника и туфа. Тёплая
бирюзовая лагуна, где плавают иглобрюхи, в воде стоят красные ворота-тории, на сваях над водой —
ресторанчик фугу с изогнутыми карнизами и бумажными фонарями, горбатый мостик, пагода-маяк, каменные
фонари-торо, сосны-бонсай, низкие сакуры, сад камней с граблёными волнами песка. Снизу скала разъедена
волнами: слоистые сталактиты с ракушечником и мёртвыми кораллами."""
import math

NAME = "Фугу-рёкан"
BRIDGE = dict(deck="bamboo_planks", slab="bamboo_slab[type=bottom]", edge="red_concrete",
              rail="bamboo_fence", post="stripped_cherry_log[axis=y]", light="pearlescent_froglight")

SURF = {}
R = 24.0                       # радиус шара-фугу
LAG = (2, 3)                   # центр лагуны
LAG_R = 8.8
LAG_BOT = -5
SHOP = (-11, 6)


def _s(x, z):
    return SURF.get((x, z), 0)


def stage1_island(I):
    I.set_biome("warm_ocean")
    I.set_biome("cherry_grove", -40, 0, -40, 40, 60, -10)
    edge, spots = I.noise(191, 0.06, 0.14), I.noise(192, 0.07, 0.15)
    cy = -3                                        # центр шара чуть ниже поверхности
    for x in range(-30, 31):
        for z in range(-30, 31):
            rr = R + 0.8 * edge(x, z)
            d = math.hypot(x, z)
            if d > rr:
                continue
            top = 1
            bot = round(cy - math.sqrt(max(0.0, rr * rr - d * d)))
            SURF[(x, z)] = top
            for y in range(bot, top + 1):
                dep = top - y
                shell = math.sqrt(d * d + (y - cy) ** 2) > rr - 1.6
                if dep == 0:
                    b = "grass_block"
                elif dep < 3:
                    b = "dirt" if dep == 1 else "sandstone"
                elif shell or y < -4:
                    if shell:
                        b = ("sandstone", "smooth_sandstone", "tuff", "sandstone", "calcite")[(y + round(spots(x, z) * 2)) % 5]
                    else:
                        b = "sandstone" if (x + y + z) % 3 else "smooth_sandstone"
                else:
                    b = "sandstone"
                I.set(x, y, z, b)
    # лагуна с песчаным дном
    lx, lz = LAG
    I.lag = set()
    for x in range(lx - 11, lx + 12):
        for z in range(lz - 11, lz + 12):
            d = math.hypot(x - lx, (z - lz) * 1.1) + 0.7 * edge(x * 2, z * 2)
            if d <= LAG_R:
                depth = LAG_BOT + round(2 * (d / LAG_R) ** 2)
                I.set(x, depth - 1, z, "sand")
                I.set(x, depth - 2, z, "sandstone")
                for y in range(depth, 1):
                    I.set(x, y, z, "water")
                for y in range(1, 20):
                    I.air(x, y, z)
                I.lag.add((x, z))
            elif d <= LAG_R + 2.2:
                I.set(x, 1, z, "sand"); I.set(x, 0, z, "sandstone")
    for (x, z) in list(I.lag):
        for y in range(LAG_BOT, 1):
            if I.get(x, y, z) == "water":
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not I.has(x + a, y, z + b):
                        I.set(x + a, y, z + b, "sandstone")


def _roof(I, x0, z0, x1, z1, y, mat_st, mat_full, eave_up="red_terracotta"):
    """Вальмовая крыша с загнутыми углами (уголки выше на 1)."""
    k = 0
    while x0 + k <= x1 - k and z0 + k <= z1 - k:
        for x in range(x0 + k, x1 - k + 1):
            I.set(x, y + k, z0 + k, f"{mat_st}[facing=south,half=bottom]")
            I.set(x, y + k, z1 - k, f"{mat_st}[facing=north,half=bottom]")
        for z in range(z0 + k + 1, z1 - k):
            I.set(x0 + k, y + k, z, f"{mat_st}[facing=east,half=bottom]")
            I.set(x1 - k, y + k, z, f"{mat_st}[facing=west,half=bottom]")
        k += 1
    I.box(x0 + k - 1, y + k - 1, z0 + k - 1, x1 - k + 1, y + k - 1, z1 - k + 1, mat_full)
    for (x, z) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        I.set(x, y + 1, z, eave_up)


def stage2_buildings(I):
    lx, lz = LAG
    # ---------- ресторанчик фугу на сваях, наполовину над водой ----------
    sx, sz = SHOP
    f = 3
    for (a, b) in ((-4, -3), (4, -3), (-4, 3), (4, 3), (0, -3), (0, 3)):
        x, z = sx + a, sz + b
        bot = min(y for y in range(LAG_BOT - 3, 3) if I.has(x, y, z) and I.get(x, y, z) != "water") if any(
            I.has(x, y, z) and I.get(x, y, z) != "water" for y in range(LAG_BOT - 3, 3)) else LAG_BOT - 1
        top_solid = max((y for y in range(LAG_BOT - 3, 3) if I.has(x, y, z) and I.get(x, y, z) != "water"), default=bot)
        for y in range(top_solid + 1, f):
            I.set(x, y, z, "stripped_cherry_log[axis=y]")
    I.box(sx - 4, f, sz - 3, sx + 4, f, sz + 3, "bamboo_planks")
    I.box(sx - 5, f, sz - 4, sx + 5, f, sz + 4, "bamboo_slab[type=top]", keep=True)            # энгава
    for x in range(sx - 4, sx + 5):
        for z in (sz - 3, sz + 3):
            post = x in (sx - 4, sx, sx + 4)
            for y in range(f + 1, f + 4):
                I.set(x, y, z, "stripped_cherry_log[axis=y]" if post else ("birch_planks" if y == f + 1 else "white_stained_glass_pane"))
    for z in range(sz - 2, sz + 3):
        for x in (sx - 4, sx + 4):
            for y in range(f + 1, f + 4):
                I.set(x, y, z, "birch_planks" if y == f + 1 else "white_stained_glass_pane")
    I.box(sx + 4, f + 1, sz - 1, sx + 4, f + 2, sz, None)                              # раздвижной проём
    I.box(sx - 4, f + 4, sz - 3, sx + 4, f + 4, sz + 3, "stripped_cherry_wood[axis=y]")
    _roof(I, sx - 6, sz - 5, sx + 6, sz + 5, f + 5, "polished_blackstone_brick_stairs", "polished_blackstone_bricks")
    # внутри: стойка повара, аквариум с рыбой, низкие столики и подушки
    I.box(sx - 3, f + 1, sz - 2, sx - 3, f + 1, sz + 2, "bamboo_mosaic")
    I.set(sx - 3, f + 2, sz - 2, "bamboo_mosaic_slab[type=bottom]")
    I.box(sx + 1, f + 1, sz - 2, sx + 3, f + 1, sz - 2, "glass")
    for (a, b) in ((0, 1), (2, 1)):
        I.set(sx + a, f + 1, sz + b, "bamboo_trapdoor[facing=north,half=top,open=false]")
        I.set(sx + a - 1, f + 1, sz + b, "red_carpet"); I.set(sx + a + 1, f + 1, sz + b, "red_carpet")
    I.set(sx - 2, f + 3, sz, "pearlescent_froglight")
    I.summon("item_frame", sx - 3.97 + 0.94, f + 2.5, sz + 0.5, '{Facing:5b,Item:{id:"minecraft:pufferfish",count:1}}')
    I.shop = (sx, sz, f)
    # норэн-занавес над входом
    I.set(sx + 5, f + 3, sz - 1, "red_wall_banner[facing=east]"); I.set(sx + 5, f + 3, sz, "white_wall_banner[facing=east]")

    # ---------- красные тории в воде ----------
    tx, tz = lx + 3, lz - 1
    for z in (tz - 3, tz + 3):
        bot = max(y for y in range(LAG_BOT - 3, 1) if I.has(tx, y, z) and I.get(tx, y, z) != "water")
        for y in range(bot + 1, 9):
            I.set(tx, y, z, "red_concrete")
    I.box(tx, 7, tz - 4, tx, 7, tz + 4, "red_concrete")
    I.box(tx, 9, tz - 5, tx, 9, tz + 5, "black_concrete")
    I.set(tx, 8, tz, "red_concrete")
    I.set(tx, 9, tz - 5, "black_concrete"); I.set(tx, 10, tz - 5, "polished_blackstone_slab[type=bottom]")
    I.set(tx, 10, tz + 5, "polished_blackstone_slab[type=bottom]")

    # ---------- горбатый мостик через лагуну ----------
    bz = lz + 6
    xs = sorted(x for (x, z) in I.lag if z == bz)
    if xs:
        a, b = xs[0] - 1, xs[-1] + 1
        n = b - a
        for i, x in enumerate(range(a, b + 1)):
            y = 1 + round(3 * math.sin(math.pi * i / n))
            I.set(x, y, bz, "cherry_planks"); I.set(x, y, bz + 1, "cherry_planks")
            I.set(x, y + 1, bz - 1, "red_concrete" if i % 3 == 0 else "cherry_fence")
            I.set(x, y + 1, bz + 2, "red_concrete" if i % 3 == 0 else "cherry_fence")
            for yy in range(y + 1, y + 3):
                for zz in (bz, bz + 1):
                    if I.get(x, yy, zz) not in (None,):
                        I.air(x, yy, zz)

    _pagoda(I)
    _pier(I)


def _pagoda(I):
    """Трёхъярусная пагода-маяк: каждый ярус уже, с загнутыми углами, на шпиле — фонарь-фугу."""
    px, pz = -3, -17
    t = _s(px, pz)
    I.box(px - 4, t + 1, pz - 4, px + 4, t + 1, pz + 4, "smooth_sandstone")
    y = t + 2
    for k, half in enumerate((3, 2, 1)):
        I.walls(px - half, y, pz - half, px + half, y + 2, pz + half, "stripped_cherry_wood[axis=y]" if k else "red_concrete")
        for (a, b) in ((-half, -half), (half, -half), (-half, half), (half, half)):
            I.box(px + a, y, pz + b, px + a, y + 2, pz + b, "red_concrete")
        if half > 1:
            I.box(px - half + 1, y, pz - half, px + half - 1, y + 2, pz - half, "white_stained_glass")
            I.box(px - half + 1, y + 1, pz + half, px + half - 1, y + 1, pz + half, "white_stained_glass")
        _roof(I, px - half - 2, pz - half - 2, px + half + 2, pz + half + 2, y + 3,
              "polished_blackstone_brick_stairs", "polished_blackstone_bricks")
        y += 3 + (half + 2) + 1 - half
    I.box(px, y, pz, px, y + 3, pz, "iron_chain[axis=y]")
    I.set(px, y + 4, pz, "gold_block")
    I.box(px + 3, t + 2, pz, px + 3, t + 3, pz, None)
    I.set(px, t + 2, pz, "ochre_froglight")


def _pier(I):
    """Бамбуковый причал в лагуну и плоскодонка у него."""
    lx, lz = LAG
    z = lz - 5
    xs = sorted(x for (x, zz) in I.lag if zz == z)
    if not xs:
        return
    for x in range(xs[0] - 1, xs[0] + 6):
        I.set(x, 1, z, "bamboo_planks"); I.set(x, 1, z - 1, "bamboo_slab[type=bottom]")
        if (x - xs[0]) % 3 == 0:
            I.set(x, 2, z - 1, "bamboo_fence")
            yb = max(y for y in range(LAG_BOT - 3, 1) if I.has(x, y, z + 1) and I.get(x, y, z + 1) != "water")                 if any(I.has(x, y, z + 1) and I.get(x, y, z + 1) != "water" for y in range(LAG_BOT - 3, 1)) else LAG_BOT - 2
            for y in range(yb + 1, 1):
                I.set(x, y, z + 1, "bamboo_block[axis=y]")
    bx = xs[0] + 3
    for k in range(-2, 3):
        I.set(bx + k, 1, z + 2, "cherry_slab[type=top]")
        if abs(k) < 2:
            I.set(bx + k, 2, z + 3, "cherry_trapdoor[facing=south,half=bottom,open=true]")
    I.set(bx, 2, z + 2, "bamboo_fence"); I.set(bx, 3, z + 2, "white_banner[rotation=4]")


def stage3_decor(I):
    lx, lz = LAG
    # бумажные фонари-тётин: белые «цилиндры» с красной полосой на цепях у энгавы
    sx, sz, f = I.shop
    for (x, y, z) in ((sx + 6, f + 3, sz + 4), (sx + 6, f + 3, sz - 4), (sx - 6, f + 3, sz + 4)):
        I.set(x, y + 1, z, "iron_chain[axis=y]")
        I.set(x, y, z, "white_wool")
        I.set(x, y - 1, z, "pearlescent_froglight")
        I.set(x, y - 2, z, "red_wool")
    # каменные фонари-торо у тропы
    for (x, z) in ((14, -10), (-4, -14), (16, 12), (-18, -6)):
        t = _s(x, z)
        I.set(x, t + 1, z, "stone_brick_wall"); I.set(x, t + 2, z, "chiseled_stone_bricks")
        I.set(x, t + 3, z, "sea_lantern")
        I.set(x, t + 4, z, "stone_brick_slab[type=bottom]")
    # сосны-бонсай: изогнутый ствол, плоские «облачка» кроны
    for (x, z, s) in ((-16, -14, 1), (18, -6, -1), (-6, 18, 1)):
        t = _s(x, z)
        trunk = [(0, 1, 0), (0, 2, 0), (s, 3, 0), (s, 4, 0), (2 * s, 5, 1), (s, 6, 1)]
        for (a, y, b) in trunk:
            I.set(x + a, t + y, z + b, "spruce_log[axis=y]")
        for (a, y, b, r) in ((2 * s, 6, 1, 2.4), (-s, 5, 0, 1.8), (s, 8, 1, 1.6)):
            I.disk(x + a, t + y, z + b, r, "spruce_leaves", keep=True)
        I.line(x + s, t + 4, z, x - 2 * s, t + 5, z, "spruce_log[axis=x]")
    # сад камней: граблёные волны песка вокруг валунов
    gx, gz = 10, -16
    for x in range(gx - 5, gx + 6):
        for z in range(gz - 4, gz + 5):
            if (x, z) in SURF:
                I.set(x, 1, z, "sand"); I.set(x, 0, z, "sandstone")
                if (round(math.hypot(x - gx - 1, z - gz)) % 2 == 0):
                    I.set(x, 1, z, "smooth_sandstone")
    I.set(gx + 1, 2, gz, "mossy_cobblestone"); I.set(gx + 1, 3, gz, "mossy_cobblestone_wall")
    I.set(gx - 3, 2, gz + 2, "cobblestone")
    # вишни, трава, цветы
    # сакуры по-японски: низкие, раскидистые «курганом», одна склонилась над лагуной; под ними — лепестки
    for i, (x, z, ln) in enumerate(((-20, 8, (1, 0)), (10, 18, (0, -1)), (20, 4, (-1, 0)), (-6, 12, (1, -1)))):
        t = _s(x, z)
        tips = I.organic_tree(x, t + 1, z, "cherry_log", "cherry_leaves", height=4, lean=ln, seed=190 + i,
                              root_floor=("moss_block", "grass_block"), crown=0.5)
        for a in range(-4, 5):
            for c in range(-4, 5):
                if (x + a, z + c) in SURF and not I.has(x + a, _s(x + a, z + c) + 1, z + c) and (a * 3 + c) % 3 == 0:
                    I.set(x + a, _s(x + a, z + c) + 1, z + c, "pink_petals[facing=north,flower_amount=4]")
    # бамбук куртинами (не стеной) и камни-ступени тропы из гладких плит
    for (x, z) in ((-18, -2), (-17, -3), (-19, -1), (22, -14), (23, -13), (21, -15), (22, -12)):
        t = _s(x, z)
        if (x, z) in SURF and not I.has(x, t + 1, z):
            for k in range(1, 5 + (x + z) % 3):
                I.set(x, t + k, z, "bamboo[age=1,leaves=large,stage=0]" if k > 3 else "bamboo[age=1,leaves=none,stage=0]")
    for i in range(14):
        x, z = round(-8 + i * 1.6), round(-14 + 2.2 * math.sin(i * 0.7))
        if (x, z) in SURF and not I.has(x, _s(x, z) + 1, z) and i % 2 == 0:
            I.set(x, _s(x, z) + 1, z, "smooth_stone_slab[type=bottom]")
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z) or (x, z) in I.lag:
            continue
        r = I.rnd.random()
        if I.get(x, t, z) == "grass_block":
            if r < 0.07:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.10:
                I.set(x, t + 1, z, "pink_petals[facing=south,flower_amount=3]")
    # кораллы, морская трава и огурцы на дне тёплой лагуны
    corals = ("brain_coral", "tube_coral", "fire_coral", "horn_coral", "bubble_coral")
    for (x, z) in I.lag:
        yb = min((y for y in range(LAG_BOT - 1, 1) if I.get(x, y, z) == "water"), default=None)
        if yb is None or I.get(x, yb - 1, z) != "sand":
            continue
        h = (x * 7 + z * 5) % 11
        if h == 0:
            I.set(x, yb, z, corals[(x + z) % 5] + "[waterlogged=true]")
        elif h == 3:
            I.set(x, yb, z, "seagrass")
        elif h == 6:
            I.set(x, yb, z, "sea_pickle[pickles=3,waterlogged=true]")


def stage4_secrets(I):
    sx, sz, f = I.shop
    # табличка — на чердаке ресторанчика: за ширмой-ставнем у стойки лестница под конёк крыши
    I.set(sx - 3, f + 1, sz + 3, "birch_planks")
    for y in range(f + 1, f + 5):
        I.set(sx - 2, y, sz + 2, "ladder[facing=north]")
    I.set(sx - 2, f + 4, sz + 2, None)
    I.set(sx - 2, f + 4, sz + 2, "bamboo_trapdoor[facing=north,half=top,open=false]")
    I.box(sx - 2, f + 5, sz - 1, sx + 2, f + 5, sz + 1, "bamboo_planks")
    I.secret_sign(sx, f + 6, sz - 1, "cherry_wall_sign[facing=south]", "Яд в печени")
    # сундук — в брюхе фугу: из сухого колодца в саду лестница вниз сквозь шар
    wx, wz = -14, -6
    t = _s(wx, wz)
    I.disk(wx, t + 1, wz, 1.6, "stone_bricks", hollow=True)
    I.set(wx - 1, t + 2, wz, "bamboo_fence"); I.set(wx + 1, t + 2, wz, "bamboo_fence")
    I.box(wx - 1, t + 3, wz, wx + 1, t + 3, wz, "bamboo_slab[type=bottom]")
    for y in range(-14, t + 1):
        I.set(wx, y, wz, "ladder[facing=north]")
        I.set(wx, y, wz - 1, I.get(wx, y, wz - 1) or "sandstone")
    I.ball(wx + 2, -16, wz, 3.0, None, squash=0.8)
    I.set(wx + 3, -15, wz + 1, "ochre_froglight")
    I.disk(wx + 2, -18, wz, 1.4, "yellow_stained_glass")
    I.set(wx, -15, wz, "ladder[facing=north]")
    I.secret_chest(wx + 4, -17, wz - 1, "west", items=[("pufferfish", 3, "Фугу для отважных"),
                                                      ("pufferfish_bucket", 1, "Надутый в ведре"),
                                                      ("milk_bucket", 1, "Противоядие")])
    # «карпы кои»: тропические рыбки в лагуне (как советуют гайды по японским садам)
    lx0, lz0 = LAG
    for (a, c, var) in ((-4, 2, 65536), (3, -3, 917504), (5, 4, 235340288)):
        I.summon("tropical_fish", lx0 + a + 0.5, LAG_BOT + 2.5, lz0 + c + 0.5, "{Variant:%d,PersistenceRequired:1b}" % var)
    # моб — иглобрюх в тёплой лагуне
    lx, lz = LAG
    spot = next((lx + a, LAG_BOT + 1, lz + c) for a in range(-3, 4) for c in range(-3, 4)
                if all(I.get(lx + a, LAG_BOT + 1 + k, lz + c) == "water" for k in (0, 1)))
    I.mob_spawn(*spot)


def stage5_extra(I):
    # шар-низ превращаем в рваный конус волноприбойной скалы, снизу — сталактиты ракушечника и кораллов
    I.taper(R=25, depth=44, keep=3, power=0.95, wobble=2,
            only={"sandstone", "smooth_sandstone", "tuff", "calcite"}, seed=19)
    I.underside(rock=("sandstone", "tuff", "calcite"), wall="sandstone_wall", tip="dead_fire_coral_block",
                hang=("dead_brain_coral_block", "bone_block[axis=y]"), light="sea_lantern", density=0.06, maxlen=7, seed=19)
    I.pebbles(14, ("sandstone", "calcite", "dead_tube_coral_block", "smooth_sandstone"), rmin=32, rmax=60, seed=19)
    # пузыри
    for (x, y, z) in ((36, 6, 20), (-34, -10, 24), (20, -20, -40), (-28, 12, -34)):
        I.ball(x, y, z, 1.6, "light_blue_stained_glass", hollow=True)
