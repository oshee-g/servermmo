"""Остров 84 — Таранный Каньон. Лагерь укротителей разорителя: вытоптанная котловина-загон посреди
каменистого плато, борозда-«таранная тропа», вытоптанное поле, дозорная вышка, стойло с сеном и осадный таран."""
import math

NAME = "Таранный Каньон"
BRIDGE = dict(deck="packed_mud", slab="mud_brick_slab[type=bottom]", edge="coarse_dirt",
              rail="dark_oak_fence", post="stripped_dark_oak_log[axis=y]", light="soul_lantern[hanging=false]")

PIT_R = 9.5          # радиус котловины-загона
PIT_FLOOR = -6       # пол котловины


def _rim(I):
    if not hasattr(I, "_r81"):
        I._r81 = I.noise(81, 0.05, 0.14, 5)
        I._h81 = I.noise(181, 0.06, 0.2, 4)
    return I._r81, I._h81


def _inside(I, x, z):
    rn, _ = _rim(I)
    # вытянутое плато с «рогом» на северо-востоке
    e = math.hypot(x / 36.0, z / 29.0)
    horn = max(0.0, 1 - math.hypot((x - 26) / 14.0, (z + 22) / 9.0)) * 0.35
    return e < 1.0 + rn(x, z) * 0.09 + horn


def stage1_island(I):
    rn, hn = _rim(I)
    for x in range(-50, 51):
        for z in range(-45, 45):
            if not _inside(I, x, z):
                continue
            e = math.hypot(x / 36.0, z / 29.0)
            t = int(round(hn(x, z) * 1.6 + (1.5 if x < -12 else 0)))
            depth = 8 + (max(0.0, 1 - e) ** 1.4) * 34 + rn(x * 2, z) * 3
            b = int(-depth)
            for y in range(b, t + 1):
                dt = t - y
                if dt == 0:
                    blk = "coarse_dirt" if (x * 7 + z * 3) % 5 == 0 else "grass_block"
                elif dt < 3:
                    blk = "dirt" if (x + z) % 4 else "rooted_dirt"
                elif y < -26:
                    blk = "deepslate" if (x + y) % 3 else "tuff"
                elif y < -14:
                    blk = "andesite" if (x * z + y) % 4 else "stone"
                else:
                    blk = "stone" if (x - y + z) % 6 else "granite"
                I.set(x, y, z, blk)
    # котловина-загон
    for x in range(-11, 12):
        for z in range(-11, 12):
            d = math.hypot(x, z)
            if d <= PIT_R:
                for y in range(PIT_FLOOR + 1, 6):
                    I.air(x, y, z)
                I.set(x, PIT_FLOOR, z, "packed_mud" if (x * 3 + z) % 4 else "coarse_dirt")
                I.set(x, PIT_FLOOR - 1, z, "mud")
            elif d <= PIT_R + 1.2:
                for y in range(PIT_FLOOR, 1):
                    I.set(x, y, z, "cobbled_deepslate" if (y + x) % 3 else "polished_andesite")
    # «таранная тропа» — борозда к северо-восточному рогу
    for i in range(0, 26):
        cx, cz = 8 + i * 0.9, -7 - i * 0.75
        for w in (-1, 0, 1):
            for dz in (-1, 0, 1):
                x, z = int(round(cx + w)), int(round(cz + dz))
                if math.hypot(x, z) <= PIT_R + 1.3:
                    continue
                top = I.top(x, z)
                if top is None:
                    continue
                for y in range(-2, top + 1):
                    I.air(x, y, z)
                I.set(x, -3, z, "dirt_path" if w == 0 else "coarse_dirt")


def stage2_buildings(I):
    # --- ворота загона: решётка между котловиной и тропой ---
    for y in range(-2, 1):
        for x, z in ((9, -6), (10, -6), (9, -7), (10, -7), (8, -7)):
            I.set(x, y, z, "iron_bars")
    I.box(8, 1, -8, 11, 1, -5, "stripped_dark_oak_wood")
    # --- дозорная вышка (северо-запад) ---
    wx, wz = -20, 11
    base = I.top(wx, wz) + 1
    for dx in (0, 4):
        for dz in (0, 4):
            I.box(wx + dx, base, wz + dz, wx + dx, base + 11, wz + dz, "dark_oak_log[axis=y]")
    for y in range(base, base + 7):
        for k in range(1, 4):
            for (x, z) in ((wx + k, wz), (wx + k, wz + 4), (wx, wz + k), (wx + 4, wz + k)):
                win = (y - base) in (3, 4) and k == 2
                I.set(x, y, z, "dark_oak_planks" if not win else "air")
    I.air(wx + 2, base, wz + 4); I.air(wx + 2, base + 1, wz + 4)
    I.set(wx + 2, base, wz + 4, "dark_oak_door[facing=south,half=lower,hinge=left,open=false,powered=false]")
    I.set(wx + 2, base + 1, wz + 4, "dark_oak_door[facing=south,half=upper,hinge=left,open=false,powered=false]")
    for y in range(base, base + 7):
        I.set(wx + 3, y, wz + 1, "ladder[facing=west]")
    I.box(wx - 1, base + 7, wz - 1, wx + 5, base + 7, wz + 5, "spruce_planks")
    I.set(wx + 3, base + 7, wz + 1, "spruce_trapdoor[facing=west,half=bottom,open=false,powered=false,waterlogged=false]")
    for x in range(wx - 1, wx + 6):
        for z in (wz - 1, wz + 5):
            I.set(x, base + 8, z, "dark_oak_fence")
    for z in range(wz - 1, wz + 6):
        for x in (wx - 1, wx + 5):
            I.set(x, base + 8, z, "dark_oak_fence")
    for i in range(4):
        I.box(wx - 1 + i, base + 12 + i, wz - 1 + i, wx + 5 - i, base + 12 + i, wz + 5 - i, "dark_oak_slab[type=bottom]")
        I.walls(wx - 1 + i, base + 12 + i, wz - 1 + i, wx + 5 - i, base + 12 + i, wz + 5 - i, "dark_oak_planks" if i < 3 else "dark_oak_slab[type=bottom]")
        if i < 3:
            I.clear(wx + i, base + 12 + i, wz + i, wx + 4 - i, base + 12 + i, wz + 4 - i)
    I.set(wx + 2, base + 16, wz + 2, "lightning_rod[facing=up,powered=false,waterlogged=false]")
    # --- стойло разорителя (северо-восток) ---
    sx, sz = 15, 13
    by = I.top(sx, sz) + 1
    I.box(sx - 1, by - 1, sz - 1, sx + 9, by - 1, sz + 6, "spruce_planks")
    for px in (sx - 1, sx + 4, sx + 9):
        for pz in (sz - 1, sz + 6):
            I.box(px, by, pz, px, by + 5, pz, "stripped_spruce_log[axis=y]")
    I.box(sx - 1, by, sz + 6, sx + 9, by + 3, sz + 6, "spruce_planks")
    for x in range(sx - 2, sx + 11):
        for k, dz in enumerate(range(-2, 8)):
            yy = by + 6 + (min(k, 9 - k) // 2)
            I.set(x, yy, sz + dz, "mud_brick_slab[type=bottom]" if k in (0, 9) else "mud_bricks")
    for x in range(sx, sx + 9):
        I.set(x, by, sz + 5, "composter[level=7]" if x % 3 == 0 else "cauldron")
    I.box(sx + 5, by, sz + 1, sx + 8, by + 2, sz + 4, "hay_block[axis=x]")
    I.box(sx + 6, by + 3, sz + 2, sx + 8, by + 3, sz + 4, "hay_block[axis=z]")
    for y in range(by + 1, by + 5):
        I.set(sx + 1, y, sz - 1, "iron_chain[axis=y]")
    I.set(sx + 1, by, sz - 1, "anvil[facing=north]")
    # --- осадный таран (юго-запад) ---
    rx, rz = -16, -15
    ry = I.top(rx, rz) + 1
    for fx in (rx - 4, rx + 4):
        I.box(fx, ry, rz - 1, fx, ry + 4, rz - 1, "spruce_log[axis=y]")
        I.box(fx, ry, rz + 1, fx, ry + 4, rz + 1, "spruce_log[axis=y]")
        I.box(fx, ry + 5, rz - 1, fx, ry + 5, rz + 1, "spruce_log[axis=z]")
        I.set(fx, ry + 4, rz, "iron_chain[axis=y]")
        I.set(fx, ry + 3, rz, "iron_chain[axis=y]")
    I.box(rx - 7, ry + 2, rz, rx + 6, ry + 2, rz, "dark_oak_log[axis=x]")
    I.set(rx + 7, ry + 2, rz, "iron_block"); I.set(rx + 8, ry + 2, rz, "chiseled_polished_blackstone")
    for wx2 in (rx - 5, rx + 5):
        for wz2 in (rz - 2, rz + 2):
            I.set(wx2, ry, wz2, "spruce_slab[type=bottom]")
            I.set(wx2, ry + 1, wz2, "dark_oak_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]")
    # --- трибуны над загоном (юг) ---
    for row in range(3):
        r = PIT_R + 2 + row
        for a in range(-50, 51, 3):
            ang = math.radians(90 + a)
            x, z = int(round(math.cos(ang) * r)), int(round(math.sin(ang) * r))
            if abs(x) <= 1:
                continue
            yy = I.top(x, z) or 0
            I.set(x, yy + 1, z, "spruce_slab[type=bottom]" if row == 0 else "spruce_planks")
            if row == 2:
                I.set(x, yy + 2, z, "spruce_slab[type=bottom]")
    # --- ограда вокруг загона: частокол с проёмом на осях ---
    for a in range(0, 360, 4):
        ang = math.radians(a)
        x, z = int(round(math.cos(ang) * (PIT_R + 1.4))), int(round(math.sin(ang) * (PIT_R + 1.4)))
        if 60 < a < 120:
            continue
        I.set(x, 1, z, "stripped_dark_oak_log[axis=y]" if a % 24 == 0 else "dark_oak_fence")
        if a % 24 == 0:
            I.set(x, 2, z, "dark_oak_fence")


def stage3_decor(I):
    # вытоптанное поле: пшеница, растоптанная полосами
    for x in range(-30, -19):
        for z in range(-6, 4):
            if I.top(x, z) is None:
                continue
            t = I.top(x, z)
            trampled = abs((x + 25) - (z + 1) * 0.6) < 1.6
            I.set(x, t, z, "coarse_dirt" if trampled else "farmland[moisture=0]")
            if not trampled:
                I.set(x, t + 1, z, f"wheat[age={(x * 5 + z * 3) % 8}]")
    # войсковые жаровни: столб из глиняного кирпича + костёр + железные прутья короной
    for (x, z) in ((-12, 6), (12, -2), (3, 14), (-6, -14), (24, 2)):
        t = I.top(x, z)
        I.box(x, t + 1, z, x, t + 2, z, "mud_bricks")
        I.set(x, t + 3, z, "campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            I.set(x + dx, t + 3, z + dz, "dark_oak_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]" %
                  {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(dx, dz)])
    # рёбра павших — костяные арки у загона
    for k, (x, z) in enumerate(((-13, -5), (-14, -2), (-14, 1))):
        t = I.top(x, z)
        I.box(x, t + 1, z, x, t + 3 + k % 2, z, "bone_block[axis=y]")
        I.set(x + 1, t + 3 + k % 2, z, "bone_block[axis=x]")
    # следы копыт — вмятины в пол загона
    for (x, z) in ((-4, 2), (-2, 5), (1, 3), (3, 6), (5, -3), (2, -5), (-5, -4)):
        I.set(x, PIT_FLOOR, z, "mud")
    # пучки травы и кустики
    for x in range(-40, 41):
        for z in range(-36, 37):
            t = I.top(x, z)
            if t is None or I.get(x, t, z) != "grass_block" or I.has(x, t + 1, z):
                continue
            r = I.rnd.random()
            if r < 0.10:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.13:
                I.set(x, t + 1, z, "dead_bush")
            elif r < 0.145:
                I.set(x, t + 1, z, "cornflower")
    # мешки с добычей у стойла
    for (x, z, b) in ((13, 12, "barrel[facing=up,open=false]"), (13, 14, "barrel[facing=north,open=false]"), (14, 11, "fletching_table")):
        I.set(x, I.top(x, z) + 1, z, b)
    I.set(-21, I.top(-21, 18) + 1, 18, "white_banner[rotation=8]")


def stage4_secrets(I):
    # 1) табличка: в глубине стога в стойле — лаз между тюками сена
    sx, sz = 15, 13
    by = None
    for y in range(-5, 12):
        if I.get(sx + 5, y, sz + 1) and I.get(sx + 5, y, sz + 1).startswith("hay_block"):
            by = y
            break
    I.air(sx + 5, by, sz + 1); I.air(sx + 6, by, sz + 1); I.air(sx + 6, by, sz + 2); I.air(sx + 7, by, sz + 2)
    I.set(sx + 8, by, sz + 2, "hay_block[axis=y]")
    I.secret_sign(sx + 7, by, sz + 3, "spruce_wall_sign[facing=north]", "Сено помнит")
    I.set(sx + 7, by, sz + 4, "hay_block[axis=x]")
    # 2) место: грот в отвесном западном обрыве, к нему ведёт лиана с выступа
    gx, gz, gy = -36, -2, -9
    for x in range(gx - 1, gx + 5):
        for z in range(gz - 2, gz + 3):
            for y in range(gy, gy + 4):
                if I.has(x, y, z):
                    I.air(x, y, z)
    I.box(gx - 1, gy - 1, gz - 2, gx + 4, gy - 1, gz + 2, "mossy_cobblestone")
    I.set(gx + 4, gy, gz, "lantern[hanging=false,waterlogged=false]")
    I.set(gx + 3, gy, gz - 2, "spruce_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]")
    edge = None
    for x in range(-50, 0):
        if I.top(x, gz) is not None:
            edge = x
            break
    for y in range(gy + 3, I.top(edge, gz) + 1):
        I.set(edge - 1, y, gz, "vine[east=true,north=false,south=false,up=false,west=false]")
    I.secret_spot(gx + 1, gy, gz, "Грот над бездной дозорных", holo_dy=1.0)
    # 3) место: гнездо на коньке вышки — над крышей, по лестнице через люк в кровле
    wx, wz = -20, 11
    base = I.top(wx + 2, wz + 2)
    for y in range(base, base + 16):
        b = I.get(wx + 2, y, wz + 2)
        if b and b.startswith("lightning_rod"):
            top = y
    I.set(wx + 2, top - 1, wz + 2, "dark_oak_planks")
    for y in range(top - 8, top - 1):
        I.set(wx + 1, y, wz + 2, "ladder[facing=east]")
    I.air(wx + 1, top - 2, wz + 2)
    I.set(wx + 1, top - 2, wz + 2, "ladder[facing=east]")
    I.box(wx + 1, top - 4, wz + 1, wx + 3, top - 4, wz + 3, "dark_oak_slab[type=top]")
    I.set(wx + 1, top - 4, wz + 2, "ladder[facing=east]")
    I.secret_chest(wx + 2, top - 3, wz + 2, "west", items=[("crossbow", 1, "Арбалет дозорного"), ("arrow", 16), ("goat_horn", 1, "Рог сбора укротителей")])
    # моб — центр загона
    I.mob_spawn(0, PIT_FLOOR + 1, 0)
    I.set_biome("savanna_plateau")


def stage5_extra(I):
    # островки-спутники с обломками частокола
    for (cx, cy, cz, r) in ((52, -4, 18, 5), (-48, 3, -30, 4), (10, -10, 50, 6), (-20, -16, -54, 3)):
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                d = math.hypot(x, z)
                if d > r:
                    continue
                h = int((r - d) * 1.6) + 1
                for y in range(-h, 1):
                    I.set(cx + x, cy + y, cz + z, "grass_block" if y == 0 else ("dirt" if y > -2 else "stone"))
        for k in range(-r + 1, r, 2):
            I.set(cx + k, cy + 1, cz, "dark_oak_fence" if k % 4 else "stripped_dark_oak_log[axis=y]")
        I.set(cx, cy + 1, cz + 1, "hay_block[axis=y]")
    # каменные «зубы» и висячие корни под островом
    for (x, z, L) in ((0, 0, 14), (12, 8, 9), (-14, -6, 11), (-8, 16, 7), (20, -12, 8), (-24, 6, 6)):
        b = None
        for y in range(-48, 10):
            if I.has(x, y, z):
                b = y
                break
        if b is None:
            continue
        L = min(L, b + 46)
        for i in range(L):
            r = (L - i) / L * 2.2
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if math.hypot(dx, dz) <= r:
                        I.set(x + dx, b - 1 - i, z + dz, "dripstone_block" if i % 3 else "tuff", keep=True)
        I.set(x, b - 1 - L, z, "pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]")
    for x in range(-34, 35, 3):
        for z in range(-28, 29, 3):
            b = None
            for y in range(-48, 10):
                if I.has(x, y, z):
                    b = y
                    break
            if b is not None and b > -20 and I.rnd.random() < 0.5:
                I.set(x, b - 1, z, "hanging_roots")
