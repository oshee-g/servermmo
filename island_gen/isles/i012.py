"""Остров 12 — Светящийся спрут. Чёрная сланцевая глыба с провалом-сенотом посередине: шахта уходит
в затопленный тёмный грот, где живут светящиеся спруты. На поверхности — вышка ныряльщиков над сенотом,
красильня светящихся чернил, базальтовые «клыки» и причал, снизу — длинные сталактиты."""
import math

NAME = "Сенот Светящихся Чернил"
BRIDGE = dict(deck="polished_deepslate", slab="cobbled_deepslate_slab[type=bottom]", edge="deepslate_tiles",
              rail="deepslate_tile_wall", post="smooth_basalt", light="verdant_froglight")

CEN = (2, -2)              # центр сенота
GROT = (2, -13, -2)        # центр грота
GR = (10.5, 5.2, 9.0)      # полуоси грота


def _nz(I):
    if not hasattr(I, "_n12"):
        I._n12 = (I.noise(11, 0.04, 0.11), I.noise(12, 0.1, 0.22), I.noise(13, 0.15, 0.3))
    return I._n12


def _R(I, x, z):
    a, _, _ = _nz(I)
    # вытянутая с востока на запад глыба с «выеденным» южным заливом
    e = math.hypot(x / 1.18, z)
    return e, 27 + 4 * a(x, z) - 6 * max(0.0, 1 - math.hypot(x + 4, z - 30) / 12)


def stage1_island(I):
    a, b, c = _nz(I)

    def inside(x, z):
        e, r = _R(I, x, z)
        return e < r

    def top(x, z):
        e, r = _R(I, x, z)
        d = e / r
        h = 1.5 + 1.8 * b(x, z) + 3 * max(0.0, 0.55 - d)
        if d > 0.8:
            h -= (d - 0.8) * 12
        return round(h)

    def bottom(x, z):
        e, r = _R(I, x, z)
        d = e / r
        return -round(8 + 36 * max(0.0, 1 - d) ** 1.2 + 3 * c(x, z))

    def layers(x, y, z, dep):
        if dep == 0:
            return "moss_block" if b(x * 1.3, z) > -0.1 else "cobbled_deepslate"
        if dep == 1:
            return "moss_block" if b(x * 1.3, z) > 0.3 else "deepslate"
        if y < -26:
            return "blackstone" if c(x, y * 2) > 0.3 else "deepslate"
        v = c(x + y, z)
        if v > 0.5:
            return "tuff"
        if v < -0.55:
            return "smooth_basalt"
        return "deepslate"

    I.landmass(inside, top, bottom, layers)

    # затопленный грот
    gx, gy, gz = GROT
    rx, ry, rz = GR
    cells = []
    for x in range(int(gx - rx) - 1, int(gx + rx) + 2):
        for y in range(int(gy - ry) - 1, int(gy + ry) + 2):
            for z in range(int(gz - rz) - 1, int(gz + rz) + 2):
                wob = 0.12 * c(x * 2, z * 2 + y)
                if ((x - gx) / rx) ** 2 + ((y - gy) / ry) ** 2 + ((z - gz) / rz) ** 2 <= 1 + wob:
                    I.set(x, y, z, "water"); cells.append((x, y, z))
    # шахта сенота: вода до y=-2, выше — открытый колодец
    cx, cz = CEN
    for y in range(gy, 9):
        for x in range(-5, 6):
            for z in range(-5, 6):
                rr = 3.6 + 0.6 * math.sin(y * 0.7 + x)
                if math.hypot(x, z) <= rr:
                    I.set(cx + x, y, cz + z, "water" if y <= -2 else None)
    # светящийся лишайник на стенах грота — редко, чтобы грот оставался тёмным
    for (x, y, z) in cells:
        if I.rnd.random() > 0.05:
            continue
        for face, (dx, dy, dz) in (("north", (0, 0, -1)), ("south", (0, 0, 1)), ("west", (-1, 0, 0)),
                                   ("east", (1, 0, 0)), ("down", (0, -1, 0))):
            nb = I.get(x + dx, y + dy, z + dz)
            if nb and not nb.startswith("water"):
                I.set(x, y, z, f"glow_lichen[{face}=true,waterlogged=true]")
                break
    # дно грота: глина и гравий с морской травой
    for (x, y, z) in cells:
        nb = I.get(x, y - 1, z)
        if nb and not nb.startswith(("water", "glow")) and I.get(x, y, z) == "water":
            I.set(x, y - 1, z, "clay" if (x + z) % 3 else "gravel")
            r = I.rnd.random()
            if r < 0.25:
                I.set(x, y, z, "seagrass")
            elif r < 0.3 and I.get(x, y + 1, z) == "water":
                I.set(x, y, z, "tall_seagrass[half=lower]"); I.set(x, y + 1, z, "tall_seagrass[half=upper]")
    I.set_biome("deep_dark", -14, -30, -14, 18, -6, 12)


def _rim(I):
    """Каменный парапет вокруг сенота с четырьмя проходами."""
    cx, cz = CEN
    for k in range(64):
        a = k / 64 * 6.283
        x, z = round(cx + 5.6 * math.cos(a)), round(cz + 5.6 * math.sin(a))
        if (k // 4) % 4 == 0:
            continue
        t = I.top(x, z)
        if t is None:
            continue
        I.set(x, t + 1, z, "deepslate_brick_wall" if k % 3 else "polished_deepslate_wall")


def _tower(I):
    """Вышка ныряльщиков: тёмная дубовая рама-арка над сенотом, ворот с цепями в воду."""
    cx, cz = CEN
    feet = [(-5, -5), (5, -5), (-5, 5), (5, 5)]
    for fx, fz in feet:
        t = I.top(cx + fx, cz + fz)
        for y in range(t + 1, 13):
            I.set(cx + fx, y, cz + fz, "dark_oak_log[axis=y]")
    for i in range(-5, 6):
        I.set(cx + i, 13, cz - 5, "dark_oak_log[axis=x]"); I.set(cx + i, 13, cz + 5, "dark_oak_log[axis=x]")
        I.set(cx - 5, 13, cz + i, "dark_oak_log[axis=z]"); I.set(cx + 5, 13, cz + i, "dark_oak_log[axis=z]")
    for i in range(-4, 5):
        I.set(cx + i, 13, cz, "stripped_dark_oak_log[axis=x]")
    # шатровая крыша из сланцевой черепицы
    for lv in range(4):
        r = 6 - lv * 1.6
        for x in range(-7, 8):
            for z in range(-7, 8):
                if max(abs(x), abs(z)) <= r and max(abs(x), abs(z)) > r - 1.6:
                    I.set(cx + x, 14 + lv, cz + z, "deepslate_tile_slab[type=bottom]" if lv == 3 else "deepslate_tiles")
    I.set(cx, 18, cz, "lightning_rod[facing=up]")
    # ворот и цепи, уходящие в воду
    I.set(cx, 12, cz, "grindstone[face=ceiling,facing=north]")
    for y in range(-6, 12):
        I.set(cx - 2, y, cz, "iron_chain[axis=y]" if y > -2 else "iron_chain[axis=y,waterlogged=true]")
        I.set(cx + 2, y, cz, "iron_chain[axis=y]" if y > -2 else "iron_chain[axis=y,waterlogged=true]")
    I.set(cx - 2, 12, cz, "stripped_dark_oak_log[axis=x]"); I.set(cx + 2, 12, cz, "stripped_dark_oak_log[axis=x]")
    # водолазная клеть на цепях
    for x in (-3, -2, -1, 1, 2, 3):
        I.set(cx + x, -7, cz, "dark_oak_slab[type=top,waterlogged=true]")
    # мостки-ступени вокруг ног
    for fx, fz in feet:
        t = I.top(cx + fx + (1 if fx > 0 else -1), cz + fz)
        if t is not None:
            I.set(cx + fx + (1 if fx > 0 else -1), t + 1, cz + fz, "dark_oak_trapdoor[facing=north,half=bottom]")


def _dyehouse(I):
    """Красильня светящихся чернил: сланцевые стены, вытяжная труба, чаны-котлы."""
    x1, z1, x2, z2 = -20, 5, -11, 13
    g = max(I.top(x, z) for x in range(x1, x2 + 1) for z in range(z1, z2 + 1) if I.top(x, z) is not None)
    I.box(x1, g - 3, z1, x2, g, z2, "cobbled_deepslate")
    I.box(x1, g, z1, x2, g, z2, "polished_blackstone_bricks")
    for x in range(x1 + 1, x2):
        for z in range(z1 + 1, z2):
            if (x + z) % 2 == 0:
                I.set(x, g, z, "cyan_glazed_terracotta[facing=north]")
    I.walls(x1, g + 1, z1, x2, g + 4, z2, "deepslate_tiles")
    for y in range(g + 1, g + 5):
        for x, z in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
            I.set(x, y, z, "dark_oak_log[axis=y]")
    I.clear(x1 + 1, g + 1, z1 + 1, x2 - 1, g + 6, z2 - 1)
    # крыша-скат
    for i, y in enumerate(range(g + 5, g + 9)):
        for x in range(x1 - 1, x2 + 2):
            I.set(x, y, z1 - 1 + i, f"deepslate_tile_stairs[facing=south]")
            I.set(x, y, z2 + 1 - i, f"deepslate_tile_stairs[facing=north]")
    for x in range(x1 - 1, x2 + 2):
        I.box(x, g + 9, z1 + 3, x, g + 9, z2 - 3, "deepslate_tile_slab[type=bottom]")
    for z in range(z1, z2 + 1):
        for y in range(g + 5, g + 9):
            if z1 - 1 + (y - g - 5) < z < z2 + 1 - (y - g - 5):
                I.set(x1, y, z, "dark_oak_planks"); I.set(x2, y, z, "dark_oak_planks")
    # дверь на восток, окна из голубого стекла
    I.set(x2, g + 1, 9, "dark_oak_door[facing=east,half=lower,hinge=right]")
    I.set(x2, g + 2, 9, "dark_oak_door[facing=east,half=upper,hinge=right]")
    for z in (7, 11):
        I.set(x2, g + 3, z, "cyan_stained_glass"); I.set(x1, g + 3, z, "cyan_stained_glass")
    for x in (-18, -13):
        I.set(x, g + 3, z1, "light_blue_stained_glass"); I.set(x, g + 3, z2, "light_blue_stained_glass")
    # чаны: три котла, пресс, сушильные рамы
    for z in (7, 9, 11):
        I.set(x1 + 1, g + 1, z, "water_cauldron[level=3]")
    I.set(x1 + 1, g + 1, 8, "dark_oak_slab[type=bottom]"); I.set(x1 + 1, g + 1, 10, "dark_oak_slab[type=bottom]")
    I.set(-14, g + 1, z1 + 1, "loom[facing=south]")
    I.set(-15, g + 1, z1 + 1, "cartography_table")
    I.set(-16, g + 1, z1 + 1, "barrel[facing=up]")
    I.set(-13, g + 1, z2 - 1, "lectern[facing=north]")
    I.set(-17, g + 1, z2 - 1, "deepslate_brick_stairs[facing=south]")
    I.set(-16, g + 4, 9, "soul_lantern[hanging=true]")
    I.set(-16, g + 5, 9, "iron_chain[axis=y]")
    I.set(-16, g + 6, 9, "dark_oak_planks")
    for z in (7, 9, 11):
        I.summon("glow_item_frame", x2 - 0.03 - 1, g + 2.5, z + 0.5,
                 '{Facing:4b,Item:{id:"minecraft:glow_ink_sac",count:1},Fixed:1b}')
    # вытяжная труба
    for y in range(g + 1, g + 12):
        I.set(x1 + 2, y, z2 - 1, "deepslate_bricks" if y < g + 11 else "cracked_deepslate_bricks")
    I.set(x1 + 2, g + 1, z2 - 1, "campfire[lit=false,facing=east]")
    I._dye = (x1, g, z1, x2, z2)


def _pier(I):
    """Причал над южным заливом — откуда ныряльщики спускались к воде облаков."""
    x0 = -6
    zs = None
    for z in range(40, 0, -1):
        if I.top(x0, z) is not None:
            zs = z; break
    g = I.top(x0, zs)
    I._pier = (x0, g, zs)
    for z in range(zs - 2, zs + 8):
        for x in (x0 - 1, x0, x0 + 1):
            I.set(x, g + 1, z, "spruce_planks" if z % 3 else "dark_oak_planks")
        if z > zs and (z - zs) % 3 == 0:
            for x in (x0 - 2, x0 + 2):
                for y in range(g - 3, g + 3):
                    I.set(x, y, z, "dark_oak_log[axis=y]")
                I.set(x, g + 3, z, "soul_lantern")
            I.set(x0 - 2, g + 2, z, "dark_oak_log[axis=y]")
    for z in range(zs, zs + 8):
        I.set(x0 - 2, g + 2, z, "dark_oak_fence", keep=True)
        I.set(x0 + 2, g + 2, z, "dark_oak_fence", keep=True)
    # бухта каната и брошенная лодка-кадка
    I.set(x0 + 1, g + 2, zs + 6, "barrel[facing=up]")
    I.set(x0 - 1, g + 2, zs + 6, "dark_oak_trapdoor[facing=south,half=bottom]")


def stage2_buildings(I):
    _rim(I)
    _tower(I)
    _dyehouse(I)
    _pier(I)


def stage3_decor(I):
    a, b, c = _nz(I)
    # базальтовые «клыки» по краю — каждый своей высоты и наклона
    fangs = [(-24, -8, 9, 1), (-19, -16, 6, 0), (-8, -22, 11, -1), (8, -23, 7, 1), (20, -15, 10, 0),
             (27, -4, 5, 1), (24, 9, 8, -1), (12, 20, 6, 0)]
    for (x, z, h, lean) in fangs:
        t = I.top(x, z)
        if t is None:
            continue
        for k in range(h):
            r = 1.6 * (1 - k / h) + 0.4
            ox = round(lean * k / 4)
            I.disk(x + ox, t + 1 + k, z, r, "basalt[axis=y]" if k < h - 2 else "polished_basalt[axis=y]")
        I.set(x + round(lean * h / 4), t + 1 + h, z, "pointed_dripstone[vertical_direction=up,thickness=tip]")
        I.set(x - 1, t + 2, z, "glow_lichen[east=true]", keep=True)
    # мох, папоротники, светоягоды
    for (x, z) in list(I.columns()):
        t = I.top(x, z)
        if t is None or I.get(x, t, z) != "moss_block" or I.has(x, t + 1, z):
            continue
        r = I.rnd.random()
        if r < 0.12:
            I.set(x, t + 1, z, "moss_carpet")
        elif r < 0.16:
            I.set(x, t + 1, z, "fern")
        elif r < 0.18:
            I.set(x, t + 1, z, "short_grass")
        elif r < 0.19:
            I.set(x, t + 1, z, "small_dripleaf[half=lower,facing=north]")
            I.set(x, t + 2, z, "small_dripleaf[half=upper,facing=north]")
    # «чернильные фонари»: изогнутый сланцевый крюк с фонарём душ
    for (x, z, d) in ((-8, 4, 1), (12, -6, -1), (8, 10, 1), (-12, -6, 1)):
        t = I.top(x, z)
        for y in range(t + 1, t + 4):
            I.set(x, y, z, "polished_deepslate_wall")
        I.set(x, t + 4, z, "polished_deepslate")
        I.set(x + d, t + 4, z, "deepslate_tile_slab[type=top]")
        I.set(x + d, t + 3, z, "soul_lantern[hanging=true]")
    # маячный столб для ночных ловцов: призмариновая колонна с морскими фонарями и сеткой-воронкой
    sx, sz = 15, 1
    t = I.top(sx, sz)
    I.box(sx - 1, t + 1, sz - 1, sx + 1, t + 1, sz + 1, "dark_prismarine")
    I.box(sx, t + 2, sz, sx, t + 6, sz, "prismarine_wall")
    I.set(sx, t + 7, sz, "sea_lantern")
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        I.set(sx + dx, t + 6, sz + dz, "dark_oak_trapdoor[facing=" + {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(dx, dz)] + ",half=top,open=true]")
    # сохнущие сети и бочки у красильни
    x1, g, z1, x2, z2 = I._dye
    for z in range(z1, z2 + 1, 2):
        I.set(x2 + 2, g + 1, z, "dark_oak_fence")
        I.set(x2 + 2, g + 2, z, "cobweb" if z % 4 == 1 else "dark_oak_fence")
    I.set(x2 + 3, g + 1, z1, "barrel[facing=north]")
    I.set(x2 + 3, g + 1, z1 + 1, "water_cauldron[level=1]")


def stage4_secrets(I):
    gx, gy, gz = GROT
    # Табличка 1: в подводной нише западной стены грота, на самом дне
    nx = int(gx - GR[0])
    for x in range(nx - 3, nx + 1):
        for y in (gy - 1, gy):
            I.set(x, y, gz, "water")
    I.set(nx - 4, gy, gz, "deepslate")
    I.secret_sign(nx - 3, gy, gz, "dark_oak_wall_sign[facing=east,waterlogged=true]", "Чернила светят")
    I.set(nx - 3, gy - 1, gz, "sea_pickle[pickles=1,waterlogged=true]")
    # Сундук: воздушный карман за 1-блочным подводным лазом с востока
    for x in range(11, 16):
        I.set(x, -12, gz, "water"); I.set(x, -11, gz, "water" if x < 15 else "deepslate")
    I.set(15, -12, gz, "water")
    I.box(15, -13, gz - 2, 19, -6, gz + 2, "deepslate", keep=False)
    for x in range(15, 16):
        I.set(x, -12, gz, "water")
    for x in range(16, 19):
        for z in range(gz - 1, gz + 2):
            if x < 18:
                I.set(x, -11, z, "water")
            else:
                I.set(x, -11, z, "tuff")
            for y in range(-10, -7):
                I.air(x, y, z)
    I.set(16, -12, gz, "water")
    I.set(16, -8, gz + 1, "glow_lichen[up=true]")
    I.secret_chest(18, -10, gz, "west", [("glow_ink_sac", 12, "Светящиеся чернила"),
                                         ("glow_item_frame", 2, "Рамка ныряльщика"),
                                         ("nautilus_shell", 1, "Раковина из бездны")])
    # Табличка 2: под настилом причала — лестница по последней свае вниз
    x0, g, zs = I._pier
    zl = zs + 6
    I.box(x0 - 1, g - 2, zl - 1, x0 + 1, g - 2, zl + 1, "spruce_slab[type=top]")
    I.set(x0, g + 1, zl, "spruce_trapdoor[facing=north,half=top]")
    I.air(x0, g, zl); I.air(x0, g - 1, zl)
    I.set(x0, g, zl, "ladder[facing=south]"); I.set(x0, g - 1, zl, "ladder[facing=south]")
    I.set(x0, g, zl - 1, "dark_oak_planks"); I.set(x0, g - 1, zl - 1, "dark_oak_planks")
    I.set(x0 + 1, g - 1, zl + 1, "dark_oak_planks")
    I.secret_sign(x0 + 1, g - 1, zl, "spruce_wall_sign[facing=west]", "Ниже лишь тучи")
    I.set(x0 + 2, g - 1, zl, "dark_oak_log[axis=y]")
    # Красивое место: карниз в северном обрыве, спуск по лестнице через расщелину
    xs = 4
    zr = min(z for z in range(-40, 0) if I.top(xs, z) is not None)
    t = I.top(xs, zr + 5)
    for y in range(t - 6, t + 1):
        I.air(xs, y, zr + 5)
        I.set(xs, y, zr + 6, "deepslate", keep=False)
        I.set(xs, y, zr + 5, "ladder[facing=north]")
    for z in range(zr - 1, zr + 6):
        for x in (xs - 1, xs, xs + 1):
            I.set(x, t - 7, z, "cobbled_deepslate")
            for y in range(t - 6, t - 3):
                if not (x == xs and z == zr + 5):
                    I.air(x, y, z)
    I.set(xs - 1, t - 6, zr + 4, "moss_block"); I.set(xs + 1, t - 6, zr + 3, "cobbled_deepslate_slab[type=bottom]")
    I.secret_spot(xs, t - 6, zr + 1, "Карниз Чернильной Луны", holo_dy=0.6)
    # Моб: в глубине тёмного грота
    I.mob_spawn(gx - 3, gy - 1, gz + 3)


def stage5_extra(I):
    # сталактиты снизу: сланцевые конусы с капельниками
    for (x, z, ln) in ((0, 0, 0), (-12, 6, 9), (10, -8, 11), (16, 8, 7), (-6, -14, 8), (-18, -4, 6), (6, 16, 7)):
        b = None
        for y in range(-48, 10):
            if I.has(x, y, z):
                b = y; break
        if b is None or ln == 0:
            continue
        for k in range(1, ln + 1):
            r = 2.4 * (1 - k / ln)
            if b - k < -46:
                break
            I.disk(x, b - k, z, r, "deepslate" if k % 3 else "tuff")
        if b - ln - 2 >= -48:
            I.set(x, b - ln - 1, z, "pointed_dripstone[vertical_direction=down,thickness=base]")
            I.set(x, b - ln - 2, z, "pointed_dripstone[vertical_direction=down,thickness=tip]")
    # сланцевая скала-кекур с висячими светоягодами
    sx, sy, sz = 44, 6, -26
    for k in range(9):
        I.disk(sx + (k % 2), sy - k, sz, 3.6 - k * 0.35, "deepslate" if k % 3 else "smooth_basalt")
    I.disk(sx, sy + 1, sz, 2.6, "moss_block")
    for (dx, dz, ln) in ((2, 1, 3), (-2, -1, 4), (1, -2, 2)):
        for i in range(ln):
            I.set(sx + dx, sy - 9 - i, sz + dz, "cave_vines_plant" if i < ln - 1 else "cave_vines[berries=true]")
    # обломки-скалы
    for (x, y, z, r) in ((-42, -4, 18, 3), (-36, 10, -34, 2), (30, -12, 40, 3), (-48, 2, -6, 2)):
        for k in range(r * 2):
            I.disk(x, y - k, z, r * (1 - k / (r * 2)) + 0.4, "deepslate" if k else "moss_block")
        I.set(x, y + 1, z, "moss_carpet")
    # низ: срезаем сланцевый «барабан» в рваный конус (стенки сенота защищены), сталактиты с капельниками,
    # светящийся лишайник и светоягоды в нишах — снизу остров мерцает
    I.taper(R=33, depth=40, keep=3, power=1.15, wobble=3,
            only={"deepslate", "tuff", "smooth_basalt", "cobbled_deepslate"}, seed=12)
    I.underside(rock=("deepslate", "smooth_basalt", "tuff"), wall="cobbled_deepslate_wall",
                tip="pointed_dripstone[vertical_direction=down,thickness=tip]",
                hang=("cave_vines[berries=true]", "glow_lichen[up=true]"), light="sea_lantern", density=0.06, maxlen=7, seed=12)
    I.pebbles(14, ("deepslate", "smooth_basalt", "tuff", "moss_block"), rmin=40, rmax=64, seed=12)
    I.prop_falling()
