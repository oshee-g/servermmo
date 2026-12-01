"""Остров 11 — Муушрум. Пустошь грибных бурёнок: мицелиевое плато, гигантские красные и бурые грибы,
дом-гриб пастуха, грибная доильня с загоном, похлёбочная кухня, а снизу свисают грибные корни-гифы."""
import math

NAME = "Мицелиевая Пустошь Бурёнок"
BRIDGE = dict(deck="brown_mushroom_block", slab="mud_brick_slab[type=bottom]", edge="mushroom_stem",
              rail="crimson_fence", post="mushroom_stem", light="shroomlight")

RED = "red_mushroom_block"
BRN = "brown_mushroom_block"
STEM = "mushroom_stem"


def _r(I):
    if not hasattr(I, "_m11"):
        I._m11 = (I.noise(1, 0.05, 0.12), I.noise(2, 0.08, 0.2), I.noise(3, 0.1, 0.25))
    return I._m11


def _radius(I, x, z):
    a, _, _ = _r(I)
    ang = math.atan2(z, x)
    # три «лопасти» шляпки — силуэт трилистника
    return 29 + 3.5 * a(x, z) + 3.0 * math.cos(3 * ang + 0.6)


def stage1_island(I):
    a, b, c = _r(I)

    def inside(x, z):
        return math.hypot(x, z) < _radius(I, x, z)

    def top(x, z):
        d = math.hypot(x, z) / _radius(I, x, z)
        h = 1.3 * b(x, z)
        h += 5.5 * max(0.0, 1 - math.hypot(x + 16, z + 13) / 9.5)   # грибной холм
        h += 2.5 * max(0.0, 1 - math.hypot(x - 18, z - 17) / 7)
        if d > 0.86:
            h -= (d - 0.86) * 14
        return round(h)

    def bottom(x, z):
        d = math.hypot(x, z) / _radius(I, x, z)
        # корень-гифа: глубокий центральный конус + три отростка
        ang = math.atan2(z, x)
        lobe = 0.5 + 0.5 * math.cos(3 * ang + 0.6 + math.pi)
        return -round(4 + 30 * (1 - d) ** 1.6 + 8 * lobe * (1 - d) ** 2 + 2.5 * c(x, z))

    def layers(x, y, z, dep):
        if dep == 0:
            return "mycelium"
        if dep <= 2:
            return "dirt" if (x + z) % 5 else "rooted_dirt"
        if dep <= 4:
            return "coarse_dirt"
        if y < -22:
            return "tuff" if c(x, y) > 0.2 else "deepslate"
        if c(x * 0.7, z + y) > 0.45:
            return "granite"
        return "stone" if (y * 3 + x) % 11 else "andesite"

    I.landmass(inside, top, bottom, layers)
    # Родник «молочной» воды: маленький пруд с кальцитовым дном
    for x in range(-8, 3):
        for z in range(13, 24):
            d = math.hypot(x + 3, z - 18)
            if d <= 4.6:
                I.clear(x, 1, z, x, 8, z)
                I.box(x, -3, z, x, 0, z, "dirt", keep=True)
                I.set(x, 0, z, "mycelium" if d > 3.3 else "water")
                if d <= 3.3:
                    I.set(x, -1, z, "water")
                    I.set(x, -2, z, "calcite")
    I.set_biome("mushroom_fields")


def _house(I):
    """Дом пастуха внутри гигантского красного гриба."""
    cx, cz = -14, 9
    g = I.top(cx, cz)
    I.cyl(cx, g, g + 8, cz, 3.4, STEM, hollow=True)
    I.disk(cx, g, cz, 2.6, "spruce_planks")
    I.disk(cx, g + 5, cz, 2.6, "stripped_spruce_wood")  # второй ярус — спальня
    I.air(cx + 1, g + 5, cz + 1)
    for y in range(g + 1, g + 5):
        I.set(cx + 1, y, cz + 1, "ladder[facing=north]")
    I.set(cx + 1, g + 5, cz + 1, "ladder[facing=north]")
    # дверь на юго-восток
    I.air(cx + 3, g + 1, cz); I.air(cx + 3, g + 2, cz)
    I.set(cx + 3, g + 1, cz, "spruce_door[facing=west,half=lower,hinge=left]")
    I.set(cx + 3, g + 2, cz, "spruce_door[facing=west,half=upper,hinge=left]")
    I.set(cx + 4, g, cz, "brown_mushroom_block")
    # круглые окна-поры
    for dx, dz in ((-3, 0), (0, 3), (0, -3)):
        I.set(cx + dx, g + 3, cz + dz, "brown_stained_glass_pane")
        I.set(cx + dx, g + 7, cz + dz, "red_stained_glass_pane")
    # шляпка-купол с белыми пятнами
    for x in range(-8, 9):
        for z in range(-8, 9):
            d = math.hypot(x, z)
            if d <= 7.8:
                h = int(round(3.2 * math.sqrt(max(0, 1 - (d / 8) ** 2))))
                for y in range(g + 9, g + 9 + h + 1):
                    blk = RED
                    if y == g + 9 + h and (x * 7 + z * 3) % 9 == 0:
                        blk = STEM
                    I.set(cx + x, y, cz + z, blk)
                if d > 6.8:
                    I.set(cx + x, g + 8, cz + z, RED)
    I.disk(cx, g + 9, cz, 2.6, "spruce_planks")
    # мебель
    I.set(cx - 2, g + 1, cz, "crafting_table")
    I.set(cx - 1, g + 1, cz - 2, "furnace[facing=south]")
    I.set(cx, g + 1, cz - 2, "smoker[facing=south]")
    I.set(cx - 2, g + 1, cz + 1, "barrel[facing=up]")
    I.set(cx - 1, g + 1, cz + 2, "water_cauldron[level=3]")
    I.set(cx - 2, g + 6, cz, "red_bed[facing=east,part=head]")
    I.set(cx - 1, g + 6, cz, "red_bed[facing=east,part=foot]")
    I.set(cx, g + 6, cz - 2, "chiseled_bookshelf[facing=south]")
    I.set(cx, g + 8, cz, "shroomlight")
    I.set(cx, g + 4, cz, "lantern[hanging=true]")
    I.set(cx, g + 5, cz, "iron_chain[axis=y]")
    I._house = (cx, g, cz)


def _dairy(I):
    """Доильня-загон: стены из грязевого кирпича, навес из бурой шляпки, кормушки."""
    x1, z1, x2, z2 = 7, -22, 21, -8
    g = 1
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            t = I.top(x, z)
            for y in range(min(t, g - 3), g):
                I.set(x, y, z, "coarse_dirt")
            I.clear(x, g, z, x, g + 6, z)
            I.set(x, g - 1, z, "mycelium")
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            I.set(x, g, z, "mud_bricks"); I.set(x, g + 1, z, "crimson_fence")
    for z in range(z1, z2 + 1):
        for x in (x1, x2):
            I.set(x, g, z, "mud_bricks"); I.set(x, g + 1, z, "crimson_fence")
    for x, z in ((x1, z1), (x2, z1), (x1, z2), (x2, z2), (14, z1), (14, z2), (x1, -15), (x2, -15)):
        for y in range(g, g + 4):
            I.set(x, y, z, STEM)
        I.set(x, g + 4, z, "shroomlight")
    # ворота к дому
    I.set(x1, g, -15, "coarse_dirt"); I.set(x1, g + 1, -15, "crimson_fence_gate[facing=east]")
    I.clear(x1, g + 2, -15, x1, g + 4, -15)
    # навес над стойлами с северной стороны
    for x in range(x1, x2 + 1):
        for z in range(z1, z1 + 4):
            I.set(x, g + 4, z, BRN if (x + z) % 4 else "brown_mushroom_block[up=false]")
    for x in range(x1 + 1, x2, 3):
        I.set(x, g, z1 + 1, "composter[level=6]")
        I.set(x + 1, g, z1 + 1, "hay_block[axis=x]")
    I.set(x2 - 1, g, z2 - 1, "water_cauldron[level=2]")
    I.set(x2 - 2, g, z2 - 1, "cauldron")
    I.set(x1 + 1, g, z2 - 1, "mud_brick_slab[type=bottom]")
    I._pen = (14, g, -15)


def _kitchen(I):
    """Похлёбочная: открытая кухня под низкой бурой шляпкой — котлы, костры, миски."""
    cx, cz = 13, 13
    g = I.top(cx, cz) + 1
    I.disk(cx, g - 1, cz, 4.5, "packed_mud")
    I.disk(cx, g - 1, cz, 2.2, "mud_bricks")
    for dx, dz in ((-4, -2), (4, 2), (-2, 4), (2, -4)):
        for y in range(g, g + 3):
            I.set(cx + dx, y, cz + dz, "stripped_mangrove_log[axis=y]")
    for x in range(-6, 7):
        for z in range(-6, 7):
            d = math.hypot(x, z)
            if d <= 6.2:
                I.set(cx + x, g + 3 + (1 if d < 3 else 0), cz + z, BRN)
    I.set(cx, g, cz, "campfire[lit=true,facing=north]")
    I.set(cx, g + 1, cz, "cauldron")
    I.set(cx + 2, g, cz, "smoker[facing=west]")
    I.set(cx - 2, g, cz, "mud_brick_stairs[facing=east]")
    I.set(cx, g, cz + 2, "mud_brick_stairs[facing=north]")
    I.set(cx + 1, g, cz - 2, "mangrove_planks")
    I.set(cx + 1, g + 1, cz - 2, "brown_mushroom")
    I.set(cx - 1, g, cz - 2, "mangrove_planks")
    I.set(cx - 1, g + 1, cz - 2, "red_mushroom")
    I.set(cx + 3, g, cz - 1, "barrel[facing=west]")
    I.set(cx + 3, g + 1, cz - 1, "decorated_pot")


def stage2_buildings(I):
    _house(I)
    _dairy(I)
    _kitchen(I)


def _red_shroom(I, x, z, h, r):
    g = I.top(x, z)
    for y in range(g + 1, g + h + 1):
        I.set(x, y, z, STEM)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = math.hypot(dx, dz)
            if d <= r + 0.3:
                I.set(x + dx, g + h + 1, z + dz, RED)
                if d > r - 1.1:
                    I.set(x + dx, g + h, z + dz, RED)
                    if r >= 3 and d > r - 0.6:
                        I.set(x + dx, g + h - 1, z + dz, RED)
    if r >= 3:
        I.disk(x, g + h + 2, z, r - 1.6, RED)


def _brown_shroom(I, x, z, h, r, tilt=0):
    g = I.top(x, z)
    for y in range(g + 1, g + h + 1):
        I.set(x + (tilt if y > g + h // 2 else 0), y, z, STEM)
    I.disk(x + tilt, g + h + 1, z, r, BRN)


def stage3_decor(I):
    # гигантские грибы — каждый со своим ростом и шириной шляпки
    _red_shroom(I, -20, -5, 6, 3)
    _red_shroom(I, -4, -22, 9, 4)
    _red_shroom(I, 24, 2, 5, 2)
    _brown_shroom(I, -17, -14, 8, 5)     # на холме
    _brown_shroom(I, 3, 24, 6, 4, tilt=1)
    _brown_shroom(I, -20, 15, 4, 3)
    _brown_shroom(I, 22, -2, 10, 3)
    _red_shroom(I, 6, 4, 4, 2)
    # тропинки из подзола и коры
    for (ax, az, bx, bz) in ((-10, 9, 6, -15), (6, -15, 13, 9), (-10, 9, -3, 18)):
        n = int(max(abs(bx - ax), abs(bz - az)))
        for i in range(n + 1):
            x = round(ax + (bx - ax) * i / n); z = round(az + (bz - az) * i / n)
            for w in (0, 1):
                t = I.top(x + w, z)
                if t is not None and I.get(x + w, t, z) == "mycelium":
                    I.set(x + w, t, z, "podzol")
    # мелкие грибы и лишайник
    for (x, z) in list(I.columns()):
        t = I.top(x, z)
        if t is None or I.get(x, t, z) != "mycelium" or I.has(x, t + 1, z):
            continue
        r = I.rnd.random()
        if r < 0.05:
            I.set(x, t + 1, z, "red_mushroom")
        elif r < 0.10:
            I.set(x, t + 1, z, "brown_mushroom")
        elif r < 0.115:
            I.set(x, t + 1, z, "crimson_roots")
    # грибные фонари: три склонённых «спороносца» вдоль тропы
    for (x, z, h) in ((-2, -3, 3), (9, -4, 4), (2, 12, 2)):
        g = I.top(x, z)
        for y in range(g + 1, g + h + 1):
            I.set(x, y, z, "mushroom_stem")
        I.set(x, g + h + 1, z, "shroomlight")
        I.set(x + 1, g + h + 1, z, "brown_mushroom_block")
        I.set(x - 1, g + h + 1, z, "brown_mushroom_block")
        I.set(x, g + h + 1, z + 1, "brown_mushroom_block")
        I.set(x, g + h + 1, z - 1, "brown_mushroom_block")
    # грибная грядка-«рассадник» у дома: рамка из открытых люков, мицелий, красные и бурые грибы
    sx, sz = -6, 2
    g = I.top(sx, sz)
    for x in range(sx, sx + 5):
        for z in range(sz, sz + 3):
            I.set(x, g, z, "mycelium")
            if (x + z) % 2 == 0:
                I.set(x, g + 1, z, "red_mushroom" if x % 3 else "brown_mushroom")
    for x in range(sx - 1, sx + 6):
        I.set(x, g + 1, sz - 1, "dark_oak_trapdoor[facing=north,half=bottom,open=true]")
        I.set(x, g + 1, sz + 3, "dark_oak_trapdoor[facing=south,half=bottom,open=true]")
    I.set(sx + 5, g + 1, sz + 1, "composter[level=5]")
    # молочные бидоны у пруда
    for x, z in ((1, 15), (1, 16)):
        t = I.top(x, z)
        I.set(x, t + 1, z, "cauldron")
    I.set(-7, I.top(-7, 18) + 1, 18, "brown_mushroom_block")


def stage4_secrets(I):
    cx, g, cz = I._house
    # Сундук 1: погреб под домом-грибом — люк в полу, лестница вниз, комнатка с похлёбкой
    I.box(cx - 2, g - 4, cz - 2, cx + 1, g - 1, cz + 1, "rooted_dirt")
    I.clear(cx - 1, g - 3, cz - 1, cx + 1, g - 2, cz + 1)
    I.set(cx - 1, g, cz - 1, "spruce_trapdoor[facing=south,half=top]")
    I.air(cx - 1, g - 1, cz - 1)
    I.set(cx - 1, g - 1, cz - 2, "rooted_dirt")
    for y in (g - 3, g - 2, g - 1):
        I.set(cx - 1, y, cz - 1, "ladder[facing=south]")
    I.set(cx + 1, g - 3, cz + 1, "shroomlight")
    I.secret_chest(cx + 1, g - 3, cz, "west", [("mushroom_stew", 3, "Похлёбка пастуха"),
                                             ("suspicious_stew", 1, "Пятнистое варево"),
                                             ("mycelium", 8, "Грибница с пустоши")], holo_dy=0.9)
    # Табличка: внутри шляпки самого высокого красного гриба (-4,-22) — лаз через полый ствол
    x, z = -4, -22
    gg = None
    for y in range(-5, 20):
        if I.get(x, y, z) == STEM and I.get(x, y - 1, z) not in (STEM, None):
            gg = y; break
    gg = gg or 1
    I.box(x - 1, gg, z - 1, x + 1, gg + 8, z + 1, STEM)
    for y in range(gg, gg + 9):
        I.set(x, y, z, "ladder[facing=north]" if y > gg else "air")
    I.set(x, gg + 1, z - 1, STEM)
    I.air(x, gg, z + 1); I.air(x, gg + 1, z + 1)   # узкий лаз с южной стороны у корня
    I.set(x, gg, z, "ladder[facing=north]")
    I.air(x, gg + 9, z); I.air(x + 1, gg + 9, z); I.air(x, gg + 9, z + 1)
    I.set(x - 1, gg + 9, z, "brown_mushroom_block")
    I.secret_sign(x + 1, gg + 9, z, "crimson_wall_sign[facing=west]", "Споры шепчут")
    I.set(x + 2, gg + 9, z, RED)
    I.set(x + 1, gg + 10, z, RED); I.set(x, gg + 10, z, RED)
    # Сундук 2: на крошечном грибке-спутнике у северо-западного края (stage5 делает островок)
    I.secret_chest(-36, 3, -27, "south", [("brown_mushroom", 16, "Бурые шляпки"),
                                          ("red_mushroom", 16, "Красные шляпки"),
                                          ("milk_bucket", 1, "Грибное молоко")], block="barrel")
    # Красивое место: грот под восточной лопастью, спуск по лианам с края
    sx, sz = 27, -8
    t = I.top(sx, sz)
    for y in range(t - 7, t - 2):
        for dx in range(-4, 1):
            for dz in range(-2, 3):
                if I.has(sx + dx, y, sz + dz):
                    I.air(sx + dx, y, sz + dz)
    I.box(sx - 4, t - 8, sz - 2, sx, t - 8, sz + 2, "mycelium")
    for dz in (-1, 1):
        I.set(sx - 2, t - 7, sz + dz, "red_mushroom")
    I.set(sx - 4, t - 7, sz, "shroomlight")
    # лианы по внешней стенке
    for y in range(t - 6, t + 1):
        if not I.has(sx + 1, y, sz):
            I.set(sx + 1, y, sz, "vine[west=true]")
    I.set(sx, t - 1, sz, "mycelium")
    I.secret_spot(sx - 2, t - 7, sz, "Грот Спорового Дождя", holo_dy=0.5)
    I.mob_spawn(*I._pen)


def stage5_extra(I):
    # островок-спутник с маленьким грибом для бочки
    def islet(cx, cy, cz, r, cap):
        for x in range(-r - 1, r + 2):
            for z in range(-r - 1, r + 2):
                d = math.hypot(x, z)
                if d <= r:
                    depth = int((r - d) * 1.8) + 1
                    I.set(cx + x, cy, cz + z, "mycelium")
                    for y in range(cy - depth, cy):
                        I.set(cx + x, y, cz + z, "dirt" if y > cy - 2 else "tuff")
        if cap:
            for y in range(cy + 1, cy + 5):
                I.set(cx, y, cz, STEM)
            I.disk(cx, cy + 5, cz, r + 1, cap)
    islet(-36, 2, -27, 3, None)
    # бочка в «пеньке» гриба: вокруг ствол-кольцо, бочка открыта лишь на юг
    for dx, dz in ((1, 0), (-1, 0), (0, -1)):
        I.set(-36 + dx, 3, -27 + dz, STEM)
    for y in range(4, 7):
        I.set(-36, y, -27, STEM)
    I.disk(-36, 7, -27, 3.3, RED)
    # ступеньки-шляпки к нему с края острова
    for (x, y, z) in ((-27, 1, -21), (-30, 2, -23), (-33, 2, -24)):
        I.disk(x, y, z, 1.2, BRN)
        I.set(x, y - 1, z, STEM); I.set(x, y - 2, z, STEM)
    islet(44, -6, 22, 4, RED)
    islet(-10, -10, 46, 3, BRN)
    islet(30, 8, -40, 2, RED)
    # гифы — свисающие корни грибницы снизу
    for (x, z, ln) in ((0, 0, 14), (8, -6, 9), (-9, 7, 11), (-6, -12, 8), (12, 10, 7), (-14, -2, 6), (4, 15, 8)):
        b = None
        for y in range(-50, 10):
            if I.has(x, y, z):
                b = y; break
        if b is None:
            continue
        for k in range(1, ln + 1):
            blk = "mushroom_stem" if k < ln - 2 else ("mangrove_roots" if k < ln else "shroomlight")
            if b - k >= -48:
                I.set(x + (k // 5) % 2, b - k, z, blk)
    # спорные облачка (белые пятна) над пустошью
    for (x, y, z, r) in ((-30, 20, 30, 4), (35, 24, -10, 3), (5, 28, -40, 5)):
        for dx in range(-r, r + 1):
            for dz in range(-r // 2, r // 2 + 1):
                if (dx * dx) / (r * r) + (dz * dz) / max(1, (r / 2) ** 2) <= 1:
                    I.set(x + dx, y, z + dz, "white_wool")
                    if abs(dx) < r - 1:
                        I.set(x + dx, y + 1, z + dz, "white_wool")
    # низ: из «блина» — в рваный конус из земли, гранита и камня; снизу свисают грибные ножки с шляпками-каплями
    I.deepen(R=31, depth=36, keep=2, power=1.05, wobble=5, palette=("coarse_dirt", "dirt", "granite", "stone", "andesite"), seed=11)
    I.underside(rock=("dirt", "granite", "stone"), wall="mushroom_stem", tip="red_mushroom_block",
                hang=("hanging_roots", "mushroom_stem"), light="shroomlight", density=0.06, maxlen=6, seed=11)
    I.pebbles(12, ("coarse_dirt", "mycelium", "red_mushroom_block", "granite"), rmin=38, rmax=62, seed=11)
