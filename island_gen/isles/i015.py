"""Остров 15 — Броненосец. «Пластинчатая Меса»: полосатая меса бесплодных земель, сверху донизу сложенная
слоями цветной терракоты, как срез каньона. Посреди плато — глинобитная купольная кладовая-«щиточная», где
сушат и сортируют сброшенные броненосцами щитки; рядом — мастерская в духе пуэбло (плоская крыша с
торчащими балками, лестницы на крышу), где из щитков куют броню для волков, и двор с готовой бронёй.
По плато разбросаны норы-холмики броненосцев, кактусы и останцы-«худу»."""
import math

NAME = "Пластинчатая Меса"
BRIDGE = dict(deck="packed_mud", slab="mud_brick_slab[type=bottom]", edge="orange_terracotta",
              rail="acacia_fence", post="stripped_acacia_log[axis=y]", light="ochre_froglight")

SURF = {}
BANDS = ("terracotta", "orange_terracotta", "terracotta", "yellow_terracotta", "brown_terracotta", "terracotta",
         "white_terracotta", "red_terracotta", "terracotta", "light_gray_terracotta", "orange_terracotta", "brown_terracotta")
SHELL = (-4, -3)             # центр купольной щиточной
SHOP = (15, 8)
WOLF = (14, -10)
BURROWS = ((-18, 12), (6, 18), (-22, -10), (20, -2))


def _s(x, z):
    return SURF.get((x, z), 0)


def _band(y, x, z, n):
    return BANDS[(y + round(n(x, z) * 1.5)) % len(BANDS)]


def stage1_island(I):
    I.set_biome("badlands")
    edge, rough, wav = I.noise(151, 0.05, 0.13), I.noise(152, 0.1, 0.25), I.noise(153, 0.02, 0.05)
    for x in range(-36, 37):
        for z in range(-34, 35):
            r = math.hypot(x / 31, z / 25) + 0.06 * edge(x, z)
            if r > 1:
                continue
            top = 2 + (1 if rough(x, z) > 0.5 else 0)
            # меса ступенями к краю: внешнее кольцо ниже
            if r > 0.86:
                top -= 1
            # высокий ярус месы на западе — двухступенчатый, обрывы показывают слои
            m = -(x + 0.45 * z) - 13 + 2.5 * edge(x * 1.3, z * 1.3)
            if m > 0 and r < 0.97:
                top += 4 if m < 4 else 8
            # низ — ступенчатый полосатый конус
            depth = 6 + int((1 - r) * 12) * 3
            bot = max(-46, top - depth)
            SURF[(x, z)] = top
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "red_sand" if rough(x * 2, z * 2) > -0.15 else "coarse_dirt"
                elif dep == 1:
                    b = "red_sandstone" if rough(x * 2, z * 2) > -0.15 else "dirt"
                else:
                    b = _band(y, x, z, wav)
                I.set(x, y, z, b)
    # пятна красного песка — поддержаны песчаником (сделано выше), а «худу»-останцы — столбы с шапками
    for (x, z, h) in ((-24, 2, 9), (-14, -18, 7), (22, 16, 8), (8, -21, 6), (-26, -4, 5), (25, 4, 6)):
        t = _s(x, z)
        for y in range(t + 1, t + h + 1):
            r = 1.6 - 0.35 * math.sin((y - t) * 0.9)
            I.disk(x, y, z, r, BANDS[(y + 3) % len(BANDS)])
        I.disk(x, t + h + 1, z, 2.3, "red_sandstone")
        I.disk(x, t + h + 2, z, 1.4, "smooth_red_sandstone")


def stage2_buildings(I):
    # ---------- купольная кладовая-«щиточная»: глинобитный купол рядами кладки, внутри полость ----------
    cx, cz = SHELL
    g = _s(cx, cz)
    plates = ("brown_terracotta", "pink_terracotta", "brown_terracotta", "terracotta")
    for x in range(cx - 11, cx + 12):
        for z in range(cz - 10, cz + 11):
            for y in range(g + 1, g + 11):
                q = ((x - cx) / 10.5) ** 2 + ((z - cz) / 9) ** 2 + ((y - g) / 9.5) ** 2
                if q > 1:
                    continue
                inner = q < 0.62
                if inner:
                    continue                                       # полый внутри
                # горизонтальные ряды глинобитной кладки, обмазка местами облупилась до терракоты
                b = ("packed_mud", "mud_bricks", "packed_mud", "terracotta")[(y - g) % 4]
                if (x * 7 + y * 3 + z * 5) % 13 == 0:
                    b = "brown_terracotta"
                I.set(x, y, z, b)
    # пол внутри
    for x in range(cx - 9, cx + 10):
        for z in range(cz - 8, cz + 9):
            if ((x - cx) / 10.5) ** 2 + ((z - cz) / 9) ** 2 < 0.6:
                I.set(x, g, z, "smooth_red_sandstone")
    # дымник на макушке, торчащие балки-виги поясом, дверь на восток
    I.set(cx, g + 10, cz, "mud_brick_wall"); I.set(cx, g + 11, cz, "campfire[lit=false]")
    for (a, c) in ((9, 0), (-9, 0), (0, 8), (0, -8), (7, 5), (-7, -5)):
        I.set(cx + a, g + 4, cz + c, "stripped_acacia_log[axis=" + ("x" if abs(a) >= abs(c) else "z") + "]")
    I.box(cx + 10, g + 1, cz, cx + 10, g + 2, cz, None)
    I.set(cx + 10, g + 1, cz, "acacia_door[facing=east,half=lower,hinge=left]")
    I.set(cx + 10, g + 2, cz, "acacia_door[facing=east,half=upper,hinge=left]")
    # внутри — лотки со щитками (бурые ковры на плитах) и горшки
    for (a, c) in ((-4, -3), (-4, 3), (3, -4)):
        I.box(cx + a, g + 1, cz + c, cx + a + 1, g + 1, cz + c, "acacia_slab[type=bottom]")
        I.set(cx + a, g + 2, cz + c, "brown_carpet")
    I.set(cx - 6, g + 1, cz, "decorated_pot"); I.set(cx + 5, g + 1, cz + 3, "barrel[facing=up]")
    I.shell_g = g

    # ---------- мастерская пуэбло ----------
    sx, sz = SHOP
    g = max(_s(sx + a, sz + b) for a in range(-6, 7) for b in range(-5, 6))
    def adobe(x0, z0, x1, z1, y0, h):
        I.box(x0, y0, z0, x1, y0, z1, "packed_mud")
        I.walls(x0, y0 + 1, z0, x1, y0 + h, z1, "mud_bricks")
        I.box(x0, y0 + h + 1, z0, x1, y0 + h + 1, z1, "packed_mud")
        I.walls(x0, y0 + h + 2, z0, x1, y0 + h + 2, z1, "mud_brick_wall")
        for z in range(z0 + 1, z1, 2):                            # торчащие балки-виги
            I.set(x0 - 1, y0 + h, z, "stripped_acacia_log[axis=x]")
            I.set(x1 + 1, y0 + h, z, "stripped_acacia_log[axis=x]")
    adobe(sx - 6, sz - 5, sx + 2, sz + 5, g, 4)                      # нижний ярус
    adobe(sx - 4, sz - 3, sx + 1, sz + 2, g + 6, 3)                  # верхний ярус (ступенью)
    I.box(sx - 5, g + 1, sz - 4, sx + 1, g + 4, sz + 4, None)
    I.box(sx - 3, g + 7, sz - 2, sx, g + 9, sz + 1, None)
    # двери-проёмы и окошки
    I.box(sx + 2, g + 1, sz, sx + 2, g + 2, sz, None)
    I.set(sx + 2, g + 3, sz, "stripped_acacia_log[axis=z]")
    for (x, z) in ((sx - 2, sz - 5), (sx - 2, sz + 5), (sx - 6, sz)):
        I.set(x, g + 3, z, "orange_stained_glass_pane")
    I.set(sx + 1, g + 8, sz, None)
    # приставные лестницы на крыши (наружные, как в пуэбло)
    for y in range(g + 1, g + 7):
        I.set(sx + 3, y, sz - 3, "ladder[facing=east]")
    I.box(sx + 3, g + 7, sz - 3, sx + 3, g + 8, sz - 3, "acacia_fence")
    # внутри: кузня брони для волков
    I.set(sx - 5, g + 1, sz - 4, "smithing_table"); I.set(sx - 4, g + 1, sz - 4, "anvil[facing=north]")
    I.set(sx - 5, g + 1, sz + 4, "blast_furnace[facing=east,lit=true]")
    I.set(sx - 5, g + 1, sz + 3, "barrel[facing=up]"); I.set(sx - 4, g + 1, sz + 4, "decorated_pot")
    I.box(sx - 3, g + 1, sz - 1, sx - 1, g + 1, sz + 1, "orange_carpet")
    I.set(sx - 2, g + 4, sz, "lantern[hanging=true]")
    I.summon("item_frame", sx - 2 + 0.5, g + 2.5, sz - 3.97, '{Facing:3b,Item:{id:"minecraft:armadillo_scute",count:1}}')
    I.summon("item_frame", sx - 0.5, g + 2.5, sz - 3.97, '{Facing:3b,Item:{id:"minecraft:wolf_armor",count:1}}')
    I.summon("item_frame", sx - 5 + 0.03 + 0.94, g + 2.5, sz + 0.5, '{Facing:5b,Item:{id:"minecraft:brush",count:1}}')
    # навес-рамада из жердей у входа
    for (a, b) in ((4, -2), (4, 2), (7, -2), (7, 2)):
        I.box(sx + a, g + 1, sz + b, sx + a, g + 3, sz + b, "acacia_fence")
    I.box(sx + 3, g + 4, sz - 2, sx + 7, g + 4, sz + 2, "acacia_slab[type=bottom]")
    for z in range(sz - 2, sz + 3, 2):
        I.set(sx + 8, g + 4, z, "stripped_acacia_log[axis=x]")
    I.set(sx + 5, g + 1, sz, "cauldron")
    # сушёный перец-«ристра» на стене: гирлянда из красной терракоты
    for k in range(3):
        I.set(sx + 3, g + 3 - k, sz + 3, "red_terracotta" if k != 1 else "red_glazed_terracotta[facing=north]")

    # ---------- двор готовой брони: навес-рамада, стойки с выставленной волчьей бронёй ----------
    wx, wz = WOLF
    g = _s(wx, wz)
    I.box(wx - 3, g + 1, wz - 2, wx + 3, g + 1, wz + 2, "cut_red_sandstone")
    for (a, b) in ((-3, -2), (3, -2), (-3, 2), (3, 2)):
        I.box(wx + a, g + 2, wz + b, wx + a, g + 4, wz + b, "acacia_fence")
    I.box(wx - 3, g + 5, wz - 2, wx + 3, g + 5, wz + 2, "acacia_slab[type=bottom]")
    rots = ((0.0, 1.0), (0.383, 0.924), (0.707, 0.707))
    for k, a in enumerate((-2, 0, 2)):
        I.set(wx + a, g + 2, wz, "acacia_fence")
        I.summon("item_display", wx + a + 0.5, g + 3.6, wz + 0.5,
                 '{item:{id:"minecraft:wolf_armor",count:1},transformation:{left_rotation:[0f,%.3ff,0f,%.3ff],'
                 'right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.9f,0.9f,0.9f]}}' % rots[k])
    I.set(wx + 3, g + 2, wz, "grindstone[face=floor,facing=north]")

def stage3_decor(I):
    # кактусы (с цветами), мёртвые кусты, сухая трава, акации
    for (x, z) in ((-8, 14), (10, -14), (-20, -16), (24, -10), (-28, 8), (2, 22), (18, 20), (-12, 20)):
        t = _s(x, z)
        if I.get(x, t, z) != "red_sand" or I.has(x, t + 1, z):
            continue
        h = 2 + (x * x + z) % 3
        I.box(x, t + 1, z, x, t + h, z, "cactus")
        I.set(x, t + h + 1, z, "cactus_flower")
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        b = I.get(x, t, z)
        r = I.rnd.random()
        if b == "red_sand":
            if r < 0.025:
                I.set(x, t + 1, z, "dead_bush")
            elif r < 0.05:
                I.set(x, t + 1, z, "short_dry_grass")
        elif b == "coarse_dirt":
            if r < 0.06:
                I.set(x, t + 1, z, "tall_dry_grass")
            elif r < 0.07:
                I.set(x, t + 1, z, "dead_bush")
    # акации по-саванному: ствол из коры (acacia_wood) уходит вбок на 1 каждые 2-3 блока, развилка,
    # на каждом конце — плоский зонтик листвы в 2 слоя (нижний шире), края рваные
    def acacia(x, z, h, dx, dz, fork):
        t = _s(x, z)
        I.set(x, t, z, "coarse_dirt")
        cx, cz = x, z
        for k in range(1, h + 1):
            if k in (3, 5):
                cx += dx; cz += dz
            I.set(cx, t + k, cz, "acacia_wood[axis=y]")
        ends = [(cx, t + h, cz)]
        if fork:
            fx, fz = cx - dx * 2 - dz, cz - dz * 2 + dx
            I.line(cx, t + h - 2, cz, fx, t + h + 1, fz, "acacia_wood[axis=y]")
            ends.append((fx, t + h + 1, fz))
        for i, (ex, ey, ez) in enumerate(ends):
            r = 3.2 - i * 0.7
            for a in range(-4, 5):
                for c in range(-4, 5):
                    d = math.hypot(a, c) + ((ex * 3 + a * 7 + c * 5) % 5) * 0.12
                    if d <= r:
                        I.set(ex + a, ey + 1, ez + c, "acacia_leaves", keep=True)
                    if d <= r - 1.3:
                        I.set(ex + a, ey + 2, ez + c, "acacia_leaves", keep=True)
    acacia(-16, 6, 6, 1, 0, True)
    acacia(4, 12, 7, 0, -1, True)
    acacia(-6, -18, 5, -1, 1, False)
    # норы-холмики (у входа выброшенная земля)
    for (x, z) in BURROWS:
        t = _s(x, z)
        I.disk(x, t + 1, z, 2.3, "coarse_dirt")
        I.disk(x, t + 2, z, 1.2, "coarse_dirt")
        I.set(x + 2, t + 1, z, None); I.set(x + 1, t + 1, z, None); I.set(x + 1, t + 2, z, None)
    # кольцо из горшков у мастерской, «скелет быка» у худу
    for (x, z) in ((10, 3), (11, 13), (20, 14)):
        I.set(x, _s(x, z) + 1, z, "decorated_pot")
    t = _s(-22, 4)
    I.set(-22, t + 1, 4, "bone_block[axis=x]"); I.set(-21, t + 1, 4, "bone_block[axis=x]")
    I.set(-20, t + 1, 4, "skeleton_skull[rotation=4]")
    # тропа из плит песчаника от моста к мастерской
    for x in range(0, 9):
        z = round(4 + math.sin(x * 0.6) * 1.5)
        if (x, z) in SURF:
            I.set(x, _s(x, z), z, "smooth_red_sandstone")


def stage4_secrets(I):
    # табличка 1 — в конце норы: лаз 2 высоты от холмика вниз и вбок
    x, z = BURROWS[0]
    t = _s(x, z)
    path = [(x + 1, t + 1, z), (x + 1, t, z), (x + 2, t - 1, z), (x + 3, t - 2, z), (x + 4, t - 2, z), (x + 5, t - 2, z - 1),
            (x + 6, t - 2, z - 2), (x + 6, t - 2, z - 3)]
    for (a, y, b) in path:
        I.set(a, y, b, None); I.set(a, y + 1, b, None)
        I.set(a, y - 1, b, I.get(a, y - 1, b) or "coarse_dirt")
    ex, ey, ez = path[-1]
    I.box(ex - 1, ey, ez - 2, ex + 1, ey + 1, ez - 1, None)
    I.box(ex - 1, ey - 1, ez - 2, ex + 1, ey - 1, ez - 1, "rooted_dirt")
    I.set(ex, ey + 1, ez - 3, "brown_terracotta")
    I.secret_sign(ex, ey + 1, ez - 2, "acacia_wall_sign[facing=south]", "Здесь спят")
    # табличка 2 — внутри купольной щиточной: лаз-щель в кладке с западной стороны
    cx, cz = SHELL
    g = I.shell_g
    for y in (g + 1, g + 2):
        for x in range(cx - 11, cx - 5):
            I.set(x, y, cz + 3, None)
    I.set(cx + 3, g + 1, cz - 2, "ochre_froglight")
    I.box(cx + 4, g + 1, cz - 1, cx + 4, g + 1, cz + 1, "brown_carpet")
    sx, sy, sz = cx + 1, g + 1, cz
    I.secret_sign(sx, sy, sz, "acacia_sign[rotation=12]", "Не будите")
    # Три стороны ниши закрыты кладкой; с четвёртой остаётся узкий доступ.
    for dx, dz in ((-1, 0), (1, 0), (0, -1)):
        I.set(sx + dx, sy, sz + dz, "brown_terracotta")
    I.set(sx, sy + 2, sz, "terracotta")
    # моб — броненосец у мастерской, на открытой земле
    sx, sz = SHOP
    I.mob_spawn(sx + 6, _s(sx + 6, sz + 5) + 1, sz + 5)


def stage5_extra(I):
    # парящие обломки месы — полосатые останцы-островки
    for (x, y, z, r) in ((44, 0, -12, 4.5), (-40, 6, 28, 3.6), (14, -10, 46, 3.0), (-34, -4, -40, 4.0)):
        for a in range(-6, 7):
            for b in range(-6, 7):
                d = math.hypot(a, b)
                if d > r:
                    continue
                depth = round((r - d) * 2.2) + 1
                for k in range(depth):
                    I.set(x + a, y - k, z + b, "red_sand" if k == 0 else BANDS[(y - k) % len(BANDS)])
                if k > 0 and d < r - 2:
                    I.set(x + a, y - depth, z + b, "red_sandstone")
        I.set(x, y + 1, z, "dead_bush")
    # перекати-поле: шарики из мёртвых кустов (листва без листьев не годится — делаем из коряг)
    for (x, y, z) in ((30, 14, 26), (-26, 18, -24), (36, 10, -32)):
        I.ball(x, y, z, 1.4, "stripped_acacia_wood[axis=y]", hollow=True)
    # полосатые «сталактиты» из-под нижних ступеней
    for (x, z) in ((0, 0), (6, 3), (-6, -3), (3, -6), (-3, 6), (9, -1), (-9, 1)):
        bt = min((y for y in range(-48, 3) if I.has(x, y, z)), default=None)
        if bt is None:
            continue
        ln = 4 + (abs(x) + abs(z)) % 5
        for k in range(1, ln):
            if bt - k < -47:
                break
            I.set(x, bt - k, z, BANDS[(bt - k) % len(BANDS)])
    # низ: полосатые сталактиты из терракоты разной длины, корни акаций и редкие охряные огоньки
    I.underside(rock=("terracotta", "orange_terracotta", "brown_terracotta"), wall="red_sandstone_wall",
                tip="pointed_dripstone[vertical_direction=down,thickness=tip]", hang=("hanging_roots",),
                light="ochre_froglight", density=0.05, maxlen=6, seed=15)
    I.pebbles(14, ("orange_terracotta", "red_sand", "terracotta", "yellow_terracotta"), rmin=40, rmax=64, seed=15)
    I.prop_falling()
