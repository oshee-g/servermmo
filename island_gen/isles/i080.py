"""Остров 80 — Кадавр. Двугорбая дюна-мертвец: погибший караван, чьи погонщики иссохли в кадавров. В восточном горбу
выдолблен караван-сарай (логово кадавра), на западном горбу лежит исполинский скелет верблюда, между горбами — высохший оазис
и колодец без воды. Снизу — полосатый терракотовый «вымя-корень»."""
import math

NAME = "Караван Иссохших"
BRIDGE = dict(deck="smooth_sandstone", slab="cut_sandstone_slab[type=bottom]", edge="chiseled_sandstone",
              rail="sandstone_wall", post="stripped_acacia_log[axis=y]", light="ochre_froglight")

HUMPS = ((-13, 7, 9.0, 8.5), (13, -6, 10.0, 9.5))   # (x, z, высота, радиус)
STRIPES = ("orange_terracotta", "terracotta", "white_terracotta", "brown_terracotta", "red_sandstone",
           "yellow_terracotta", "sandstone", "light_gray_terracotta")


SKULL = TENT = None


def _shore(I):
    wob = I.noise(76, 0.05, 0.18, 5)
    def inside(x, z):
        # вытянутый «верблюжий» овал с талией посередине
        waist = 1.0 - 0.22 * math.exp(-(x / 6.0) ** 2)
        r = math.hypot(x / 31.0, z / (21.0 * waist))
        return r < 1.0 + wob(x, z) * 0.08
    return inside, wob


def _hump_h(x, z):
    h = 0.0
    for hx, hz, hh, hr in HUMPS:
        h += hh * math.exp(-((x - hx) ** 2 + (z - hz) ** 2) / (hr * hr))
    return h


def _settle(I):
    """песок без опоры прессуется в песчаник (тонкие кромки барханов)"""
    for (x, y, z), b in list(I.v.d.items()):
        if b in ("sand", "suspicious_sand") and (x, y - 1, z) not in I.v.d:
            I.set(x, y, z, "sandstone")


def stage1_island(I):
    inside, wob = _shore(I)
    ripple = I.noise(7601, 0.25, 0.4, 3)

    def top(x, z):
        h = _hump_h(x, z) + ripple(x, z) * 0.6
        # чаша высохшего оазиса
        h -= 3.0 * math.exp(-((x + 1) ** 2 + (z - 11) ** 2) / 30.0)
        return round(h)

    def bottom(x, z):
        r = math.hypot(x / 31.0, z / 21.0)
        cone = 34 * max(0.0, 1 - r) ** 1.6
        # два «вымени» под горбами
        for hx, hz, hh, hr in HUMPS:
            cone += 9 * math.exp(-((x - hx) ** 2 + (z - hz) ** 2) / 40.0)
        return -3 - round(cone + wob(x * 2, z * 2) * 2)

    def layers(x, y, z, d):
        if d <= 1:
            return "sand"
        if d <= 4:
            return "sandstone" if (x + z) % 7 else "smooth_sandstone"
        if y > -4:
            return "sandstone"
        return STRIPES[(y + 400) // 3 % len(STRIPES)]
    I.landmass(inside, top, bottom, layers)

    # высохший оазис: потрескавшаяся грязь и мёртвая глина
    for x in range(-8, 7):
        for z in range(5, 18):
            if (x + 1) ** 2 + (z - 11) ** 2 < 28:
                t = I.top(x, z)
                if t is not None:
                    I.set(x, t, z, "packed_mud" if (x * 3 + z) % 4 else "mud_bricks")
                    I.set(x, t - 1, z, "sandstone")
    # сухой колодец (шахта вниз)
    I.clear(-1, -12, 11, -1, 2, 11)
    _settle(I)


def stage2_buildings(I):
    # --- караван-сарай внутри восточного горба ---
    I.clear(8, 1, -11, 18, 5, -1)
    I.box(8, 0, -11, 18, 0, -1, "smooth_sandstone")
    for x in range(8, 19):
        for z in range(-11, 0):
            if (x + z) % 2 == 0:
                I.set(x, 0, z, "cut_sandstone")
    # потолок-свод: гарантированно сплошной
    I.box(7, 6, -12, 19, 6, 0, "smooth_sandstone", keep=True)
    I.walls(7, 1, -12, 19, 5, 0, "cut_sandstone")
    I.box(8, 6, -11, 18, 6, -1, "sandstone")
    for x in (10, 13, 16):
        for z in (-9, -3):
            I.box(x, 1, z, x, 5, z, "chiseled_sandstone" if x == 13 else "cut_sandstone")
            I.set(x, 5, z, "smooth_sandstone")
    # арочный вход с запада, у z=-6
    I.clear(7, 1, -7, 7, 3, -5)
    I.clear(4, 1, -7, 6, 3, -5)
    I.box(4, 0, -7, 6, 0, -5, "cut_sandstone")
    I.set(7, 4, -6, "chiseled_red_sandstone")
    I.set(7, 3, -7, "sandstone_stairs[facing=north,half=top]")
    I.set(7, 3, -5, "sandstone_stairs[facing=south,half=top]")
    # стойла: корыта и прогнившее сено
    for z in (-10, -8):
        I.set(18, 1, z, "cauldron")
        I.set(17, 1, z, "acacia_fence")
    I.box(15, 1, -11, 18, 1, -11, "hay_block[axis=x]")
    I.set(16, 2, -11, "hay_block[axis=z]")
    I.set(9, 1, -1, "brown_terracotta"); I.set(10, 1, -1, "brown_terracotta")

    # --- минарет погонщиков (северо-запад) ---
    mx, mz = -10, -12
    gy = I.top(mx, mz)
    for y in range(gy, gy + 14):
        I.disk(mx, y, mz, 2.2, "cut_red_sandstone" if y % 4 else "chiseled_red_sandstone", hollow=True)
    I.disk(mx, gy, mz, 2.2, "red_sandstone")
    I.disk(mx, gy + 14, mz, 3.2, "smooth_red_sandstone")
    I.disk(mx, gy + 15, mz, 3.2, "red_sandstone_wall", hollow=True)
    for y in range(gy + 15, gy + 18):
        I.disk(mx, y, mz, 2.0 - (y - gy - 15) * 0.6, "orange_terracotta")
    I.set(mx, gy + 18, mz, "lightning_rod")
    I.set(mx + 2, gy + 1, mz, None); I.set(mx + 2, gy + 2, mz, None)   # дверной проём на восток
    for y in range(gy + 1, gy + 14):
        I.set(mx - 1, y, mz, "ladder[facing=east]")
    I.set(mx - 1, gy + 14, mz, None)
    I.set(mx - 2, gy + 14, mz, "smooth_red_sandstone")

    # --- шатёр торговца пряностями (юго-восток) ---
    tx, tz = 14, 11
    ty = I.top(tx, tz) + 1
    for i, (dx, dz) in enumerate(((-3, -2), (3, -2), (-3, 2), (3, 2))):
        I.box(tx + dx, ty, tz + dz, tx + dx, ty + 2, tz + dz, "stripped_acacia_log[axis=y]")
    for dx in range(-4, 5):
        h = 4 - abs(dx) // 2
        for dz in range(-3, 4):
            I.set(tx + dx, ty + h, tz + dz, "red_wool" if dz % 2 else "orange_wool")
    global TENT
    TENT = (tx, tz, ty - 1)
    I.box(tx - 3, ty - 1, tz - 2, tx + 3, ty - 1, tz + 2, "acacia_planks")
    I.set(tx + 2, ty, tz - 1, "decorated_pot[facing=west]")
    I.set(tx + 2, ty, tz + 1, "decorated_pot[facing=west,cracked=true]")
    I.set(tx - 2, ty, tz + 1, "loom[facing=east]")
    I.set(tx - 2, ty, tz - 1, "barrel[facing=up]")
    I.set(tx, ty, tz + 2, "brown_carpet"); I.set(tx + 1, ty, tz + 2, "orange_carpet")

    # --- ограда сухого колодца ---
    wy = I.top(-3, 11) or 0
    for dx, dz in ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)):
        I.box(-1 + dx, -1, 11 + dz, -1 + dx, wy, 11 + dz, "mud_bricks")
        I.set(-1 + dx, wy + 1, 11 + dz, "mud_brick_wall")
    I.set(-2, wy + 2, 10, "stripped_acacia_log[axis=y]"); I.set(0, wy + 2, 12, "stripped_acacia_log[axis=y]")
    I.set(-2, wy + 3, 10, "acacia_planks"); I.set(0, wy + 3, 12, "acacia_planks")
    I.line(-2, wy + 4, 10, 0, wy + 4, 12, "stripped_acacia_wood[axis=x]")
    I.set(-1, wy + 3, 11, "iron_chain[axis=y]")
    I.set(-1, wy + 2, 11, "cauldron")
    for y in range(-11, wy + 1):
        I.set(-1, y, 12, "mud_bricks", keep=True)
        if -9 <= y <= wy:
            I.set(-1, y, 11, "ladder[facing=north]")
    I.box(-2, -12, 10, 0, -12, 12, "packed_mud")


def stage3_decor(I):
    # исполинский скелет верблюда на западном горбу
    global SKULL
    hx, hz = -13, 7
    base = I.top(hx, hz)
    SKULL = (hx, hz, base)
    for i, dx in enumerate(range(-6, 7, 2)):
        r = 4.5 - abs(dx) * 0.25
        for a in range(0, 181, 12):
            t = math.radians(a)
            I.set(hx + dx, base + round(math.sin(t) * r), hz + round(math.cos(t) * r), "bone_block[axis=x]", keep=True)
    I.line(hx - 9, base + 5, hz, hx + 9, base + 5, hz, "bone_block[axis=x]")          # хребет
    I.line(hx + 9, base + 5, hz, hx + 12, base + 9, hz, "bone_block[axis=y]")         # шея
    I.set(hx + 15, base + 9, hz, "bone_block[axis=x]")
    for dz in (-3, 3):
        I.line(hx - 6, base + 1, hz + dz, hx - 6, base - 1, hz + dz, "bone_block[axis=y]")
        I.line(hx + 6, base + 1, hz + dz, hx + 6, base - 1, hz + dz, "bone_block[axis=y]")

    # «фонари каравана»: кость-шест, цепь и медовая свеча в черепке
    for x, z in ((2, -4), (-4, -2), (5, 8), (22, 2), (-22, -3), (-6, 18)):
        t = I.top(x, z)
        if t is None:
            continue
        I.set(x, t + 1, z, "bone_block[axis=y]"); I.set(x, t + 2, z, "bone_block[axis=y]")
        I.set(x, t + 3, z, "stripped_birch_wood[axis=x]")
        I.set(x + 1, t + 3, z, "bone_block[axis=x]")
        I.set(x + 1, t + 2, z, "iron_chain[axis=y]")
        I.set(x + 1, t + 1, z, "lantern[hanging=true]")

    # мёртвые пальмы оазиса
    for px, pz, hgt in ((-6, 15, 6), (4, 14, 5), (-7, 7, 4)):
        t = I.top(px, pz)
        for y in range(t + 1, t + hgt + 1):
            I.set(px + (1 if y > t + hgt - 2 else 0), y, pz, "stripped_jungle_log[axis=y]")
        tx = px + 1
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
            I.set(tx + dx, t + hgt + (0 if abs(dx) + abs(dz) == 1 else -1), pz + dz, "dead_brain_coral_block" if (dx + dz) % 2 else "brown_mushroom_block")

    # пустынная мелочь
    for _ in range(140):
        x, z = I.rnd.randint(-28, 28), I.rnd.randint(-19, 19)
        t = I.top(x, z)
        if t is None or not I.get(x, t, z).startswith("sand"):
            continue
        r = I.rnd.random()
        if r < 0.45:
            I.set(x, t + 1, z, "dead_bush")
        elif r < 0.65:
            I.set(x, t + 1, z, "short_dry_grass")
        elif r < 0.75:
            I.set(x, t + 1, z, "tall_dry_grass")
        elif r < 0.8 and not I.has(x + 1, t + 1, z) and not I.has(x - 1, t + 1, z) and not I.has(x, t + 1, z + 1) and not I.has(x, t + 1, z - 1):
            I.set(x, t + 1, z, "cactus"); I.set(x, t + 2, z, "cactus_flower")
        elif r < 0.9:
            I.set(x, t, z, "suspicious_sand")
    # брошенная поклажа у входа в сарай
    I.set(4, 1, -8, "barrel[facing=north]"); I.set(5, 1, -9, "decorated_pot[facing=south]")
    I.set(3, 1, -8, "brown_carpet")
    I.set(12, 1, -2, "skeleton_skull[rotation=6]")
    I.set(9, 1, -10, "candle[candles=3,lit=false]")


def stage4_secrets(I):
    I.set_biome("desert")
    # логово кадавра — среди стойл караван-сарая, где иссох последний погонщик
    I.mob_spawn(13, 1, -6)
    # 1) табличка: на дне сухого колодца, в нише за кладкой
    I.clear(-1, -11, 12, -1, -10, 12)
    I.set(-1, -10, 14, "packed_mud"); I.set(-1, -11, 13, "packed_mud")
    for y in (-11, -10):
        I.set(-1, y, 11, None)
    I.secret_sign(-1, -10, 13, "acacia_wall_sign[facing=north]", "колодец сух")
    # 2) сундук: внутри полого черепа скелета верблюда, лаз — через глазницу у шеи
    hx, hz, base = SKULL
    I.box(hx + 12, base + 9, hz - 1, hx + 14, base + 11, hz + 1, "bone_block[axis=y]")
    I.clear(hx + 13, base + 9, hz, hx + 13, base + 10, hz)
    I.clear(hx + 12, base + 9, hz, hx + 12, base + 10, hz)
    I.set(hx + 14, base + 10, hz - 1, "coal_block"); I.set(hx + 14, base + 10, hz + 1, "coal_block")
    I.secret_chest(hx + 13, base + 9, hz, "west",
                   [("bone", 8, "Ребро первого верблюда"), ("gold_nugget", 12, "Монеты погонщика"), ("saddle", 1, "Истлевшее седло")])
    # 3) бочка: в погребе шатра — люк в полу у ткацкого станка
    tx, tz, fy = TENT
    I.set(tx - 1, fy, tz, "spruce_trapdoor[facing=south,half=top]")
    I.clear(tx - 1, fy - 3, tz, tx - 1, fy - 1, tz)
    I.clear(tx - 1, fy - 3, tz + 1, tx + 1, fy - 2, tz + 1)
    I.box(tx - 1, fy - 4, tz, tx + 2, fy - 4, tz + 1, "sandstone")
    for y in range(fy - 3, fy):
        I.set(tx - 1, y, tz - 1, "sandstone")
        I.set(tx - 1, y, tz, "ladder[facing=south]")
    I.secret_chest(tx + 2, fy - 3, tz + 1, "west",
                   [("cocoa_beans", 16, "Пряности каравана"), ("dried_kelp_block", 2, "Сушёные финики"),
                    ("rabbit_hide", 3, "Бурдюк из шкуры")], block="barrel")
    # 4) место: шахта в боку восточного горба -> штольня, выходящая в обрыв над бездной
    sx, sz = 21, -6
    t = I.top(sx, sz)
    for y in range(-5, t + 1):
        I.set(sx, y, sz, None)
        I.set(sx, y, sz - 1, "smooth_sandstone")
        I.set(sx, y, sz, "ladder[facing=south]")
    end = sx
    for x in range(sx + 1, 40):
        if not I.has(x, -6, sz):
            break
        end = x
    for x in range(sx, end + 1):
        I.clear(x, -5, sz, x, -4, sz)
        I.set(x, -6, sz, "smooth_red_sandstone")
    I.set(sx, -5, sz, "ladder[facing=south]"); I.set(sx, -4, sz, "ladder[facing=south]")
    I.set(end, -6, sz, "red_sandstone_slab[type=bottom]")
    I.set(end - 1, -5, sz, "orange_carpet")
    I.set(end - 2, -6, sz, "chiseled_sandstone")
    I.secret_sign(end - 2, -5, sz, "acacia_sign[rotation=4]", "конец штольни")


def stage5_extra(I):
    # островки-барханы
    for cx, cz, r, cy in ((-48, 22, 5, -6), (44, 30, 4, 4), (-36, -38, 6, -10), (50, -24, 3.5, 8)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            for z in range(int(cz - r - 1), int(cz + r + 2)):
                d = math.hypot(x - cx, z - cz) / r
                if d >= 1:
                    continue
                h = round(2 * (1 - d))
                depth = round(7 * (1 - d) ** 1.3) + 1
                for y in range(cy - depth, cy + h + 1):
                    I.set(x, y, z, "sand" if y >= cy + h - 1 and y > cy - depth else STRIPES[(y + 300) // 2 % 6])
        I.set(cx, cy + 3, cz, "dead_bush")
    _settle(I)
    # разбитая повозка на островке
    I.box(-50, -3, 21, -46, -3, 23, "stripped_spruce_log[axis=x]")
    I.set(-50, -4, 20, "dark_oak_trapdoor[facing=north,half=bottom,open=true]")
    I.set(-46, -4, 24, "dark_oak_trapdoor[facing=south,half=bottom,open=true]")
    I.set(-47, -2, 22, "decorated_pot[facing=east,cracked=true]")
    # песчаные сталактиты под островом
    for x, z, ln in ((-20, 4, 6), (-6, -10, 8), (8, 12, 7), (21, -2, 5), (0, 0, 9), (-15, -8, 5), (16, 6, 6)):
        b = None
        for y in range(-60, 30):
            if I.has(x, y, z):
                b = y; break
        if b is None:
            continue
        for i in range(ln):
            blk = "smooth_sandstone" if i < ln // 2 else "pointed_dripstone[vertical_direction=down,thickness=middle]"
            if i == ln - 1:
                blk = "pointed_dripstone[vertical_direction=down,thickness=tip]"
            I.set(x, b - 1 - i, z, blk)
    # пылевые облака из бежевой шерсти
    for cx, cy, cz in ((-30, 22, 30), (34, 26, -34), (0, 30, 44)):
        for dx in range(-4, 5):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) < 5:
                    I.set(cx + dx, cy, cz + dz, "white_wool" if (dx + dz) % 3 else "light_gray_wool")
