"""Остров 21 — Нюхач. Археологическая долина: вытянутое лопастное плато с приподнятым восточным уступом,
в середине — чашеобразная поляна-пастбище (здесь пасутся нюхачи), по краю — раскопы с разноцветными слоями грунта,
палатка археологов, ситовой навес, оранжерея древних растений. Низ — слоистый «керн» из пород."""
import math

NAME = "Долина Древних Семян"
BRIDGE = dict(deck="packed_mud", slab="mud_brick_slab[type=bottom]", edge="brown_terracotta",
              rail="mud_brick_wall", post="stripped_jungle_log[axis=y]", light="ochre_froglight")

# слои «керна» — видны на обрывах как археологические страты
STRATA = ["coarse_dirt", "packed_mud", "brown_terracotta", "orange_terracotta", "yellow_terracotta",
          "white_terracotta", "light_gray_terracotta", "terracotta", "tuff", "tuff", "deepslate", "cobbled_deepslate"]


def _body(x, z):
    """Расстояние в «единицах формы»: <1 — внутри. Неровное лопастное плато (без звериных очертаний):
    основной овал + восточный уступ-мыс + две пологие лопасти по бокам."""
    a = math.atan2(z, x)
    b = math.hypot(x / 34.0, z / 25.0) * (1 + 0.07 * math.sin(4 * a + 0.9))
    east = math.hypot((x - 26) / 16.0, (z + 4) / 13.0)
    lobes = min(math.hypot((x + 12) / 11.0, (z - 20) / 9.0), math.hypot((x - 6) / 12.0, (z + 21) / 8.0))
    return min(b, east, lobes)


def stage1_island(I):
    edge = I.noise(1, 0.08, 0.2)
    lump = I.noise(2, 0.03, 0.09)
    root = I.noise(3, 0.1, 0.25)

    def inside(x, z):
        return _body(x, z) + edge(x, z) * 0.06 < 1.0

    def top(x, z):
        f = _body(x, z)
        d = math.hypot(x / 15.0, z / 12.0)
        bowl = -2 if d < 1.0 else (-1 if d < 1.25 else 0)      # чаша-пастбище в центре
        rim = 2 if 0.55 < f < 0.85 else (1 if f <= 0.92 else 0)   # валик по краю «спины»
        if x > 26:                                                 # восточный уступ выше
            rim += 2 if f < 0.7 else 1
        return bowl + rim + round(lump(x, z) * 1.2)

    def bottom(x, z):
        f = _body(x, z)
        k = (1 - f)
        cone = -6 - k * k * 34 - abs(root(x, z)) * 6
        # три свисающих «корня» керна
        for rx, rz, rr in ((-8, 4, 7), (16, -6, 5), (30, 2, 4)):
            dd = math.hypot(x - rx, z - rz)
            if dd < rr:
                cone -= (rr - dd) * 2.2
        return max(-47, cone)

    def layers(x, y, z, dep):
        if dep == 0:
            return "grass_block" if math.hypot(x / 15.0, z / 12.0) > 1.0 else "moss_block"
        if dep < 3:
            return "dirt" if dep == 1 else "rooted_dirt"
        i = min(len(STRATA) - 1, (dep - 3) // 3)
        if (x * 7 + z * 13 + y * 3) % 41 == 0 and i > 3:
            return "suspicious_gravel"
        return STRATA[i]

    I.landmass(inside, top, bottom, layers)

    # раскоп-траншея на северо-западе: ступенчатая выемка, открывающая цветные слои
    for x in range(-24, -13):
        for z in range(-14, -7):
            t = I.top(x, z)
            if t is None:
                continue
            depth = 4 if (-21 <= x <= -16 and -12 <= z <= -9) else 2
            for y in range(t - depth + 1, t + 1):
                I.air(x, y, z)
    # ещё один круглый шурф у западного края
    for x in range(-34, -26):
        for z in range(-3, 4):
            if math.hypot(x + 30, z) < 3.2:
                t = I.top(x, z)
                if t is not None:
                    for y in range(t - 2, t + 1):
                        I.air(x, y, z)
    I.set_biome("meadow")


def stage2_buildings(I):
    # --- палатка археологов (полосатая шерстяная) на юго-западе ---
    px, pz = -20, 12
    gy = I.top(px, pz) + 1
    I.box(px - 4, gy - 1, pz - 3, px + 4, gy - 1, pz + 3, "stripped_jungle_wood")
    for i in range(4):
        w = 3 - i
        blk = "brown_wool" if i % 2 == 0 else "white_wool"
        for x in range(px - 4, px + 5):
            I.set(x, gy + i, pz - w, blk)
            I.set(x, gy + i, pz + w, blk)
    for x in range(px - 4, px + 5):
        I.set(x, gy + 4, pz, "brown_wool")
    for z in range(pz - 2, pz + 3):
        for y in range(gy, gy + 4):
            if abs(z - pz) <= 3 - (y - gy):
                I.set(px + 4, y, z, "white_wool")
    I.clear(px - 4, gy, pz - 1, px - 4, gy + 1, pz + 1)  # вход с запада
    I.set(px - 2, gy, pz + 1, "white_bed[facing=east,part=foot]")
    I.set(px - 1, gy, pz + 1, "white_bed[facing=east,part=head]")
    I.set(px + 2, gy, pz - 1, "cartography_table")
    I.set(px + 3, gy, pz - 1, "barrel[facing=up]")
    I.set(px + 2, gy, pz + 1, "decorated_pot[facing=west]")
    I.set(px + 3, gy, pz + 1, "chiseled_bookshelf[facing=west]")
    I.set(px + 1, gy + 2, pz, "lantern[hanging=true]")
    # колышки-растяжки
    for dz in (-4, 4):
        I.set(px - 4, gy - 1, pz + dz, "stripped_jungle_wood")
        I.set(px - 4, gy, pz + dz, "jungle_fence")
        I.set(px + 4, gy - 1, pz + dz, "stripped_jungle_wood")
        I.set(px + 4, gy, pz + dz, "jungle_fence")

    # --- ситовой навес у раскопа: столбы, крыша из бамбуковых плит, сита-люки ---
    sx, sz = -18, -18
    sy = I.top(sx, sz) + 1
    I.box(sx - 3, sy - 1, sz - 2, sx + 3, sy - 1, sz + 2, "packed_mud")
    for cx in (sx - 3, sx + 3):
        for cz in (sz - 2, sz + 2):
            I.box(cx, sy, cz, cx, sy + 3, cz, "stripped_bamboo_block[axis=y]")
    I.box(sx - 3, sy + 4, sz - 2, sx + 3, sy + 4, sz + 2, "bamboo_mosaic_slab[type=bottom]")
    for x in range(sx - 2, sx + 3, 2):
        I.set(x, sy, sz - 1, "bamboo_fence")
        I.set(x, sy + 1, sz - 1, "spruce_trapdoor[half=bottom,open=false]")  # сито
        I.set(x, sy, sz + 1, "suspicious_sand")
    I.set(sx + 1, sy, sz, "smooth_sandstone_slab[type=bottom]")
    I.set(sx - 1, sy, sz, "decorated_pot[facing=south,cracked=true]")

    # --- оранжерея древних растений на восточном уступе ---
    gx, gz = 30, 0
    g0 = I.top(gx, gz) + 1
    I.box(gx - 5, g0 - 1, gz - 4, gx + 5, g0 - 1, gz + 4, "mud_bricks")
    I.walls(gx - 5, g0, gz - 4, gx + 5, g0, gz + 4, "mud_bricks")
    I.walls(gx - 5, g0 + 1, gz - 4, gx + 5, g0 + 3, gz + 4, "light_gray_stained_glass")
    for cx in (gx - 5, gx + 5):
        for cz in (gz - 4, gz + 4):
            I.box(cx, g0, cz, cx, g0 + 4, cz, "stripped_jungle_log[axis=y]")
    for y in range(4):
        I.box(gx - 5 + y, g0 + 4 + y, gz - 4 + y, gx + 5 - y, g0 + 4 + y, gz + 4 - y, "glass", keep=True)
        if y < 3:
            I.clear(gx - 4 + y, g0 + 4 + y, gz - 3 + y, gx + 4 - y, g0 + 4 + y, gz + 3 - y)
    I.clear(gx - 5, g0, gz, gx - 5, g0 + 1, gz)
    I.set(gx - 5, g0, gz, "jungle_door[facing=east,half=lower,hinge=left]")
    I.set(gx - 5, g0 + 1, gz, "jungle_door[facing=east,half=upper,hinge=left]")
    I.box(gx - 3, g0, gz - 2, gx + 3, g0, gz + 2, "farmland[moisture=7]")
    I.box(gx - 3, g0, gz, gx + 3, g0, gz, "mud_bricks")
    for x in range(gx - 3, gx + 4):
        I.set(x, g0 + 1, gz - 2, "torchflower")
        I.set(x, g0 + 1, gz + 2, "pitcher_plant[half=lower]")
        I.set(x, g0 + 2, gz + 2, "pitcher_plant[half=upper]")
        I.set(x, g0 + 1, gz - 1, "torchflower_crop[age=1]")
        I.set(x, g0 + 1, gz + 1, "pitcher_crop[age=2,half=lower]")
    I.set(gx + 4, g0, gz + 3, "composter[level=6]")
    I.set(gx + 4, g0, gz - 3, "water_cauldron[level=3]")
    I.set(gx, g0 + 6, gz, "pearlescent_froglight")

    # --- ограда пастбища: кольцо из стенок глиняного кирпича с калиткой и арками-«рёбрами» ---
    for a in range(0, 360, 2):
        r = math.radians(a)
        x, z = round(math.cos(r) * 14.5), round(math.sin(r) * 11.5)
        t = I.top(x, z, ymax=10)
        if t is not None:
            I.set(x, t + 1, z, "mud_brick_wall")
    I.set(-14, I.top(-14, 0, ymax=10) + 1, 0, "jungle_fence_gate[facing=east]")
    # кормушка-желоб внутри
    for z in range(-3, 4):
        I.set(-9, -1, z, "spruce_slab[type=bottom]" if z % 3 else "hay_block")
    # древняя каменная арка из обломков с узорными горшками (над входом в чашу)
    ax = -16
    for y in range(0, 6):
        I.set(ax, y, -4, "chiseled_tuff" if y == 5 else "tuff_bricks")
        I.set(ax, y, 4, "chiseled_tuff_bricks" if y == 5 else "tuff_bricks")
    for z in range(-3, 4):
        I.set(ax, 6, z, "polished_tuff_slab[type=bottom]" if abs(z) == 3 else "tuff_brick_slab[type=bottom]")
    I.set(ax, 5, 0, "tuff_brick_wall")


def stage3_decor(I):
    r = I.rnd
    for x in range(-40, 49):
        for z in range(-34, 35):
            t = I.top(x, z, ymax=12)
            if t is None or I.has(x, t + 1, z):
                continue
            b = I.get(x, t, z)
            v = r.random()
            if b == "grass_block":
                if v < 0.18:
                    I.set(x, t + 1, z, "short_grass")
                elif v < 0.22:
                    I.set(x, t + 1, z, r.choice(["cornflower", "oxeye_daisy", "pink_petals[facing=north,flower_amount=3]"]))
            elif b == "moss_block" and v < 0.12:
                I.set(x, t + 1, z, "moss_carpet")
    # торчащие из обрыва кости-«находки» и горшки на краю раскопа
    for (x, z, f) in ((-23, -15, "north"), (-14, -11, "east"), (-19, -7, "south")):
        t = I.top(x, z)
        I.set(x, t + 1, z, f"decorated_pot[facing={f}]")
    for y, x in ((-3, -22), (-4, -15)):
        I.set(x, y, -13, "bone_block[axis=x]")
    # разметочные колышки с верёвкой (флажки)
    for x in range(-25, -12, 3):
        t = I.top(x, -15)
        I.set(x, t + 1, -15, "bamboo_fence")
        I.set(x, t + 2, -15, "orange_banner[rotation=8]")
    # следы нюхача — ямки из грубой земли по пастбищу
    for x, z in ((-6, 3), (-3, 5), (0, 4), (3, 6), (6, 4), (8, 1), (5, -3), (1, -5)):
        I.set(x, I.top(x, z, ymax=4), z, "coarse_dirt")
    # фонари-«черепки»: тумба из глиняного кирпича, сверху светлячок-кустик и охристая жаба-лампа
    for x, z in ((-12, 16), (12, 16), (12, -16), (-28, 6)):
        t = I.top(x, z, ymax=10)
        I.set(x, t + 1, z, "mud_brick_wall")
        I.set(x, t + 2, z, "chiseled_sandstone")
        I.set(x, t + 3, z, "ochre_froglight")
    # висячие корни снизу
    for x in range(-40, 49, 2):
        for z in range(-30, 31, 2):
            b = None
            for y in range(-48, 6):
                if I.has(x, y, z):
                    b = y
                    break
            if b is not None and r.random() < 0.35:
                I.set(x, b - 1, z, "hanging_roots")


def stage4_secrets(I):
    # моб — на пастбище в чаше, внутри ограды
    I.mob_spawn(2, I.top(2, 0, ymax=4) + 1, 0)
    for x in range(-2, 7):
        for z in range(-4, 5):
            for y in range(-1, 4):
                if I.has(x, y, z) and y > I.top(x, z, ymax=4):
                    I.air(x, y, z)

    # 1) Шахта под раскопом: в углу глубокой траншеи люк, под ним лестница вниз в полость в «керне»
    hx, hz = -20, -11
    t = I.top(hx, hz)
    I.set(hx, t, hz, "spruce_trapdoor[half=top,open=false,facing=north]")
    for y in range(-15, t):
        I.air(hx, y, hz)
        I.set(hx, y, hz - 1, "packed_mud")
        I.set(hx, y, hz, "ladder[facing=south]")
    # грот с видом наружу (на север, сквозь обрыв)
    for x in range(-24, -15):
        for z in range(-20, -10):
            for y in range(-18, -14):
                if math.hypot((x + 20) / 4.5, (z + 15) / 5.0) < 1 and I.has(x, y, z):
                    I.air(x, y, z)
    for z in range(-26, -18):
        for y in range(-17, -15):
            if I.has(-20, y, z):
                I.air(-20, y, z)
    I.set(-21, -18, -14, "sniffer_egg[hatch=1]")
    I.set(-19, -18, -16, "sniffer_egg[hatch=0]")
    I.set(-23, -18, -13, "decorated_pot[facing=east]")
    I.secret_spot(-20, -17, -17, "Гнездо в древнем керне")

    # 2) Островок-семенник: с кончика задней лапы — тропа из подвешенных плит вниз-наружу
    path = [(-22, 32, -1), (-24, 35, -2), (-25, 38, -3), (-27, 41, -4), (-28, 44, -5), (-30, 47, -6), (-31, 50, -6)]
    for x, z, y in path:
        I.set(x, y, z, "mud_brick_slab[type=top]")
        I.set(x, y - 1, z, "hanging_roots")
    cx, cz, cy = -34, 56, -7
    for y in range(cy - 7, cy + 1):
        rr = 4.5 - (cy - y) * 0.6
        if rr > 0:
            I.disk(cx, y, cz, rr, "moss_block" if y == cy else ("rooted_dirt" if y > cy - 3 else "yellow_terracotta"))
    I.set(cx, cy + 1, cz, "torchflower")
    I.set(cx + 1, cy + 1, cz + 1, "pitcher_plant[half=lower]")
    I.set(cx + 1, cy + 2, cz + 1, "pitcher_plant[half=upper]")
    I.set(cx - 2, cy + 1, cz - 1, "jungle_slab[type=bottom]")
    I.set(cx - 2, cy + 1, cz + 1, "jungle_slab[type=bottom]")
    I.secret_spot(cx, cy + 1, cz - 2, "Семенник на краю неба")


def _stage5_body(I):
    # спутники: «окаменевшие» глыбы со страт-полосами и одна с гнездом
    sats = [(54, -40, 6, 4), (-58, -30, -10, 5), (40, 52, 10, 3), (-50, 20, 14, 3)]
    for i, (cx, cz, cy, R) in enumerate(sats):
        for y in range(cy - R * 3, cy + 1):
            rr = R * (1 - (cy - y) / (R * 3.2)) if y < cy else R
            if rr <= 0.4:
                continue
            blk = "grass_block" if y == cy else STRATA[min(len(STRATA) - 1, (cy - y) // 2 + i)]
            I.disk(cx, y, cz, rr, blk)
        I.set(cx, cy + 1, cz, ["short_grass", "torchflower", "oxeye_daisy", "sniffer_egg[hatch=2]"][i])
    # пылевые облака песчаного цвета
    for cx, cz, cy in ((-10, -50, 22), (30, 44, 26), (-48, 0, 18)):
        for x in range(-6, 7):
            for z in range(-3, 4):
                if (x * x) / 36 + (z * z) / 9 < 1:
                    I.set(cx + x, cy, cz + z, "white_wool" if (x + z) % 5 else "light_gray_wool")
        I.disk(cx - 1, cy + 1, cz, 2.5, "white_wool")
    # сталактиты из капельника под «корнями»
    for rx, rz in ((-8, 4), (16, -6), (30, 2), (-20, -10), (6, 14)):
        b = next((y for y in range(-48, 6) if I.has(rx, y, rz)), None)
        if b is None or b < -44:
            continue
        for k in range(1, 4):
            st = "tip" if k == 3 else ("frustum" if k == 2 else "base")
            I.set(rx, b - k, rz, f"pointed_dripstone[vertical_direction=down,thickness={st}]")


def stage5_extra(I):
    _stage5_body(I)
    I.prop_falling()   # подпорки под висящий песок/гравий
    # --- раскоп экспедиции по мотивам гайдов об археологии: ступенчатая траншея с сеткой разметки,
    # палатка-лаборатория, леса, ряды расписных горшков; палитра «руин троп» (грязевой кирпич, терракота)
    dx0, dz0 = 10, 12
    t0 = I.top(dx0, dz0) or 1
    for x in range(dx0 - 4, dx0 + 5):
        for z in range(dz0 - 3, dz0 + 4):
            d = max(abs(x - dx0) - 1, abs(z - dz0))
            depth = max(0, 3 - d)
            tt = I.top(x, z)
            if tt is None:
                continue
            for y in range(tt - depth + 1, tt + 1):
                I.air(x, y, z)
            base = tt - depth
            if depth:
                I.set(x, base, z, ("suspicious_gravel" if (x + z) % 5 == 0 else "gravel") if depth == 3 else
                      ("mud_bricks" if (x * z) % 4 == 0 else "packed_mud"))
                I.set(x, base - 1, z, "packed_mud")
    for x in range(dx0 - 4, dx0 + 5, 2):                       # колышки разметки сеткой
        for z in (dz0 - 4, dz0 + 4):
            tt = I.top(x, z)
            if tt is not None:
                I.set(x, tt + 1, z, "oak_fence")
    for y in range(t0 - 2, t0 + 3):                            # леса для спуска
        I.set(dx0 + 4, y, dz0, "scaffolding[distance=0,bottom=false,waterlogged=false]")
    tx, tz = dx0 - 1, dz0 + 7                                  # палатка
    tt = I.top(tx, tz) or t0
    for k in range(3):
        I.box(tx - 2 + k, tt + 1 + k, tz - 2, tx - 2 + k, tt + 1 + k, tz + 2, "white_wool" if k < 2 else "light_gray_wool")
        I.box(tx + 2 - k, tt + 1 + k, tz - 2, tx + 2 - k, tt + 1 + k, tz + 2, "white_wool" if k < 2 else "light_gray_wool")
    I.box(tx - 1, tt + 1, tz - 2, tx + 1, tt + 2, tz + 2, None)
    I.set(tx, tt + 1, tz + 1, "cartography_table")
    I.set(tx - 1, tt + 1, tz, "decorated_pot"); I.set(tx + 1, tt + 1, tz - 1, "barrel[facing=up]")
    I.set(tx, tt + 3, tz, "lantern[hanging=true]")
    for i in range(5):                                         # ряд найденных горшков
        x, z = dx0 - 3 + i * 2, dz0 - 6
        tt = I.top(x, z)
        if tt is not None and not I.has(x, tt + 1, z):
            I.set(x, tt + 1, z, "decorated_pot")
    # низ: короткие терракотовые зубцы между шпилями, камешки из грязевого кирпича
    I.underside(rock=("packed_mud", "brown_terracotta", "orange_terracotta"), wall="mud_brick_wall", tip="hanging_roots",
                hang=("hanging_roots",), light=None, density=0.04, maxlen=4, seed=21)
    I.pebbles(12, ("packed_mud", "mud_bricks", "brown_terracotta", "moss_block"), rmin=44, rmax=66, seed=21)
    I.prop_falling()
