"""Остров 5 — Треска. Северный остров-подкова: высокие гранитные обрывы со снежными шапками обнимают
глубокий холодный фьорд-лагуну, вход в который закрыт каменным молом. Вдоль внутреннего берега — красные
рыбацкие домики-рорбу на сваях над водой, в вершине фьорда — белёная солильня с бочками соли, перед ней
на плоских камнях сохнет «клипфиск» (солёная треска). Над входом во фьорд перекинута деревянная арка-ворота
со свисающими сетями и фонарями, на южном мысу — дозорная будка. В лагуне — лодка на якоре."""
import math

NAME = "Солёный Фьорд Трескоедов"
BRIDGE = dict(deck="spruce_planks", slab="spruce_slab[type=bottom]", edge="red_terracotta",
              rail="spruce_fence", post="stripped_spruce_log[axis=y]", light="lantern[hanging=false]")

F = (math.sqrt(0.5), math.sqrt(0.5))       # направление к устью фьорда (на северо-восток, +x +z)
P = (-math.sqrt(0.5), math.sqrt(0.5))
SURF = {}
LAG = set()                                # клетки (x,z) воды лагуны
WATER_TOP, WATER_BOT = 0, -7


def UV(x, z):
    return x * F[0] + z * F[1], x * P[0] + z * P[1]


def W(u, v):
    return round(F[0] * u + P[0] * v), round(F[1] * u + P[1] * v)


def _lag_w(u):
    """Полуширина фьорда на расстоянии u вдоль оси."""
    if u < -11:
        return -1
    return 6.5 + 0.09 * (u + 11) - 4.5 * max(0.0, (-11 + 4.5 - u) / 4.5) ** 0.5 if u < -6.5 else 6.5 + 0.09 * (u + 11)


def _s(x, z):
    return SURF.get((x, z), 0)


def stage1_island(I):
    I.set_biome("stony_shore")
    I.set_biome("snowy_slopes", -40, 13, -40, 40, 60, 40)
    edge, rough, low = I.noise(51, 0.05, 0.12), I.noise(52, 0.1, 0.25), I.noise(53, 0.03, 0.07)
    for x in range(-40, 41):
        for z in range(-40, 41):
            u, v = UV(x, z)
            r = math.hypot(u / 31, v / 26) + 0.05 * edge(x, z)
            if r > 1:
                continue
            w = _lag_w(u)
            dl = abs(v) - w if w > 0 else math.hypot(u + 11, v) + 3      # расстояние до фьорда
            if w > 0 and dl < 0 and r < 0.93:
                LAG.add((x, z))
                top = WATER_BOT - 1
            else:
                back = 1 - 0.55 * min(1.0, max(0.0, (u + 8) / 34))          # к устью скалы ниже
                h = 3 + max(0.0, dl) * 2.3
                h = min(h, 24) * back
                h *= min(1.0, (1 - r) * 5.5)                                # внешний обрыв к краю
                if 0 <= dl < 3.2:
                    h = 1                                                   # береговой уступ
                top = max(1, round(h + 1.4 * rough(x, z)))
                if (x, z) not in LAG and 0.93 <= r and w > 0 and dl < 0:
                    top = 1                                                 # мол у устья
            SURF[(x, z)] = top
            bot = round(-3 - 42 * (1 - r) ** 1.6 + 3 * low(x, z))
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0 and top >= 15:
                    b = "snow_block"
                elif dep == 0 and top > 3:
                    b = "grass_block" if rough(x * 2, z * 2) > -0.1 else "stone"
                elif dep == 0:
                    b = "gravel" if (x * 3 + z) % 4 else "stone"
                elif dep < 3 and 3 < top < 15:
                    b = "dirt"
                else:
                    band = (y + round(low(x, z) * 3)) % 9
                    b = ("stone", "granite", "stone", "diorite", "stone", "andesite", "tuff", "stone", "granite")[band]
                I.set(x, y, z, b)
    # мол у устья: ступенчатая стенка из каменных кирпичей
    for (x, z), t in list(SURF.items()):
        u, v = UV(x, z)
        w = _lag_w(u)
        if w > 0 and abs(v) < w and (x, z) not in LAG:
            for y in range(WATER_BOT - 2, 2):
                I.set(x, y, z, "stone_bricks" if (x + y) % 3 else "mossy_stone_bricks")
            SURF[(x, z)] = 1
    # вода лагуны; дно — гравий и глина
    for (x, z) in LAG:
        I.set(x, WATER_BOT - 1, z, "gravel" if (x + 2 * z) % 3 else "clay")
        for y in range(WATER_BOT, WATER_TOP + 1):
            I.set(x, y, z, "water")
        for y in range(WATER_TOP + 1, 30):
            I.air(x, y, z)
    # стенки: никакой утечки
    for (x, z) in LAG:
        for y in range(WATER_BOT, WATER_TOP + 1):
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if not I.has(x + a, y, z + b):
                    I.set(x + a, y, z + b, "stone")


def stage2_buildings(I):
    # ---------- рорбу: красные домики на сваях, наполовину над водой ----------
    houses = ((-3, 1, "east"), (9, 1, "east"), (3, -1, "west"), (16, -1, "west"))
    I.rorbu = []
    for i, (u, side, door) in enumerate(houses):
        w = _lag_w(u)
        cx, cz = W(u, side * (w - 1.0))
        I.rorbu.append((cx, cz))
        f = 3                                                # пол
        # сваи: и в воде, и на берегу
        for a in (-2, 2):
            for b in (-2, 2):
                bot = max(y for y in range(WATER_BOT - 2, f) if I.has(cx + a, y, cz + b) and I.get(cx + a, y, cz + b) != "water") \
                    if any(I.has(cx + a, y, cz + b) and I.get(cx + a, y, cz + b) != "water" for y in range(WATER_BOT - 2, f)) else WATER_BOT - 1
                for y in range(bot + 1, f):
                    wl = y in (WATER_TOP, WATER_TOP - 1)
                    I.set(cx + a, y, cz + b, ("mossy_cobblestone" if (a + b + y) % 2 else "mossy_stone_bricks") if wl else "spruce_log[axis=y]")
        I.box(cx - 2, f, cz - 2, cx + 2, f, cz + 2, "spruce_planks")
        red = "red_terracotta" if i % 2 == 0 else "red_concrete"
        I.walls(cx - 2, f + 1, cz - 2, cx + 2, f + 3, cz + 2, red)
        for a in (-2, 2):
            for b in (-2, 2):
                I.box(cx + a, f + 1, cz + b, cx + a, f + 3, cz + b, "white_terracotta")   # белые углы
        # двускатная крыша из тёмной черепицы, конёк вдоль оси x
        for k in range(3):
            I.box(cx - 3, f + 4 + k, cz - 3 + k, cx + 3, f + 4 + k, cz - 3 + k, "dark_oak_stairs[facing=south]")
            I.box(cx - 3, f + 4 + k, cz + 3 - k, cx + 3, f + 4 + k, cz + 3 - k, "dark_oak_stairs[facing=north]")
        I.box(cx - 3, f + 7, cz, cx + 3, f + 7, cz, "dark_oak_slab[type=bottom]")
        for a in (-2, 2):
            I.box(cx + a, f + 4, cz - 1, cx + a, f + 5, cz + 1, red)
            I.set(cx + a, f + 6, cz, red)
        I.set(cx - 2, f + 5, cz, "white_stained_glass")
        # окна с белыми рамами
        I.set(cx, f + 2, cz - 2, "glass_pane"); I.set(cx, f + 2, cz + 2, "glass_pane")
        dx = 2 if door == "east" else -2
        I.set(cx + dx, f + 1, cz, f"spruce_door[facing={door},half=lower,hinge=left]")
        I.set(cx + dx, f + 2, cz, f"spruce_door[facing={door},half=upper,hinge=left]")
        # мостки-причал вокруг дома
        for b in range(-3, 4):
            for a in (-3, 3):
                if not I.has(cx + a, f, cz + b):
                    I.set(cx + a, f, cz + b, "spruce_slab[type=top]")
        I.set(cx + 3, f + 1, cz + 3, "spruce_fence"); I.set(cx - 3, f + 1, cz - 3, "spruce_fence")
        # внутри у каждого своё: печка / бочки / верстак сетей / кровать
        inside = (("smoker[facing=south,lit=true]", "barrel[facing=up]"),
                  ("loom[facing=north]", "white_wool"),
                  ("barrel[facing=up]", "red_bed[facing=north,part=foot]"),
                  ("furnace[facing=south]", "cauldron"))[i]
        I.set(cx - 1, f + 1, cz - 1, inside[0]); I.set(cx + 1, f + 1, cz + 1, inside[1])
        I.set(cx, f + 3, cz, "lantern[hanging=true]")
        # спуск с мостков на берег
        for k in range(1, 3):
            bx, bz = W(u, side * (w + k))
            if (bx, bz) in SURF:
                I.set(bx, f - k + 1, bz, "spruce_slab[type=bottom]")

    # ---------- солильня в вершине фьорда ----------
    sx, sz = W(-16, 0)
    g = max(_s(sx + a, sz + b) for a in range(-4, 5) for b in range(-4, 5))
    g = min(g, 6)
    for a in range(-5, 6):
        for b in range(-5, 6):
            for y in range(1, g + 1):
                if (sx + a, sz + b) in SURF:
                    I.set(sx + a, y, sz + b, "cobblestone" if y < g else "stone_bricks")
            for y in range(g + 1, g + 12):
                I.air(sx + a, y, sz + b)
    I.walls(sx - 4, g + 1, sz - 4, sx + 4, g + 4, sz + 4, "white_terracotta")
    for a in (-4, 4):
        for b in (-4, 4):
            I.box(sx + a, g + 1, sz + b, sx + a, g + 4, sz + b, "stripped_spruce_log[axis=y]")
    for k in range(5):
        I.box(sx - 5, g + 5 + k, sz - 5 + k, sx + 5, g + 5 + k, sz - 5 + k, "spruce_stairs[facing=south]")
        I.box(sx - 5, g + 5 + k, sz + 5 - k, sx + 5, g + 5 + k, sz + 5 - k, "spruce_stairs[facing=north]")
    I.box(sx - 5, g + 10, sz, sx + 5, g + 10, sz, "spruce_slab[type=bottom]")
    for a in (-4, 4):
        for k in range(5):
            I.box(sx + a, g + 5 + k, sz - 4 + k, sx + a, g + 5 + k, sz + 4 - k, "white_terracotta")
    I.box(sx + 4, g + 1, sz - 1, sx + 4, g + 3, sz + 1, None)            # широкие ворота к воде
    I.set(sx + 4, g + 4, sz, "stripped_spruce_log[axis=z]")
    # соль: груды кальцита и белой смеси, бочки, весы
    I.box(sx - 3, g + 1, sz - 3, sx - 2, g + 1, sz - 2, "calcite")
    I.set(sx - 3, g + 2, sz - 3, "white_concrete_powder")
    I.box(sx - 3, g + 1, sz + 2, sx - 1, g + 1, sz + 3, "barrel[facing=up]")
    I.set(sx - 3, g + 2, sz + 3, "barrel[facing=up]")
    I.set(sx + 1, g + 1, sz - 3, "smithing_table"); I.set(sx + 2, g + 1, sz - 3, "spruce_pressure_plate")
    I.set(sx, g + 4, sz, "lantern[hanging=true]")
    I.summon("item_frame", sx - 3.97, g + 2.5, sz + 0.5, '{Facing:5b,Item:{id:"minecraft:cod",count:1}}')
    I.salt = (sx, sz, g)
    # ---------- лодка-плоскодонка на якоре ----------
    bx, bz = W(5, 0)
    for k in range(-3, 4):
        x, z = W(5 + k, 0)
        I.set(x, 1, z, "spruce_planks" if abs(k) < 3 else "spruce_stairs[facing=north]")
        for side in (1, -1):
            xx, zz = W(5 + k, side * (1 if abs(k) < 3 else 0.4))
            if (xx, zz) != (x, z):
                I.set(xx, 1, zz, "spruce_slab[type=top]")
                if abs(k) < 3:
                    I.set(xx, 2, zz, "spruce_trapdoor[facing=north,half=bottom,open=true]")
    mx, mz = W(5, 0)
    I.box(mx, 2, mz, mx, 6, mz, "stripped_spruce_log[axis=y]")
    I.set(mx, 6, mz, "white_banner[rotation=4]")
    I.set(mx, 4, mz + 1, "white_wool"); I.set(mx, 3, mz + 1, "white_wool")
    I.boat = (bx, bz)


def stage3_decor(I):
    sx, sz, g = I.salt
    # клипфиск: плоские камни перед солильней, на них сохнет распластанная треска
    for i, (u, v) in enumerate(((-11, -3), (-11, 3), (-12, 0), (-10, -1), (-10, 2), (-12, -2), (-12, 2))):
        x, z = W(u, v)
        if (x, z) in LAG or (x, z) not in SURF:
            continue
        t = _s(x, z)
        I.set(x, t + 1, z, "smooth_stone_slab[type=bottom]" if i % 2 else "polished_diorite_slab[type=bottom]")
        I.summon("item_display", x + 0.5, t + 1.55, z + 0.5,
                 '{item:{id:"minecraft:cod",count:1},transformation:{left_rotation:[0.7071f,0f,0f,0.7071f],'
                 'right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.8f,0.8f,0.8f]}}')
    # ели на склонах, лишайник и папоротник
    for (x, z) in ((-20, 4), (-6, -22), (14, -20), (-24, -10), (6, 22), (-12, 20), (22, 4)):
        t = _s(x, z)
        if t < 3 or (x, z) in LAG:
            continue
        h = 7 + (x * x + z) % 5
        I.conifer(x, t + 1, z, "spruce_log", "spruce_leaves", height=h, seed=x * 3 + z, snow=t >= 13)
    for (x, z), t in SURF.items():
        if (x, z) in LAG or I.has(x, t + 1, z):
            continue
        b = I.get(x, t, z)
        r = I.rnd.random()
        if b == "snow_block" and r < 0.5:
            I.set(x, t + 1, z, "snow[layers=2]" if r < 0.2 else "snow[layers=1]")
        elif b == "grass_block":
            if r < 0.07:
                I.set(x, t + 1, z, "fern")
            elif r < 0.09:
                I.set(x, t + 1, z, "sweet_berry_bush[age=2]")
            elif r < 0.10:
                I.set(x, t + 1, z, "lily_of_the_valley")
        elif b == "gravel" and r < 0.04:
            I.set(x, t + 1, z, "stone_button[face=floor,facing=north,powered=false]")
    # швартовые тумбы и сети на берегу
    for (u, v) in ((0, 9), (12, -9), (20, 9), (-6, -8)):
        x, z = W(u, v)
        if (x, z) in SURF and (x, z) not in LAG:
            t = _s(x, z)
            I.set(x, t + 1, z, "stripped_spruce_log[axis=y]"); I.set(x, t + 2, z, "spruce_trapdoor[facing=north,half=bottom,open=false]")
    # морская трава и ламинарии в лагуне
    for (x, z) in LAG:
        h = (x * 5 + z * 9) % 13
        if h == 0:
            for k in range(4 + (x % 2)):
                y = WATER_BOT + k
                I.set(x, y, z, "kelp_plant" if k < 3 + (x % 2) else "kelp")
        elif h in (4, 7):
            I.set(x, WATER_BOT, z, "seagrass")
    # мачты-ветряки на гребне — флюгеры в виде трески
    for (x, z) in ((-14, -14), (-2, -20)):
        t = _s(x, z)
        I.box(x, t + 1, z, x, t + 5, z, "spruce_fence")
        I.set(x, t + 6, z, "white_terracotta"); I.set(x + 1, t + 6, z, "light_gray_terracotta")
        I.set(x - 1, t + 6, z, "light_gray_terracotta"); I.set(x + 2, t + 6, z, "spruce_trapdoor[facing=east,half=bottom,open=true]")


def _skel_pt(t):
    """Ось арки-ворот над устьем, от одного мыса к другому (t 0..1)."""
    u = 27.5
    v = -15 + 30 * t
    y = 4 + 16 * math.sin(math.pi * t)
    return u, v, y


def stage4_secrets(I):
    # ---------- деревянная арка-ворота фьорда: брёвна по дуге, с неё свисают сети и фонари ----------
    for i in range(0, 61):
        t = i / 60
        u, v, y = _skel_pt(t)
        x, z = W(u, v)
        I.set(x, round(y), z, "stripped_spruce_log[axis=y]" if i % 6 else "spruce_log[axis=y]")
        if i % 8 == 4 and 0.12 < t < 0.88:                 # свисающие сети и фонари
            drop = 2 + (i // 8) % 3
            for k in range(1, drop):
                I.set(x, round(y) - k, z, "iron_chain[axis=y]" if i % 16 == 4 else "cobweb")
            I.set(x, round(y) - drop, z, "lantern[hanging=true]" if i % 16 == 4 else "cobweb")
    # опоры арки на мысах — каменные «быки» с подкосами
    for t in (0.0, 1.0):
        u, v, y = _skel_pt(t)
        x, z = W(u, v)
        g = max(_s(x, z), 1)
        I.box(x - 1, g, z - 1, x + 1, round(y), z + 1, "cobblestone")
        I.set(x, round(y) + 1, z, "lantern[hanging=false]")
    # дозорная будка на южном мысу; сундук 1 — в погребке под люком в её полу
    u, v, y = _skel_pt(0.0)
    hx, hz = W(u - 3, v - 2)
    hy = max(_s(hx, hz), 2)
    I.box(hx - 2, hy - 3, hz - 2, hx + 2, hy, hz + 2, "cobblestone")
    I.box(hx - 1, hy - 2, hz - 1, hx + 1, hy - 1, hz + 1, None)
    I.walls(hx - 2, hy + 1, hz - 2, hx + 2, hy + 3, hz + 2, "spruce_planks")
    for (a, b) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        I.box(hx + a, hy + 1, hz + b, hx + a, hy + 3, hz + b, "stripped_spruce_log[axis=y]")
    for k in range(3):
        I.box(hx - 3 + k, hy + 4 + k, hz - 3, hx - 3 + k, hy + 4 + k, hz + 3, "dark_oak_stairs[facing=east]")
        I.box(hx + 3 - k, hy + 4 + k, hz - 3, hx + 3 - k, hy + 4 + k, hz + 3, "dark_oak_stairs[facing=west]")
    I.box(hx, hy + 7, hz - 3, hx, hy + 7, hz + 3, "dark_oak_slab[type=bottom]")
    I.set(hx + 2, hy + 1, hz, "spruce_door[facing=east,half=lower,hinge=left]")
    I.set(hx + 2, hy + 2, hz, "spruce_door[facing=east,half=upper,hinge=left]")
    I.set(hx, hy + 2, hz - 2, "glass_pane"); I.set(hx - 2, hy + 2, hz, "glass_pane")
    I.set(hx - 1, hy + 1, hz + 1, "barrel[facing=up]")
    I.set(hx, hy + 3, hz, "lantern[hanging=true]")
    I.set(hx + 1, hy, hz + 1, "spruce_trapdoor[facing=north,half=top,open=false]")
    I.set(hx + 1, hy - 1, hz + 1, "ladder[facing=north]"); I.set(hx + 1, hy - 2, hz + 1, "ladder[facing=north]")
    I.secret_chest(hx - 1, hy - 2, hz, "east", items=[("cod", 6, "Сушёная треска-клипфиск"),
                                                    ("bone_meal", 8, "Толчёная рыбья мука"),
                                                    ("fishing_rod", 1, "Удочка старого шкипера")])

    # ---------- табличка — под перевёрнутой затонувшей лодкой на дне лагуны ----------
    sx, sz = W(-6, 2)
    by = WATER_BOT
    for k in range(-2, 3):
        x, z = W(-6 + k, 2)
        I.set(x, by + 1, z, "spruce_slab[type=top,waterlogged=true]")
        for side in (1, -1):
            xx, zz = W(-6 + k, 2 + side)
            I.set(xx, by, zz, "spruce_planks")
    I.secret_sign(sx, by, sz, "spruce_sign[rotation=4,waterlogged=true]", "Под днищем")

    # ---------- сундук 2 — подводный лаз из лагуны в сухой грот внутри скалы ----------
    gu, gv = 8, -1
    w = _lag_w(gu)
    for k in range(1, 8):                           # тоннель в западную стену, на глубине
        x, z = W(gu, -(w + k - 0.5))
        for y in (-5, -4):
            I.set(x, y, z, "water")
        I.set(x, -6, z, "gravel")
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for y in (-5, -4):
                if not I.has(x + a, y, z + b):
                    I.set(x + a, y, z + b, "stone")
        I.set(x, -3, z, I.get(x, -3, z) or "stone", keep=True)
    ex, ez = W(gu, -(w + 7.5))
    for y in range(-3, 1):                          # колодец вверх до уровня моря
        I.set(ex, y, ez, "water")
    for a in range(-2, 3):
        for b in range(-2, 3):
            if (a, b) != (0, 0):
                for y in range(-3, 1):
                    I.set(ex + a, y, ez + b, I.get(ex + a, y, ez + b) if I.get(ex + a, y, ez + b) not in (None,) else "stone")
    I.box(ex - 2, 1, ez - 2, ex + 2, 3, ez + 2, None)       # сухой грот над колодцем
    I.box(ex - 3, 4, ez - 3, ex + 3, 4, ez + 3, "stone")
    I.set(ex + 1, 1, ez + 1, "sea_pickle[pickles=3,waterlogged=false]")
    I.set(ex - 2, 3, ez - 2, "glow_lichen[up=true]")
    I.secret_chest(ex - 2, 1, ez + 2, "east", items=[("cod_bucket", 1, "Живая треска в ведре"),
                                                    ("prismarine_crystals", 4, "Огни северного моря"),
                                                    ("heart_of_the_sea", 1, "Сердце фьорда")])
    # моб: треска — в глубокой лагуне
    mx, mz = W(12, 0)
    I.mob_spawn(mx, -3, mz)


def stage5_extra(I):
    # айсберги вокруг
    for (x, y, z, r) in ((40, -4, -20, 4.5), (-18, -8, 46, 3.5), (-44, 0, -30, 3.0), (48, 2, 30, 2.6)):
        I.ball(x, y, z, r, "packed_ice", squash=0.6)
        I.ball(x, y + round(r * 0.6), z, r * 0.6, "snow_block", keep=True, squash=0.8)
        I.line(x, y - 1, z, x + 1, y - round(r * 2.5), z, "blue_ice")
        I.set(x, y + round(r) + 1, z, "ice")
    # морские столбы-кекуры
    for (x, z, h) in ((36, 30, 10), (30, 40, 7), (-38, 22, 8)):
        for y in range(-6, h - 6):
            I.disk(x, y, z, 1.8 - (y + 6) * 0.08, "stone" if y % 4 else "granite")
        I.set(x, h - 5, z, "snow[layers=3]")
    # сосульки-корни под островом
    for (u, v) in ((-14, 0), (-6, 12), (-6, -12), (6, 14), (6, -14), (-20, 8), (-20, -8)):
        x, z = W(u, v)
        bt = min((y for y in range(-48, 4) if I.has(x, y, z)), default=None)
        if bt is None:
            continue
        ln = 4 + (abs(u) + abs(v)) % 6
        for k in range(1, ln):
            if bt - k < -47:
                break
            I.set(x, bt - k, z, "stone" if k < ln - 2 else "packed_ice")
        I.set(x, max(-48, bt - ln), z, "pointed_dripstone[vertical_direction=down,thickness=tip]")
    # бакен у мола
    x, z = W(34, 0)
    I.box(x, -2, z, x, 1, z, "spruce_log[axis=y]")
    I.set(x, 2, z, "red_wool"); I.set(x, 3, z, "white_wool"); I.set(x, 4, z, "red_wool")
    I.set(x, 5, z, "lantern[hanging=false]")
    I.prop_falling()
    # причальный хлам: ящики из досок джунглей, бухты каната (цепи), рыбные весы на столбе, чайки-«пятнышки»
    for i, (u, v) in enumerate(((1, 8), (13, -8), (19, 8), (-4, -7))):
        x, z = W(u, v)
        if (x, z) not in SURF or (x, z) in LAG:
            continue
        t = _s(x, z)
        I.set(x, t + 1, z, "jungle_planks" if i % 2 else "barrel[facing=up]")
        I.set(x + 1, t + 1, z, "jungle_planks"); I.set(x, t + 2, z, "jungle_planks") if i % 2 == 0 else None
        I.set(x - 1, t + 1, z, "iron_chain[axis=x]")
    x, z = W(10, -8)
    if (x, z) in SURF:
        t = _s(x, z)
        I.box(x, t + 1, z, x, t + 3, z, "spruce_fence")
        I.set(x + 1, t + 3, z, "spruce_fence"); I.set(x + 1, t + 2, z, "iron_chain[axis=y]")
        I.set(x + 1, t + 1, z, "waxed_cut_copper_slab[type=top]")                    # рыбные весы
    for (x, y, z) in ((10, 14, 30), (16, 18, 24), (-4, 22, 34)):
        I.set(x, y, z, "white_wool"); I.set(x + 1, y, z, "light_gray_wool")
    # разъеденный низ: гранитно-каменные сталактиты с ледяными концами, сосульки, редкие морские фонари
    I.underside(rock=("stone", "granite", "diorite"), wall="cobblestone_wall", tip="packed_ice",
                hang=("ice",), light="sea_lantern", density=0.06, maxlen=7, seed=5)
    I.pebbles(14, ("stone", "granite", "packed_ice", "snow_block"), rmin=40, rmax=64, seed=5)
