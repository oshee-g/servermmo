"""Остров 16 — Снежный голем. Сугробный остров-полумесяц: на холме — тыквенный маяк из льда и снега с кольцом
светильников-тыкв (по нему снеговики находят дорогу в метель),
иглу-«морозилка» для снежков, замёрзшая тыквенная оранжерея, снежковое поле-арена, ледяные пики и ледяные сосульки снизу."""
import math

NAME = "Тыквенный Сугроб"
BRIDGE = dict(deck="snow_block", slab="smooth_quartz_slab[type=bottom]", edge="packed_ice", rail="white_stained_glass_pane",
              post="stripped_spruce_log[axis=y]", light="jack_o_lantern")

STATUE = (-6, -8)
IGLOO = (17, -13)
HOTHOUSE = (-17, 13)
ARENA = (13, 14)
POND = (-19, -13)


def _shape(I):
    n1 = I.noise(1, 0.05, 0.12)
    n2 = I.noise(2, 0.08, 0.2)

    def rad(x, z):
        a = math.atan2(z, x)
        # полумесяц-сугроб: выпуклая сторона на север-запад, вогнутая «бухта» на юго-востоке закрыта арена-языком
        return 30 + 4 * math.cos(a * 2 + 0.6) + 3.5 * n1(x, z)

    def inside(x, z):
        return math.hypot(x, z) < rad(x, z)

    def top(x, z):
        d = math.hypot(x, z) / rad(x, z)
        h = 1.5 * n2(x, z) + 2 * (1 - d)
        hs = math.hypot(x - STATUE[0], z - STATUE[1])
        if hs < 11:
            h += 7 * (1 - hs / 11) ** 1.3
        if math.hypot(x - ARENA[0], z - ARENA[1]) < 8:
            h = 0
        return round(h)

    def bottom(x, z):
        d = math.hypot(x, z) / rad(x, z)
        return round(-3 - 34 * (1 - d) ** 1.6 + 3 * n1(x * 1.7, z * 1.7))

    def layers(x, y, z, dep):
        if dep == 0:
            return "snow_block"
        if dep < 3:
            return "powder_snow" if (x * 7 + z * 3) % 41 == 0 and dep == 1 else "snow_block"
        if dep < 5:
            return "packed_ice"
        if (x + y * 2 + z) % 13 == 0:
            return "blue_ice"
        if y < -22:
            return "packed_ice" if (x * z + y) % 5 else "ice"
        return "stone" if (x + z + y) % 7 else "diorite"

    I.landmass(inside, top, bottom, layers)
    return top


def stage1_island(I):
    I.set_biome("snowy_plains")
    I.set_biome("ice_spikes", -40, -48, -40, 0, 60, 0)
    top = _shape(I)
    I._top16 = top
    # замёрзший пруд: чаша изо льда, сверху лёд, под ним вода
    px, pz = POND
    for x in range(px - 6, px + 7):
        for z in range(pz - 5, pz + 6):
            if ((x - px) / 6.2) ** 2 + ((z - pz) / 5.2) ** 2 <= 1:
                t = I.top(x, z)
                for y in range(t - 2, t + 1):
                    I.set(x, y, z, "water")
                I.set(x, t, z, "ice")
                I.set(x, t - 3, z, "packed_ice")
    # пруд замкнут: стенки
    for x in range(px - 8, px + 9):
        for z in range(pz - 7, pz + 8):
            if I.get(x, I.top(x, z) or 0, z) != "ice":
                for y in range(-4, 1):
                    if I.has(x, y + 1, z) or y <= (I.top(x, z) or 0):
                        I.set(x, y, z, I.get(x, y, z) or "packed_ice", keep=True)
    # ледяной грот под холмом маяка (просто красивая пустота)
    for x in range(-10, -2):
        for z in range(-12, -4):
            for y in range(-5, -1):
                if math.hypot(x + 6, z + 8) < 3.6 - abs(y + 3) * 0.4:
                    I.air(x, y, z)


def _stairs(I, x, y, z, f):
    I.set(x, y, z, f"spruce_stairs[facing={f}]")


def stage2_buildings(I):
    top = I._top16
    # --- Тыквенный маяк на холме: башня из снежного и плотного льда, кольцо тыквенных фонарей, шатёр ---
    sx, sz = STATUE
    g = top(sx, sz) + 1
    for y in range(g, g + 15):
        r = 3.4 - (y - g) * 0.05
        I.disk(sx, y, sz, r, "snow_block" if (y - g) % 4 else "packed_ice", hollow=y > g)
    I.disk(sx, g, sz, 3.0, "spruce_planks")
    for (a, c) in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        I.set(sx + a, g + 6, sz + c, "blue_ice"); I.set(sx + a, g + 10, sz + c, "light_blue_stained_glass")
    I.set(sx, g + 1, sz + 3, None); I.set(sx, g + 2, sz + 3, None)
    I.set(sx, g + 1, sz + 3, "spruce_door[facing=south,half=lower,hinge=left]")
    I.set(sx, g + 2, sz + 3, "spruce_door[facing=south,half=upper,hinge=left]")
    for y in range(g + 1, g + 15):
        I.set(sx, y, sz - 2, "ladder[facing=south]")
    I.disk(sx, g + 15, sz, 4.4, "spruce_planks")                       # фонарная площадка с балконом
    I.disk(sx, g + 16, sz, 4.4, "spruce_fence", hollow=True)
    I.set(sx, g + 15, sz - 2, "ladder[facing=south]")
    for i in range(8):                                                   # кольцо тыквенных фонарей
        a = i * math.tau / 8
        x, z = round(sx + math.cos(a) * 2), round(sz + math.sin(a) * 2)
        f = "south" if math.sin(a) > 0.5 else "north" if math.sin(a) < -0.5 else ("east" if math.cos(a) > 0 else "west")
        I.set(x, g + 16, z, f"jack_o_lantern[facing={f}]")
    for k in range(5):                                                   # шатёр
        I.disk(sx, g + 18 + k, sz, 4.2 - k * 0.9, "spruce_planks" if k % 2 else "dark_oak_planks")
    I.box(sx, g + 17, sz, sx, g + 17, sz, "spruce_fence")
    I.set(sx, g + 23, sz, "lightning_rod[facing=up]")
    I.disk(sx, g + 18, sz, 4.6, "snow[layers=2]", keep=True)

    # --- Иглу «Снежковая морозилка» ---
    ix, iz = IGLOO
    b = top(ix, iz) + 1
    I.ball(ix, b - 1, iz, 6, "snow_block", hollow=True)
    I.clear(ix - 7, b - 7, iz - 7, ix + 7, b - 2, iz + 7)
    I.disk(ix, b - 1, iz, 5.5, "packed_ice")
    for x in range(ix - 5, ix + 6):
        for z in range(iz - 5, iz + 6):
            for y in range(b, b + 5):
                if math.hypot(x - ix, z - iz) < 5 and I.get(x, y, z) == "snow_block" and math.sqrt((x - ix) ** 2 + (y - b + 1) ** 2 + (z - iz) ** 2) < 5.2:
                    I.air(x, y, z)
    # входной тоннель на запад
    for x in range(ix - 9, ix - 4):
        I.box(x, b, iz - 1, x, b + 2, iz + 1, "snow_block")
        I.box(x, b, iz, x, b + 1, iz, None)
        I.set(x, b - 1, iz, "packed_ice")
    I.box(ix - 5, b, iz, ix - 5, b + 1, iz, None)
    # ледяные окна
    for (wx, wz) in ((ix + 6, iz), (ix, iz + 6), (ix, iz - 6)):
        I.set(wx, b + 1, wz, "ice")
    # стеллажи снежков: бочки и полки
    for k, z in enumerate(range(iz - 2, iz + 3)):
        I.set(ix + 4, b, z, "barrel[facing=up]" if k % 2 else "powder_snow_cauldron[level=3]")
    I.set(ix + 3, b + 1, iz - 2, "spruce_shelf[facing=west]")
    I.set(ix + 3, b + 1, iz + 2, "spruce_shelf[facing=west]")
    I.set(ix, b + 4, iz, "pearlescent_froglight")

    # --- Замёрзшая тыквенная оранжерея ---
    hx, hz = HOTHOUSE
    b = top(hx, hz) + 1
    I.box(hx - 6, b - 1, hz - 4, hx + 6, b - 1, hz + 4, "spruce_planks")
    for x in range(hx - 6, hx + 7):
        for z in range(hz - 4, hz + 5):
            edge = x in (hx - 6, hx + 6) or z in (hz - 4, hz + 4)
            if edge:
                corner = x in (hx - 6, hx + 6) and z in (hz - 4, hz + 4)
                for y in range(b, b + 4):
                    I.set(x, y, z, "stripped_spruce_log[axis=y]" if corner or x == hx else "ice")
            # двускатная ледяная крыша
            ry = b + 4 + (4 - abs(z - hz)) // 2
            I.set(x, ry, z, "packed_ice" if x in (hx - 6, hx + 6, hx) else "light_blue_stained_glass")
    I.box(hx + 6, b, hz, hx + 6, b + 1, hz, None)
    I.set(hx + 6, b, hz, "spruce_door[facing=east,half=lower,hinge=left]")
    I.set(hx + 6, b + 1, hz, "spruce_door[facing=east,half=upper,hinge=left]")
    for x in range(hx - 5, hx + 6):
        for z in (hz - 3, hz - 2, hz + 2, hz + 3):
            I.set(x, b - 1, z, "podzol")
            if (x + z) % 3 == 0:
                I.set(x, b, z, "pumpkin" if x % 2 else "carved_pumpkin[facing=north]")
            elif (x + z) % 3 == 1:
                I.set(x, b, z, "pumpkin_stem[age=5]")
    for x in range(hx - 5, hx + 6, 2):
        I.set(x, b + 4, hz, "iron_chain[axis=y]")
        I.set(x, b + 3, hz, "lantern[hanging=true]")

    # --- Снежковое поле (арена) ---
    ax, az = ARENA
    for x in range(ax - 8, ax + 9):
        for z in range(az - 8, az + 9):
            d = math.hypot(x - ax, z - az)
            if d <= 7.5:
                I.set(x, -1, z, "snow_block")
                I.set(x, 0, z, None)
            if 6.5 < d <= 7.5:
                for y in range(0, 3):
                    I.set(x, y, z, "snow_block" if y < 2 else "packed_ice")
    # бойницы-сугробы внутри
    for (bx, bz) in ((ax - 3, az - 2), (ax + 3, az + 1), (ax, az + 4)):
        I.box(bx - 1, 0, bz, bx + 1, 0, bz, "snow_block")
        I.set(bx, 1, bz, "snow[layers=4]")
    # арка входа с запада
    I.box(ax - 7, 0, az - 1, ax - 7, 1, az + 1, None)
    I.box(ax - 7, 2, az - 1, ax - 7, 2, az + 1, "blue_ice")
    I.set(ax - 7, 3, az, "carved_pumpkin[facing=west]")


def stage3_decor(I):
    top = I._top16
    r = I.rnd
    # ледяные пики, расставленные вручную
    for (x, z, h) in ((-26, -6, 9), (-22, -22, 12), (-12, -25, 7), (4, -27, 6), (-28, 8, 5), (24, 2, 4)):
        t = top(x, z)
        if t is None or not I.has(x, t, z):
            continue
        for y in range(t + 1, t + h + 1):
            w = max(0, int((t + h - y) / h * 2.2))
            for dx in range(-w, w + 1):
                for dz in range(-w, w + 1):
                    if abs(dx) + abs(dz) <= w:
                        I.set(x + dx, y, z + dz, "packed_ice" if (y + dx) % 3 else "blue_ice")
    # заснеженные ели (ручные места)
    for (x, z, h) in ((8, -4, 7), (-2, 18, 6), (-24, 18, 5), (2, 6, 5), (20, -24, 6), (-14, 2, 6)):
        t = I.top(x, z)
        I.conifer(x, t + 1, z, "spruce_log", "spruce_leaves", height=h + 3, seed=160 + x * 2 + z, snow=True)
        # сугроб-намёт у подветренной стороны ствола: слои снега разной высоты
        for (a, c, L) in ((1, 1, 4), (2, 1, 2), (1, 2, 3), (2, 2, 1)):
            if not I.has(x + a, t + 1, z + c):
                I.set(x + a, t + 1, z + c, f"snow[layers={L}]")
    # вешки-фонари вдоль тропы к маяку: снежный столбик, еловая жердь, фонарь под снежной шапкой
    for (x, z) in ((0, -2), (4, 4), (-12, 6), (8, -12), (-4, 10)):
        t = I.top(x, z)
        I.set(x, t + 1, z, "snow_block"); I.set(x, t + 2, z, "spruce_fence"); I.set(x, t + 3, z, "lantern[hanging=false]")
        I.set(x + 1, t + 1, z, "snow[layers=4]")
    # снег-покрывало
    for (x, z) in list(I.columns()):
        if abs(x) > 32 or abs(z) > 32:
            continue
        t = I.top(x, z)
        if t is not None and I.get(x, t, z) == "snow_block" and not I.has(x, t + 1, z) and r.random() < 0.55:
            I.set(x, t + 1, z, f"snow[layers={1 + int(r.random() * 2)}]")
    # тыквенные «семечки» у маяка: разбросанные тыквы
    for (x, z) in ((-12, -14), (0, -14), (-1, -3)):
        t = I.top(x, z)
        I.set(x, t + 1, z, "carved_pumpkin[facing=east]")


def stage4_secrets(I):
    # по плану у острова нет секреток — только моб
    ax, az = ARENA
    I.air(ax + 1, 0, az - 1)
    I.mob_spawn(ax + 1, 0, az - 1)


def stage5_extra(I):
    # ледяные сосульки под островом
    for (x, z, ln) in ((0, 0, 9), (8, -8, 6), (-10, 6, 7), (12, 10, 5), (-6, -16, 6), (16, -2, 4), (-18, -4, 5), (4, 16, 5)):
        for yy in range(-48, 0):
            if I.has(x, yy, z):
                b = yy
                break
        else:
            continue
        ln = min(ln, b + 48)
        for k in range(1, ln + 1):
            I.set(x, b - k, z, "blue_ice" if k < ln - 1 else "ice")
            if k < ln // 2:
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    I.set(x + dx, b - k, z + dz, "packed_ice")
    # дрейфующие льдины с вмёрзшими еловыми пеньками
    for (cx, cz, rr, cy) in ((46, -20, 5, -6), (-44, 30, 6, -10), (30, 48, 4, 3), (-50, -38, 4, -2)):
        for y in range(0, 4):
            I.disk(cx, cy - y, cz, rr - y * 1.3, "packed_ice" if y else "snow_block")
        I.set(cx, cy + 1, cz, "spruce_log[axis=y]")
        I.set(cx, cy + 2, cz, "snow[layers=3]")
        I.set(cx + 1, cy + 1, cz, "pumpkin")
    # снежные облака
    for (cx, cy, cz) in ((-30, 26, 40), (36, 22, -40), (10, 30, 50)):
        for k in range(5):
            I.ball(cx + k * 3, cy + (k % 2), cz, 2.6, "white_wool", squash=0.5, keep=True)
            I.set(cx + k * 3, cy - 2, cz, "powder_snow")
    # низ: из «блина» — в ледяной рваный конус; сосульки из диорита и льда (диорит — как «грязный снег»),
    # бело-серые камешки-снежки вокруг
    I.deepen(R=30, depth=36, keep=2, power=1.1, wobble=5,
             palette=("snow_block", "white_concrete_powder", "packed_ice", "diorite", "stone"), seed=16)
    I.underside(rock=("packed_ice", "diorite", "stone"), wall="diorite_wall", tip="blue_ice",
                hang=("ice",), light="sea_lantern", density=0.06, maxlen=7, seed=16)
    I.pebbles(16, ("snow_block", "packed_ice", "white_concrete", "diorite"), rmin=40, rmax=64, seed=16)
    I.prop_falling()
