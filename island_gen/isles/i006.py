"""Остров 6 — Тропическая рыба. Атолл-подкова вокруг тёплой рифовой лагуны: коралловые сады под водой,
хижина смотрителя рифа на сваях, полосатый маяк, у юго-восточного берега — выветренный «грот-валун» из
песчаника с ракушечником, к нему ведут ступени-волны."""
import math

NAME = "Коралловая Подкова"
BRIDGE = dict(deck="smooth_sandstone", slab="cut_sandstone_slab[type=bottom]", edge="orange_terracotta",
              rail="cherry_fence", post="stripped_cherry_log[axis=y]", light="sea_lantern")

LAG_R = 12.5          # радиус лагуны
LAG_C = (2, -1)       # центр лагуны слегка смещён


def _lag_d(x, z):
    return math.hypot(x - LAG_C[0], z - LAG_C[1])


def _floor(x, z):
    d = _lag_d(x, z)
    return int(-8 + (d / LAG_R) ** 2 * 6)


def stage1_island(I):
    rim = I.noise(1, 0.05, 0.14)
    dune = I.noise(2, 0.08, 0.2)
    root = I.noise(3, 0.1, 0.3)

    def R(x, z):
        a = math.atan2(z, x)
        return 30 + rim(x, z) * 4 + 2 * math.sin(a * 3 + 0.7)

    def inside(x, z):
        return math.hypot(x, z) <= R(x, z)

    def top(x, z):
        if _lag_d(x, z) <= LAG_R:
            return _floor(x, z)
        d = math.hypot(x, z)
        edge = R(x, z) - d
        h = 1 + dune(x, z) * 2 + min(edge, 6) * 0.25
        return int(h) if edge > 2 else 0

    def bottom(x, z):
        d = math.hypot(x, z) / R(x, z)
        return int(-10 - (1 - d) ** 1.6 * 34 - root(x, z) * 4)

    def layers(x, y, z, dep):
        if _lag_d(x, z) <= LAG_R:
            return "sand" if dep < 2 else "sandstone" if dep < 5 else "smooth_sandstone" if y > -14 else "orange_terracotta"
        if dep == 0:
            return "sand"
        if dep < 3:
            return "sand" if dep == 1 else "sandstone"
        band = (y + int(root(x, z) * 2)) % 7
        if y < -12:
            return ("orange_terracotta", "yellow_terracotta", "white_terracotta", "terracotta",
                    "orange_terracotta", "pink_terracotta", "light_gray_terracotta")[band]
        return "sandstone" if band < 4 else "smooth_sandstone" if band < 6 else "chiseled_sandstone"

    I.landmass(inside, top, bottom, layers)
    # вода лагуны
    for x in range(-16, 20):
        for z in range(-18, 18):
            if _lag_d(x, z) <= LAG_R:
                for y in range(_floor(x, z) + 1, 0):
                    I.set(x, y, z, "water")
    I.set_biome("warm_ocean", -20, -48, -20, 24, 60, 20)
    I.set_biome("beach")


def stage2_buildings(I):
    # --- хижина смотрителя рифа на сваях над лагуной (северная часть) ---
    hx, hz = -3, -10
    for px, pz in ((hx - 3, hz - 2), (hx + 3, hz - 2), (hx - 3, hz + 2), (hx + 3, hz + 2)):
        for y in range(_floor(px, pz) + 1, 2):
            I.set(px, y, pz, "stripped_cherry_log[axis=y]")
    I.box(hx - 3, 1, hz - 2, hx + 3, 1, hz + 2, "cherry_planks")
    I.walls(hx - 3, 2, hz - 2, hx + 3, 4, hz + 2, "white_concrete")
    for x in range(hx - 3, hx + 4):
        I.set(x, 2, hz - 2, "light_blue_concrete"); I.set(x, 2, hz + 2, "light_blue_concrete")
    for z in range(hz - 2, hz + 3):
        I.set(hx - 3, 2, z, "light_blue_concrete"); I.set(hx + 3, 2, z, "light_blue_concrete")
    I.clear(hx - 3, 2, hz + 2, hx - 3, 2, hz + 2)
    I.set(hx, 2, hz + 2, "cherry_door[facing=south,half=lower,hinge=left]")
    I.set(hx, 3, hz + 2, "cherry_door[facing=south,half=upper,hinge=left]")
    for wx in (hx - 2, hx + 2):
        I.set(wx, 3, hz - 2, "light_blue_stained_glass_pane[east=true,west=true]")
        I.set(wx, 3, hz + 2, "light_blue_stained_glass_pane[east=true,west=true]")
    I.set(hx - 3, 3, hz, "glass_pane[north=true,south=true]")
    I.set(hx + 3, 3, hz, "glass_pane[north=true,south=true]")
    # крыша — полосатая, как плавник рыбы
    for k in range(4):
        col = ("orange_terracotta", "white_terracotta")[k % 2]
        I.box(hx - 4 + k, 5 + k, hz - 3, hx + 4 - k, 5 + k, hz + 3, col)
    I.clear(hx - 2, 5, hz - 2, hx + 2, 7, hz + 2)
    for k in range(3):
        I.box(hx - 3 + k, 5 + k, hz - 2, hx + 3 - k, 5 + k, hz + 2, None)
    # причал с хижины на берег и мостки к югу
    for z in range(hz + 3, hz + 8):
        I.set(hx, 1, z, "cherry_planks"); I.set(hx - 1, 1, z, "cherry_slab[type=bottom]"); I.set(hx + 1, 1, z, "cherry_slab[type=bottom]")
    for x in range(hx + 4, hx + 9):
        I.set(x, 1, hz, "cherry_planks")
        I.set(x, 2, hz - 1, "cherry_fence")
    # --- маяк-ракушка на западном берегу ---
    lx, lz = -22, 9
    for y in range(1, 15):
        r = 3.2 - y * 0.12
        col = "white_concrete" if (y // 2) % 2 == 0 else "orange_concrete"
        I.disk(lx, y, lz, r, col, hollow=True)
        I.disk(lx, y, lz, r - 1, None)
    I.disk(lx, 0, lz, 3.2, "smooth_sandstone")
    I.set(lx + 3, 1, lz, None); I.set(lx + 3, 2, lz, None)
    I.set(lx + 2, 1, lz, None); I.set(lx + 2, 2, lz, None)
    for y in range(1, 15):
        I.set(lx - 1, y, lz, "ladder[facing=east]")
    I.set(lx - 2, 0, lz, "smooth_sandstone")
    I.disk(lx, 15, lz, 2.6, "cut_sandstone")
    for a in range(8):
        ax = lx + round(2.6 * math.cos(a * math.pi / 4)); az = lz + round(2.6 * math.sin(a * math.pi / 4))
        I.set(ax, 16, az, "cherry_fence")
    I.set(lx, 16, lz, "sea_lantern"); I.set(lx, 17, lz, "light_blue_stained_glass")
    I.set(lx, 18, lz, "sea_lantern")
    I.set(lx, 19, lz, "orange_concrete"); I.set(lx, 20, lz, "end_rod[facing=up]")
    I.clear(lx - 1, 15, lz, lx - 1, 15, lz)
    I.set(lx - 1, 15, lz, "ladder[facing=east]")
    # --- выветренный грот-валун из песчаника и ракушечника (юго-восток), полый внутри ---
    fx, fy, fz = 13, 6, 15
    rough = I.noise(61, 0.2, 0.45)
    for dx in range(-8, 9):
        for dy in range(-5, 6):
            for dz in range(-5, 6):
                e = (dx / 7.5) ** 2 + (dy / 4.6) ** 2 + (dz / 4.0) ** 2 + 0.18 * rough(fx + dx + dy, fz + dz)
                if e > 1:
                    continue
                layer = (fy + dy) % 4
                b = ("sandstone", "smooth_sandstone", "calcite", "cut_sandstone")[layer]
                if rough(dx * 2, dz * 2 + dy) > 0.55:
                    b = "dead_brain_coral_block"                     # вросшие кораллы
                I.set(fx + dx, fy + dy, fz + dz, b if e > 0.5 else None)
    # «окна» выветривания
    for (a, b_, c) in ((-3, 2, -4), (2, 3, 4), (-6, 0, 2)):
        I.set(fx + a, fy + b_, fz + c, None)
    # вход-пещера со стороны пляжа
    I.clear(fx + 7, fy - 1, fz, fx + 7, fy, fz)
    I.clear(fx + 6, fy - 1, fz, fx + 6, fy, fz)
    I.set(fx + 6, fy - 2, fz, "smooth_sandstone")
    # каменная «нога» под валуном
    for y in range(1, fy - 3):
        I.disk(fx - 1, y, fz, 2.4 - y * 0.15, "sandstone")
    I.set(fx - 1, fy - 4, fz, "smooth_sandstone")
    # ступени-волны ко входу
    for k, (sx, sy) in enumerate(((fx + 11, 1), (fx + 10, 2), (fx + 9, 3), (fx + 8, 4))):
        I.box(sx, 0, fz, sx, sy - 1, fz, "prismarine_bricks")
        I.set(sx, sy, fz, "dark_prismarine_slab[type=bottom]" if k % 2 else "prismarine_brick_slab[type=bottom]")
    # --- беседка-зонт на пляже ---
    ux, uz = 8, -22
    for y in range(1, 5):
        I.set(ux, y, uz, "stripped_cherry_log[axis=y]")
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            d = math.hypot(dx, dz)
            if d <= 3.3:
                I.set(ux + dx, 5 if d < 2 else 4, uz + dz, ("lime_wool", "yellow_wool", "magenta_wool")[int(math.atan2(dz, dx) * 3 / math.pi + 3) % 3])
    I.set(ux, 6, uz, "lime_wool")
    for dx, dz in ((2, 0), (-2, 0), (0, 2)):
        I.set(ux + dx, 1, uz + dz, "white_carpet" if dx else "yellow_carpet")
        I.set(ux + dx, 0, uz + dz, "sand")
    I.set(ux + 1, 1, uz + 1, "decorated_pot")


def stage3_decor(I):
    rnd = I.rnd
    # коралловые сады на дне лагуны
    reef = ("brain", "tube", "fire", "bubble", "horn")
    for x in range(-12, 16):
        for z in range(-15, 13):
            d = _lag_d(x, z)
            if d > LAG_R - 0.5:
                continue
            f = _floor(x, z)
            if f + 1 > -2:
                continue
            k = reef[(x * 3 + z * 7) % 5 if (x + z) % 3 else (x - z) % 5]
            r = rnd.random()
            if r < 0.18:
                I.set(x, f, z, k + "_coral_block")
                I.set(x, f + 1, z, k + "_coral[waterlogged=true]")
            elif r < 0.33:
                I.set(x, f + 1, z, k + "_coral_fan[waterlogged=true]")
            elif r < 0.45:
                I.set(x, f + 1, z, "seagrass")
            elif r < 0.5:
                I.set(x, f + 1, z, f"sea_pickle[pickles={1 + (x * z) % 4},waterlogged=true]")
    # три коралловых «башни» в лагуне
    for (cx, cz, k, h) in ((-4, 4, "fire", 4), (7, 3, "tube", 3), (4, -7, "brain", 4)):
        f = _floor(cx, cz)
        for y in range(f, f + h):
            I.set(cx, y, cz, k + "_coral_block")
            for dx, dz, fan in ((1, 0, "east"), (-1, 0, "west"), (0, 1, "south"), (0, -1, "north")):
                if (y + dx + dz) % 2 == 0 and I.get(cx + dx, y, cz + dz) == "water":
                    I.set(cx + dx, y, cz + dz, f"{k}_coral_wall_fan[facing={fan},waterlogged=true]")
        I.set(cx, f + h, cz, k + "_coral[waterlogged=true]")
    # пальмы с изогнутыми стволами
    palms = ((-17, -14, 1, 0), (-25, -3, 0, 1), (20, -14, -1, 0), (-10, 22, 0, -1), (24, 10, -1, 0), (-15, 18, 1, -1))
    for (px, pz, bx, bz) in palms:
        y0 = (I.top(px, pz) or 0) + 1
        x, z = px, pz
        for h in range(8):
            if h in (3, 6):
                x += bx; z += bz
            I.set(x, y0 + h, z, "jungle_log[axis=y]")
        ty = y0 + 8
        I.set(x, ty, z, "jungle_leaves")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            for s in range(1, 5 if dx * dz == 0 else 4):              # вайи пальмы свисают к концам
                I.set(x + dx * s, ty - (0, 0, 0, 1, 2)[s], z + dz * s, "jungle_leaves")
            if dx * dz == 0:
                I.set(x + dx * 4, ty - 3, z + dz * 4, "jungle_leaves")
        I.set(x + 1, ty - 1, z, "cocoa[age=2,facing=west]")
        I.set(x, ty - 1, z + 1, "cocoa[age=1,facing=north]")
    # ракушки и выброшенные кораллы на песке
    for i in range(60):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(15, 28)
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        t = I.top(x, z)
        if t is None or not I.get(x, t, z).startswith("sand") or I.has(x, t + 1, z):
            continue
        I.set(x, t + 1, z, ("dead_brain_coral_fan", "dead_tube_coral", "dead_horn_coral_fan", "dead_bush", "short_grass")[i % 5])
    # ограда из песчаника вдоль внутренней кромки лагуны с морскими фонарями
    for a in range(0, 360, 6):
        x = round(LAG_C[0] + math.cos(math.radians(a)) * (LAG_R + 1.3))
        z = round(LAG_C[1] + math.sin(math.radians(a)) * (LAG_R + 1.3))
        if -7 <= x <= 1 and z < -6:
            continue
        t = I.top(x, z)
        if t is None:
            continue
        if a % 36 == 0:
            I.set(x, t + 1, z, "sandstone_wall"); I.set(x, t + 2, z, "sea_lantern")
        elif a % 12 == 0:
            I.set(x, t + 1, z, "cut_sandstone_slab[type=bottom]")
    # гирлянда флажков-рыбок от хижины к зонту
    for i, x in enumerate(range(1, 9)):
        I.set(x, 5, -15 - i, ("orange_stained_glass", "white_stained_glass", "yellow_stained_glass")[i % 3])
    # сети и бочки у хижины
    I.set(-7, 2, -9, "barrel[facing=up]"); I.set(-7, 3, -9, "cobweb")
    I.set(1, 2, -9, "composter[level=3]")
    I.set(-1, 2, -11, "cherry_trapdoor[facing=north,half=bottom,open=false]")
    I.set(-5, 2, -11, "loom[facing=south]")
    I.set(-3, 2, -11, "cherry_slab[type=bottom]")
    I.set(-3, 3, -11, "potted_dead_bush")
    I.set(-5, 3, -11, "lantern[hanging=false]")
    # трава на песке в глубине атолла
    for i in range(80):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(16, 26)
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        t = I.top(x, z)
        if t is not None and I.get(x, t, z) == "sand" and t >= 1:
            I.set(x, t, z, "grass_block") if i % 4 == 0 else None
            if I.get(x, t, z) == "grass_block" and not I.has(x, t + 1, z):
                I.set(x, t + 1, z, ("fern", "short_grass", "orange_tulip", "allium")[i % 4])


def stage4_secrets(I):
    # Сундук 1 — в глубине грота-валуна: по ступеням-волнам ко входу, внутри полумрак
    fx, fy, fz = 13, 6, 15
    I.box(fx - 3, fy - 3, fz - 1, fx + 7, fy - 3, fz + 1, "smooth_sandstone")
    I.clear(fx - 1, fy - 2, fz, fx + 7, fy, fz)
    I.set(fx + 7, fy - 2, fz, "smooth_sandstone"); I.set(fx + 6, fy - 2, fz, "smooth_sandstone")
    I.secret_chest(fx - 2, fy - 2, fz, "east", items=[("tropical_fish_bucket", 1, "Ведро с рифовой рыбкой"),
                                                       ("tube_coral_fan", 6), ("heart_of_the_sea", 1, "Сердце рифа")],
                   block="barrel")
    # Сундук 2 — на дне лагуны в пещерке под коралловой аркой
    cx, cz = 8, 8
    f = _floor(cx, cz)
    I.box(cx - 1, f - 2, cz - 1, cx + 1, f - 1, cz + 1, "sandstone")
    I.set(cx, f, cz, "water")
    I.box(cx - 2, f + 3, cz - 1, cx + 2, f + 3, cz + 1, "horn_coral_block")
    for dx in (-2, 2):
        for y in range(f + 1, f + 3):
            I.set(cx + dx, y, cz, "horn_coral_block")
    I.secret_chest(cx, f, cz, "north", items=[("nautilus_shell", 2, "Раковина лагуны"), ("prismarine_crystals", 8),
                                             ("sea_pickle", 4)], block="chest")
    I.set(cx, f, cz, I.get(cx, f, cz).replace("[facing=north]", "[facing=north,waterlogged=true]"))
    for dz in (-1, 1):
        I.set(cx, f + 1, cz + dz, "tall_seagrass[half=lower]"); I.set(cx, f + 2, cz + dz, "tall_seagrass[half=upper]")
    # рыба живёт в лагуне
    I.mob_spawn(-5, -4, -2)


def stage5_extra(I):
    rnd = I.rnd
    # песчаные островки-спутники с пальмой и затопленной чашей
    for (cx, cz, r, y) in ((-46, -30, 5, -4), (44, 34, 4, 2), (-38, 44, 3.5, -8), (50, -24, 3, 6)):
        for dx in range(-6, 7):
            for dz in range(-6, 7):
                d = math.hypot(dx, dz)
                if d > r:
                    continue
                depth = int((r - d) * 1.8) + 2
                for k in range(depth):
                    I.set(cx + dx, y - k, cz + dz, "sand" if k == 0 else "sandstone" if k < 3 else "orange_terracotta")
        for h in range(1, 5):
            I.set(cx + (1 if h > 3 else 0), y + h, cz, "jungle_log[axis=y]")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            I.set(cx + 1 + dx, y + 5, cz + dz, "jungle_leaves"); I.set(cx + 1 + dx * 2, y + 4, cz + dz * 2, "jungle_leaves")
        I.set(cx + 1, y + 5, cz, "jungle_leaves")
    # висячие терракотовые сталактиты и капельник под атоллом
    for i in range(40):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(4, 26)
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        low = None
        for y in range(-48, 0):
            if I.has(x, y, z):
                low = y; break
        if low is None:
            continue
        ln = 2 + (i % 5)
        for k in range(1, ln):
            I.set(x, low - k, z, ("orange_terracotta", "yellow_terracotta", "white_terracotta")[(i + k) % 3])
        I.set(x, low - ln, z, "pointed_dripstone[vertical_direction=down,thickness=frustum]")
        I.set(x, low - ln - 1, z, "pointed_dripstone[vertical_direction=down,thickness=tip]")
    # облачка-«пена прибоя» из белой шерсти
    for (cx, cy, cz) in ((-30, 14, 30), (34, 18, -36), (-52, 6, 2)):
        for dx in range(-4, 5):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) * 2 < 6:
                    I.set(cx + dx, cy, cz + dz, "white_wool")
                    if abs(dx) < 2:
                        I.set(cx + dx, cy + 1, cz + dz, "white_wool")
    # низ — не «барабан»: срезаем в рваный перевёрнутый конус, затем сталактиты из песчаника и кораллов
    I.taper(R=31, depth=36, keep=2, power=1.15, wobble=2.5,
            only={"sand", "sandstone", "smooth_sandstone", "chiseled_sandstone", "terracotta", "orange_terracotta",
                  "yellow_terracotta", "white_terracotta", "pink_terracotta", "light_gray_terracotta"}, seed=6)
    I.underside(rock=("sandstone", "smooth_sandstone", "orange_terracotta"), wall="sandstone_wall",
                tip="dead_brain_coral_block", hang=("dead_tube_coral_block", "bone_block[axis=y]"),
                light="sea_lantern", density=0.06, maxlen=6, seed=6)
    I.pebbles(12, ("sandstone", "sand", "dead_horn_coral_block", "smooth_sandstone"), rmin=36, rmax=62, seed=6)
    I.prop_falling()
