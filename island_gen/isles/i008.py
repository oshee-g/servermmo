"""Остров 8 — Овца. Высокогорное пастбище, будто лежащее на пушистом облаке: весь низ острова — комковатое
белое руно из шерсти. Сверху холмы разделены сложенными всухую каменными стенками на выпасы, на главном
холме — каменная мельница-прядильня с шерстяными крыльями, у подножия — стригальный амбар с ломаной
крышей и тюками шерсти, пастушья кибитка на колёсах, грядки красильных цветов. Посреди луга лежит
исполинский красный клубок, и нитка от него тянется через весь остров к амбару. Вокруг плывут пухлые облака и клочья руна."""
import math

NAME = "Руно Высокогорья"
BRIDGE = dict(deck="mossy_cobblestone", slab="cobblestone_slab[type=bottom]", edge="white_wool",
              rail="mossy_cobblestone_wall", post="stripped_birch_log[axis=y]", light="glowstone")

SURF = {}
MILL = (-12, -11)
BARN = (13, 9)
BALL = (14, -13)
WAGON = (-15, 14)
PEN = (1, 2)


def _s(x, z):
    return SURF.get((x, z), 0)


def stage1_island(I):
    I.set_biome("meadow")
    edge, hill, low, fluff = I.noise(81, 0.05, 0.12), I.noise(82, 0.04, 0.09), I.noise(83, 0.1, 0.2), I.noise(84, 0.12, 0.3)
    for x in range(-38, 39):
        for z in range(-38, 39):
            a = math.atan2(z, x)
            R = 29 + 2.5 * math.cos(3 * a + 0.6) + 2 * edge(x, z)         # трилистник-холмы
            d = math.hypot(x, z)
            if d > R:
                continue
            k = d / R
            mill_h = 12 * math.exp(-(((x - MILL[0]) ** 2 + (z - MILL[1]) ** 2) / 140))
            top = round(2 + 2.2 * hill(x, z) + mill_h - 2 * k ** 4)
            SURF[(x, z)] = top
            soil = round(-3 - 2 * k)
            # руно снизу: пухлые комья шерсти
            bot = round(-6 - 22 * (1 - k) ** 1.2 + 5 * fluff(x, z) * (1 - k * 0.5))
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "grass_block"
                elif dep < 3:
                    b = "dirt"
                elif y > soil:
                    b = "stone" if (x + y + z) % 5 else "andesite"
                else:
                    wool = fluff(x * 2 + y, z * 2 - y)
                    b = "white_wool" if wool > -0.25 else ("white_concrete" if wool > -0.55 else "light_gray_wool")
                I.set(x, y, z, b)
    # пухлые «завитки» руна по краю — шарики шерсти под кромкой
    for i in range(22):
        a = i * math.tau / 22 + 0.13
        R = 27 + 2.5 * math.cos(3 * a + 0.6)
        x, z = round(math.cos(a) * R), round(math.sin(a) * R)
        y = -6 - (i % 3) * 2
        I.ball(x, y, z, 3.4 + (i % 4) * 0.5, "white_wool", keep=True)
    # нижние ярусы облака — крупные клубы, свисающие всё ниже к центру
    for (R, n, y0, r0) in ((20, 12, -12, 5.0), (11, 8, -19, 5.5), (0, 1, -26, 6.0)):
        for i in range(n):
            a = i * math.tau / n + R * 0.07
            x, z = round(math.cos(a) * R), round(math.sin(a) * R)
            y = y0 - (i % 2) * 2
            I.ball(x, y, z, r0 + (i % 3) * 0.6, "white_wool" if i % 4 else "white_concrete", keep=True, squash=0.8)


def _wall(I, pts):
    """Каменная стенка всухую по ломаной; на осях x=0/z=0 оставляет проход с калиткой."""
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(z1 - z0))
        for i in range(n + 1):
            x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n)
            if (x, z) not in SURF:
                continue
            t = _s(x, z)
            if x == 0 or z == 0:
                I.set(x, t + 1, z, "spruce_fence_gate[facing=north,open=true]" if abs(x1 - x0) > abs(z1 - z0)
                      else "spruce_fence_gate[facing=east,open=true]")
                continue
            I.set(x, t + 1, z, "mossy_cobblestone" if (x * 7 + z) % 3 == 0 else "cobblestone")
            if (x + z) % 4 != 0:
                I.set(x, t + 2, z, "cobblestone_wall" if (x + z) % 3 else "mossy_cobblestone_wall")


def stage2_buildings(I):
    # ---------- мельница-прядильня на холме ----------
    mx, mz = MILL
    g = min(_s(mx + a, mz + b) for a in range(-3, 4) for b in range(-3, 4))
    for y in range(g - 2, g + 15):
        r = 3.6 - (y - g) * 0.07
        I.disk(mx, y, mz, r, "stone_bricks" if (y % 4) else "mossy_stone_bricks", hollow=y > g)
    I.disk(mx, g, mz, 3.0, "spruce_planks")
    for k in range(5):                                  # коническая шапка
        I.disk(mx, g + 15 + k, mz, 3.8 - k * 0.8, "dark_oak_planks" if k % 2 else "spruce_planks")
    I.set(mx, g + 20, mz, "lightning_rod[facing=up]")
    I.set(mx + 3, g + 1, mz, None); I.set(mx + 3, g + 2, mz, None)
    I.set(mx + 3, g + 1, mz, "spruce_door[facing=east,half=lower,hinge=left]")
    I.set(mx + 3, g + 2, mz, "spruce_door[facing=east,half=upper,hinge=left]")
    for y in (g + 5, g + 9):
        I.set(mx - 3, y, mz, "glass_pane"); I.set(mx, y + 1, mz - 3, "glass_pane")
    # пояс-карниз из перевёрнутых ступеней между камнем и шапкой (правило: переход материалов отмечать)
    for i in range(24):
        a = i * math.tau / 24
        x, z = round(mx + math.cos(a) * 3.4), round(mz + math.sin(a) * 3.4)
        f = "west" if math.cos(a) > 0.7 else "east" if math.cos(a) < -0.7 else ("north" if math.sin(a) > 0 else "south")
        I.set(x, g + 14, z, f"granite_stairs[facing={f},half=top]", keep=True)
    # ось и крылья — смотрят на юг (+z). Крылья ДИАГОНАЛЬЮ (застыли «на ходу»), каждое — рама из брёвен,
    # решётка-переплёт со ступенями, полотно в 2 слоя, по задней кромке люки (даёт тень лопасти)
    hub_y = g + 12
    I.set(mx, hub_y, mz + 4, "stripped_oak_log[axis=z]")
    I.set(mx, hub_y, mz + 5, "oak_log[axis=z]")
    I.set(mx, hub_y, mz + 6, "iron_chain[axis=z]")
    for (dx, dy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        for k in range(1, 9):
            x, y = mx + dx * k, hub_y + dy * k
            I.set(x, y, mz + 5, "stripped_spruce_log[axis=y]" if k % 3 else "spruce_planks")
            if k > 2:
                # полотно — сторона «по ходу» вращения, 2 блока, вдали чуть отклонено назад (z+1) — изгиб ветром
                for w in (1, 2):
                    if dx * dy > 0:
                        px, py = x - dx * w, y
                    else:
                        px, py = x, y - dy * w
                    zz = mz + 5 + (1 if k > 6 and w == 2 else 0)
                    I.set(px, py, zz, "white_wool" if (k + w) % 4 else "red_wool")
                if k % 2 == 0:
                    if dx * dy > 0:
                        I.set(x - dx * 3, y, mz + 5, "spruce_trapdoor[facing=south,half=bottom,open=true]")
                    else:
                        I.set(x, y - dy * 3, mz + 5, "spruce_trapdoor[facing=south,half=bottom,open=true]")
    # внутри: прялка (станок), мешки шерсти, лестница к балкону под крышей
    I.set(mx - 1, g + 1, mz - 1, "loom[facing=south]")
    I.set(mx + 1, g + 1, mz - 2, "white_wool"); I.set(mx + 1, g + 2, mz - 2, "white_wool")
    I.set(mx - 2, g + 1, mz + 1, "barrel[facing=up]")
    for y in range(g + 1, g + 14):
        I.set(mx, y, mz - 2, "ladder[facing=south]")
    I.disk(mx, g + 13, mz, 2.6, "spruce_planks")
    I.set(mx, g + 13, mz - 2, "ladder[facing=south]")
    I.set(mx + 1, g + 14, mz + 1, "lantern[hanging=false]")
    I.mill = (mx, mz, g)

    # ---------- стригальный амбар с ломаной (мансардной) крышей ----------
    bx, bz = BARN
    g = max(_s(bx + a, bz + b) for a in range(-5, 6) for b in range(-4, 5)) + 1
    for a in range(-5, 6):
        for b in range(-4, 5):
            for y in range(_s(bx + a, bz + b) + 1, g):
                I.set(bx + a, y, bz + b, "cobblestone")
    I.box(bx - 5, g, bz - 4, bx + 5, g, bz + 4, "spruce_planks")
    I.walls(bx - 5, g + 1, bz - 4, bx + 5, g + 4, bz + 4, "red_terracotta")
    for a in (-5, 0, 5):
        for b in (-4, 4):
            I.box(bx + a, g + 1, bz + b, bx + a, g + 4, bz + b, "white_terracotta")
    prof = ((0, 5), (1, 5), (2, 4), (3, 3), (4, 2), (5, 0))     # ломаная крыша: (подъём, полуширина)
    for (dy, hw) in prof:
        for s in (1, -1):
            z = bz + s * hw
            I.box(bx - 6, g + 5 + dy, z, bx + 6, g + 5 + dy, z, "dark_oak_planks" if hw > 2 else "spruce_planks")
        if hw > 0:
            I.box(bx - 5, g + 5 + dy, bz - hw + 1, bx - 5, g + 5 + dy, bz + hw - 1, "red_terracotta")
            I.box(bx + 5, g + 5 + dy, bz - hw + 1, bx + 5, g + 5 + dy, bz + hw - 1, "red_terracotta")
    I.box(bx - 6, g + 10, bz, bx + 6, g + 10, bz, "dark_oak_slab[type=bottom]")
    I.box(bx - 5, g + 1, bz - 1, bx - 5, g + 3, bz + 1, None)                 # большие ворота на запад
    I.set(bx - 5, g + 4, bz, "white_terracotta")
    for b in (-1, 1):
        I.set(bx - 6, g + 1, bz + b * 2, "spruce_trapdoor[facing=west,half=bottom,open=true]")
    I.set(bx + 5, g + 7, bz, "white_stained_glass"); I.set(bx - 5, g + 7, bz, "white_stained_glass")
    # внутри: стригальный помост, тюки шерсти всех цветов, станки
    I.box(bx + 1, g + 1, bz - 2, bx + 3, g + 1, bz + 2, "spruce_slab[type=bottom]")
    bales = ("white_wool", "light_gray_wool", "gray_wool", "black_wool", "brown_wool", "pink_wool", "yellow_wool")
    for i, wool in enumerate(bales):
        I.set(bx - 3 + i, g + 1, bz + 3, wool)
        if i % 2 == 0:
            I.set(bx - 3 + i, g + 2, bz + 3, bales[(i + 3) % len(bales)])
    I.set(bx + 4, g + 1, bz - 3, "loom[facing=west]"); I.set(bx + 4, g + 1, bz - 2, "loom[facing=west]")
    I.set(bx - 4, g + 1, bz - 3, "cauldron"); I.set(bx - 3, g + 1, bz - 3, "water_cauldron[level=3]")
    I.set(bx, g + 4, bz, "lantern[hanging=true]")
    I.summon("item_frame", bx + 4.97, g + 2.5, bz + 0.5, '{Facing:4b,Item:{id:"minecraft:shears",count:1}}')
    I.barn_door = (bx - 6, bz, g)

    # ---------- пастушья кибитка на колёсах ----------
    wx, wz = WAGON
    g = _s(wx, wz) + 1
    for a in (-2, 2):                                      # колёса
        for b in (-2, 2):
            I.set(wx + a, g, wz + b, "dark_oak_trapdoor[facing=" + ("north" if b < 0 else "south") + ",half=bottom,open=true]")
    I.box(wx - 2, g + 1, wz - 1, wx + 2, g + 1, wz + 1, "spruce_planks")
    I.walls(wx - 2, g + 2, wz - 1, wx + 2, g + 3, wz + 1, "green_terracotta")
    for a in range(-2, 3):                                 # гнутая крыша
        I.set(wx + a, g + 4, wz - 1, "dark_oak_stairs[facing=south]")
        I.set(wx + a, g + 4, wz + 1, "dark_oak_stairs[facing=north]")
        I.set(wx + a, g + 4, wz, "dark_oak_slab[type=bottom]")
    I.set(wx + 2, g + 2, wz, "spruce_door[facing=east,half=lower,hinge=left]")
    I.set(wx + 2, g + 3, wz, "spruce_door[facing=east,half=upper,hinge=left]")
    I.set(wx - 2, g + 3, wz, "glass_pane")
    I.set(wx - 1, g + 4, wz - 1, "stone_bricks"); I.set(wx - 1, g + 5, wz - 1, "campfire[lit=false]")   # труба
    I.set(wx + 3, g + 1, wz, "spruce_stairs[facing=west]")
    I.set(wx - 3, g + 1, wz, "spruce_fence")                # дышло

    # ---------- исполинский клубок ----------
    cx, cz = BALL
    g = _s(cx, cz)
    cy = g + 4
    for x in range(cx - 6, cx + 7):
        for y in range(cy - 6, cy + 7):
            for z in range(cz - 6, cz + 7):
                d = math.dist((x, y, z), (cx, cy, cz))
                if d > 5.2:
                    continue
                band = (x - cx) * 0.7 + (y - cy) - (z - cz) * 0.4                 # витки нитей
                band2 = (z - cz) * 0.8 - (y - cy) * 0.5
                if d > 4.1 or (abs(band) % 3 < 1):
                    b = "red_wool" if (round(band) % 3) else "red_terracotta"
                    if abs(band2) % 4 < 1 and d > 4.1:
                        b = "pink_wool"
                    I.set(x, y, z, b)
    I.ball_c = (cx, cy, cz)


def stage3_decor(I):
    # каменные стенки-выпасы
    _wall(I, [(-24, -2), (-14, 2), (-6, 8), (-4, 20), (-2, 27)])
    _wall(I, [(5, -26), (6, -16), (2, -8), (-6, -4), (-24, -6)])
    _wall(I, [(26, 2), (18, 0), (8, -3), (6, -8)])
    # загон для овец — овальная ограда
    px, pz = PEN
    for i in range(48):
        a = i * math.tau / 48
        x, z = round(px + 6.5 * math.cos(a)), round(pz + 5 * math.sin(a))
        if (x, z) in SURF:
            I.set(x, _s(x, z) + 1, z, "spruce_fence_gate[facing=east,open=false]" if i == 0 else "spruce_fence")
    I.set(px, _s(px, pz) + 1, pz, "hay_block[axis=y]")
    I.set(px - 2, _s(px - 2, pz + 1) + 1, pz + 1, "water_cauldron[level=3]")
    # нитка клубка: красная дорожка через луг до ворот амбара (волнистая)
    cx, cy, cz = I.ball_c
    bx, bz, bg = I.barn_door
    n = 60
    for i in range(n + 1):
        t = i / n
        x = round(cx + (bx - cx) * t + 3 * math.sin(t * math.pi * 3))
        z = round(cz + 5 + (bz - cz - 5) * t)
        if (x, z) in SURF and not I.has(x, _s(x, z) + 1, z):
            I.set(x, _s(x, z) + 1, z, "red_carpet")
    # грядки красильных цветов у амбара: каждая полоса — свой цвет
    flowers = ("dandelion", "poppy", "cornflower", "allium", "azure_bluet", "oxeye_daisy", "lily_of_the_valley",
               "orange_tulip", "pink_tulip", "blue_orchid")
    for i, fl in enumerate(flowers):
        z = 16 + (i // 5) * 3
        x0 = 4 + (i % 5) * 3
        for dx in range(2):
            x = x0 + dx
            if (x, z) in SURF:
                t = _s(x, z)
                I.set(x, t, z, "grass_block")
                I.set(x, t + 1, z, fl)
                I.set(x, t + 1, z + 1, fl) if (x, z + 1) in SURF and _s(x, z + 1) == t else None
    # стога сена и клочки шерсти на траве
    for (x, z) in ((-8, -18), (20, -4), (-20, 6), (8, 22)):
        t = _s(x, z)
        I.box(x, t + 1, z, x + 1, t + 2, z + 1, "hay_block[axis=y]")
        I.set(x, t + 3, z, "hay_block[axis=y]")
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        r = I.rnd.random()
        if r < 0.1:
            I.set(x, t + 1, z, "short_grass")
        elif r < 0.12:
            I.set(x, t + 1, z, "white_carpet")
        elif r < 0.13:
            I.set(x, t + 1, z, "cornflower")
        elif r < 0.135:
            I.set(x, t + 1, z, "tall_grass[half=lower]")
            I.set(x, t + 2, z, "tall_grass[half=upper]")
    # одинокие берёзы у стенок
    for (x, z, h) in ((-20, -14, 6), (22, -16, 5), (-6, 24, 6)):
        t = _s(x, z)
        I.organic_tree(x, t + 1, z, "birch_log", "birch_leaves", height=h + 2, lean=(1, 0) if x < 0 else (-1, 1),
                       seed=80 + h + x, root_floor=("moss_block", "coarse_dirt"), crown=0.55)


def stage4_secrets(I):
    # место 1 — «Сердце клубка»: внутри клубка полость, вход — щель между витками с тыльной стороны
    cx, cy, cz = I.ball_c
    I.ball(cx, cy, cz, 2.6, None)
    for y in (cy - 1, cy):
        for k in range(2, 7):
            I.set(cx - k, y, cz - 1, None)
    I.set(cx, cy - 3, cz, "red_wool"); I.disk(cx, cy - 2, cz, 1.6, "pink_carpet")
    I.set(cx + 1, cy + 1, cz + 1, "shroomlight")
    I.secret_spot(cx, cy - 1, cz, "Сердце клубка", holo_dy=0.8)
    # место 2 — «Над крыльями»: балкон-галерея под шапкой мельницы, выход через окошко за лестницей
    mx, mz, g = I.mill
    for a in range(-1, 2):
        I.set(mx + a, g + 13, mz + 4, "spruce_slab[type=top]")
    I.set(mx, g + 14, mz + 3, None)
    I.box(mx - 2, g + 13, mz - 5, mx + 2, g + 13, mz - 4, "spruce_planks")
    I.set(mx, g + 14, mz - 3, None); I.set(mx, g + 15, mz - 3, None)
    for a in range(-2, 3):
        I.set(mx + a, g + 14, mz - 5, "spruce_fence")
    I.set(mx - 2, g + 14, mz - 4, "spruce_fence"); I.set(mx + 2, g + 14, mz - 4, "spruce_fence")
    I.secret_spot(mx, g + 14, mz - 4, "Над крыльями мельницы", holo_dy=0.6)
    # место 3 — «Внутри руна»: под стогом у края — лаз вниз, в пещеру внутри шерстяного облака
    x, z = -26, 4
    t = _s(x, z)
    I.set(x, t + 1, z, "hay_block[axis=y]"); I.set(x + 1, t + 1, z + 1, "hay_block[axis=y]")
    hole = (x + 1, z)
    for y in range(t - 9, t + 1):
        I.set(hole[0], y, hole[1], None)
        I.set(hole[0], y, hole[1], "ladder[facing=east]")
        I.set(hole[0] - 1, y, hole[1], I.get(hole[0] - 1, y, hole[1]) or "white_wool")
    cy = t - 12
    I.ball(x + 3, cy, z, 3.2, None, squash=0.75)
    I.ball(x + 3, cy - 3, z, 2.5, "white_wool", keep=True)
    I.set(hole[0], t - 10, hole[1], "ladder[facing=east]")
    I.disk(x + 3, cy - 2, z, 1.2, "white_stained_glass")
    I.set(x + 5, cy, z + 1, "end_rod[facing=up]")
    I.secret_spot(x + 3, cy - 1, z, "Внутри руна", holo_dy=0.7)
    # моб — в загоне
    px, pz = PEN
    I.mob_spawn(px + 2, _s(px + 2, pz) + 1, pz - 1)


def stage5_extra(I):
    # пухлые кучевые облака — бесформенные, разного размера (без звериных очертаний)
    for (x, y, z, s, wool) in ((40, 12, 18, 1, "white_wool"), (-30, 18, 40, -1, "white_wool"),
                               (-46, 6, -18, 1, "light_gray_wool"), (24, 20, -42, -1, "white_wool"),
                               (6, -14, 48, 1, "white_wool")):
        I.ball(x, y, z, 3.0, wool, squash=0.55)
        I.ball(x + 3 * s, y + 1, z + 2, 2.4, wool, keep=True, squash=0.55)
        I.ball(x - 2 * s, y, z - 2, 2.0, wool, keep=True, squash=0.55)
    # нитки-«паутинки» тянутся из-под острова: свисающие клочья шерсти
    for i in range(10):
        a = i * math.tau / 10 + 0.4
        x, z = round(math.cos(a) * 12), round(math.sin(a) * 12)
        bt = min((y for y in range(-48, 3) if I.has(x, y, z)), default=None)
        if bt is None:
            continue
        ln = 3 + i % 4
        for k in range(1, ln + 1):
            I.set(x, bt - k, z, "white_wool" if k < ln else "cobweb")
    # колокольчик на столбе у загона — у каждой овцы свой
    I.set(9, _s(9, 6) + 1, 6, "spruce_fence"); I.set(9, _s(9, 6) + 2, 6, "spruce_fence")
    I.set(9, _s(9, 6) + 3, 6, "bell[attachment=floor,facing=north]")
    I.pebbles(18, ("white_wool", "white_wool", "light_gray_wool", "white_concrete"), rmin=38, rmax=64, ymin=-36, ymax=6, seed=8)
