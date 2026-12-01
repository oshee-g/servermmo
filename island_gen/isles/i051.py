"""Остров 51 — Черепаха. «Атолл Лунных Кладок»: кольцо дюн
с тёплой лагуной внутри (из воды торчат замшелые камни-кочки), от кольца в разные стороны убегают
неровные песчаные косы. Станция смотрителей кладок, лунный маяк для черепашат, загоны с яйцами."""
import math

NAME = "Атолл Лунных Кладок"
BRIDGE = dict(deck="smooth_sandstone", slab="smooth_sandstone_slab[type=bottom]", edge="green_terracotta",
              rail="birch_fence", post="stripped_birch_log[axis=y]", light="pearlescent_froglight")

SPITS = [(26, 13, 0.6, 9, 5), (-5, 31, 1.35, 7, 4)]   # косы: центр, наклон, длина, ширина
LAG_RX, LAG_RZ = 15, 18


def _in_ellipse(x, z, cx, cz, rx, rz, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    u, v = (x - cx) * c + (z - cz) * s, -(x - cx) * s + (z - cz) * c
    return (u / rx) ** 2 + (v / rz) ** 2


def lagoon(x, z):
    return _in_ellipse(x, z, 0, -1, LAG_RX, LAG_RZ) <= 1.0


def stage1_island(I):
    wob = I.noise(5, 0.08, 0.22)

    def part(x, z):
        """0 - вне, 1 - кольцо атолла, 3 - песчаная коса"""
        a = math.atan2(z, x)
        if _in_ellipse(x, z, 0, 0, 25, 28) * (1 + 0.16 * math.sin(3 * a + 0.4) + 0.08 * math.sin(7 * a)) + 0.14 * wob(x, z) <= 1:
            return 1
        for fx, fz, rot, a, b in SPITS:
            if _in_ellipse(x, z, fx, fz, a, b, rot) + 0.18 * wob(x, z) <= 1:
                return 3
        return 0

    def top(x, z):
        p = part(x, z)
        if p == 1:
            e = _in_ellipse(x, z, 0, 0, 25, 28)
            li = _in_ellipse(x, z, 0, -1, LAG_RX, LAG_RZ)
            if li <= 1:
                return -5 + round(2 * li)           # чаша лагуны
            return round(2.5 * math.sin(min(1, (e - 0.35) / 0.65) * math.pi) + 0.8 * wob(x, z))
        if p == 3:
            return 0
        return 0

    def bottom(x, z):
        p = part(x, z)
        if p == 1:
            e = _in_ellipse(x, z, 0, 0, 25, 28)
            # низ атолла: пологий купол, из центра — корень
            return round(-9 * max(0.0, 1 - e) ** 0.5 - 26 * max(0, 0.35 - e) * 2.4 + 2 * wob(x * 2, z * 2)) - 2
        return -3 - round(2 * max(0.0, wob(x, z)))

    def layers(x, y, z, dep):
        p = part(x, z)
        if lagoon(x, z):
            if dep == 0:
                return "sand"
            return "sandstone" if dep < 3 else "stone"
        if p == 1 and y < -5:
            # низ атолла: слои песчаника, ракушечника и известняка
            band = (y + int(math.hypot(x, z) / 4)) % 5
            return ("sandstone", "smooth_sandstone", "calcite", "sandstone", "tuff")[band]
        if dep == 0:
            return "sand"
        if dep < 3:
            return "sandstone" if p != 3 else "smooth_sandstone"
        return "calcite" if (x * 5 + y * 3 + z) % 9 == 0 else "diorite" if y > -6 else "smooth_sandstone"

    I.landmass(lambda x, z: part(x, z) > 0, top, lambda x, z: min(bottom(x, z), top(x, z) - 3), layers)
    # лагуна: вода до y=-1
    for x in range(-LAG_RX - 1, LAG_RX + 2):
        for z in range(-LAG_RZ - 2, LAG_RZ + 1):
            if lagoon(x, z):
                t = I.top(x, z)
                for y in range(t + 1, 0):
                    I.set(x, y, z, "water")
    # замшелые камни-кочки в лагуне — россыпью, без узора
    for (cx, cz, rr) in ((-7, 6, 1.6), (4, -9, 1.1), (9, 4, 1.8), (-3, -13, 1.2), (-10, -5, 1.0), (2, 10, 1.3), (11, -3, 0.9)):
        I.disk(cx, -1, cz, rr, "mossy_cobblestone")
        I.set(cx, -1, cz, "moss_block")
        t = I.top(cx, cz, ymax=-2)
        for y in range(t + 1, -1):
            I.disk(cx, y, cz, 1.0, "smooth_sandstone")


def _palm(I, x, z, lean, h):
    """пальма: наклонный ствол, веер листьев"""
    t = I.top(x, z)
    dx, dz = lean
    px, pz = x, z
    for y in range(1, h + 1):
        if y > h // 2:
            px, pz = x + dx * (y - h // 2) // 2, z + dz * (y - h // 2) // 2
        I.set(px, t + y, pz, "jungle_log[axis=y]")
    cy = t + h + 1
    I.set(px, cy, pz, "jungle_leaves")
    for ax, az in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for k in (1, 2, 3):
            I.set(px + ax * k, cy - (1 if k == 3 else 0), pz + az * k, "jungle_leaves")
    I.set(px + 1, cy - 1, pz, "cocoa[age=2,facing=west]")


def stage2_buildings(I):
    # --- Станция смотрителей кладок на восточной косе: дом на сваях ---
    x0, z0 = 20, 15
    for sx, sz in ((x0 - 3, z0 - 3), (x0 + 3, z0 - 3), (x0 - 3, z0 + 3), (x0 + 3, z0 + 3)):
        I.box(sx, 0, sz, sx, 2, sz, "stripped_birch_log[axis=y]")
    I.box(x0 - 3, 3, z0 - 3, x0 + 3, 3, z0 + 3, "birch_planks")
    I.walls(x0 - 3, 4, z0 - 3, x0 + 3, 6, z0 + 3, "smooth_sandstone")
    I.walls(x0 - 3, 4, z0 - 3, x0 + 3, 4, z0 + 3, "cut_sandstone")
    for k in (-3, 3):
        I.box(x0 + k, 4, z0 - 3, x0 + k, 6, z0 - 3, "stripped_birch_log[axis=y]")
        I.box(x0 + k, 4, z0 + 3, x0 + k, 6, z0 + 3, "stripped_birch_log[axis=y]")
    I.set(x0, 5, z0 - 3, "glass_pane"); I.set(x0, 5, z0 + 3, "glass_pane")
    I.set(x0 + 3, 5, z0, "glass_pane")
    I.box(x0 - 3, 4, z0, x0 - 3, 5, z0, None)
    I.set(x0 - 3, 4, z0, "birch_door[facing=west,half=lower,hinge=left]")
    I.set(x0 - 3, 5, z0, "birch_door[facing=west,half=upper,hinge=left]")
    # шатровая крыша из бамбуковой мозаики со свесом, конёк — песчаник
    for i in range(4):
        I.box(x0 - 4 + i, 7 + i, z0 - 4 + i, x0 + 4 - i, 7 + i, z0 + 4 - i,
              "bamboo_mosaic_slab[type=bottom]" if i == 0 else ("bamboo_mosaic" if i < 3 else "cut_sandstone"))
    # лестница на станцию
    for k in range(4):
        I.set(x0 - 4 - k, 3 - k, z0, "birch_stairs[facing=east,half=bottom]")
    # --- Лунный маяк на юго-западном берегу ---
    mx, mz = -21, -19
    for y in range(0, 14):
        r = 2.6 - y * 0.08
        I.disk(mx, y, mz, r, "white_terracotta" if (y // 2) % 2 else "light_blue_terracotta", hollow=y > 0)
    I.disk(mx, 14, mz, 3, "smooth_quartz")
    for a in range(8):
        I.set(mx + round(2.9 * math.cos(a * 0.785)), 15, mz + round(2.9 * math.sin(a * 0.785)), "white_stained_glass_pane")
    I.set(mx, 15, mz, "pearlescent_froglight")
    I.set(mx, 16, mz, "pearlescent_froglight")
    I.disk(mx, 17, mz, 2.2, "quartz_slab[type=bottom]")
    I.set(mx, 18, mz, "lightning_rod[facing=up]")
    I.box(mx + 2, 1, mz, mx + 2, 2, mz, None)
    for y in range(1, 14):
        I.set(mx - 1, y, mz, "ladder[facing=east]")
    # --- Причал в лагуну с юга ---
    for z in range(-20, -11):
        I.set(-1, 0, z, "birch_planks"); I.set(0, 0, z, "stripped_birch_wood[axis=z]"); I.set(1, 0, z, "birch_planks")
        if z % 3 == 0:
            for sx in (-1, 1):
                t = I.top(sx, z, ymax=-1)
                for y in range(t + 1, 0):
                    I.set(sx, y, z, "stripped_birch_log[axis=y]")
            I.set(-2, 1, z, "birch_fence"); I.set(2, 1, z, "birch_fence")
    I.box(-2, 0, -12, 2, 0, -10, "birch_planks")
    # --- Загоны-гнездовья (песчаные круги с низкой оградой) ---
    for cx, cz in ((-17, 4), (16, -6), (-6, 22)):
        for a in range(0, 360, 20):
            px, pz = cx + 3.4 * math.cos(math.radians(a)), cz + 3.4 * math.sin(math.radians(a))
            if (a // 20) % 6 != 0:
                t = I.top(px, pz)
                I.set(px, t + 1, pz, "bamboo_fence")
    # ворота к северной косе: две арки из выбеленного плавника-кости (найденные китовые рёбра)
    for z in (26, 30):
        I.box(-4, 1, z, -4, 4, z, "bone_block[axis=y]")
        I.box(4, 1, z, 4, 4, z, "bone_block[axis=y]")
        I.box(-4, 5, z, 4, 5, z, "bone_block[axis=x]")


def stage3_decor(I):
    # пальмы — каждая вручную
    for x, z, lean, h in ((-12, 22, (1, 1), 7), (12, 20, (-1, 1), 8), (-22, -4, (1, 0), 6),
                          (22, -2, (-1, 0), 7), (8, -24, (0, -1), 6), (-7, 33, (0, 1), 5)):
        _palm(I, x, z, lean, h)
    # яйца в гнездовьях
    for cx, cz in ((-17, 4), (16, -6), (-6, 22)):
        for dx, dz, n in ((0, 0, 4), (1, 1, 2), (-1, 1, 3), (1, -1, 1), (-2, 0, 2), (0, 2, 1)):
            t = I.top(cx + dx, cz + dz)
            I.set(cx + dx, t + 1, cz + dz, f"turtle_egg[eggs={n},hatch={(dx + dz) % 3 if n < 3 else 0}]")
    # внутри станции
    x0, z0 = 20, 15
    I.set(x0 + 2, 4, z0 - 2, "cartography_table"); I.set(x0 + 2, 4, z0 + 2, "chiseled_bookshelf[facing=west]")
    I.set(x0 + 1, 4, z0 + 2, "barrel[facing=up]"); I.set(x0, 6, z0, "lantern[hanging=true]")
    I.set(x0 - 1, 4, z0 - 2, "light_blue_bed[facing=south,part=head]")
    I.set(x0 - 1, 4, z0 - 1, "light_blue_bed[facing=south,part=foot]")
    I.set(x0 + 1, 4, z0 - 2, "decorated_pot[facing=north]")
    # водоросли и огурцы в лагуне
    for x in range(-LAG_RX, LAG_RX + 1):
        for z in range(-LAG_RZ - 1, LAG_RZ):
            if lagoon(x, z) and I.get(x, -2, z) == "water":
                t = I.top(x, z, ymax=-2)
                r = I.rnd.random()
                if I.get(x, t + 1, z) != "water":
                    continue
                if r < 0.18:
                    I.set(x, t + 1, z, "seagrass")
                elif r < 0.22 and I.get(x, t + 2, z) == "water" and I.get(x, t + 3, z) == "water":
                    I.set(x, t + 1, z, "kelp_plant"); I.set(x, t + 2, z, "kelp")
                elif r < 0.25:
                    I.set(x, t + 1, z, "sea_pickle[pickles=3,waterlogged=true]")
    # плавник-коряги и сухая трава на дюнах
    for x, z, ax in ((-10, -22, "x"), (14, 10, "z"), (-19, 12, "z"), (5, 25, "x")):
        t = I.top(x, z)
        for k in range(3):
            I.set(x + (k if ax == "x" else 0), t + 1, z + (k if ax == "z" else 0), f"stripped_oak_log[axis={ax}]")
    for x in range(-26, 27):
        for z in range(-30, 42):
            t = I.top(x, z)
            if t is None or t < 0 or lagoon(x, z) or I.has(x, t + 1, z) or I.get(x, t, z) != "sand":
                continue
            r = I.rnd.random()
            if r < 0.05:
                I.set(x, t + 1, z, "short_dry_grass")
            elif r < 0.065:
                I.set(x, t + 1, z, "tall_dry_grass")
            elif r < 0.072:
                I.set(x, t + 1, z, "dead_bush")
    # ракушки-«маячки» дорожки к воде: сундучки-бочки? — нет, раковины из белой керамики
    for k, (x, z) in enumerate(((-3, 20), (-2, 18), (-1, 16), (0, 14), (1, 12))):
        t = I.top(x, z)
        if t is not None and not I.has(x, t + 1, z) and t >= -1:
            I.set(x, t + 1, z, "white_candle[candles=%d,lit=false]" % (1 + k % 4))
    # мох на дюнах северной косы
    for x in range(-12, 2):
        for z in range(27, 36):
            if I.get(x, I.top(x, z) or 0, z) == "moss_block" and I.rnd.random() < 0.3 and not I.has(x, (I.top(x, z) or 0) + 1, z):
                I.set(x, I.top(x, z) + 1, z, "moss_carpet")


def stage4_secrets(I):
    # табличка — на свае под причалом: видна только нырнувшему
    I.secret_sign(2, -2, -18, "birch_wall_sign[facing=east,waterlogged=true]", "плыви к луне")
    I.mob_spawn(0, -3, -1)
    I.set_biome("beach")
    I.set_biome("warm_ocean", -LAG_RX, -10, -LAG_RZ - 2, LAG_RX, 0, LAG_RZ)


def stage5_extra(I):
    # островки-гнёзда: песчаные отмели с кладками
    babies = [(-8, -46, 3), (6, -55, 2.5), (-3, -64, 2)]
    for bx, bz, r in babies:
        I.ball(bx, -2, bz, r, "sandstone", squash=0.5)
        I.disk(bx, -1, bz, r - 0.6, "sand")
        I.set(bx, 0, bz, "turtle_egg[eggs=2,hatch=1]")
        for y in range(1, 5):
            I.set(bx, -2 - round(r * 0.5) - y, bz, "smooth_sandstone" if y < 4 else "calcite")
    # ракушка-островок
    I.ball(48, 6, 20, 4, "smooth_quartz", squash=0.7)
    I.ball(48, 7, 20, 3, "pink_terracotta", squash=0.7, keep=False)
    I.disk(48, 9, 20, 1.5, "bone_block[axis=y]")
    I.set(48, 10, 20, "white_candle[candles=3,lit=false]")
    # облака-волны
    for cx, cy, cz in ((-46, 14, 0), (40, 18, -40), (-30, 22, 46)):
        for k in range(5):
            I.ball(cx + k * 3, cy, cz + (k % 2), 2.2, "white_wool", squash=0.45, keep=True)
    # висячие корни-водоросли под атоллом
    for k in range(22):
        a = k * 2.4
        d = 4 + (k * 5) % 20
        x, z = round(d * math.cos(a)), round(d * 1.1 * math.sin(a))
        lo = None
        for y in range(-48, 0):
            if I.has(x, y, z):
                lo = y; break
        if lo is None:
            continue
        for y in range(1, 3 + k % 6):
            I.set(x, lo - y, z, "rooted_dirt" if y < 2 + k % 6 else "hanging_roots")
    # низ атолла: сталактиты песчаника и известняка, мёртвые кораллы и ракушки, морские фонари
    I.underside(rock=("sandstone", "calcite", "diorite"), wall="sandstone_wall", tip="dead_horn_coral_block",
                hang=("dead_brain_coral_block", "bone_block[axis=y]"), light="sea_lantern", density=0.05, maxlen=6, seed=51)
    I.pebbles(12, ("sandstone", "calcite", "sand", "dead_tube_coral_block"), rmin=40, rmax=64, seed=51)
    I.prop_falling()
