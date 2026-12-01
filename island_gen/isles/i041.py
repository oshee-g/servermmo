"""Остров 41 — Норная Луговина. Холмистый луг с одной длинной извилистой грядой, уходящей на северо-запад,
весь изрыт кроличьими норами. За грядой — клеверная поляна-загон, на южном краю — морковные гряды
и гигантская полузарытая морковь, на холме — каменный круг «Лунного кролика», ясли с сеном."""
import math

NAME = "Норная Луговина"
BRIDGE = dict(deck="rooted_dirt", slab="birch_slab[type=bottom]", edge="stripped_birch_wood[axis=y]",
              rail="birch_fence", post="stripped_birch_log[axis=y]", light="ochre_froglight")

HEAD = (0, 4, 27)                       # центр основного луга, радиус
EARS = [(-12, -16, -25, -24), (-25, -24, -33, -16)]  # извилистая гряда из двух колен (x1,z1,x2,z2)
MOUNDS = [(-14, 10, 7, 5), (12, 14, 6, 4), (2, -6, 6, 3), (-18, -8, 5, 4), (19, -4, 5, 3)]  # норные холмы x,z,r,h


def _seg_d(x, z, a):
    x1, z1, x2, z2 = a
    dx, dz = x2 - x1, z2 - z1
    t = max(0.0, min(1.0, ((x - x1) * dx + (z - z1) * dz) / (dx * dx + dz * dz)))
    return math.hypot(x - x1 - dx * t, z - z1 - dz * t), t


def _shape(I):
    nz = I.noise(1, 0.08, 0.2)
    def edge(x, z):
        """>0 внутри. Возвращает «запас» до берега."""
        hx, hz, hr = HEAD
        m = hr + nz(x, z) * 2.2 - math.hypot(x - hx, z - hz)
        for a in EARS:
            d, t = _seg_d(x, z, a)
            w = 7.0 - 2.5 * t + nz(x + 50, z) * 1.8   # гряда сужается к концу, край рваный
            m = max(m, w - d)
        # клеверная низина за грядой — неправильной формы лопасть
        m = max(m, 14.0 - math.hypot(x / 1.35, z + 25) + nz(x, z + 40) * 2.2)
        return m
    return edge


def _hill(I):
    hn = I.noise(2, 0.05, 0.12)
    def h(x, z):
        y = 1 + hn(x, z) * 1.4
        for mx, mz, r, mh in MOUNDS:
            d = math.hypot(x - mx, z - mz)
            if d < r:
                y += mh * (math.cos(d / r * math.pi) + 1) / 2
        for a in EARS:                       # гряда — гребень, поднятый к концу
            d, t = _seg_d(x, z, a)
            if d < 7:
                y += (3 + 4 * t) * max(0, 1 - d / 7)
        return y
    return h


def stage1_island(I):
    edge, h = _shape(I), _hill(I)
    rn = I.noise(3, 0.1, 0.3)
    def bottom(x, z):
        m = edge(x, z)
        r = math.hypot(x, z)
        # «морковный» корень: острый конус, смещённый к югу
        return max(-42, int(-3 - min(m, 14) * 1.6 - max(0, 18 - math.hypot(x, z - 8)) * 1.3 + rn(x, z) * 2))
    def layers(x, y, z, dep):
        if dep == 0:
            return "grass_block"
        if dep < 3:
            return "dirt" if (x + z + y) % 7 else "rooted_dirt"
        if dep < 5:
            return "coarse_dirt" if (x * 3 + z) % 5 else "packed_mud"
        if y < -22:
            return "dripstone_block" if (x + y) % 4 == 0 else "tuff"
        return "stone" if (x * 7 + z * 3 + y) % 9 else "andesite"
    I.landmass(lambda x, z: edge(x, z) > 0, lambda x, z: h(x, z), bottom, layers)
    # норы: извилистые тоннели под холмами
    tunnels = [[(-14, 2, 3), (-14, 0, 8), (-10, -1, 12), (-4, -2, 13), (3, -2, 11), (9, -1, 14), (12, 2, 19)],
               [(2, 3, -2), (2, 1, -7), (-3, 0, -9), (-9, -1, -9), (-18, 2, -5)],
               [(19, 2, -9), (19, 0, -4), (17, -1, 2), (12, 0, 9)]]
    for path in tunnels:
        for (x1, y1, z1), (x2, y2, z2) in zip(path, path[1:]):
            n = max(abs(x2 - x1), abs(z2 - z1)) * 2
            for i in range(n + 1):
                t = i / n
                cx, cy, cz = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, z1 + (z2 - z1) * t
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for dy in (0, 1):
                            I.air(round(cx + dx), round(cy + dy), round(cz + dz))
                        fy = round(cy) - 1
                        if I.has(round(cx + dx), fy, round(cz + dz)):
                            I.set(round(cx + dx), fy, round(cz + dz), "coarse_dirt")
    # подземная кладовая морковки (камера на перекрёстке нор)
    I.ball(-4, 0, 13, 3.6, None, squash=0.6)
    I.disk(-4, -2, 13, 3.5, "rooted_dirt")
    # ручеёк-«поилка» вдоль левой щеки
    for i, (x, z) in enumerate([(-22, 6), (-21, 8), (-20, 10), (-19, 12), (-17, 14), (-15, 15)]):
        y = int(h(x, z))
        I.set(x, y, z, "water"); I.set(x, y - 1, z, "mud")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if not I.has(x + dx, y, z + dz):
                I.set(x + dx, y, z + dz, "mossy_cobblestone")


def _y(I, x, z):
    return I.top(x, z)


def stage2_buildings(I):
    # --- кроличья ферма-крольчатник на сваях (у правой щеки) ---
    bx, bz = 17, 10
    by = _y(I, bx, bz) + 2
    for px, pz in ((bx - 3, bz - 2), (bx + 3, bz - 2), (bx - 3, bz + 2), (bx + 3, bz + 2)):
        g = _y(I, px, pz)
        I.box(px, g + 1, pz, px, by - 1, pz, "stripped_birch_log[axis=y]")
    I.box(bx - 3, by, bz - 2, bx + 3, by, bz + 2, "birch_planks")
    for x in range(bx - 3, bx + 4):
        for z in (bz - 2, bz + 2):
            I.set(x, by + 1, z, "birch_trapdoor[facing=north,half=bottom,open=true]" if z == bz - 2 else
                  "birch_trapdoor[facing=south,half=bottom,open=true]")
    I.box(bx - 3, by + 1, bz - 1, bx - 3, by + 1, bz + 1, "white_wool")
    I.box(bx + 3, by + 1, bz - 1, bx + 3, by + 1, bz + 1, "white_wool")
    I.box(bx - 2, by + 1, bz - 1, bx + 2, by + 1, bz + 1, "hay_block[axis=x]")
    I.set(bx, by + 1, bz, "composter[level=3]")
    for i, z in enumerate(range(bz - 3, bz + 4)):
        yy = by + 2 + min(i, 6 - i)
        I.box(bx - 4, yy, z, bx + 4, yy, z, "dark_oak_slab[type=bottom]" if i in (0, 6) else "moss_block")
    I.box(bx - 4, by + 5, bz, bx + 4, by + 5, bz, "stripped_dark_oak_log[axis=x]")
    # лесенка к крольчатнику
    for k in range(1, 3):
        I.set(bx - 4 - k, by + 1 - k, bz, "birch_stairs[facing=east,half=bottom]")

    # --- гигантская полузарытая морковь на южном краю ---
    cx, cz = -6, 24
    gy = _y(I, cx, cz)
    for i in range(11):
        r = 2.6 - i * 0.22
        x = cx + i
        for dy in range(-3, 4):
            for dz in range(-3, 4):
                if math.hypot(dy, dz) <= r:
                    b = "orange_terracotta" if (i + dy) % 3 else "orange_glazed_terracotta[facing=east]"
                    I.set(x, gy + 1 + dy, cz + dz, b)
    for dx, dy, dz in ((-1, 2, 0), (-2, 3, 1), (-2, 4, -1), (-3, 5, 0), (-1, 3, -2), (-2, 2, 2), (-3, 3, 2), (-3, 4, -2)):
        I.set(cx + dx, gy + 1 + dy, cz + dz, "azalea_leaves" if dy % 2 else "green_wool")

    # --- каменный круг «Лунного кролика» на холме ---
    rx, rz = 0, -12
    ry = _y(I, rx, rz)
    for k in range(7):
        a = k / 7 * 2 * math.pi
        px, pz = round(rx + 7 * math.cos(a)), round(rz + 7 * math.sin(a))
        g = _y(I, px, pz)
        hgt = 3 + (k % 3)
        I.box(px, g + 1, pz, px, g + hgt, pz, "calcite")
        I.set(px, g + hgt + 1, pz, "smooth_quartz_slab[type=bottom]" if k % 2 else "diorite_wall")
    I.disk(rx, ry, rz, 3.2, "smooth_stone")
    I.disk(rx, ry, rz, 1.6, "chiseled_quartz_block")
    # «луна» на стеле: диск из перламутровой лягушачьей лампы и кальцита с серыми «морями»-кратерами
    sx, sz = rx, rz - 4
    I.box(sx, ry + 1, sz, sx, ry + 4, sz, "polished_diorite")
    moon = ["..###..", ".##o##.", "####oo#", "#o#####", "#####o#", ".#o###.", "..###.."]
    for j, row in enumerate(moon):
        for i, c in enumerate(row):
            if c == "#":
                I.set(sx - 3 + i, ry + 11 - j, sz, "pearlescent_froglight" if (i + j) % 4 else "white_concrete")
            elif c == "o":
                I.set(sx - 3 + i, ry + 11 - j, sz, "light_gray_concrete")

    # --- кладовая в норе: бочки и полки с корнеплодами ---
    I.box(-7, -1, 11, -7, 0, 11, "barrel[facing=up,open=false]")
    I.set(-1, -1, 15, "barrel[facing=east,open=false]")
    I.set(-6, -1, 16, "spruce_planks"); I.set(-6, 0, 16, "potted_dandelion")
    for x in range(-6, -1):
        I.set(x, 1, 10, "spruce_slab[type=top]")
    I.set(-4, 2, 13, "hanging_roots")
    I.set(-2, -1, 11, "decorated_pot[facing=north]")
    # входы в норы обрамлены корнями-аркой из мангровых корней
    for (x, y, z) in ((-14, 2, 3), (2, 3, -2), (19, 2, -9), (12, 2, 19), (-18, 2, -5)):
        g = _y(I, x, z) or y
        for dx in (-2, 2):
            I.set(x + dx, g + 1, z, "mangrove_roots")
        I.set(x - 1, g + 2, z, "mangrove_roots"); I.set(x + 1, g + 2, z, "mangrove_roots")
        I.set(x, g + 2, z, "muddy_mangrove_roots")

    # --- загон «Клеверная поляна» в низине за грядой: живая изгородь на каменном цоколе ---
    for z in range(-35, -22):
        for x in (-8, 8):
            g = _y(I, x, z)
            I.set(x, g + 1, z, "mossy_stone_bricks"); I.set(x, g + 2, z, "flowering_azalea_leaves")
    for zz, fc in ((-35, "north"), (-23, "south")):
        for x in range(-8, 9):
            g = _y(I, x, zz)
            if x:
                I.set(x, g + 1, zz, "mossy_stone_bricks"); I.set(x, g + 2, zz, "flowering_azalea_leaves")
            else:
                I.set(x, g + 1, zz, f"birch_fence_gate[facing={fc},open=false]")


    # --- ясли-кормушка у лунного круга: навес на столбах, сено и морковь для кроликов ---
    tx, tz = -11, -14
    tg = _y(I, tx, tz)
    for (a, c) in ((-2, -1), (2, -1), (-2, 1), (2, 1)):
        I.box(tx + a, tg + 1, tz + c, tx + a, tg + 3, tz + c, "birch_fence")
    I.box(tx - 3, tg + 4, tz - 2, tx + 3, tg + 4, tz + 2, "birch_slab[type=bottom]")
    I.box(tx - 1, tg + 1, tz - 1, tx + 1, tg + 1, tz + 1, "hay_block[axis=x]")
    I.set(tx, tg + 2, tz, "composter[level=6]")
    for a in (-2, 2):
        I.set(tx + a, tg + 1, tz, "birch_trapdoor[facing=" + ("east" if a < 0 else "west") + ",half=bottom,open=true]")
    # --- колодец-поилка у грядок: каменное кольцо под крышей-шляпкой ---
    wx, wz = 8, 23
    wg = _y(I, wx, wz)
    I.cyl(wx, wg - 3, wg + 1, wz, 2, "cobblestone", hollow=True)
    I.box(wx - 1, wg - 3, wz - 1, wx + 1, wg - 3, wz + 1, "clay")
    I.box(wx, wg - 2, wz, wx, wg - 1, wz, "water")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        I.box(wx + dx, wg - 2, wz + dz, wx + dx, wg - 1, wz + dz, "water")
    for dx, dz in ((-2, 0), (2, 0)):
        I.box(wx + dx, wg + 2, wz + dz, wx + dx, wg + 3, wz + dz, "spruce_fence")
    I.box(wx - 2, wg + 4, wz, wx + 2, wg + 4, wz, "stripped_spruce_log[axis=x]")
    I.set(wx, wg + 3, wz, "iron_chain[axis=y]")
    I.set(wx, wg + 2, wz, "cauldron")
    I.disk(wx, wg + 5, wz, 2.3, "spruce_slab[type=bottom]")
    I.disk(wx, wg + 5, wz, 1.2, "orange_terracotta")


def stage3_decor(I):
    # морковные гряды на южном краю
    for row, z in enumerate((14, 17, 20)):
        for x in range(4, 13):
            if not (x + row) % 9:
                continue
            g = _y(I, x, z)
            I.set(x, g, z, "farmland[moisture=7]")
            I.set(x, g + 1, z, "carrots[age=7]" if x % 3 else "beetroots[age=3]")
        g = _y(I, 3, z)
        I.set(3, g, z, "water"); I.set(3, g + 1, z, "lily_pad")
    # клевер и цветы
    flowers = ["pink_petals[facing=north,flower_amount=4]", "dandelion", "oxeye_daisy", "short_grass", "short_grass",
               "wildflowers[facing=east,flower_amount=3]", "cornflower", "short_grass", "tall_grass[half=lower]"]
    for (x, z) in sorted(I.columns()):
        t = I.top(x, z)
        if t is None or not I.get(x, t, z).startswith("grass_block") or I.has(x, t + 1, z):
            continue
        r = I.rnd.random()
        if r < 0.33:
            f = flowers[I.rnd.randrange(len(flowers))]
            I.set(x, t + 1, z, f)
            if f.startswith("tall_grass"):
                I.set(x, t + 2, z, "tall_grass[half=upper]")
    # фонари острова: «морковный светильник» — охряная лампа в рыжем стекле на берёзовом столбике
    for (x, z) in ((-9, 2), (8, 2), (-3, -20), (3, -20), (0, 30), (-16, -12), (21, 2)):
        g = _y(I, x, z)
        I.box(x, g + 1, z, x, g + 2, z, "birch_fence")
        I.set(x, g + 3, z, "orange_stained_glass")
        I.set(x, g + 4, z, "ochre_froglight")
        I.set(x, g + 5, z, "oak_leaves")
    # плетёные кормушки (бочки с сеном) у загона
    for (x, z) in ((-8, -25), (8, -26)):
        g = _y(I, x, z)
        I.set(x, g + 1, z, "hay_block[axis=y]"); I.set(x, g + 2, z, "moss_carpet")
    # кустики сладкой ягоды по гряде
    for (x, z) in ((-14, -18), (-18, -21), (-23, -24), (-28, -22), (-31, -18), (-20, -22)):
        g = _y(I, x, z)
        I.set(x, g + 1, z, "sweet_berry_bush[age=3]")
    # висячие корни в норах
    for (x, z) in ((-12, 11), (5, 11), (-6, -9), (17, 0)):
        for y in range(6, -3, -1):
            if not I.has(x, y, z) and I.has(x, y + 1, z):
                I.set(x, y, z, "hanging_roots"); break


def stage4_secrets(I):
    # по плану у Норной Луговины секреток нет; кролик живёт в клеверном загоне
    g = _y(I, 0, -30)
    I.air(0, g + 1, -30); I.air(0, g + 2, -30)
    I.mob_spawn(0, g + 1, -30)


def stage5_extra(I):
    # островки-«кочки» с крошечными огородами
    for k, (cx, cz, r) in enumerate(((44, -14, 5), (-46, -6, 4), (34, 40, 4), (-38, 36, 5), (0, 52, 3))):
        for x in range(-r - 1, r + 2):
            for z in range(-r - 1, r + 2):
                d = math.hypot(x, z)
                if d > r:
                    continue
                depth = int((r - d) * 1.8) + 1
                for y in range(-depth, 1):
                    I.set(cx + x, y + k % 3, cz + z, "grass_block" if y == 0 else ("dirt" if y > -2 else "tuff"))
        top = k % 3
        if k % 2 == 0:
            I.set(cx, top, cz, "farmland[moisture=7]"); I.set(cx, top + 1, cz, "carrots[age=5]")
            I.set(cx + 1, top + 1, cz, "dandelion")
        else:
            I.set(cx, top + 1, cz, "hay_block[axis=z]"); I.set(cx - 1, top + 1, cz, "oxeye_daisy")
        I.set(cx, -int(r * 1.8) - 1 + top, cz, "hanging_roots")
    # пуховые облачка
    for (cx, cy, cz, r) in ((-30, 14, -30, 3), (36, 18, 8, 2.5), (-10, 22, 46, 3)):
        I.ball(cx, cy, cz, r, "white_wool", squash=0.6)
        I.ball(cx + 2, cy + 1, cz, r * 0.7, "snow_block", squash=0.6)
    # висячие корни и сталактиты под лугом
    for (x, z) in sorted(I.columns()):
        if math.hypot(x, z - 4) > 22 or (x * 5 + z * 3) % 6:
            continue
        lo = min(y for (xx, y, zz) in [(x, yy, z) for yy in range(-48, 10) if I.has(x, yy, z)]) if any(I.has(x, yy, z) for yy in range(-48, 10)) else None
        if lo is None:
            continue
        ln = 1 + (x * z) % 3
        for k in range(1, ln + 1):
            I.set(x, lo - k, z, "hanging_roots" if k == ln else "rooted_dirt")
    # низ: срезаем каменный «барабан» и наращиваем конус; снизу корни и мшистые сталактиты, лианы с кромки
    I.taper(R=34, depth=42, keep=2, power=1.05, wobble=3, only={"stone", "andesite", "coarse_dirt"}, seed=41)
    I.deepen(R=30, depth=36, keep=2, power=1.05, wobble=5, palette=("coarse_dirt", "stone", "andesite", "stone", "tuff"), seed=41)
    I.underside(rock=("stone", "andesite", "mossy_cobblestone"), wall="mossy_cobblestone_wall", tip="hanging_roots",
                hang=("hanging_roots",), light=None, density=0.05, maxlen=6, edge_vines="vine", seed=41)
    I.pebbles(12, ("stone", "moss_block", "coarse_dirt", "andesite"), rmin=40, rmax=64, seed=41)
