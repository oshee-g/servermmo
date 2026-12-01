"""Остров 26 — Муушрум. Весь остров — гигантская грибная шляпка на белой ножке: сверху мицелиевое пастбище
красных бурёнок, грибная молочня, «колодец спор» в центре ведёт по ножке вниз, к тайной грибнице под островом."""
import math

NAME = "Шляпка Красных Бурёнок"
BRIDGE = dict(deck="mushroom_stem", slab="crimson_slab[type=bottom]", edge="red_mushroom_block",
              rail="crimson_fence", post="stripped_crimson_stem[axis=y]", light="shroomlight")

CAP = {}   # (x,z) -> высота мицелия


def _cap_r(x, z, wob):
    a = math.atan2(z, x)
    return 30 + 2.5 * math.sin(3 * a + 0.7) + 1.5 * math.cos(5 * a) + 2.0 * wob(x, z)


def stage1_island(I):
    I.set_biome("mushroom_fields")
    wob, bump = I.noise(1, 0.05, 0.12), I.noise(2, 0.08, 0.2)
    for x in range(-40, 41):
        for z in range(-40, 41):
            d, r = math.hypot(x, z), _cap_r(x, z, wob)
            if d > r:
                continue
            k = d / r
            top = int(round(4.2 * (1 - k ** 2.3) - 1 + 0.9 * bump(x, z)))
            bot = top - 3 - int(6 * (1 - k))
            CAP[(x, z)] = top
            gill = (int((math.atan2(z, x) + math.pi) * 9) % 2 == 0)
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "mycelium"
                elif dep <= 2:
                    b = "dirt" if (x * 7 + y * 3 + z) % 9 else "rooted_dirt"
                elif y == bot and 9 < d < r - 2:
                    b = "brown_mushroom_block" if gill else "mushroom_stem"
                elif d > r - 2.5 or y <= bot + 1:
                    b = "red_mushroom_block"
                else:
                    b = "brown_mushroom_block"
                I.set(x, y, z, b)
    # белая ножка, «юбка»-кольцо и луковица внизу
    for y in range(-4, -37, -1):
        rad = 9.2 - (-4 - y) * 0.2 + (1.2 if -31 <= y <= -28 else 0)
        for x in range(-12, 13):
            for z in range(-12, 13):
                if math.hypot(x, z) <= rad + 0.6 * wob(x * 3, y * 3):
                    spot = I.rnd.random() < 0.04
                    I.set(x, y, z, "brown_mushroom_block" if spot else "mushroom_stem")
    for x in range(-14, 15):
        for z in range(-14, 15):
            d = math.hypot(x, z)
            if 9.5 < d < 12.6:
                I.set(x, -13, z, "mushroom_stem")
                if d > 11.4:
                    I.set(x, -14, z, "mushroom_stem")
                    if (x + z) % 3 == 0:
                        I.set(x, -15, z, "white_terracotta")
    I.ball(0, -38, 0, 2.6, "mushroom_stem", squash=1.6)
    I.set(0, -42, 0, "brown_mushroom_block")


def _g(I, x, z):
    return CAP.get((x, z), I.top(x, z) or 0)


def stage2_buildings(I):
    # --- Грибная молочня (x -18..-6, z 8..16) ---
    f = max(_g(I, x, z) for x in range(-18, -5) for z in range(8, 17))
    for x in range(-18, -5):
        for z in range(8, 17):
            for y in range(_g(I, x, z) - 1, f + 1):
                I.set(x, y, z, "mushroom_stem" if y < f else "crimson_planks")
    I.walls(-18, f + 1, 8, -6, f + 4, 16, "mushroom_stem")
    for cx, cz in ((-18, 8), (-18, 16), (-6, 8), (-6, 16)):
        I.box(cx, f + 1, cz, cx, f + 4, cz, "stripped_crimson_stem[axis=y]")
    for x in (-15, -12, -9):
        I.set(x, f + 2, 8, "red_stained_glass_pane[east=true,west=true]")
        I.set(x, f + 2, 16, "red_stained_glass_pane[east=true,west=true]")
    rise = {8: 5, 16: 5, 9: 6, 15: 6, 10: 7, 14: 7, 11: 8, 13: 8, 12: 9}
    for z, h in rise.items():
        for x in range(-19, -4):
            I.set(x, f + h, z, "red_mushroom_block")
        for x in (-18, -6):
            I.box(x, f + 5, z, x, f + h - 1, z, "mushroom_stem")
    for x in range(-19, -4, 2):
        I.set(x, f + 10, 12, "brown_mushroom_block")
    # сеновал
    I.box(-17, f + 4, 9, -12, f + 4, 15, "crimson_planks")
    I.box(-17, f + 5, 9, -17, f + 5, 15, "hay_block[axis=x]")
    I.box(-16, f + 5, 9, -14, f + 5, 10, "hay_block[axis=z]")
    I.box(-16, f + 5, 14, -14, f + 6, 15, "hay_block[axis=y]")
    I.box(-11, f + 5, 9, -11, f + 5, 15, "crimson_fence[north=true,south=true]")
    for y in range(f + 1, f + 4):
        I.set(-12, y, 9, "ladder[facing=south]")
    # дверь на восток, к колодцу
    I.set(-6, f + 1, 12, "crimson_door[facing=east,half=lower,hinge=left]")
    I.set(-6, f + 2, 12, "crimson_door[facing=east,half=upper,hinge=left]")
    # внутри: котлы грибного супа, бочки, ясли
    for z in (10, 12, 14):
        I.set(-9, f + 1, z, "water_cauldron[level=3]" if z != 12 else "cauldron")
    I.set(-8, f + 1, 9, "barrel[facing=up]"); I.set(-7, f + 1, 9, "barrel[facing=north]")
    I.set(-7, f + 1, 15, "smoker[facing=west]"); I.set(-8, f + 1, 15, "crafting_table")
    I.box(-17, f + 1, 15, -13, f + 1, 15, "composter")
    I.box(-16, f + 1, 11, -13, f + 1, 13, "brown_carpet")
    I.summon("item_frame", -8.5, f + 2.5, 15.97, '{Facing:2b,Item:{id:"minecraft:mushroom_stew",count:1}}')
    I.summon("item_frame", -9.5, f + 2.5, 8.03, '{Facing:3b,Item:{id:"minecraft:bowl",count:1}}')
    I.set(-10, f + 3, 12, "shroomlight")
    # --- Колодец спор в центре (ствол уходит в ножку) ---
    w = _g(I, 0, 0)
    for x in range(-2, 3):
        for z in range(-2, 3):
            I.set(x, w, z, "mushroom_stem")
            if max(abs(x), abs(z)) == 2:
                I.set(x, w + 1, z, "red_mushroom_block")
    for x, z in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        I.box(x, w + 2, z, x, w + 3, z, "crimson_fence")
    I.box(-3, w + 4, -3, 3, w + 4, 3, "brown_mushroom_block")
    I.box(-2, w + 5, -2, 2, w + 5, 2, "brown_mushroom_block")
    I.set(0, w + 6, 0, "brown_mushroom_block")
    I.set(0, w + 3, 0, "iron_chain[axis=y]"); I.set(0, w + 2, 0, "lantern[hanging=true]")
    for y in range(-21, w + 2):
        for x in range(-1, 2):
            for z in range(-1, 2):
                I.air(x, y, z)
    for y in range(-21, w + 1):
        I.set(0, y, 1, "ladder[facing=north]")
        I.set(0, y, 2, I.get(0, y, 2) or "mushroom_stem")
    I.set(-1, w + 1, -1, "crimson_trapdoor[facing=south,half=top,open=false]")
    I.set(0, w + 1, -1, "crimson_trapdoor[facing=south,half=top,open=false]")
    I.set(1, w + 1, -1, "crimson_trapdoor[facing=south,half=top,open=false]")
    I.set(-1, w + 1, 0, "crimson_trapdoor[facing=south,half=top,open=false]")
    I.set(1, w + 1, 0, "crimson_trapdoor[facing=south,half=top,open=false]")
    I.set(0, w + 1, 0, "crimson_trapdoor[facing=south,half=top,open=false]")
    I.set(-1, w + 1, 1, "crimson_trapdoor[facing=south,half=top,open=false]")
    I.set(0, w + 1, 1, "crimson_trapdoor[facing=north,half=top,open=false]")
    I.set(1, w + 1, 1, "crimson_trapdoor[facing=south,half=top,open=false]")
    # грибница-комната внизу ножки
    for y in range(-21, -17):
        I.disk(0, y, 0, 4, None)
    I.disk(0, -22, 0, 4, "mycelium")
    for a in range(0, 360, 60):
        x, z = round(4.6 * math.cos(math.radians(a))), round(4.6 * math.sin(math.radians(a)))
        I.set(x, -19, z, "shroomlight")
    I.box(-6, -20, 0, -5, -19, 0, None)   # окошко наружу из ножки
    I.set(-6, -21, 0, "brown_mushroom_block")
    # --- Пастбище-арена (центр 15,-8) ---
    pc = (15, -8)
    for x in range(pc[0] - 8, pc[0] + 9):
        for z in range(pc[1] - 8, pc[1] + 9):
            d = math.hypot(x - pc[0], z - pc[1])
            if 6.6 < d <= 7.5:
                g = _g(I, x, z)
                gate = abs(z - pc[1]) <= 0 and x < pc[0]
                I.set(x, g + 1, z, "crimson_fence_gate[facing=west]" if gate else "crimson_fence")
                if (x + z) % 5 == 0 and not gate:
                    I.set(x, g + 2, z, "crimson_fence")
                    I.set(x, g + 3, z, "red_mushroom_block")
    I.set(19, _g(I, 19, -11) + 1, -11, "hay_block[axis=y]")
    I.set(20, _g(I, 20, -10) + 1, -10, "hay_block[axis=x]")
    I.set(12, _g(I, 12, -4) + 1, -4, "water_cauldron[level=2]")


def _red_giant(I, cx, cz, h, rcap, lean=(0, 0)):
    g = _g(I, cx, cz)
    for y in range(1, h + 1):
        ox, oz = round(lean[0] * y / h), round(lean[1] * y / h)
        I.set(cx + ox, g + y, cz + oz, "mushroom_stem")
    tx, tz = cx + lean[0], cz + lean[1]
    for dx in range(-rcap, rcap + 1):
        for dz in range(-rcap, rcap + 1):
            d = math.hypot(dx, dz)
            if d <= rcap + 0.4:
                I.set(tx + dx, g + h + 1, tz + dz, "red_mushroom_block")
                if d > rcap - 1.1:
                    I.set(tx + dx, g + h, tz + dz, "red_mushroom_block")
            if d <= rcap - 1.5:
                I.set(tx + dx, g + h + 2, tz + dz, "red_mushroom_block")
    return g


def stage3_decor(I):
    # большой полый красный гриб (с тайником в шляпке) — стволы 3x3
    g = _g(I, -14, -12)
    I.box(-15, g + 1, -13, -13, g + 10, -11, "mushroom_stem")
    I.box(-14, g + 1, -12, -14, g + 10, -12, None)
    I.box(-14, g + 1, -11, -14, g + 2, -11, None)
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            d = math.hypot(dx, dz)
            for k, y in enumerate((g + 11, g + 12, g + 13, g + 14)):
                if d <= 6.4 - k * 1.4:
                    I.set(-14 + dx, y, -12 + dz, "red_mushroom_block")
            if 5 < d <= 6.4:
                I.set(-14 + dx, g + 10, -12 + dz, "red_mushroom_block")
    I.box(-15, g + 11, -13, -13, g + 12, -11, None)
    I.set(-13, g + 12, -11, "shroomlight")
    for y in range(g + 1, g + 11):
        I.set(-14, y, -12, "ladder[facing=south]")
    # широкий плоский бурый
    g2 = _g(I, 12, 14)
    I.box(12, g2 + 1, 14, 12, g2 + 7, 14, "mushroom_stem")
    I.disk(12, g2 + 8, 14, 5.5, "brown_mushroom_block")
    I.disk(12, g2 + 8, 14, 1.5, "shroomlight")
    I.disk(12, g2 + 9, 14, 3, "brown_mushroom_block")
    # наклонный красный и маленькие «дети»
    _red_giant(I, -4, -22, 8, 3, lean=(2, -1))
    _red_giant(I, 6, -13, 4, 1)
    _red_giant(I, 23, 9, 6, 2, lean=(-1, 1))
    gb = _g(I, 8, -15)
    I.box(8, gb + 1, -15, 8, gb + 3, -15, "mushroom_stem")
    I.box(7, gb + 4, -16, 9, gb + 4, -14, "brown_mushroom_block")
    # фонари-грибы: ножка, свисающая спороколба
    for x, z in ((-6, 3), (5, -5), (-3, 18), (17, 3), (-22, -6)):
        gg = _g(I, x, z)
        I.box(x, gg + 1, z, x, gg + 3, z, "mushroom_stem")
        I.set(x, gg + 4, z, "red_mushroom_block")
        I.set(x + 1, gg + 4, z, "red_mushroom_block"); I.set(x - 1, gg + 4, z, "red_mushroom_block")
        I.set(x, gg + 4, z + 1, "red_mushroom_block"); I.set(x, gg + 4, z - 1, "red_mushroom_block")
        I.set(x + 1, gg + 3, z, "shroomlight")
    # тропы подзола от мостов к колодцу
    for t in range(3, 32):
        for x, z in ((t, 0), (-t, 0), (0, t), (0, -t)):
            if (x, z) in CAP and I.get(x, CAP[(x, z)], z) == "mycelium":
                I.set(x, CAP[(x, z)], z, "podzol" if t % 4 else "coarse_dirt")
    # мелкие грибочки по мицелию
    for (x, z), t in list(CAP.items()):
        if I.get(x, t, z) == "mycelium" and not I.has(x, t + 1, z):
            r = I.rnd.random()
            if r < 0.05:
                I.set(x, t + 1, z, "red_mushroom")
            elif r < 0.10:
                I.set(x, t + 1, z, "brown_mushroom")
    # спороцветы под шляпкой
    for (x, z), t in CAP.items():
        if 13 < math.hypot(x, z) < 26 and (x * 5 + z * 11) % 23 == 0:
            yb = min(y for y in range(t - 12, t + 1) if I.has(x, y, z))
            I.set(x, yb - 1, z, "spore_blossom")


def stage4_secrets(I):
    # 1) табличка в шляпке полого гриба (лаз в ножке, лестница внутри)
    g = _g(I, -14, -12)
    I.secret_sign(-14, g + 12, -13, "crimson_wall_sign[facing=south]", "грибная крыша")
    # 2) сундук на сеновале среди тюков
    f = max(_g(I, x, z) for x in range(-18, -5) for z in range(8, 17))
    I.secret_chest(-16, f + 5, 12, "east", [("mushroom_stew", 3, "Суп бурёнки"), ("red_mushroom", 16),
                                             ("mycelium", 4, "Пастбищный мицелий")])
    # 3) сундук в грибнице на дне колодца спор
    I.secret_chest(4, -21, 1, "west", [("suspicious_stew", 2, "Странный суп"), ("brown_mushroom", 12),
                                        ("shroomlight", 2, "Спороколба"), ("milk_bucket", 1)])
    # 4) табличка на крошечном грибном островке-спутнике (прыжок вниз с западного края)
    xr = min(x for (x, z) in CAP if z == -20)
    tr = CAP[(xr, -20)]
    sx, sy, sz = xr - 5, tr - 3, -20
    I.disk(sx, sy, sz, 3.2, "mycelium")
    I.disk(sx, sy - 1, sz, 2.6, "mushroom_stem")
    I.disk(sx, sy - 2, sz, 1.6, "red_mushroom_block")
    I.set(sx, sy - 3, sz, "red_mushroom_block")
    I.box(sx - 1, sy + 1, sz, sx - 1, sy + 3, sz, "mushroom_stem")
    I.disk(sx - 1, sy + 4, sz, 2.2, "red_mushroom_block")
    I.set(sx + 1, sy + 1, sz + 1, "red_mushroom"); I.set(sx - 2, sy + 1, sz - 2, "brown_mushroom")
    I.set(sx + 1, sy + 1, sz - 1, "brown_mushroom")
    I.secret_sign(sx, sy + 1, sz, "crimson_wall_sign[facing=east]", "прыгни вниз")
    I.mob_spawn(15, _g(I, 15, -8) + 1, -8)


def stage5_extra(I):
    # островки-шляпки вокруг
    for cx, cy, cz, r, kind in ((44, -6, 22, 4, "red"), (-30, 8, 44, 3, "brown"), (38, 12, -40, 5, "red"),
                                (-50, -14, -20, 3, "brown"), (8, -22, 50, 4, "red")):
        cap = "red_mushroom_block" if kind == "red" else "brown_mushroom_block"
        I.disk(cx, cy, cz, r, cap)
        I.disk(cx, cy + 1, cz, r - 1.2, cap)
        I.disk(cx, cy - 1, cz, r - 0.6, "mushroom_stem" if kind == "red" else "brown_mushroom_block")
        I.cyl(cx, cy - 2, cy - 2 - r * 2, cz, 1, "mushroom_stem")
        I.set(cx, cy - 3 - r * 2, cz, "mycelium")
    # нити грибницы, свисающие с юбки ножки
    for a in range(0, 360, 24):
        x, z = round(12 * math.cos(math.radians(a))), round(12 * math.sin(math.radians(a)))
        ln = 3 + (a // 24) % 4
        for k in range(1, ln + 1):
            I.set(x, -14 - k, z, "white_wool" if k < ln else "mushroom_stem")
    # облачка спор
    for cx, cy, cz in ((-40, 20, 10), (30, 26, 34), (0, 30, -48)):
        for dx in range(-4, 5):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) < 5:
                    I.set(cx + dx, cy, cz + dz, "white_stained_glass")
                    if abs(dx) + abs(dz) < 3:
                        I.set(cx + dx, cy + 1, cz + dz, "pink_stained_glass")
