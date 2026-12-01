"""Остров 9 — Корова. Альпийская сыроварня: остров — крутой склон, поднимающийся к снежной вершине на западе,
с уступами-террасами пастбищ. На лугу — шале сыровара с цветочными балконами и придавленной камнями крышей,
в толще горы — сырный погреб, где зреют головки сыра; на деревянной арке висит исполинский коровий колокол,
на гребне лежит длинный альпийский рог (музыкальный). Низ острова — слоистый известняк и диорит с натёками,
под днищем висит натёчный грот-капля со стеклянным окном вниз."""
import math

NAME = "Сырная Альпа Бурёнки"
BRIDGE = dict(deck="stripped_spruce_wood[axis=y]", slab="spruce_slab[type=bottom]", edge="calcite",
              rail="dark_oak_fence", post="spruce_log[axis=y]", light="shroomlight")

SURF = {}
PEAK = (-17, -4)
CHALET = (11, -10)
BELL = (18, 9)
CELLAR_DOOR = (-5, 2)
PASTURE = (6, 10)


def _s(x, z):
    return SURF.get((x, z), 0)


def _spot(I, x, y, z, n):
    """Слоистая порода низа: известняк, диорит, андезит и туф полосами с волнистыми границами."""
    return ("calcite", "diorite", "calcite", "andesite", "tuff")[(y + round(n(x, z) * 2)) % 5]


def stage1_island(I):
    I.set_biome("sunflower_plains")
    I.set_biome("snowy_slopes", -40, 15, -40, 0, 60, 30)
    edge, rough, low, spots = I.noise(91, 0.05, 0.12), I.noise(92, 0.1, 0.24), I.noise(93, 0.03, 0.07), I.noise(94, 0.06, 0.12)
    for x in range(-38, 39):
        for z in range(-34, 35):
            r = math.hypot(x / 32, z / 26) + 0.05 * edge(x, z)
            if r > 1:
                continue
            dpk = math.hypot((x - PEAK[0]) / 1.2, z - PEAK[1])
            mount = 31 * max(0.0, 1 - dpk / 17) ** 1.35 + 2.5 * rough(x * 0.7, z * 0.7) * max(0.0, 1 - dpk / 17)
            h = 2 + mount + 1.0 * rough(x, z)
            if mount < 14:                              # уступы-террасы на склоне
                h = 2 + math.floor((h - 2) / 3) * 3 + min(1.0, ((h - 2) % 3)) * 0.4
            h *= min(1.0, (1 - r) * 6)
            top = max(1, round(h))
            SURF[(x, z)] = top
            bot = round(-4 - 30 * (1 - r) ** 1.35 + 3 * low(x, z))
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "snow_block" if top >= 23 else ("stone" if top >= 15 else "grass_block")
                elif dep < 3 and top < 15:
                    b = "dirt"
                elif y >= -1:
                    b = ("stone", "andesite", "stone", "diorite")[(y + x // 3) % 4]
                else:
                    b = _spot(I, x, y, z, spots)          # слоистый низ
                I.set(x, y, z, b)
    # каменная кромка уступов — подпорные стенки террас
    for (x, z), t in list(SURF.items()):
        if 3 <= t < 15 and any(SURF.get((x + a, z + b), t) <= t - 2 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            I.set(x, t, z, "mossy_cobblestone" if (x + z) % 3 else "cobblestone")


def stage2_buildings(I):
    # ---------- шале сыровара ----------
    cx, cz = CHALET
    g = max(_s(cx + a, cz + b) for a in range(-4, 5) for b in range(-4, 5)) + 1
    for a in range(-5, 6):
        for b in range(-5, 6):
            for y in range(_s(cx + a, cz + b) + 1, g):
                I.set(cx + a, y, cz + b, "cobblestone")
    I.box(cx - 4, g, cz - 4, cx + 4, g, cz + 4, "stone_bricks")
    I.walls(cx - 4, g + 1, cz - 4, cx + 4, g + 3, cz + 4, "stone_bricks")           # каменный цоколь
    I.box(cx - 4, g + 4, cz - 4, cx + 4, g + 4, cz + 4, "spruce_planks")
    I.walls(cx - 4, g + 5, cz - 4, cx + 4, g + 7, cz + 4, "stripped_spruce_log[axis=y]")  # бревенчатый верх
    for a in (-4, 4):
        for b in (-4, 4):
            I.box(cx + a, g + 1, cz + b, cx + a, g + 7, cz + b, "spruce_log[axis=y]")
    # карниз под свесом: перевёрнутые ступени по периметру бревенчатого верха — свес не «висит в воздухе»
    for a in range(-5, 6):
        I.set(cx + a, g + 7, cz - 5, "spruce_stairs[facing=south,half=top]", keep=True)
        I.set(cx + a, g + 7, cz + 5, "spruce_stairs[facing=north,half=top]", keep=True)
    for b in range(-4, 5):
        I.set(cx - 5, g + 7, cz + b, "spruce_stairs[facing=east,half=top]", keep=True)
        I.set(cx + 5, g + 7, cz + b, "spruce_stairs[facing=west,half=top]", keep=True)
    # подтёки под окнами цоколя — тёмный камень (градиент старения)
    for b in (-2, 2):
        I.set(cx + 4, g + 1, cz + b, "mossy_stone_bricks")
    # пологая широкая крыша с камнями-гнётами, свесы далеко
    for k in range(4):
        I.box(cx - 6, g + 8 + k, cz - 6 + k, cx + 6, g + 8 + k, cz - 6 + k, "dark_oak_slab[type=bottom]" if k == 0 else "dark_oak_planks")
        I.box(cx - 6, g + 8 + k, cz + 6 - k, cx + 6, g + 8 + k, cz + 6 - k, "dark_oak_slab[type=bottom]" if k == 0 else "dark_oak_planks")
        for a in (-4, 4):
            I.box(cx + a, g + 8 + k, cz - 5 + k, cx + a, g + 8 + k, cz + 5 - k, "stripped_spruce_log[axis=y]")
    I.box(cx - 6, g + 12, cz - 1, cx + 6, g + 12, cz + 1, "dark_oak_planks")
    I.box(cx - 6, g + 13, cz, cx + 6, g + 13, cz, "dark_oak_slab[type=bottom]")
    for (a, k) in ((-5, 1), (-2, 2), (1, 1), (4, 2), (-3, 3), (3, 3)):
        I.set(cx + a, g + 9 + k, cz - 6 + k, "cobblestone") if k < 3 else I.set(cx + a, g + 12, cz - 2, "cobblestone")
        I.set(cx + a, g + 9 + k, cz + 6 - k, "cobblestone") if k < 3 else I.set(cx + a, g + 12, cz + 2, "cobblestone")
    # окна со ставнями
    for b in (-2, 2):
        I.set(cx + 4, g + 6, cz + b, "glass_pane")
        I.set(cx + 5, g + 6, cz + b - 1, "spruce_trapdoor[facing=east,half=bottom,open=true]")
        I.set(cx + 5, g + 6, cz + b + 1, "spruce_trapdoor[facing=east,half=bottom,open=true]")
        I.set(cx + 4, g + 2, cz + b, "glass_pane")
    # балконы с цветочными ящиками на южной и восточной сторонах
    for a in range(-4, 5):
        I.set(cx + a, g + 4, cz + 5, "spruce_slab[type=top]")
        I.set(cx + a, g + 5, cz + 6, "spruce_fence") if a % 2 else I.set(cx + a, g + 5, cz + 6, "spruce_trapdoor[facing=south,half=bottom,open=true]")
        I.set(cx + a, g + 4, cz + 6, "spruce_slab[type=top]")
    for a in (-3, -1, 1, 3):
        I.set(cx + a, g + 5, cz + 5, "potted_red_tulip" if a < 0 else "potted_poppy")
    I.set(cx, g + 5, cz + 4, "spruce_door[facing=south,half=lower,hinge=left]")
    I.set(cx, g + 6, cz + 4, "spruce_door[facing=south,half=upper,hinge=left]")
    I.set(cx - 4, g + 1, cz, "spruce_door[facing=west,half=lower,hinge=left]")
    I.set(cx - 4, g + 2, cz, "spruce_door[facing=west,half=upper,hinge=left]")
    I.set(cx - 5, g, cz, "stone_brick_stairs[facing=east]")
    # наружная лестница на балкон
    for k in range(4):
        I.set(cx + 5 - k, g + 1 + k, cz + 7, "spruce_stairs[facing=west]")
    # внутри: сыроварня внизу — котёл, печи, пресс; наверху — спальня
    I.set(cx - 2, g + 1, cz - 2, "water_cauldron[level=3]"); I.set(cx - 1, g + 1, cz - 2, "cauldron")
    I.set(cx + 2, g + 1, cz - 3, "furnace[facing=south,lit=true]"); I.set(cx + 3, g + 1, cz - 3, "smoker[facing=south]")
    I.set(cx + 2, g + 1, cz + 2, "piston[facing=down,extended=false]")     # сырный пресс
    I.set(cx + 2, g + 0, cz + 2, "stone_bricks")
    I.set(cx - 2, g + 1, cz + 2, "barrel[facing=up]"); I.set(cx - 3, g + 1, cz + 2, "barrel[facing=up]")
    I.set(cx, g + 3, cz, "lantern[hanging=true]")
    I.set(cx - 2, g + 5, cz - 2, "white_bed[facing=north,part=foot]"); I.set(cx - 2, g + 5, cz - 3, "white_bed[facing=north,part=head]")
    I.set(cx + 2, g + 5, cz - 3, "chiseled_bookshelf[facing=south]")
    I.set(cx, g + 7, cz, "lantern[hanging=true]")
    I.summon("item_frame", cx + 0.5, g + 6.5, cz - 3.97, '{Facing:3b,Item:{id:"minecraft:milk_bucket",count:1}}')

    # ---------- исполинский коровий колокол на арке ----------
    bx, bz = BELL
    g = _s(bx, bz)
    for a in (-6, 6):
        for y in range(_s(bx + a, bz) + 1, g + 18):
            I.set(bx + a, y, bz, "spruce_log[axis=y]")
        I.set(bx + a, g + 1, bz - 1, "spruce_stairs[facing=south]"); I.set(bx + a, g + 1, bz + 1, "spruce_stairs[facing=north]")
    I.box(bx - 7, g + 18, bz, bx + 7, g + 18, bz, "spruce_log[axis=x]")
    I.box(bx - 6, g + 19, bz, bx + 6, g + 19, bz, "dark_oak_slab[type=bottom]")
    I.box(bx - 1, g + 17, bz, bx + 1, g + 17, bz, "iron_chain[axis=x]")           # кожаный ремень-хомут
    I.set(bx, g + 16, bz, "iron_chain[axis=y]")
    # колокол: полый, расширяется книзу, с ободком
    for y in range(g + 6, g + 16):
        k = (g + 16 - y)
        r = 1.5 + k * 0.32
        I.disk(bx, y, bz, r, "gold_block" if y != g + 7 else "raw_gold_block", hollow=y < g + 15)
    I.disk(bx, g + 6, bz, 4.9, "raw_gold_block", hollow=True)
    I.disk(bx, g + 6, bz, 4.4, None)
    for y in range(g + 9, g + 15):
        I.set(bx, y, bz, "iron_chain[axis=y]")
    I.set(bx, g + 8, bz, "bell[attachment=ceiling,facing=north]")                 # язык колокола
    I.bell_g = g

    # ---------- альпийский рог на гребне ----------
    hx, hz = (-6, -18)
    for i in range(16):
        x = hx + i
        t = _s(x, hz)
        y = max(t + 1, _s(hx, hz) + 2 - i // 4) if i < 13 else 0
        if i < 13:
            I.set(x, y, hz, "stripped_spruce_log[axis=x]")
            if i % 4 == 0:
                I.set(x, y - 1, hz, "spruce_fence")
        I.rog_end = (x, y, hz)
    ex, ey, ez = hx + 12, max(_s(hx + 12, hz) + 1, _s(hx, hz) + 2 - 3), hz
    I.set(ex + 1, ey, ez, "stripped_spruce_log[axis=x]")
    I.set(ex + 2, ey, ez, "stripped_spruce_log[axis=y]"); I.set(ex + 2, ey + 1, ez, "spruce_log[axis=y]")
    for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        I.set(ex + 2 + a, ey + 2, ez + b, "spruce_trapdoor[facing=" + {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(a, b)] + ",half=bottom,open=true]")
    I.set(hx, _s(hx, hz) + 2, hz, "red_terracotta")                              # мундштук


def stage3_decor(I):
    # пастбище с изгородью
    px, pz = PASTURE
    for x in range(px - 7, px + 8):
        for z in range(pz - 5, pz + 6):
            if (x in (px - 7, px + 7) or z in (pz - 5, pz + 5)) and (x, z) in SURF:
                I.set(x, _s(x, z) + 1, z, "dark_oak_fence")
    I.set(px - 7, _s(px - 7, pz) + 1, pz, "dark_oak_fence_gate[facing=east,open=false]")
    I.set(px + 3, _s(px + 3, pz - 2) + 1, pz - 2, "water_cauldron[level=3]")
    I.set(px - 3, _s(px - 3, pz + 2) + 1, pz + 2, "hay_block[axis=y]")
    # бидоны молока на тележке у шале
    cx, cz = CHALET
    t = _s(cx - 7, cz + 2)
    I.box(cx - 8, t + 1, cz + 1, cx - 7, t + 1, cz + 3, "spruce_slab[type=top]")
    I.set(cx - 9, t + 1, cz + 2, "spruce_fence")
    for b in (1, 2, 3):
        I.set(cx - 7, t + 2, cz + b, "cauldron") if b != 2 else I.set(cx - 7, t + 2, cz + b, "water_cauldron[level=3]")
    I.set(cx - 8, t + 1, cz + 0, "dark_oak_trapdoor[facing=north,half=bottom,open=true]")
    I.set(cx - 8, t + 1, cz + 4, "dark_oak_trapdoor[facing=south,half=bottom,open=true]")
    # альпийские цветы, подсолнухи и трава
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        b = I.get(x, t, z)
        r = I.rnd.random()
        if b == "grass_block":
            if r < 0.09:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.105:
                I.set(x, t + 1, z, "azure_bluet")
            elif r < 0.115:
                I.set(x, t + 1, z, "allium")
            elif r < 0.12 and t < 6:
                I.set(x, t + 1, z, "sunflower[half=lower]"); I.set(x, t + 2, z, "sunflower[half=upper]")
            elif r < 0.125:
                I.set(x, t + 1, z, "pink_petals[facing=west,flower_amount=2]")
        elif b == "snow_block" and r < 0.6:
            I.set(x, t + 1, z, "snow[layers=1]")
        elif b == "stone" and r < 0.05:
            I.set(x, t + 1, z, "stone_button[face=floor,facing=north,powered=false]")
    # ели у подножия горы
    for (x, z, h) in ((-6, -10, 8), (-26, 10, 7), (-2, 16, 6), (-24, -18, 6), (22, -2, 5)):
        t = _s(x, z)
        I.conifer(x, t + 1, z, "spruce_log", "spruce_leaves", height=h + 4, trunk=2 if h >= 8 else 1, seed=90 + x + z,
                  snow=t >= 12)
    # тропа из гравийных плит от шале к погребу и колоколу
    for (x0, z0, x1, z1) in ((CHALET[0] - 5, CHALET[1], CELLAR_DOOR[0] + 2, CELLAR_DOOR[1]),
                             (CHALET[0], CHALET[1] + 8, BELL[0] - 4, BELL[1])):
        n = max(abs(x1 - x0), abs(z1 - z0))
        for i in range(0, n + 1):
            x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n)
            if (x, z) in SURF and I.get(x, _s(x, z), z) == "grass_block":
                I.set(x, _s(x, z), z, "dirt_path" if i % 3 else "coarse_dirt")
                if I.get(x, _s(x, z) + 1, z) in ("short_grass", "azure_bluet", "allium", "pink_petals[facing=west,flower_amount=2]"):
                    I.air(x, _s(x, z) + 1, z)


def _cheese(I, x, y, z, cut=False):
    """Головка сыра: 3x3 «круг» из жёлтого с красной восковой коркой; cut — с вырезанным клином."""
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if abs(a) + abs(b) == 2:
                continue
            I.set(x + a, y, z + b, "yellow_terracotta" if (a, b) != (0, 0) else "honeycomb_block")
    I.set(x, y + 1, z, "red_carpet")
    if cut:
        I.set(x + 1, y, z, "yellow_concrete")


def stage4_secrets(I):
    # ---------- сырный погреб в толще горы ----------
    dx, dz = CELLAR_DOOR
    fy = _s(dx, dz) + 1
    # тоннель на запад
    for x in range(dx - 8, dx + 1):
        I.box(x, fy, dz - 1, x, fy + 2, dz + 1, None)
        I.box(x, fy - 1, dz - 1, x, fy - 1, dz + 1, "stone_bricks")
        I.box(x, fy + 3, dz - 1, x, fy + 3, dz + 1, "stone_bricks")
    # каменная арка входа с дверью
    I.box(dx + 1, fy, dz - 2, dx + 1, fy + 3, dz + 2, "stone_bricks")
    I.set(dx + 1, fy, dz, "spruce_door[facing=east,half=lower,hinge=left]")
    I.set(dx + 1, fy + 1, dz, "spruce_door[facing=east,half=upper,hinge=left]")
    I.set(dx + 2, fy + 3, dz, "lantern[hanging=false]")
    # зал погреба
    rx, rz = dx - 14, dz
    # над погребом — насыпной травяной холм, чтобы каменный короб не торчал из склона
    for x in range(rx - 9, rx + 7):
        for z in range(rz - 7, rz + 8):
            if (x, z) not in SURF:
                continue
            dd = max(abs(x - rx) - 5, abs(z - rz) - 4, 0)
            need = fy + 6 - round(dd * 1.7)
            t = _s(x, z)
            if need > t:
                for y in range(t, need + 1):
                    I.set(x, y, z, "grass_block" if y == need else ("dirt" if y > need - 3 else "stone"))
                SURF[(x, z)] = need
    I.box(rx - 5, fy - 1, rz - 4, rx + 5, fy + 5, rz + 4, "stone_bricks")
    I.box(rx - 4, fy, rz - 3, rx + 4, fy + 4, rz + 3, None)
    I.box(rx - 4, fy - 1, rz - 3, rx + 4, fy - 1, rz + 3, "spruce_planks")
    for x in range(rx - 4, rx + 5, 2):                               # своды-балки
        I.box(x, fy + 4, rz - 3, x, fy + 4, rz + 3, "stripped_spruce_log[axis=z]")
    # стеллажи с головками сыра по стенам
    for x in (rx - 3, rx, rx + 3):
        for (zz, f) in ((rz - 2, False), (rz + 2, True)):
            _cheese(I, x, fy, zz, cut=f and x == rx)
    I.set(rx, fy + 3, rz, "lantern[hanging=true]")
    I.set(rx + 4, fy, rz, "barrel[facing=up]")
    I.summon("item_frame", rx - 4.97 + 0.94, fy + 1.5, rz + 0.5, '{Facing:5b,Item:{id:"minecraft:honeycomb",count:1}}')
    # сундук 1 — за гобеленом-знаменем на западной стене: проход за тканью в нишу
    I.box(rx - 5, fy, rz, rx - 5, fy + 1, rz, None)
    I.set(rx - 4, fy + 1, rz, "white_wall_banner[facing=east]")
    I.box(rx - 8, fy - 1, rz - 2, rx - 6, fy + 3, rz + 2, "stone_bricks")
    I.box(rx - 7, fy, rz - 1, rx - 6, fy + 1, rz + 1, None)
    I.secret_chest(rx - 7, fy, rz + 1, "east", items=[("milk_bucket", 1, "Парное альпийское молоко"),
                                                     ("cake", 1, "Сырный торт сыровара"),
                                                     ("leather", 6, "Пятнистая кожа")])
    # место 2 — «Натёчный грот»: из погреба люк в полу и лестница вниз сквозь толщу в грот-каплю под днищем
    hx, hz = rx + 2, rz
    I.set(hx, fy - 1, hz, "spruce_trapdoor[facing=north,half=top,open=false]")
    bt = min(y for y in range(-48, fy) if I.has(hx, y, hz))
    for y in range(bt, fy - 1):
        I.set(hx, y, hz, "ladder[facing=north]")
        I.set(hx, y, hz - 1, I.get(hx, y, hz - 1) or "calcite")
    uy = bt - 4                                             # грот-капля
    I.ball(hx, uy, hz, 4.4, "calcite", squash=0.8)
    I.ball(hx, uy + 1, hz + 1, 3.0, "dripstone_block", keep=True, squash=0.8)
    I.ball(hx, uy, hz, 3.3, None, squash=0.8)
    for y in range(uy + 1, bt):
        I.set(hx, y, hz, "ladder[facing=north]"); I.set(hx, y, hz - 1, "calcite")
    I.disk(hx, uy - 2, hz, 2.2, "light_gray_stained_glass")          # окно вниз
    for (a, b, ln) in ((2, 1, 3), (-2, 2, 5), (1, -2, 2), (-1, -1, 4), (3, -1, 2)):   # натёчные сосульки снаружи
        for k in range(1, ln + 1):
            I.set(hx + a, uy - 3 - k, hz + b, "dripstone_block" if k < ln else "pointed_dripstone[vertical_direction=down,thickness=tip]")
    I.set(hx - 2, uy - 1, hz, "shroomlight")
    I.secret_spot(hx, uy - 1, hz + 1, "Натёчный грот под сыроварней", holo_dy=0.7)

    # ---------- сундук 2 — внутри колокола, на полочке под самым куполом ----------
    bx, bz = BELL
    g = I.bell_g
    I.box(bx - 2, g + 1, bz - 2, bx + 2, g + 1, bz + 2, "spruce_planks")                # помост под колоколом
    for y in range(g + 2, g + 12):
        I.set(bx + 1, y, bz + 1, "ladder[facing=north]") if y > g + 6 else I.set(bx + 1, y, bz + 1, "scaffolding[distance=0,bottom=false,waterlogged=false]")
    I.set(bx - 1, g + 11, bz, "gold_block"); I.set(bx - 1, g + 11, bz - 1, "gold_block")
    I.secret_chest(bx - 1, g + 12, bz - 1, "east", items=[("bell", 1, "Колокольчик вожака стада"),
                                                         ("golden_carrot", 4, "Лакомство для бурёнки"),
                                                         ("lead", 2)])

    # ---------- место 1 — «Альпийский уступ» на задней стене горы ----------
    px, pz = PEAK
    lx = px - 9
    t = _s(lx, pz)
    edge_t = max(_s(lx + a, pz) for a in range(0, 4))
    I.box(lx - 3, t + 1, pz - 2, lx - 1, t + 1, pz + 2, "mossy_cobblestone")
    I.box(lx - 3, t + 2, pz - 2, lx - 1, t + 4, pz + 2, None)
    for z in range(pz - 2, pz + 3):
        I.set(lx - 4, t + 2, z, "dark_oak_fence")
    I.set(lx - 2, t + 2, pz + 2, "spruce_stairs[facing=north]")
    I.set(lx - 2, t + 2, pz - 2, "potted_lily_of_the_valley")
    # подъём к уступу: узкий карниз-тропа вдоль склона с юга
    for k in range(10):
        x, z = lx - 1 + (k % 2), pz + 3 + k
        if (x, z) in SURF:
            y = max(t + 1 - k // 2, _s(x, z) + 1)
            I.set(x, y, z, "cobblestone_slab[type=bottom]") if not I.has(x, y, z) else None
    I.secret_spot(lx - 2, t + 2, pz, "Альпийский уступ над облаками", holo_dy=0.8)

    # моб — корова на пастбище
    ppx, ppz = PASTURE
    I.mob_spawn(ppx + 1, _s(ppx + 1, ppz) + 1, ppz)


def stage5_extra(I):
    # островки-кочки с цветами и пятнистым низом
    spots = I.noise(95, 0.06, 0.12)
    for (x, y, z, r) in ((44, 2, -16, 4.0), (-40, -4, 30, 3.4), (16, 10, 46, 3.0), (-30, 6, -42, 3.6)):
        for a in range(-5, 6):
            for b in range(-5, 6):
                d = math.hypot(a, b)
                if d > r:
                    continue
                depth = round((r - d) * 1.6)
                for k in range(depth + 1):
                    I.set(x + a, y - k, z + b, "grass_block" if k == 0 else _spot(I, x + a, y - k, z + b, spots))
        I.set(x, y + 1, z, "azure_bluet"); I.set(x + 1, y + 1, z - 1, "short_grass")
    # «сырная луна»: головка сыра с выеденными дырками висит в небе
    cx, cy, cz = 0, 30, 44
    I.cyl(cx, cy, cy + 2, cz, 4.5, "yellow_terracotta")
    I.disk(cx, cy + 3, cz, 4.5, "red_terracotta"); I.disk(cx, cy - 1, cz, 4.5, "red_terracotta")
    for (a, b) in ((2, 1), (-1, -2), (-2, 2)):
        I.set(cx + a, cy + 1, cz + b, None); I.set(cx + a, cy + 2, cz + b, None)
    for x in range(cx, cx + 6):
        for z in range(cz, cz + 6):
            for y in range(cy - 1, cy + 4):
                I.air(x, y, z)                                  # вырезан клин
    # низ: известняковые сталактиты с натёками, корни, редкие огоньки, камешки
    I.underside(rock=("calcite", "diorite", "tuff"), wall="diorite_wall", tip="pointed_dripstone[vertical_direction=down,thickness=tip]",
                hang=("hanging_roots",), light="shroomlight", density=0.06, maxlen=6, seed=9)
    I.pebbles(14, ("calcite", "diorite", "grass_block", "andesite"), rmin=40, rmax=62, seed=9)
