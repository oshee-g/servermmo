"""Остров 18 — Коза. «Двуглавый Перевал»: зубчатый горный массив, над которым поднимаются две островерхие
скальные вершины-иглы, чуть наклонённые друг от друга. Между ними на высокой террасе стоит горный
монастырь: белёные стены с красным поясом, плоская крыша, золотые навершия, ряд молитвенных колоколов.
От вершин к монастырю тянутся гирлянды молитвенных флажков, по отвесным стенам вьются козьи тропы —
дощатые карнизы на скобах с цепными перилами. На снежном поле — ледниковая трещина."""
import math

NAME = "Двуглавый Перевал"
BRIDGE = dict(deck="calcite", slab="smooth_stone_slab[type=bottom]", edge="red_terracotta",
              rail="stone_brick_wall", post="white_terracotta", light="lantern[hanging=false]")

SURF = {}
MONK = (0, 6)               # монастырь
HORNS = ((-1, -9, -2), (1, 9, -2))   # (сторона, x основания, z основания)


def _s(x, z):
    return SURF.get((x, z), 0)


def _horn_path(side, bx, bz, n=90):
    """Осевая линия скальной иглы: поднимается почти вертикально, с наклоном наружу и изломами."""
    pts = []
    for i in range(n + 1):
        t = i / n
        x = bx + side * (5 * t ** 1.5) + 1.2 * math.sin(t * 7 + side)
        y = 9 + 30 * t
        z = bz - 4 * t + 0.9 * math.sin(t * 5 + 1)
        pts.append((x, y, z, t))
    return pts


def stage1_island(I):
    I.set_biome("jagged_peaks")
    I.set_biome("grove", -40, -48, 10, 40, 60, 40)
    edge, rough, low, jag = I.noise(181, 0.05, 0.13), I.noise(182, 0.1, 0.24), I.noise(183, 0.03, 0.07), I.noise(184, 0.15, 0.35)
    for x in range(-36, 37):
        for z in range(-34, 35):
            a = math.atan2(z, x)
            R = 27 + 3 * math.cos(3 * a) + 2.5 * edge(x, z)
            d = math.hypot(x, z)
            if d > R:
                continue
            k = d / R
            # массив: зубцы-пики + центральная терраса монастыря
            m = 6 + 10 * (1 - k) ** 1.2 + 6 * max(0.0, jag(x, z)) * (1 - k) + 2 * rough(x, z)
            dm = math.hypot(x - MONK[0], (z - MONK[1]) * 1.2)
            if dm < 9:
                m = 14
            elif dm < 12:
                m = max(m, 14 - (dm - 9) * 2)
            m *= min(1.0, (1 - k) * 4)
            top = max(1, round(m))
            SURF[(x, z)] = top
            bot = round(-8 - 32 * (1 - k) ** 1.2 + 4 * low(x, z) - 6 * max(0.0, jag(z, x)) * (1 - k))
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    if top >= 15:
                        b = "snow_block"
                    elif top >= 10:
                        b = "stone" if rough(x * 2, z * 2) > 0 else "andesite"
                    else:
                        b = "grass_block" if z > 6 else ("snow_block" if top > 7 else "grass_block")
                elif dep < 2 and top < 10:
                    b = "dirt"
                else:
                    b = ("stone", "stone", "andesite", "diorite", "stone", "tuff", "calcite")[(y + round(jag(x, z) * 3)) % 7]
                I.set(x, y, z, b)
    # две скальные иглы-вершины
    I.horn_tips = []
    for side, bx, bz in HORNS:
        pts = _horn_path(side, bx, bz)
        for i, (cx, cy, cz, t) in enumerate(pts):
            r = 4.6 * (1 - t) + 0.9
            rib = False
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                for y in range(int(cy - r - 1), int(cy + r + 2)):
                    for z in range(int(cz - r - 1), int(cz + r + 2)):
                        dd = math.dist((x, y, z), (cx, cy, cz))
                        if dd <= r + (0.35 if rib else 0):
                            b = ("stone", "andesite", "stone", "tuff", "diorite")[(y + round(x * 0.5)) % 5] if dd > r - 1 else "stone"
                            if t > 0.8 and dd > r - 0.8:
                                b = "snow_block"
                            I.set(x, y, z, b)
        # подножие иглы врастает в массив
        for y in range(_s(bx, bz) - 2, 12):
            I.disk(bx, y, bz, 5.2, "stone", keep=True)
        I.horn_tips.append(tuple(round(v) for v in pts[-1][:3]))


def stage2_buildings(I):
    mx, mz = MONK
    g = 14
    # платформа
    for x in range(mx - 8, mx + 9):
        for z in range(mz - 7, mz + 8):
            if (x, z) in SURF:
                I.set(x, g, z, "polished_andesite" if (x + z) % 2 else "smooth_stone")
                for y in range(g + 1, g + 14):
                    I.air(x, y, z)
    # основной корпус: белые стены, красный пояс поверху, окна-ниши с наличниками
    x0, x1, z0, z1 = mx - 6, mx + 6, mz - 4, mz + 4
    I.walls(x0, g + 1, z0, x1, g + 5, z1, "white_terracotta")
    I.walls(x0, g + 6, z0, x1, g + 7, z1, "red_terracotta")
    I.box(x0, g + 8, z0, x1, g + 8, z1, "smooth_stone_slab[type=bottom]")
    I.box(x0 + 1, g + 7, z0 + 1, x1 - 1, g + 7, z1 - 1, "spruce_planks")
    for x in range(x0 + 2, x1 - 1, 3):
        for z in (z0, z1):
            I.set(x, g + 3, z, "black_stained_glass_pane")
            I.set(x, g + 4, z, "black_terracotta")
            I.set(x - 1, g + 3, z, "black_terracotta"); I.set(x + 1, g + 3, z, "black_terracotta")
    # стены слегка скошены внутрь — ступенька у подножия
    for x in range(x0 - 1, x1 + 2):
        for z in (z0 - 1, z1 + 1):
            I.set(x, g + 1, z, "white_terracotta")
    for z in range(z0, z1 + 1):
        for x in (x0 - 1, x1 + 1):
            I.set(x, g + 1, z, "white_terracotta")
    # вход с юга с крыльцом и занавесью
    I.box(mx - 1, g + 1, z1, mx + 1, g + 3, z1, None)
    I.box(mx - 1, g + 1, z1 + 1, mx + 1, g + 1, z1 + 1, None)
    I.box(mx - 2, g + 4, z1 + 1, mx + 2, g + 4, z1 + 1, "red_terracotta")
    I.box(mx - 2, g + 1, z1 + 1, mx - 2, g + 3, z1 + 1, "spruce_log[axis=y]")
    I.box(mx + 2, g + 1, z1 + 1, mx + 2, g + 3, z1 + 1, "spruce_log[axis=y]")
    for x in (mx - 1, mx, mx + 1):
        I.set(x, g + 3, z1 + 1, "yellow_wall_banner[facing=south]" if x == mx else "red_wall_banner[facing=south]")
    # верхняя «золотая» беседка на крыше с навершием
    I.box(mx - 2, g + 9, mz - 2, mx + 2, g + 9, mz + 2, "red_terracotta")
    for (a, b) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        I.box(mx + a, g + 10, mz + b, mx + a, g + 11, mz + b, "red_terracotta")
    I.box(mx - 3, g + 12, mz - 3, mx + 3, g + 12, mz + 3, "gold_block")
    I.box(mx - 2, g + 13, mz - 2, mx + 2, g + 13, mz + 2, "smooth_stone_slab[type=bottom]")
    I.set(mx, g + 13, mz, "gold_block"); I.set(mx, g + 14, mz, "gold_block")
    I.set(mx, g + 15, mz, "lightning_rod[facing=up]")
    for (a, b) in ((-6, -4), (6, -4), (-6, 4), (6, 4)):
        I.set(mx + a, g + 9, mz + b, "gold_block"); I.set(mx + a, g + 10, mz + b, "end_rod[facing=up]")
    # внутри: алтарь с золотом, свечи, подушки (ковры), гонг-колокол
    I.box(mx - 2, g + 1, z0 + 1, mx + 2, g + 1, z0 + 1, "red_terracotta")
    I.set(mx, g + 2, z0 + 1, "gold_block")
    for x in (mx - 2, mx + 2):
        I.set(x, g + 2, z0 + 1, "yellow_candle[candles=4,lit=true]")
    for x in range(mx - 4, mx + 5, 2):
        for z in (mz, mz + 2):
            I.set(x, g + 1, z, "red_carpet" if (x + z) % 4 else "orange_carpet")
    I.set(mx + 5, g + 1, z0 + 1, "bell[attachment=floor,facing=south]")
    I.set(mx, g + 6, mz, "lantern[hanging=true]")
    # ряд молитвенных колоколов вдоль террасы (колокола на столбиках)
    for x in range(mx - 6, mx + 7, 3):
        z = mz + 7
        if (x, z) in SURF:
            I.set(x, g + 1, z, "spruce_fence"); I.set(x, g + 2, z, "bell[attachment=floor,facing=south]")
    I.monk = (mx, mz, g)

    # ---------- козьи тропы: карнизы на скобах вокруг массива ----------
    for side in (1, -1):
        y = 2
        for i in range(40):
            a = (i / 40) * math.pi * 0.95 * side + (0 if side > 0 else math.pi)
            r = 22 - i * 0.12
            x, z = round(math.cos(a) * r), round(math.sin(a) * r)
            y = 2 + i // 3
            if y >= g:
                break
            # карниз ставим только если он прилегает к склону
            if _s(x, z) > y + 1 and not I.has(x, y, z):
                continue
            for dx, dz in ((0, 0), (1, 0), (0, 1)):
                if not I.has(x + dx, y, z + dz):
                    I.set(x + dx, y, z + dz, "spruce_slab[type=top]")
                for yy in (y + 1, y + 2):
                    if I.get(x + dx, yy, z + dz) and I.get(x + dx, yy, z + dz) not in ("spruce_slab[type=top]",):
                        I.air(x + dx, yy, z + dz)
            if i % 4 == 0:
                I.set(x, y - 1, z, "iron_bars")


def stage3_decor(I):
    mx, mz, g = I.monk
    # молитвенные флажки: гирлянды от вершин к крыше монастыря (цветной ковёр на цепях не держится —
    # делаем из шерсти-«флажков» через одну вдоль натянутой линии из цепей)
    colors = ("blue_wool", "white_wool", "red_wool", "lime_wool", "yellow_wool")
    for tip in I.horn_tips:
        x0, y0, z0 = tip
        x1, y1, z1 = mx, g + 12, mz
        n = int(max(abs(x1 - x0), abs(z1 - z0), abs(y1 - y0))) * 2
        for i in range(n + 1):
            t = i / n
            x = round(x0 + (x1 - x0) * t)
            z = round(z0 + (z1 - z0) * t)
            y = round(y0 + (y1 - y0) * t - 5 * math.sin(t * math.pi))
            if I.has(x, y, z):
                continue
            I.set(x, y, z, colors[i % 5] if i % 2 == 0 else "white_stained_glass_pane")
    # ели в долине (роща), папоротник, снег
    for (x, z, h) in ((-14, 18, 9), (12, 20, 8), (-4, 24, 7), (20, 10, 7), (-22, 10, 8)):
        t = _s(x, z)
        I.conifer(x, t + 1, z, "spruce_log", "spruce_leaves", height=h + 4, trunk=2 if h >= 9 else 1, seed=180 + x + z, snow=True)
    # переход трава→камень по гайду терраформинга: полоса крупнозёма и щебня, чем круче склон — тем шире
    for (x, z), t in list(SURF.items()):
        if I.get(x, t, z) != "grass_block":
            continue
        steep = max(abs(SURF.get((x + a, z + c), t) - t) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        rocky = any(I.get(x + a, SURF.get((x + a, z + c), t), z + c) in ("stone", "andesite", "snow_block")
                    for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (0, 2)))
        if rocky or steep >= 2:
            I.set(x, t, z, "coarse_dirt" if (x + z) % 3 else "andesite")
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        b = I.get(x, t, z)
        r = I.rnd.random()
        if b == "snow_block" and r < 0.5:
            I.set(x, t + 1, z, "snow[layers=1]")
        elif b == "grass_block":
            if r < 0.07:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.09:
                I.set(x, t + 1, z, "fern")
            elif r < 0.10:
                I.set(x, t + 1, z, "lily_of_the_valley")
        elif b in ("stone", "andesite") and r < 0.04:
            I.set(x, t + 1, z, "stone_button[face=floor,facing=north,powered=false]")
    # каменные туры (пирамидки) на гребнях — метки козьих троп
    for (x, z) in ((-18, -12), (16, -16), (22, -2), (-24, 0)):
        t = _s(x, z)
        I.set(x, t + 1, z, "cobblestone"); I.set(x, t + 2, z, "cobblestone_wall"); I.set(x, t + 3, z, "stone_button[face=floor,facing=north,powered=false]")


def stage4_secrets(I):
    mx, mz, g = I.monk
    # сундук 1 — за алтарём монастыря: в задней стене щель, прикрытая знаменем, ведёт в келью
    z0 = mz - 4
    I.set(mx + 1, g + 1, z0, None); I.set(mx + 1, g + 2, z0, None)
    I.box(mx - 1, g, z0 - 4, mx + 3, g + 4, z0 - 1, "white_terracotta")
    I.box(mx, g + 1, z0 - 3, mx + 2, g + 3, z0 - 1, None)
    I.set(mx + 5, g, z0 - 3, "white_terracotta")
    I.secret_chest(mx + 5, g + 1, z0 - 3, "south", items=[("goat_horn", 1, "Рог Утренней Молитвы"),
                                                     ("white_wool", 8, "Козий пух"),
                                                     ("milk_bucket", 1)])
    # Три стенки и скрытая кровля сохраняют нишу сундука в боковом коридоре.
    for dx, dz in ((-1, 0), (1, 0), (0, 1)):
        I.set(mx + 5 + dx, g + 1, z0 - 3 + dz, "white_terracotta")
    I.set(mx + 5, g + 3, z0 - 3, "calcite")
    # сундук 2 — в ледниковой трещине на снежном поле: лестница вниз по стенке, ниша изо льда
    cx, cz = -16, -6
    t = _s(cx, cz)
    for x in range(cx - 4, cx + 5):
        for y in range(t - 8, t + 1):
            I.air(x, y, cz)
        I.set(x, t - 9, cz, "packed_ice")
        for zz in (cz - 1, cz + 1):
            for y in range(t - 8, t + 1):
                if not I.has(x, y, zz):
                    I.set(x, y, zz, "packed_ice")
    for y in range(t - 8, t + 1):
        I.set(cx - 4, y, cz, "ladder[facing=east]")
        I.set(cx - 5, y, cz, I.get(cx - 5, y, cz) or "packed_ice")
    I.box(cx + 3, t - 8, cz + 1, cx + 4, t - 7, cz + 2, None)
    I.box(cx + 2, t - 9, cz + 1, cx + 5, t - 9, cz + 3, "blue_ice")
    I.box(cx + 5, t - 8, cz + 1, cx + 5, t - 6, cz + 3, "blue_ice")
    I.box(cx + 3, t - 8, cz + 3, cx + 4, t - 6, cz + 3, "blue_ice")
    I.box(cx + 3, t - 6, cz + 1, cx + 4, t - 6, cz + 2, "packed_ice")
    I.secret_chest(cx + 4, t - 8, cz + 2, "west", items=[("goat_horn", 1, "Рог Снежной Бури"),
                                                        ("powder_snow_bucket", 1, "Сугроб в ведре"),
                                                        ("leather_boots", 1, "Сапоги горного пастуха")])
    # секретное место — пещерка в толще правой иглы: внутри скалы лаз-уступами от подножия
    tip = I.horn_tips[1]
    side, bx, bz = HORNS[1]
    pts = _horn_path(side, bx, bz)
    for (hx, hy, hz, t) in pts[:-2]:
        r = 4.6 * (1 - t) + 0.9
        if r < 1.9:
            break
        I.ball(hx, hy, hz, max(0.8, r - 1.6), None)
    last_open = None
    for (hx, hy, hz, t) in pts:
        if 4.6 * (1 - t) + 0.9 >= 1.9:
            last_open = (round(hx), round(hy), round(hz))
    # вход в иглу у подножия — расщелина
    for y in range(_s(bx, bz) + 1, 14):
        I.air(bx + 4, y, bz); I.air(bx + 3, y, bz)
    # внутри — ступени-уступы по полости
    for (hx, hy, hz, t) in pts:
        r = 4.6 * (1 - t) + 0.9
        if r < 1.9:
            break
        x, y, z = round(hx), round(hy - (r - 1.6)), round(hz)
        if not I.has(x, y, z):
            I.set(x, y, z, "calcite")
    lx, ly, lz = last_open
    I.set(lx, ly - 1, lz, "calcite")
    I.box(lx - 1, ly + 1, lz, lx + 1, ly + 1, lz, None)
    I.secret_spot(lx, ly, lz, "Окно в скальной игле", holo_dy=0.6)
    # моб — коза на горном лугу у южного подножия
    I.mob_spawn(6, _s(6, 22) + 1, 22)


def stage5_extra(I):
    # острые скальные «клыки» под массивом
    for i in range(14):
        a = i * math.tau / 14 + 0.2
        rr = 6 + (i % 3) * 6
        x, z = round(math.cos(a) * rr), round(math.sin(a) * rr)
        bt = min((y for y in range(-48, 4) if I.has(x, y, z)), default=None)
        if bt is None:
            continue
        ln = 4 + (i * 3) % 7
        for k in range(1, ln):
            if bt - k < -47:
                break
            I.disk(x, bt - k, z, max(0.4, 1.6 - k * 0.25), "stone" if k % 3 else "calcite")
    # парящие скалы-«постаменты» с одинокой елью и снежной шапкой
    for (x, y, z, r) in ((44, 10, -14, 3.6), (-40, 14, 30, 3.0), (24, 20, 46, 2.6), (-30, 4, -42, 4.0)):
        I.ball(x, y, z, r, "stone", squash=0.9)
        I.disk(x, y + round(r * 0.9), z, r - 0.8, "snow_block")
        I.box(x, y + round(r * 0.9) + 1, z, x, y + round(r * 0.9) + 3, z, "spruce_log[axis=y]")
        I.disk(x, y + round(r * 0.9) + 3, z, 1.5, "spruce_leaves", keep=True)
        I.line(x, y - round(r), z, x + 1, y - round(r) - 4, z, "stone")
    # одинокий флажок на макушке левой иглы
    lx, ly, lz = I.horn_tips[0]
    I.set(lx, ly + 1, lz, "spruce_fence"); I.set(lx, ly + 2, lz, "spruce_fence")
    I.set(lx, ly + 3, lz, "red_banner[rotation=4]")
    # низ: острые каменные «клыки» дополняем сталактитами из кальцита и туфа, снежные камешки вокруг
    I.underside(rock=("stone", "calcite", "tuff"), wall="cobblestone_wall", tip="pointed_dripstone[vertical_direction=down,thickness=tip]",
                hang=("hanging_roots",), light=None, density=0.05, maxlen=7, seed=18)
    I.pebbles(16, ("stone", "calcite", "snow_block", "andesite"), rmin=40, rmax=64, seed=18)
