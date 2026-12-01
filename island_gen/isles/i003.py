"""Остров 3 — Головастик. «Икорные Заводи»: мангровое болото с рваным лопастным берегом. Наверху — мелкий
икорный пруд с кувшинками и лягушачьей икрой, хижина смотрителя-икорня на мангровых сваях, стеклянные садки
трёх «лягушачьих» цветов. С юго-западного края вниз спускается цепочка из трёх ступенчатых заводей-чеков
(как рисовые террасы) — в них зреет икра; по дамбам между ними идёт дощатый настил к нижней заводи,
под которой висит тайный пузырь-грот."""
import math

NAME = "Икорные Заводи"
BRIDGE = dict(deck="mangrove_planks", slab="mangrove_slab[type=bottom]", edge="muddy_mangrove_roots",
              rail="mangrove_fence", post="mangrove_log[axis=y]", light="verdant_froglight")

C = (0.0, 4.0)                                  # центр головы
F = (math.sqrt(0.5), math.sqrt(0.5))            # «вперёд» — морда смотрит на северо-восток (+x,+z)
P = (-math.sqrt(0.5), math.sqrt(0.5))           # «влево» относительно морды
HEAD_R = 20.5
POND_UV = (-1.0, 0.0)                           # пруд чуть позади центра головы
POND_R = 6.6
SURF = {}
TAIL_PTS = []                                   # (x, z, t) осевая линия хвоста


def W(u, v):
    """Локальные координаты (u — вперёд к морде, v — влево) -> мировые x, z."""
    return round(C[0] + F[0] * u + P[0] * v), round(C[1] + F[1] * u + P[1] * v)


def _tail_axis():
    pts = []
    for i in range(241):
        t = i / 240
        u = -14 - 44 * t
        v = 6.5 * math.sin(t * math.pi * 2.3) * (0.4 + t)
        pts.append((C[0] + F[0] * u + P[0] * v, C[1] + F[1] * u + P[1] * v, t))
    return pts


def _tail_w(t):
    return 8.5 * (1 - t) ** 0.75 + 1.6


def _tail_top(t, n):
    return round(-11 * t ** 1.25 + 0.7 * n)


def _s(x, z):
    return SURF.get((x, z), 0)


def stage1_island(I):
    I.set_biome("mangrove_swamp")
    TAIL_PTS[:] = _tail_axis()
    rim, bump, low = I.noise(31, 0.05, 0.12), I.noise(32, 0.12, 0.25), I.noise(33, 0.03, 0.07)
    # ---------- голова ----------
    for x in range(-30, 31):
        for z in range(-26, 35):
            dx, dz = x - C[0], z - C[1]
            u, v = dx * F[0] + dz * F[1], dx * P[0] + dz * P[1]
            r = math.hypot(u / 1.08, v)                  # слегка вытянута вперёд
            R = HEAD_R + 3.5 * rim(x, z) + 2.5 * math.sin(3 * math.atan2(v, u) + 0.8)
            if r > R:
                continue
            k = r / R
            top = 1 + round(0.9 * bump(x, z)) - (1 if k > 0.9 else 0)
            bot = round(-5 - 27 * (1 - k) ** 1.55 + 3 * low(x, z) - 4 * max(0.0, -u / R) * (1 - k))
            SURF[(x, z)] = top
            for y in range(bot, top + 1):
                dep = top - y
                band = (y + round(low(x * 2, z * 2) * 2)) % 7
                if dep == 0:
                    b = "grass_block" if bump(x * 3, z * 3) > -0.35 else "mud"
                elif dep < 3:
                    b = "dirt" if dep == 1 else "mud"
                elif y > bot + 4:
                    b = ("packed_mud", "mud", "clay", "packed_mud", "brown_terracotta", "mud", "dirt")[band]
                else:
                    b = "mangrove_roots" if (x + z + y) % 3 else "muddy_mangrove_roots"
                I.set(x, y, z, b)
    # ---------- цепочка заводей-чеков вниз по склону (вместо однородной косы) ----------
    I.paddies = []
    for (t, r, top) in ((0.30, 7.0, -3), (0.62, 6.0, -7), (0.94, 5.0, -11)):
        px, pz, _ = TAIL_PTS[round(t * 240)]
        I.paddies.append((round(px), round(pz), r, top))
    for x in range(-64, 8):
        for z in range(-64, 8):
            if (x, z) in SURF:
                continue
            best, bt = 99.0, 0.0
            for (px, pz, t) in TAIL_PTS[::2]:
                d = math.hypot(x - px, z - pz)
                if d < best:
                    best, bt = d, t
            terr = None
            for (cx, cz, r, top) in I.paddies:
                dd = math.hypot(x - cx, z - cz)
                if dd <= r + 0.9 * rim(x * 1.7, z * 1.7):
                    terr = (cx, cz, r, top, dd)
            if terr:
                top = terr[3]
                thick = 2 + round(max(0.0, terr[2] - terr[4]) * 2.2)          # снизу каждая заводь — капля
            elif best <= 2.3 and bt < 0.98:
                top = round(-14 * bt ** 1.1 + 0.5)                # дамба-перемычка между заводями
                thick = 4
            else:
                continue
            SURF[(x, z)] = top
            for y in range(top - thick, top + 1):
                dep = top - y
                b = "moss_block" if dep == 0 else ("mud" if dep == 1 else ("packed_mud" if (y + x) % 4 else "mud_bricks"))
                I.set(x, y, z, b)
    # в каждой заводи — мелкая вода за земляным валиком, с икрой
    for (cx, cz, r, top) in I.paddies:
        for x in range(cx - 8, cx + 9):
            for z in range(cz - 8, cz + 9):
                d = math.hypot(x - cx, z - cz)
                if d <= r - 2.2 and SURF.get((x, z)) == top:
                    I.set(x, top, z, "water"); I.set(x, top - 1, z, "mud")
                elif d <= r - 1.2 and SURF.get((x, z)) == top:
                    I.set(x, top + 1, z, "mud_bricks" if (x + z) % 3 else "packed_mud")
    # ---------- икорный пруд: мелкий, 2 блока воды, илистое дно ----------
    px, pz = W(*POND_UV)
    I.pond = (px, pz)
    for x in range(px - 9, px + 10):
        for z in range(pz - 9, pz + 10):
            d = math.hypot(x - px, z - pz) + 0.7 * rim(x * 2, z * 2)
            if d <= POND_R:
                I.set(x, -2, z, "mud" if (x + z) % 3 else "clay")
                I.set(x, -1, z, "water"); I.set(x, 0, z, "water")
                for y in (1, 2):
                    I.air(x, y, z)
            elif d <= POND_R + 1.6:
                for y in range(-1, 2):
                    I.set(x, y, z, "mud" if y < 1 else "grass_block")
                I.air(x, 2, z)


def stage2_buildings(I):
    # ---------- хижина-икорня на мангровых сваях (позади-справа от пруда) ----------
    hx, hz = W(-9, -10)
    g = max(_s(hx + a, hz + b) for a in range(-3, 4) for b in range(-3, 4))
    f = g + 3                                             # пол на сваях
    for a, b in ((-3, -3), (3, -3), (-3, 3), (3, 3), (0, -3), (0, 3)):
        for y in range(_s(hx + a, hz + b) + 1, f):
            I.set(hx + a, y, hz + b, "mangrove_log[axis=y]")
        I.set(hx + a, _s(hx + a, hz + b) + 1, hz + b, "muddy_mangrove_roots")
    I.box(hx - 3, f, hz - 3, hx + 3, f, hz + 3, "mangrove_planks")
    I.walls(hx - 3, f + 1, hz - 3, hx + 3, f + 3, hz + 3, "stripped_mangrove_wood[axis=y]")
    for a in (-3, 3):
        for b in (-3, 3):
            I.box(hx + a, f + 1, hz + b, hx + a, f + 3, hz + b, "mangrove_log[axis=y]")
    # круглые окна-икринки
    for (a, b) in ((0, -3), (0, 3), (-3, 0)):
        I.set(hx + a, f + 2, hz + b, "lime_stained_glass")
    I.set(hx + 3, f + 1, hz, "mangrove_door[facing=east,half=lower,hinge=left]")
    I.set(hx + 3, f + 2, hz, "mangrove_door[facing=east,half=upper,hinge=left]")
    # крыша-«листок кувшинки»: зелёный приплюснутый купол с вырезом
    for k in range(4):
        rr = 5.2 - k * 1.3
        I.disk(hx, f + 4 + k, hz, rr, "green_terracotta" if k < 2 else "lime_terracotta")
    I.box(hx + 2, f + 4, hz - 1, hx + 5, f + 5, hz + 1, None)        # вырез листа
    I.set(hx, f + 8, hz, "white_concrete")                           # «цветок» на макушке
    I.set(hx, f + 9, hz, "pink_petals[facing=north,flower_amount=4]")
    # крыльцо и лесенка
    I.box(hx + 4, f, hz - 1, hx + 5, f, hz + 1, "mangrove_slab[type=top]")
    for i, y in enumerate(range(f - 1, g, -1)):
        I.set(hx + 6 + i, y, hz, "mangrove_stairs[facing=west]")
    # внутри: стол смотрителя, бочки с ряской, банки
    I.set(hx - 2, f + 1, hz - 2, "barrel[facing=up]"); I.set(hx - 2, f + 1, hz - 1, "barrel[facing=up]")
    I.set(hx - 2, f + 1, hz + 2, "water_cauldron[level=2]")
    I.set(hx - 1, f + 1, hz + 2, "brewing_stand")
    I.set(hx + 1, f + 1, hz - 2, "mangrove_pressure_plate")
    I.set(hx, f + 1, hz - 2, "mangrove_fence"); I.set(hx, f + 2, hz - 2, "mangrove_pressure_plate")
    I.set(hx, f + 3, hz, "pearlescent_froglight")
    I.box(hx - 1, f + 1, hz, hx + 1, f + 1, hz + 1, "green_carpet")
    I.summon("item_frame", hx - 2 + 0.03, f + 2.5, hz + 0.5, '{Facing:5b,Item:{id:"minecraft:tadpole_bucket",count:1}}')
    I.summon("item_frame", hx + 0.5, f + 2.5, hz + 2.97, '{Facing:2b,Item:{id:"minecraft:frogspawn",count:1}}')

    # ---------- садки: три стеклянных аквариума — по цвету трёх лягушек ----------
    for i, (glass, light) in enumerate((("orange_stained_glass", "ochre_froglight"),
                                        ("lime_stained_glass", "verdant_froglight"),
                                        ("purple_stained_glass", "pearlescent_froglight"))):
        tx, tz = W(-10 + i * 5, 11)
        g = _s(tx, tz)
        I.box(tx - 1, g + 1, tz - 1, tx + 1, g + 1, tz + 1, "polished_tuff")
        I.walls(tx - 1, g + 2, tz - 1, tx + 1, g + 4, tz + 1, glass)
        I.box(tx, g + 2, tz, tx, g + 3, tz, "water")
        I.set(tx, g + 1, tz, light)
        I.set(tx, g + 2, tz, "seagrass")
        I.set(tx, g + 4, tz, "water")
        I.box(tx - 1, g + 5, tz - 1, tx + 1, g + 5, tz + 1, "mangrove_slab[type=bottom]")
        I.set(tx, g + 5, tz, "mangrove_trapdoor[facing=north,half=bottom,open=false]")

    # ---------- навес-наблюдательня над верхней заводью: помост на сваях, сачки и банки для икры ----------
    cx, cz, r, top = I.paddies[0]
    f = top + 3
    for (a, c) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        for y in range(top - 1, f + 4):
            I.set(cx + a, y, cz + c, "mangrove_log[axis=y]")
    I.box(cx - 3, f, cz - 3, cx + 3, f, cz - 1, "mangrove_planks")
    for x in range(cx - 3, cx + 4):
        I.set(x, f + 1, cz - 3, "mangrove_fence")
    I.set(cx - 3, f + 1, cz - 2, "mangrove_fence"); I.set(cx + 3, f + 1, cz - 2, "mangrove_fence")
    for k in range(3):
        I.box(cx - 4 + k, f + 4 + k, cz - 4, cx - 4 + k, f + 4 + k, cz + 4, "mangrove_stairs[facing=east]")
        I.box(cx + 4 - k, f + 4 + k, cz - 4, cx + 4 - k, f + 4 + k, cz + 4, "mangrove_stairs[facing=west]")
    I.box(cx - 1, f + 7, cz - 4, cx + 1, f + 7, cz + 4, "mangrove_slab[type=bottom]")
    I.box(cx - 3, f + 4, cz - 4, cx + 3, f + 4, cz - 4, "moss_block")
    I.set(cx + 2, f + 1, cz - 2, "barrel[facing=up]"); I.set(cx - 2, f + 1, cz - 2, "water_cauldron[level=2]")
    I.set(cx, f + 3, cz - 2, "iron_chain[axis=y]"); I.set(cx, f + 2, cz - 2, "lantern[hanging=true]")
    for y in range(top + 1, f):
        I.set(cx + 4, y, cz - 2, "ladder[facing=east]")
    I.set(cx + 4, f, cz - 2, "mangrove_trapdoor[facing=east,half=top,open=true]")

    # ---------- настил по дамбам к нижней заводи ----------
    last = None
    for i, (px, pz, t) in enumerate(TAIL_PTS):
        if t < 0.02 or t > 0.9:
            continue
        x, z = round(px), round(pz)
        if (x, z) == last:
            continue
        last = (x, z)
        y = _s(x, z)
        for a, b in ((0, 0), (1, 0), (0, 1)):
            if (x + a, z + b) in SURF:
                I.set(x + a, _s(x + a, z + b), z + b, "mangrove_planks")
        if i % 22 == 0:
            I.set(x + 2, y + 1, z - 1, "mangrove_fence")
            I.set(x + 2, y + 2, z - 1, "mangrove_fence")
            I.set(x + 2, y + 3, z - 1, "verdant_froglight" if i % 44 else "ochre_froglight")


def stage3_decor(I):
    px, pz = I.pond
    # кувшинки, икра и водоросли в пруду
    for x in range(px - 8, px + 9):
        for z in range(pz - 8, pz + 9):
            if I.get(x, 0, z) != "water":
                continue
            h = (x * 7 + z * 13) % 17
            if h in (0, 5):
                I.set(x, 1, z, "lily_pad")
            elif h in (3, 11) and math.hypot(x - px, z - pz) < 4.5:
                I.set(x, 1, z, "frogspawn")
            if h == 8:
                I.set(x, -1, z, "seagrass")
            elif h == 14:
                I.set(x, -1, z, "tall_seagrass[half=lower]"); I.set(x, 0, z, "tall_seagrass[half=upper]")
    # тростник и мангровые ростки по берегу
    for x in range(px - 10, px + 11):
        for z in range(pz - 10, pz + 11):
            t = _s(x, z)
            if I.get(x, t, z) not in ("grass_block", "mud") or I.has(x, t + 1, z):
                continue
            near = any(I.get(x + a, 0, z + b) == "water" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if near and t == 0 and (x + 2 * z) % 3 == 0:
                for k in range(1, 3 + (x * z) % 2):
                    I.set(x, t + k, z, "sugar_cane")
            elif near and (x * 3 + z) % 5 == 0:
                I.set(x, t + 1, z, "mangrove_propagule[age=4,hanging=false,stage=1,waterlogged=false]")
    # зелень болота: ряска-ковёр, трава, светлячковые кусты, листовой опад
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        b = I.get(x, t, z)
        r = I.rnd.random()
        if b == "grass_block":
            if r < 0.06:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.075:
                I.set(x, t + 1, z, "blue_orchid")
            elif r < 0.085:
                I.set(x, t + 1, z, "firefly_bush")
            elif r < 0.1:
                I.set(x, t + 1, z, "leaf_litter[facing=north,segment_amount=3]")
        elif b == "moss_block" and r < 0.08:
            I.set(x, t + 1, z, "moss_carpet")
        elif b == "green_terracotta" and r < 0.05:
            I.set(x, t + 1, z, "lime_carpet")
    # маленькие мангры у кромки болота
    for (u, v, h) in ((-4, 17, 5), (8, -16, 4), (-15, -6, 6)):
        x, z = W(u, v)
        t = _s(x, z)
        # мангра на ходульных корнях: ствол приподнят, корни-арки уходят в ил
        for a, b in ((2, 1), (-2, 1), (1, -2), (-1, 2), (2, -1), (-2, -2)):
            I.line(x, t + 3, z, x + a, t + 1, z + b, "mangrove_roots")
            I.set(x + a, t, z + b, "muddy_mangrove_roots")
        tips = I.organic_tree(x, t + 3, z, "mangrove_log", "mangrove_leaves", height=h, lean=((u % 3) - 1, (v % 3) - 1),
                              seed=u * 7 + v, roots=False, crown=0.65)
        for (ex, ey, ez) in tips[:3]:
            I.set(ex, ey - 2, ez, "mangrove_propagule[age=4,hanging=true,stage=1,waterlogged=false]", keep=True)


def stage4_secrets(I):
    # Секретное место: «Пузырь под кончиком хвоста». На настиле у кончика — неприметный мангровый люк
    # среди зелёной кромки; под ним лестница вниз сквозь тонкий хвост в висящий пузырь-грот со стеклянным дном.
    px, pz, t = TAIL_PTS[226]
    x, z = round(px), round(pz)
    top = _s(x, z)
    cy = top - 7
    I.ball(x, cy, z, 3.6, "moss_block", squash=0.85)
    I.ball(x, cy, z, 2.6, None, squash=0.85)
    I.disk(x, cy - 2, z, 1.6, "light_blue_stained_glass")                   # окно в бездну
    I.set(x + 2, cy - 1, z, "verdant_froglight")
    I.set(x - 2, cy - 1, z + 1, "moss_carpet")
    I.set(x - 1, cy - 1, z - 2, "mangrove_roots")
    for y in range(cy + 1, top + 1):
        I.set(x, y, z, "ladder[facing=north]")
        I.set(x, y, z - 1, I.get(x, y, z - 1) or "mud", keep=True)
    I.set(x, top + 1, z, "mangrove_trapdoor[facing=south,half=bottom,open=false]")
    I.secret_spot(x, cy - 1, z + 1, "Пузырь под нижней заводью", holo_dy=0.6)
    # моб: головастик — в мелком икорном пруду
    ppx, ppz = I.pond
    I.mob_spawn(ppx, -1, ppz)


def stage5_extra(I):
    # мангровые корни свисают из-под болота
    for (u, v) in ((0, 0), (6, 6), (-6, 5), (5, -7), (-7, -6), (11, 1), (-2, 12), (2, -13)):
        x, z = W(u, v)
        bt = min((y for y in range(-48, 2) if I.has(x, y, z)), default=None)
        if bt is None:
            continue
        ln = 5 + (abs(u) + abs(v)) % 5
        for k in range(1, ln + 1):
            if bt - k < -47:
                break
            I.set(x, bt - k, z, "mangrove_roots" if k < ln else "muddy_mangrove_roots")
            if k < 3:
                I.set(x + 1, bt - k, z, "mangrove_roots")
        I.set(x, max(bt - ln - 1, -48), z, "hanging_roots")
    # капли-икринки в небе: шары из стекла с икринкой-фроглайтом внутри
    for (x, y, z, glass, core) in ((34, 10, 26, "white_stained_glass", "pearlescent_froglight"),
                                   (-6, 16, 44, "light_gray_stained_glass", "verdant_froglight"),
                                   (40, -6, -14, "white_stained_glass", "ochre_froglight"),
                                   (-46, 4, 18, "light_gray_stained_glass", "pearlescent_froglight")):
        I.ball(x, y, z, 2.2, glass, hollow=True)
        I.set(x, y, z, core)
    # островки-кувшинки: плоские мшистые «листья» с крошечной лужей и цветком
    for (x, y, z, r) in ((-30, -6, 40, 4.2), (46, 2, 4, 3.6), (14, -16, -46, 3.2)):
        I.disk(x, y, z, r, "moss_block")
        I.disk(x, y - 1, z, r - 0.8, "mud")
        I.disk(x, y - 2, z, r - 2, "mangrove_roots")
        I.set(x, y, z, "water"); I.set(x, y - 1, z, "mud")
        I.set(x - 1, y + 1, z - 1, "white_tulip")
        I.set(x + 1, y + 1, z - 1, "pink_petals[facing=east,flower_amount=3]")
    # разъеденный низ: сталактиты из грязи и корней, висячие корни, светлячки-лягушачьи огоньки
    I.underside(rock=("mud", "packed_mud", "muddy_mangrove_roots"), wall="mud_brick_wall", tip="hanging_roots",
                hang=("hanging_roots", "mangrove_roots"), light="verdant_froglight", density=0.07, maxlen=6,
                edge_vines="vine", seed=3)
    I.pebbles(14, ("mud", "moss_block", "mangrove_roots", "packed_mud"), rmin=34, rmax=62, seed=3)
