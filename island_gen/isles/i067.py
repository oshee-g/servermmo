"""Остров 67 — Волк. Заснеженная тайга вокруг Воющего утёса: под утёсом — логово стаи, у опушки — изба охотника
со шкурами, на макушке утёса — площадка, где стая воет на висящую над островом каменную Луну."""
import math

NAME = "Воющий утёс"
BRIDGE = dict(deck="spruce_planks", slab="spruce_slab[type=bottom]", edge="stripped_spruce_wood",
              rail="spruce_fence", post="spruce_log[axis=y]", light="lantern")

CRAG = (-11, -12)
LODGE = (13, 10)


def _crag_h(x, z):
    dx, dz = x - CRAG[0], z - CRAG[1]
    d = math.hypot(dx * 0.9, dz * 1.2)
    return max(0.0, 19 - d * 1.35)


def stage1_island(I):
    edge = I.noise(671, 0.07, 0.2, 5)
    hill = I.noise(672, 0.03, 0.09, 5)
    under = I.noise(673, 0.1, 0.3, 4)

    def rad(x, z):
        a = math.atan2(z, x)
        return 29 + 3.5 * edge(x, z) + 3 * math.cos(a * 3 + 0.6)

    def inside(x, z):
        return math.hypot(x, z) <= rad(x, z)

    def top(x, z):
        d = math.hypot(x, z) / rad(x, z)
        t = 1.2 * hill(x, z) + _crag_h(x, z)
        if d > 0.84:
            t -= (d - 0.84) * 18
        return round(t)

    def bottom(x, z):
        d = math.hypot(x, z) / rad(x, z)
        return round(-(6 + 30 * (1 - d) ** 1.3 + 5 * under(x, z)))

    def layers(x, y, z, dep):
        steep = _crag_h(x, z) > 3
        if dep == 0:
            if steep:
                return "stone" if (x + z) % 4 else "andesite"
            return "podzol" if hill(x * 2, z * 2) > 0.3 else "grass_block[snowy=false]"
        if dep < 3 and not steep:
            return "dirt" if (x * y + z) % 5 else "coarse_dirt"
        if y < -18:
            return "deepslate" if under(x, z) > 0 else "tuff"
        if (x + y * 3 + z * 2) % 37 == 0:
            return "iron_ore"
        return "stone" if (x + y) % 6 else "andesite"

    I.landmass(inside, top, bottom, layers)
    # логово: пещера под утёсом, вход с юга
    cx, cz = CRAG[0], CRAG[1] + 1
    I.ball(cx, 3, cz, 5.2, None, squash=0.65)
    for z in range(cz + 3, cz + 9):
        I.clear(cx - 1, 1, z, cx + 1, 3, z)
    I.box(cx - 5, 0, cz - 5, cx + 5, 0, cz + 5, "coarse_dirt", keep=True)
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            if I.get(x, 1, z) is None and I.get(x, 0, z) is not None:
                I.set(x, 0, z, "packed_mud" if (x + z) % 3 == 0 else "coarse_dirt")


def _spruce(I, x, z, h):
    g = I.top(x, z)
    if g is None:
        return
    I.box(x, g + 1, z, x, g + h, z, "spruce_log[axis=y]")
    for k in range(h - 2):
        y = g + 3 + k
        r = max(0.6, (h - 2 - k) * 0.38) if k % 2 == 0 else max(0.4, (h - 2 - k) * 0.24)
        I.disk(x, y, z, r, "spruce_leaves", keep=True)
    I.set(x, g + h + 1, z, "spruce_leaves")
    I.set(x, g + h + 2, z, "spruce_leaves")


def stage2_buildings(I):
    lx, lz = LODGE
    # изба охотника: сруб из бревен с выступающими углами
    I.box(lx - 5, 0, lz - 4, lx + 5, 0, lz + 4, "cobblestone")
    I.box(lx - 4, 1, lz - 3, lx + 4, 1, lz + 3, "spruce_planks")
    for y in range(2, 6):
        ax = "x" if y % 2 else "z"
        for x in range(lx - 5, lx + 6):
            I.set(x, y, lz - 4, "spruce_log[axis=x]"); I.set(x, y, lz + 4, "spruce_log[axis=x]")
        for z in range(lz - 4, lz + 5):
            I.set(lx - 5, y, z, "spruce_log[axis=z]"); I.set(lx + 5, y, z, "spruce_log[axis=z]")
        for (x, z) in ((lx - 5, lz - 4), (lx + 5, lz - 4), (lx - 5, lz + 4), (lx + 5, lz + 4)):
            I.set(x, y, z, f"spruce_log[axis={ax}]")
    I.clear(lx - 4, 2, lz - 3, lx + 4, 5, lz + 3)
    # двускатная крыша
    for k in range(5):
        for x in range(lx - 6, lx + 7):
            I.set(x, 6 + k, lz - 5 + k, "spruce_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]")
            I.set(x, 6 + k, lz + 5 - k, "spruce_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]")
        I.box(lx - 5, 6, lz - 4 + k, lx - 5, 5 + k, lz + 4 - k, "stripped_spruce_wood")
        I.box(lx + 5, 6, lz - 4 + k, lx + 5, 5 + k, lz + 4 - k, "stripped_spruce_wood")
    for x in range(lx - 6, lx + 7):
        I.set(x, 11, lz, "dark_oak_slab[type=bottom]")
    # дверь (на запад, к опушке), окна
    I.clear(lx - 5, 2, lz, lx - 5, 3, lz)
    I.set(lx - 5, 2, lz, "spruce_door[facing=west,half=lower,hinge=left,open=false,powered=false]")
    I.set(lx - 5, 3, lz, "spruce_door[facing=west,half=upper,hinge=left,open=false,powered=false]")
    for (x, z) in ((lx - 2, lz - 4), (lx + 2, lz - 4), (lx - 2, lz + 4), (lx + 2, lz + 4)):
        I.set(x, 3, z, "glass_pane[east=true,west=true,north=false,south=false,waterlogged=false]")
    # каменный очаг с трубой
    I.box(lx + 3, 1, lz - 1, lx + 5, 12, lz + 1, "cobblestone", keep=False)
    I.box(lx + 4, 2, lz, lx + 4, 13, lz, "cobblestone")
    I.set(lx + 4, 13, lz, "campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]")
    I.clear(lx + 3, 2, lz, lx + 3, 3, lz)
    I.set(lx + 3, 2, lz, "campfire[facing=west,lit=true,signal_fire=false,waterlogged=false]")
    I.set(lx + 3, 4, lz, "mossy_cobblestone")
    # крыльцо
    I.box(lx - 8, 0, lz - 2, lx - 6, 1, lz + 2, "spruce_planks")
    for z in (lz - 2, lz + 2):
        I.box(lx - 8, 2, z, lx - 8, 4, z, "spruce_fence")
    I.box(lx - 8, 5, lz - 2, lx - 6, 5, lz + 2, "spruce_slab[type=bottom]")
    # погреб под избой (тайник) — пол из досок над ним
    I.clear(lx - 2, -2, lz - 2, lx + 1, -1, lz + 1)
    I.box(lx - 3, -3, lz - 3, lx + 2, -3, lz + 2, "cobblestone")
    I.set(lx - 1, 0, lz - 1, "spruce_planks")
    I.set(lx - 1, 1, lz - 1, "spruce_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]")
    I.set(lx - 1, 0, lz - 1, None)
    I.box(lx - 1, -2, lz - 2, lx - 1, 0, lz - 2, "cobblestone")
    for y in (-2, -1, 0):
        I.set(lx - 1, y, lz - 1, "ladder[facing=south,waterlogged=false]")
    # сушилка шкур у избы
    for x in (lx - 3, lx + 3):
        I.box(x, 1, lz + 7, x, 4, lz + 7, "stripped_spruce_log[axis=y]")
    I.box(lx - 3, 5, lz + 7, lx + 3, 5, lz + 7, "spruce_fence")
    for x, c in zip(range(lx - 2, lx + 3), ("brown", "gray", "white", "light_gray", "brown")):
        I.set(x, 4, lz + 7, f"{c}_wool")
        I.set(x, 3, lz + 7, f"{c}_carpet")
    # загородка у входа в логово: камни-валуны и обглоданный частокол с калиткой
    cx, cz = CRAG[0], CRAG[1] + 1
    for (x, z) in ((cx - 3, cz + 8), (cx + 3, cz + 8), (cx - 4, cz + 6), (cx + 4, cz + 6)):
        I.ball(x, 1, z, 1.6, "mossy_cobblestone")
    I.box(cx - 2, 1, cz + 8, cx + 2, 2, cz + 8, "spruce_fence")
    I.set(cx, 1, cz + 8, "spruce_fence_gate[facing=south,in_wall=false,open=false,powered=false]")
    I.set(cx, 2, cz + 8, None)


def stage3_decor(I):
    rnd = I.rnd
    for (x, z, h) in ((4, -22, 11), (18, -14, 9), (24, -4, 12), (-25, 6, 10), (-18, 15, 13), (-6, 22, 9),
                      (6, 19, 8), (22, 18, 7), (-23, -4, 8), (10, -8, 10), (-2, 9, 7), (-14, 25, 8), (26, 6, 9)):
        _spruce(I, x, z, h)
    for x in range(-34, 35):
        for z in range(-34, 35):
            t = I.top(x, z)
            if t is None or I.has(x, t + 1, z):
                continue
            b = I.get(x, t, z) or ""
            r = rnd.random()
            if b.startswith(("grass_block", "podzol")):
                if r < 0.10:
                    I.set(x, t + 1, z, "fern")
                elif r < 0.13:
                    I.set(x, t + 1, z, "sweet_berry_bush[age=3]")
                elif r < 0.17:
                    I.set(x, t + 1, z, "large_fern[half=lower]"); I.set(x, t + 2, z, "large_fern[half=upper]")
                elif r < 0.45:
                    I.set(x, t + 1, z, "snow[layers=1]")
            elif b in ("stone", "andesite") and r < 0.35:
                I.set(x, t + 1, z, "snow[layers=2]")
    # каменный волк, сидящий у входа в логово
    sx, sz = CRAG[0] + 6, CRAG[1] + 10
    I.box(sx, 1, sz, sx + 1, 2, sz + 2, "light_gray_wool")
    I.box(sx, 3, sz, sx + 1, 4, sz + 1, "light_gray_wool")
    I.box(sx, 4, sz - 1, sx + 1, 5, sz - 1, "white_wool")
    I.set(sx, 6, sz, "gray_wool"); I.set(sx + 1, 6, sz, "gray_wool")
    I.set(sx, 4, sz - 2, "black_wool")
    I.box(sx, 1, sz + 3, sx + 1, 1, sz + 4, "gray_wool")
    I.set(sx, 1, sz - 1, "white_wool"); I.set(sx + 1, 1, sz - 1, "white_wool")
    # кости в логове
    cx, cz = CRAG[0], CRAG[1] + 1
    for (x, z) in ((cx - 3, cz - 1), (cx + 2, cz - 3), (cx + 3, cz + 1)):
        I.set(x, 1, z, "bone_block[axis=x]")
    I.set(cx - 2, 1, cz + 2, "skeleton_skull[powered=false,rotation=6]")
    for (x, z, c) in ((cx, cz - 2, "brown"), (cx - 1, cz - 2, "brown"), (cx + 1, cz - 1, "light_gray")):
        I.set(x, 1, z, f"{c}_carpet")
    # волчьи следы-тропа из гравия и мох через лес
    for k in range(14):
        x, z = CRAG[0] + 1 + k * 1.6, CRAG[1] + 10 + k * 0.4
        t = I.top(x, z)
        if t is not None and (I.get(x, t, z) or "").startswith(("grass", "podzol")):
            I.set(x, t, z, "coarse_dirt")
    # фонари-рога: бревно с ветвистыми рогами из ограды и фонарём
    for (x, z) in ((2, 4), (-4, 14), (20, 1)):
        g = I.top(x, z)
        if g is None:
            continue
        I.box(x, g + 1, z, x, g + 3, z, "stripped_spruce_log[axis=y]")
        I.set(x - 1, g + 4, z, "spruce_fence"); I.set(x + 1, g + 4, z, "spruce_fence")
        I.set(x - 1, g + 5, z, "spruce_fence"); I.set(x + 1, g + 5, z, "spruce_fence")
        I.set(x, g + 4, z, "lantern[hanging=false,waterlogged=false]")
    # утварь в избе
    lx, lz = LODGE
    I.set(lx - 3, 2, lz - 2, "crafting_table")
    I.set(lx - 3, 2, lz + 2, "barrel[facing=up,open=false]")
    I.set(lx - 2, 2, lz + 2, "smoker[facing=north,lit=false]")
    I.set(lx + 1, 2, lz + 2, "brown_bed[facing=east,occupied=false,part=foot]")
    I.set(lx + 2, 2, lz + 2, "brown_bed[facing=east,occupied=false,part=head]")
    I.box(lx - 1, 2, lz - 1, lx + 1, 2, lz + 1, "gray_carpet", keep=True)
    I.set(lx, 5, lz, "lantern[hanging=true,waterlogged=false]")
    I.set(lx - 4, 4, lz - 3, "skeleton_wall_skull[facing=south,powered=false]")


def stage4_secrets(I):
    I.set_biome("snowy_taiga")
    cx, cz = CRAG[0], CRAG[1] + 1
    I.mob_spawn(cx, 1, cz - 1)
    lx, lz = LODGE
    # сундук — в погребе под люком избы
    I.secret_chest(lx + 1, -2, lz + 1, "west", [("bone", 16, "Кости вожака"), ("leather", 8, "Волчьи шкуры"),
                                                 ("wolf_armor", 1, "Ошейник Альфы"), ("sweet_berries", 12)])
    # табличка — внутри полого поваленного ствола великана (стена от ствола)
    fx, fz = -22, 16
    g = I.top(fx, fz) or 0
    for x in range(fx - 7, fx + 1):
        I.box(x, g + 1, fz - 2, x, g + 4, fz + 1, "spruce_wood")
        I.box(x, g + 2, fz - 1, x, g + 3, fz, None)
        I.box(x, g, fz - 2, x, g, fz + 1, "podzol")
    I.box(fx - 7, g + 2, fz - 1, fx - 7, g + 3, fz, "spruce_wood")
    I.set(fx - 6, g + 3, fz - 1, "brown_mushroom")
    I.secret_sign(fx - 6, g + 2, fz, "spruce_wall_sign[facing=east,waterlogged=false]", "Чти стаю")
    I.box(fx + 1, g + 2, fz - 2, fx + 1, g + 4, fz + 1, "moss_block")
    I.box(fx + 1, g + 2, fz - 1, fx + 1, g + 3, fz, None)
    I.set(fx + 1, g + 2, fz - 1, "fern")
    # место 1 — площадка на макушке утёса, куда ведут камни с северной (обратной) стороны
    peak = I.top(CRAG[0], CRAG[1])
    I.disk(CRAG[0], peak, CRAG[1], 2.2, "polished_andesite")
    I.set(CRAG[0], peak + 1, CRAG[1], "white_carpet")
    for k, (dx, dz) in enumerate(((0, -6), (2, -8), (-1, -10), (1, -12))):
        I.set(CRAG[0] + dx, peak - 3 - k * 2, CRAG[1] + dz, "cobblestone")
    I.secret_spot(CRAG[0], peak + 1, CRAG[1], "Камень Лунного Воя", holo_dy=1.2)
    # место 2 — уступ под обрывом на востоке, к нему спуск по лианам из расщелины
    ex = 30
    while ex > 15 and not I.has(ex, 0, 0 + 9):
        ex -= 1
    ez = 9
    I.box(ex - 1, -9, ez - 2, ex + 3, -9, ez + 2, "mossy_cobblestone")
    I.clear(ex - 1, -8, ez - 2, ex + 4, -5, ez + 2)
    sx = ex - 3
    ttop = I.top(sx, ez) or 0
    for y in range(-8, ttop + 3):
        I.set(sx - 1, y, ez, "stone", keep=True)
        I.set(sx, y, ez, None)
        if y <= ttop:
            I.set(sx, y, ez, "vine[east=false,north=false,south=false,up=false,west=true]")
    I.clear(sx + 1, -8, ez, ex - 2, -6, ez)
    I.set(ex + 2, -8, ez + 1, "lantern[hanging=false,waterlogged=false]")
    I.secret_spot(ex + 1, -8, ez, "Уступ Одинокого Волка", holo_dy=1.0)


def stage5_extra(I):
    # висящая над утёсом каменная Луна
    mx, my, mz = CRAG[0] - 4, 42, CRAG[1] - 6
    for x in range(-5, 6):
        for z in range(-5, 6):
            for y in range(-5, 6):
                d = math.sqrt(x * x + y * y + z * z)
                if d <= 5.2 and abs(z) <= 1:
                    blk = "pearlescent_froglight" if (x * 3 + y * 5) % 11 == 0 else ("calcite" if d < 4 else "smooth_quartz")
                    if (x - 2) ** 2 + (y - 1) ** 2 <= 2:
                        blk = "diorite"
                    I.set(mx + x, my + y, mz + z, blk)
    # снеговые облака
    for (cx, cy, cz, a, b) in ((30, 28, -30, 7, 4), (-38, 24, 30, 6, 3), (40, 34, 26, 5, 3)):
        for i in range(-a, a + 1):
            for j in range(-b, b + 1):
                if (i / a) ** 2 + (j / b) ** 2 <= 1:
                    I.set(cx + i, cy, cz + j, "snow_block")
                    if (i / a) ** 2 + (j / b) ** 2 <= 0.4:
                        I.set(cx + i, cy + 1, cz + j, "white_wool")
    # корни елей, висящие из-под острова
    for k in range(30):
        ang = k * 1.7
        r = 5 + (k * 11) % 21
        x, z = round(r * math.cos(ang)), round(r * math.sin(ang))
        y0 = next((y for y in range(-48, 0) if I.has(x, y, z)), None)
        if y0 is None:
            continue
        if k % 2:
            for y in range(y0 - 1 - (k % 5), y0):
                I.set(x, y, z, "hanging_roots" if y == y0 - 1 - (k % 5) else "rooted_dirt")
        else:
            for y in range(y0 - 3 - (k % 4), y0):
                I.set(x, y, z, "stone" if y > y0 - 3 else "cobblestone")
    # спутники: каменные «клыки» с елью
    for (cx, cy, cz, r) in ((-46, 2, -16, 5), (44, -4, -40, 4), (20, 6, 50, 5)):
        for y in range(9):
            I.disk(cx, cy - y, cz, r * (1 - y / 9.0) + 0.3, "stone" if y else "grass_block[snowy=false]")
        I.box(cx, cy + 1, cz, cx, cy + 6, cz, "spruce_log[axis=y]")
        for y in range(cy + 3, cy + 8):
            I.disk(cx, y, cz, (cy + 8 - y) * 0.5, "spruce_leaves", keep=True)
        I.set(cx + 2, cy + 1, cz, "snow[layers=1]")
        I.set(cx - 2, cy + 1, cz + 1, "sweet_berry_bush[age=2]")
