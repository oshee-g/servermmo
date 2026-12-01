"""Остров 20 — Кошка. «Черепичный квартал»: тесный старый городок на крутом холме — домики стоят уступами,
крыши разных цветов на разной высоте, так что по ним можно бежать, перепрыгивая, как кошка. На вершине —
кирпичная башня с часами, на самой высокой крыше — лунная арка. Внизу — площадь
с рыбным прилавком под полосатым навесом, переулки с бельём на верёвках, груды коробок, подоконники
с цветами, трубы с дымком. Под островом — скальный конус с подвальными окошками и висячими фонарями."""
import math

NAME = "Черепичный Квартал"
BRIDGE = dict(deck="bricks", slab="brick_slab[type=bottom]", edge="terracotta",
              rail="dark_oak_fence", post="dark_oak_log[axis=y]", light="lantern[hanging=false]")

SURF = {}
HILL = (-8, -8)
SQUARE = (10, 10)
TOWER = (-10, -10)
# дома: (x, z, ширина по x, глубина по z, этажи, стена, крыша-ступени, крыша-полная, фасад вдоль оси)
HOUSES = [
    (4, -2, 7, 6, 2, "white_terracotta", "deepslate_tile_stairs", "deepslate_tiles", "x"),
    (-4, 4, 6, 7, 2, "bricks", "dark_oak_stairs", "dark_oak_planks", "z"),
    (-14, 2, 6, 6, 3, "yellow_terracotta", "brick_stairs", "bricks", "x"),
    (-2, -12, 6, 6, 2, "light_blue_terracotta", "mud_brick_stairs", "mud_bricks", "z"),
    (10, -10, 6, 7, 2, "pink_terracotta", "deepslate_tile_stairs", "deepslate_tiles", "x"),
    (-18, -6, 6, 6, 2, "white_terracotta", "spruce_stairs", "spruce_planks", "z"),
    (16, 0, 6, 6, 1, "orange_terracotta", "granite_stairs", "polished_granite", "x"),
    (-10, 14, 7, 6, 1, "lime_terracotta", "dark_oak_stairs", "dark_oak_planks", "x"),
    (2, 16, 6, 6, 1, "white_terracotta", "brick_stairs", "bricks", "z"),
]


def _s(x, z):
    return SURF.get((x, z), 0)


def stage1_island(I):
    I.set_biome("plains")
    edge, rough, low = I.noise(201, 0.05, 0.13), I.noise(202, 0.1, 0.24), I.noise(203, 0.03, 0.07)
    for x in range(-34, 35):
        for z in range(-34, 35):
            a = math.atan2(z, x)
            R = 27 + 2 * math.cos(2 * a) + 2 * edge(x, z)
            d = math.hypot(x, z)
            if d > R:
                continue
            k = d / R
            dh = math.hypot(x - HILL[0], z - HILL[1])
            h = 2 + 12 * max(0.0, 1 - dh / 26) ** 1.3
            h = 2 + math.floor((h - 2) / 3) * 3                 # уступы-террасы под дома
            h *= min(1.0, (1 - k) * 5)
            top = max(1, round(h))
            SURF[(x, z)] = top
            bot = round(-6 - 30 * (1 - k) ** 1.3 + 4 * low(x, z))
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "grass_block"
                elif dep < 3:
                    b = "dirt"
                else:
                    b = ("stone", "stone", "andesite", "stone_bricks" if y > -4 else "stone", "tuff")[(y + x) % 5]
                I.set(x, y, z, b)
    # подпорные стенки террас из кирпича
    for (x, z), t in list(SURF.items()):
        if any(SURF.get((x + a, z + b), t) <= t - 2 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            I.set(x, t, z, "bricks" if (x + z) % 4 else "mossy_stone_bricks")


def _house(I, idx, x, z, w, d, fl, wall, rst, rfull, axis):
    g = max(_s(x + a, z + b) for a in range(w) for b in range(d)) + 1
    for a in range(-1, w + 1):
        for b in range(-1, d + 1):
            for y in range(_s(x + a, z + b) + 1, g):
                I.set(x + a, y, z + b, "stone_bricks")
            for y in range(g, g + fl * 4 + 8):
                I.air(x + a, y, z + b)
    I.box(x, g, z, x + w - 1, g, z + d - 1, "oak_planks")
    H = fl * 4
    I.walls(x, g + 1, z, x + w - 1, g + H, z + d - 1, wall)
    # фахверк: тёмные балки по углам и поэтажные пояса
    for (a, b) in ((0, 0), (w - 1, 0), (0, d - 1), (w - 1, d - 1)):
        I.box(x + a, g + 1, z + b, x + a, g + H, z + b, "dark_oak_log[axis=y]")
    for k in range(1, fl + 1):
        yy = g + 4 * k
        for a in range(w):
            I.set(x + a, yy, z, "stripped_dark_oak_log[axis=x]"); I.set(x + a, yy, z + d - 1, "stripped_dark_oak_log[axis=x]")
        for b in range(d):
            I.set(x, yy, z + b, "stripped_dark_oak_log[axis=z]"); I.set(x + w - 1, yy, z + b, "stripped_dark_oak_log[axis=z]")
        if k < fl:
            I.box(x + 1, yy, z + 1, x + w - 2, yy, z + d - 2, "oak_planks")
    # окна с подоконниками-ящиками цветов
    flowers = ("potted_red_tulip", "potted_poppy", "potted_blue_orchid", "potted_cornflower", "potted_oxeye_daisy")
    for k in range(fl):
        yy = g + 2 + 4 * k
        for a in range(2, w - 2, 2):
            for (zz, f) in ((z, "north"), (z + d - 1, "south")):
                I.set(x + a, yy, zz, "glass_pane"); I.set(x + a, yy + 1, zz, "glass_pane")
                oz = zz - 1 if f == "north" else zz + 1
                if not I.has(x + a, yy - 1, oz):
                    I.set(x + a, yy - 1, oz, f"spruce_trapdoor[facing={f},half=top,open=false]")
                    I.set(x + a, yy, oz, flowers[(idx + a + k) % 5])
    # дверь
    dz = z + d - 1
    I.set(x + 1, g + 1, dz, f"spruce_door[facing=south,half=lower,hinge=left]")
    I.set(x + 1, g + 2, dz, f"spruce_door[facing=south,half=upper,hinge=left]")
    I.set(x + 1, g, dz + 1, "stone_brick_slab[type=top]")
    # крутая двускатная крыша
    top = g + H + 1
    if axis == "x":
        k = 0
        while k <= d // 2:
            I.box(x - 1, top + k, z - 1 + k, x + w, top + k, z - 1 + k, f"{rst}[facing=south]")
            I.box(x - 1, top + k, z + d - k, x + w, top + k, z + d - k, f"{rst}[facing=north]")
            if z + k <= z + d - 1 - k:
                for a in (0, w - 1):
                    I.box(x + a, top + k, z + k, x + a, top + k, z + d - 1 - k, wall)
            k += 1
        I.box(x - 1, top + k - 1, z + d // 2, x + w, top + k - 1, z + d // 2, rfull) if d % 2 else None
        ridge = top + k - 1
    else:
        k = 0
        while k <= w // 2:
            I.box(x - 1 + k, top + k, z - 1, x - 1 + k, top + k, z + d, f"{rst}[facing=east]")
            I.box(x + w - k, top + k, z - 1, x + w - k, top + k, z + d, f"{rst}[facing=west]")
            if x + k <= x + w - 1 - k:
                for b in (0, d - 1):
                    I.box(x + k, top + k, z + b, x + w - 1 - k, top + k, z + b, wall)
            k += 1
        I.box(x + w // 2, top + k - 1, z - 1, x + w // 2, top + k - 1, z + d, rfull) if w % 2 else None
        ridge = top + k - 1
    # труба
    cx, cz = x + w - 2, z + 1
    I.box(cx, top, cz, cx, ridge + 2, cz, "bricks")
    I.set(cx, ridge + 3, cz, "campfire[lit=true,signal_fire=false]") if idx % 3 == 0 else I.set(cx, ridge + 3, cz, "brick_slab[type=bottom]")
    # внутри: у каждого дома своё
    inside = (("crafting_table", "barrel[facing=up]"), ("furnace[facing=south]", "cauldron"),
              ("bookshelf", "lectern[facing=south]"), ("loom[facing=south]", "white_wool"),
              ("smoker[facing=south]", "barrel[facing=up]"), ("cartography_table", "bookshelf"),
              ("composter", "flower_pot"), ("brewing_stand", "cauldron"), ("chest[facing=south]", "red_bed[facing=north,part=foot]"))[idx]
    I.set(x + 1, g + 1, z + 1, inside[0]); I.set(x + w - 2, g + 1, z + 1, inside[1])
    I.set(x + w // 2, g + 3, z + d // 2, "lantern[hanging=true]")
    return g, top, ridge


def stage2_buildings(I):
    I.houses = []
    for i, h in enumerate(HOUSES):
        I.houses.append(_house(I, i, *h))
    # ---------- башня с часами ----------
    tx, tz = TOWER
    g = max(_s(tx + a, tz + b) for a in range(-3, 4) for b in range(-3, 4)) + 1
    for a in range(-3, 4):
        for b in range(-3, 4):
            for y in range(_s(tx + a, tz + b) + 1, g):
                I.set(tx + a, y, tz + b, "stone_bricks")
    I.walls(tx - 3, g, tz - 3, tx + 3, g + 18, tz + 3, "bricks")
    for (a, b) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        I.box(tx + a, g, tz + b, tx + a, g + 19, tz + b, "stone_bricks")
    I.box(tx - 2, g, tz - 2, tx + 2, g, tz + 2, "oak_planks")
    # циферблат на южной стороне: белый круг с рисками-часами и двумя стрелками
    fz = tz + 4
    cy = g + 14
    for x in range(tx - 3, tx + 4):
        for y in range(cy - 3, cy + 4):
            if math.hypot(x - tx, y - cy) <= 3.2:
                I.set(x, y, fz, "white_concrete")
    for (a, b) in ((0, 3), (3, 0), (0, -3), (-3, 0)):                                          # риски 12/3/6/9
        I.set(tx + a, cy + b, fz, "black_concrete")
    I.set(tx, cy, fz, "gold_block")
    I.set(tx, cy + 1, fz, "black_concrete"); I.set(tx, cy + 2, fz, "black_concrete")           # минутная
    I.set(tx + 1, cy, fz, "black_concrete")                                                    # часовая
    I.box(tx - 4, cy - 4, fz, tx + 4, cy - 4, fz, "stone_brick_slab[type=top]")                # карниз-полочка
    # шатёр-крыша и шпиль
    for k in range(5):
        I.box(tx - 4 + k, g + 19 + k, tz - 4 + k, tx + 4 - k, g + 19 + k, tz + 4 - k, "deepslate_tiles" if k % 2 == 0 else "deepslate_tile_slab[type=top]")
    I.set(tx, g + 24, tz, "iron_bars"); I.set(tx, g + 25, tz, "iron_bars")
    I.set(tx, g + 26, tz, "lightning_rod[facing=up]")                                          # шпиль-громоотвод
    I.set(tx + 1, g + 25, tz, "iron_bars"); I.set(tx - 1, g + 25, tz, "iron_bars")
    I.box(tx, g + 1, tz + 3, tx, g + 2, tz + 3, None)
    I.set(tx, g + 1, tz + 3, "spruce_door[facing=south,half=lower,hinge=left]")
    I.set(tx, g + 2, tz + 3, "spruce_door[facing=south,half=upper,hinge=left]")
    for y in range(g + 1, g + 18):
        I.set(tx - 2, y, tz - 2, "ladder[facing=east]")
    I.box(tx - 2, g + 18, tz - 2, tx + 2, g + 18, tz + 2, "oak_planks")
    I.set(tx - 2, g + 18, tz - 2, "ladder[facing=east]")
    I.tower = (tx, tz, g)

    # ---------- рыбный прилавок на площади ----------
    sx, sz = SQUARE
    t = _s(sx, sz)
    for x in range(sx - 6, sx + 7):
        for z in range(sz - 5, sz + 6):
            if (x, z) in SURF:
                I.set(x, _s(x, z), z, "cobblestone" if (x * 3 + z) % 5 else "mossy_cobblestone")
    for (a, b) in ((-2, -1), (2, -1), (-2, 1), (2, 1)):
        I.box(sx + a, t + 1, sz + b, sx + a, t + 3, sz + b, "spruce_fence")
    for a in range(-3, 4):
        for b in (-2, -1, 0, 1, 2):
            I.set(sx + a, t + 4, sz + b, "red_wool" if (a % 2) else "white_wool")
    I.box(sx - 1, t + 1, sz - 1, sx + 1, t + 1, sz - 1, "barrel[facing=up]")
    I.box(sx - 1, t + 1, sz + 1, sx + 1, t + 1, sz + 1, "spruce_slab[type=top]")
    for (a, item) in ((-1, "cod"), (0, "salmon"), (1, "tropical_fish")):
        I.summon("item_display", sx + a + 0.5, t + 2.15, sz + 1.5,
                 '{item:{id:"minecraft:%s",count:1},transformation:{left_rotation:[0.7071f,0f,0f,0.7071f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.7f,0.7f,0.7f]}}' % item)
    # фонтан-миска с рыбками
    I.disk(sx + 4, t + 1, sz - 3, 1.6, "stone_bricks", hollow=True)
    I.set(sx + 4, t + 1, sz - 3, "water_cauldron[level=3]")


def stage3_decor(I):
    # бельевые верёвки между домами: цепь + цветные «рубашки» и «носки»
    pairs = ((0, 1), (2, 5), (3, 4), (1, 7))
    colors = ("light_blue_wool", "white_wool", "pink_wool", "yellow_wool", "red_wool")
    for (i, j) in pairs:
        hi, hj = HOUSES[i], HOUSES[j]
        gi, ti, ri = I.houses[i]
        gj, tj, rj = I.houses[j]
        a = (hi[0] + hi[2] // 2, min(ti, tj) - 2, hi[1] + hi[3] // 2)
        b = (hj[0] + hj[2] // 2, min(ti, tj) - 2, hj[1] + hj[3] // 2)
        n = int(max(abs(b[0] - a[0]), abs(b[2] - a[2])))
        for k in range(n + 1):
            x = round(a[0] + (b[0] - a[0]) * k / n)
            z = round(a[2] + (b[2] - a[2]) * k / n)
            y = a[1]
            if I.has(x, y, z):
                continue
            I.set(x, y, z, "iron_chain[axis=x]" if abs(b[0] - a[0]) > abs(b[2] - a[2]) else "iron_chain[axis=z]")
            if k % 3 == 1 and not I.has(x, y - 1, z):
                I.set(x, y - 1, z, colors[(k + i) % 5])
    # груды коробок в переулке (бочки и коричневая шерсть)
    for (x, z, h) in ((-8, 0, 2), (-9, 1, 1), (12, 4, 1), (6, 8, 2)):
        t = _s(x, z)
        for y in range(t + 1, t + 1 + h):
            I.set(x, y, z, "brown_wool" if (x + y) % 2 else "barrel[facing=up]")
    # фонари на кронштейнах, трава в щелях, вазоны
    # уличные фонари: каменная тумба → столб → кронштейн → цепь → фонарь (свет висит, а не стоит на земле)
    for i, (x, z) in enumerate(((0, 8), (-8, -2), (8, -4), (-14, 10), (14, 14))):
        t = _s(x, z)
        if I.has(x, t + 1, z):
            continue
        I.set(x, t + 1, z, "stone_brick_wall"); I.box(x, t + 2, z, x, t + 4, z, "dark_oak_fence")
        d = (1, 0) if i % 2 else (0, 1)
        I.set(x + d[0], t + 4, z + d[1], "dark_oak_fence")
        I.set(x + d[0], t + 3, z + d[1], "iron_chain[axis=y]")
        I.set(x + d[0], t + 2, z + d[1], "lantern[hanging=true]")
        I.set(x, t + 5, z, "dark_oak_trapdoor[facing=north,half=bottom,open=false]")
    # мостовые «натоптаны»: в мощение вкраплены гравий, андезит, тропинка и крупнозём там, где чаще ходят
    sx, sz = SQUARE
    for x in range(sx - 6, sx + 7):
        for z in range(sz - 5, sz + 6):
            if (x, z) in SURF and I.get(x, _s(x, z), z) in ("cobblestone", "mossy_cobblestone"):
                h = (x * 5 + z * 9) % 11
                if h == 0:
                    I.set(x, _s(x, z), z, "andesite")
                elif h == 3 and abs(x - sx) < 3:
                    I.set(x, _s(x, z), z, "dirt_path")
                elif h == 7:
                    I.set(x, _s(x, z), z, "coarse_dirt")
                elif h == 9 and not I.has(x, _s(x, z) + 1, z):
                    I.set(x, _s(x, z) + 1, z, "stone_button[face=floor,facing=north,powered=false]")
    # подсветка в земле: светокамень под мховым ковром у колодца-фонтана (свет без видимого источника)
    for (a, c) in ((3, -2), (5, -4), (6, -1)):
        x, z = sx + a, sz + c
        if (x, z) in SURF and not I.has(x, _s(x, z) + 1, z):
            I.set(x, _s(x, z), z, "glowstone"); I.set(x, _s(x, z) + 1, z, "moss_carpet")
    # вывески-«висюльки» лавок на цепях у дверей
    for i, (hx, hz, w, d) in enumerate([(h[0], h[1], h[2], h[3]) for h in HOUSES[:4]]):
        g, top, ridge = I.houses[i]
        x, z = hx + 3, hz + d
        if not I.has(x, g + 4, z + 1):
            I.set(x, g + 4, z + 1, "spruce_wall_hanging_sign[facing=south]")
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        r = I.rnd.random()
        if I.get(x, t, z) == "grass_block":
            if r < 0.08:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.10:
                I.set(x, t + 1, z, "dandelion")
            elif r < 0.11:
                I.set(x, t + 1, z, "azure_bluet")
    # кошачьи миски у дверей
    for (x, z) in ((5, 5), (-3, 12), (-13, 9)):
        if (x, z) in SURF and not I.has(x, _s(x, z) + 1, z):
            I.set(x, _s(x, z) + 1, z, "cauldron") if (x + z) % 2 else I.set(x, _s(x, z) + 1, z, "flower_pot")
    # лунная арка на самой высокой крыше (дом 2): кошки любят сидеть на месяце
    h = HOUSES[2]
    g, top, ridge = I.houses[2]
    cx, cz = h[0] + h[2] // 2, h[1] + h[3] // 2
    for k in range(-5, 6):
        a = k / 5 * math.pi / 2
        y = ridge + 1 + round(5 * math.cos(a))
        x = cx + round(4 * math.sin(a))
        I.set(x, y, cz, "end_stone_bricks" if abs(k) < 4 else "end_stone")
        if abs(k) < 3:
            I.set(x + (1 if k > 0 else -1), y, cz, "end_stone_bricks")


def stage4_secrets(I):
    # табличка — на крыше за трубой самого высокого дома: добраться прыжками по крышам
    h = HOUSES[2]
    g, top, ridge = I.houses[2]
    cx, cz = h[0] + h[2] - 2, h[1] + 1
    # за трубой — кирпичная ниша-«будка» под козырьком, открытая только на север
    I.set(cx - 1, ridge + 1, cz - 1, "bricks"); I.set(cx + 1, ridge + 1, cz - 1, "bricks")
    I.set(cx - 1, ridge + 2, cz - 1, "bricks"); I.set(cx + 1, ridge + 2, cz - 1, "bricks")
    I.set(cx, ridge + 2, cz - 1, "brick_slab[type=bottom]")
    I.secret_sign(cx, ridge + 1, cz - 1, "spruce_wall_sign[facing=north]", "Мяу с высоты")
    # сундук 1 — на чердаке розового дома, вход через слуховое окошко во фронтоне
    h = HOUSES[4]
    g, top, ridge = I.houses[4]
    ax, az = h[0] + h[2] // 2, h[1] + h[3] // 2
    I.box(h[0] + 1, top, h[1] + 1, h[0] + h[2] - 2, top, h[1] + h[3] - 2, "oak_planks")
    I.box(ax - 1, top + 1, az, ax + 1, top + 1, az, None)
    I.set(h[0] - 1, top + 1, az, None); I.set(h[0], top + 1, az, None); I.set(h[0], top + 2, az, None)
    I.set(h[0] - 1, top + 1, az, None)
    I.secret_chest(ax + 1, top + 1, az, "west", items=[("cod", 6, "Припрятанная рыбка"),
                                                     ("string", 8, "Нитки для игр"),
                                                     ("name_tag", 1, "Ошейник с бубенцом")])
    # сундук 2 — в тупике узкого переулка за коробками и бельём
    x, z = -9, 3
    t = _s(x, z)
    I.box(x - 2, t + 1, z + 1, x + 2, t + 3, z + 3, "bricks")
    I.box(x - 1, t + 1, z + 1, x - 1, t + 2, z + 2, None)
    I.set(x - 1, t + 3, z + 1, "spruce_trapdoor[facing=north,half=top,open=false]")
    I.set(x - 1, t + 1, z, None); I.set(x - 1, t + 2, z, None)
    I.secret_chest(x - 1, t + 1, z + 2, "north", items=[("tropical_fish", 4, "Рыбка в обёртке"),
                                                       ("feather", 6, "Пёрышки-дразнилки"),
                                                       ("music_disc_cat", 1, "Кошачья пластинка")])
    # моб — кошка на площади у рыбного прилавка
    sx, sz = SQUARE
    I.mob_spawn(sx + 3, _s(sx + 3, sz + 3) + 1, sz + 3)


def stage5_extra(I):
    # подвальные окошки и висячие фонари под островом
    for i in range(12):
        a = i * math.tau / 12
        x, z = round(math.cos(a) * 15), round(math.sin(a) * 15)
        bt = min((y for y in range(-48, 3) if I.has(x, y, z)), default=None)
        if bt is None:
            continue
        I.set(x, bt + 2, z, "yellow_stained_glass") if I.has(x, bt + 2, z) else None
        for k in range(1, 4 + i % 3):
            I.set(x, bt - k, z, "iron_chain[axis=y]")
        I.set(x, bt - 4 - i % 3, z, "lantern[hanging=true]")
    # облачка-«клубочки пыли» и парящие черепичные обломки
    for (x, y, z) in ((40, 12, 14), (-38, 18, -24), (16, 24, -40)):
        I.ball(x, y, z, 3.0, "white_wool", squash=0.6)
        I.ball(x + 3, y + 1, z, 2.0, "white_wool", squash=0.6)
    for (x, y, z, st) in ((-36, 4, 30, "deepslate_tile_stairs"), (44, -6, -20, "brick_stairs"), (24, 2, 44, "dark_oak_stairs")):
        I.box(x - 1, y, z, x + 1, y, z, f"{st}[facing=south]")
        I.box(x - 1, y + 1, z + 1, x + 1, y + 1, z + 1, f"{st}[facing=south]")
        I.set(x, y - 1, z, "stone_bricks")
    # низ: наращиваем конус из кирпича-фундаментов и камня, «подвальные» сталактиты, корни
    I.taper(R=29, depth=34, keep=2, power=1.0, wobble=3, only={"stone", "andesite", "tuff", "stone_bricks", "dirt"},
            seed=20, tops={k: min(v, 3) for k, v in SURF.items()})
    I.deepen(R=27, depth=40, keep=3, power=1.0, wobble=5, palette=("dirt", "stone", "andesite", "tuff", "stone"), seed=20)
    I.underside(rock=("stone", "andesite", "bricks"), wall="cobblestone_wall", tip="hanging_roots",
                hang=("hanging_roots",), light=None, density=0.05, maxlen=6, edge_vines="vine", seed=20)
    I.pebbles(12, ("bricks", "stone", "terracotta", "dirt"), rmin=40, rmax=64, seed=20)
