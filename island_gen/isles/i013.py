"""Остров 13 — Свинья. «Хутор Свинопаса»: холмистый хутор в форме фасолины — свинарник с грязевой лужей,
морковные грядки, трюфельные дубы, на холме — сенной сарай с сеновалом и подъёмной балкой. Из свинарника
вниз уходит «корневая лестница» — винтовые ступени сквозь толщу острова к нише под днищем."""
import math

NAME = "Хутор Свинопаса"
BRIDGE = dict(deck="packed_mud", slab="mud_brick_slab[type=bottom]", edge="pink_terracotta",
              rail="spruce_fence", post="stripped_spruce_log[axis=y]", light="pearlescent_froglight")

TOP = {}
SHAFT = (19, -6)


def _in(x, z, w):
    a = math.hypot(x + 8, z) - (22 + 2 * w(x, z))
    b = math.hypot(x - 12, z - 4) - (17 + 2 * w(z, x))
    return min(a, b)


def stage1_island(I):
    I.set_biome("plains")
    w, hh = I.noise(5, 0.05, 0.11), I.noise(6, 0.1, 0.25)
    for x in range(-40, 40):
        for z in range(-34, 34):
            e = _in(x, z, w)
            if e > 0:
                continue
            h = 1 + 5 * math.exp(-((x + 14) ** 2 + (z + 6) ** 2) / 110) + 3 * math.exp(-((x - 14) ** 2 + (z - 14) ** 2) / 70)
            h += 0.7 * hh(x, z) - math.exp(-((x - 7) ** 2 + (z - 9) ** 2) / 14) * 1.5
            if e > -3:
                h -= 1
            top = round(h)
            bot = round(-5 - 16 * min(1, -e / 18) ** 1.3 + 2 * w(x * 2, z * 2))
            TOP[(x, z)] = top
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "grass_block"
                elif dep < 3:
                    b = "dirt"
                elif dep < 5:
                    b = "coarse_dirt" if (x + z) % 4 else "rooted_dirt"
                else:
                    band = (y + 40) % 6
                    b = ("pink_terracotta", "terracotta", "white_terracotta", "terracotta", "brown_terracotta", "stone")[band]
                I.set(x, y, z, b)


def _t(I, x, z):
    return TOP.get((x, z), 0)


def stage2_buildings(I):
    # --- свинарник (x 13..23, z -11..-1) ---
    f = max(_t(I, x, z) for x in range(13, 24) for z in range(-11, 0))
    for x in range(13, 24):
        for z in range(-11, 0):
            for y in range(_t(I, x, z), f):
                I.set(x, y, z, "mud_bricks")
            I.set(x, f, z, "packed_mud" if (x + z) % 3 else "mud")
    I.walls(13, f + 1, -11, 23, f + 1, -1, "mud_bricks")
    I.walls(13, f + 2, -11, 23, f + 3, -1, "stripped_spruce_log[axis=y]")
    for x in range(14, 23):
        for z in (-11, -1):
            if x % 2:
                I.set(x, f + 2, z, "spruce_fence[east=true,west=true]"); I.air(x, f + 3, z)
    for z in range(-10, -1):
        if z % 2:
            I.set(13, f + 2, z, "spruce_fence[north=true,south=true]"); I.air(13, f + 3, z)
    I.box(13, f + 1, -7, 13, f + 2, -5, None)  # широкий проём к лужам
    for k, yy in enumerate(range(f + 4, f + 8)):
        I.box(12 + k, yy, -12, 24 - k, yy, -12 + 0, "pink_terracotta")
        I.box(12 + k, yy, 0, 24 - k, yy, 0, "pink_terracotta")
        for z in range(-12, 1):
            I.set(12 + k, yy, z, "pink_terracotta"); I.set(24 - k, yy, z, "pink_terracotta")
    I.box(16, f + 8, -12, 20, f + 8, 0, "pink_glazed_terracotta[facing=north]")
    # стойла внутри: перегородки, кормушки, сено
    for x in (16, 19):
        I.box(x, f + 1, -10, x, f + 1, -8, "spruce_fence[north=true,south=true]")
    I.box(14, f + 1, -10, 22, f + 1, -10, "composter")
    I.set(21, f + 1, -10, "hay_block[axis=x]"); I.set(22, f + 1, -9, "hay_block[axis=z]")
    I.box(17, f + 1, -2, 21, f + 1, -2, "spruce_trapdoor[facing=north,half=bottom,open=false]")
    I.set(14, f + 1, -2, "cauldron"); I.set(15, f + 1, -2, "water_cauldron[level=1]")
    I.set(18, f + 7, -6, "pearlescent_froglight")
    # люк в полу -> шахта к корневой лестнице
    sx, sz = SHAFT
    bt = min(y for y in range(-40, f) if I.has(sx, y, sz))
    for y in range(bt, f):
        I.air(sx, y, sz)
        I.set(sx, y, sz, "ladder[facing=south]")
        I.set(sx, y, sz - 1, I.get(sx, y, sz - 1) or "pink_terracotta")
    I.set(sx, f, sz, "spruce_trapdoor[facing=south,half=top,open=false]")
    I.set(sx + 1, f + 1, sz, "hay_block[axis=y]")
    # --- загон с грязевой лужей (центр 6,9) ---
    cx, cz = 6, 9
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 7, cz + 8):
            d = math.hypot((x - cx) / 1.15, z - cz)
            g = _t(I, x, z)
            if d < 5.2:
                I.set(x, g, z, "mud")
                I.set(x, g - 1, z, "mud")
                if d < 2.3 and (x + z) % 2 == 0:
                    I.set(x, g, z, "water")
            elif 6.4 < d <= 7.4:
                gate = x > cx and abs(z - cz) <= 0
                I.set(x, g + 1, z, "spruce_fence_gate[facing=east]" if gate else "spruce_fence")
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 3, cz + 4):
            if I.get(x, _t(I, x, z), z) == "water":
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + a, _t(I, x, z), z + b)
                    if I.get(*q) != "water":
                        I.set(*q, "mud")
    I.set(cx - 5, _t(I, cx - 5, cz + 2) + 1, cz + 2, "spruce_trapdoor[facing=east,half=bottom,open=true]")
    # --- сенной сарай-сеновал на холме: каменный низ, дощатый верх, ворота, подъёмная балка ---
    g = max(_t(I, x, z) for x in range(-26, -9) for z in range(-10, -2))
    x0, x1, z0, z1 = -24, -12, -10, -2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(_t(I, x, z) + 1, g + 1):
                I.set(x, y, z, "cobblestone")
    I.box(x0, g, z0, x1, g, z1, "spruce_planks")
    I.walls(x0, g + 1, z0, x1, g + 3, z1, "cobblestone")
    I.walls(x0, g + 4, z0, x1, g + 7, z1, "stripped_spruce_log[axis=y]")
    for x in range(x0, x1 + 1, 3):
        for z in (z0, z1):
            I.box(x, g + 1, z, x, g + 7, z, "spruce_log[axis=y]")
    I.box(x0 + 1, g + 4, z0 + 1, x1 - 1, g + 4, z1 - 1, "spruce_planks")          # пол сеновала
    for k in range(5):                                                       # двускатная крыша со свесом
        I.box(x0 - 1, g + 8 + k, z0 - 1 + k, x1 + 1, g + 8 + k, z0 - 1 + k, "dark_oak_stairs[facing=south]")
        I.box(x0 - 1, g + 8 + k, z1 + 1 - k, x1 + 1, g + 8 + k, z1 + 1 - k, "dark_oak_stairs[facing=north]")
        if z0 + k <= z1 - k:
            for x in (x0, x1):
                I.box(x, g + 8 + k, z0 + k, x, g + 8 + k, z1 - k, "spruce_planks")
    I.box(x0 - 1, g + 12, (z0 + z1) // 2, x1 + 1, g + 12, (z0 + z1) // 2, "dark_oak_slab[type=bottom]")
    I.box(x1, g + 1, -7, x1, g + 3, -5, None)                                 # большие ворота на восток
    I.set(x1 + 1, g + 1, -7, "spruce_trapdoor[facing=east,half=bottom,open=true]")
    I.set(x1 + 1, g + 1, -5, "spruce_trapdoor[facing=east,half=bottom,open=true]")
    I.box(x0 + 1, g + 1, z0 + 1, x0 + 3, g + 3, z0 + 2, "hay_block[axis=y]")
    I.box(x0 + 1, g + 5, z0 + 1, x1 - 1, g + 5, z0 + 3, "hay_block[axis=x]")
    I.set(x1 + 1, g + 8, -6, "spruce_log[axis=x]"); I.set(x1 + 2, g + 8, -6, "spruce_log[axis=x]")   # балка подъёмника
    I.set(x1 + 2, g + 7, -6, "iron_chain[axis=y]"); I.set(x1 + 2, g + 6, -6, "hay_block[axis=y]")
    I.box(x1, g + 5, -7, x1, g + 6, -5, None)                                 # дверца сеновала
    for y in range(g + 1, g + 5):                                            # лестница на сеновал
        I.set(x0 + 5, y, z0 + 1, "ladder[facing=south]")
    I.set(x0 + 5, g + 4, z0 + 1, "ladder[facing=south]")
    I.set(x0 + 6, g + 3, z0 + 1, "lantern[hanging=false]")
    I.barn_g = g

def stage3_decor(I):
    # грядки: морковь, картофель, свёкла с канавкой воды
    x0, z0 = -20, 9
    gy = min(_t(I, x, z) for x in range(x0, x0 + 13) for z in range(z0, z0 + 9))
    for x in range(x0 - 1, x0 + 14):
        for z in range(z0 - 1, z0 + 10):
            for y in range(gy + 1, _t(I, x, z) + 1):
                I.air(x, y, z)
            border = x in (x0 - 1, x0 + 13) or z in (z0 - 1, z0 + 9)
            if border:
                I.set(x, gy + 1, z, "stripped_spruce_log[axis=" + ("x" if z in (z0 - 1, z0 + 9) else "z") + "]")
                continue
            I.set(x, gy - 1, z, "dirt")
            if z == z0 + 4:
                I.set(x, gy, z, "water")
                continue
            I.set(x, gy, z, "farmland[moisture=7]")
            crop = ("carrots[age=7]", "potatoes[age=7]", "beetroots[age=3]")[(x - x0) // 5 % 3]
            I.set(x, gy + 1, z, crop)
    # пугало
    I.box(-14, gy + 2, z0 + 4, -14, gy + 3, z0 + 4, "spruce_fence")
    I.set(-14, gy + 4, z0 + 4, "carved_pumpkin[facing=east]")
    I.set(-15, gy + 3, z0 + 4, "spruce_fence[east=true]"); I.set(-13, gy + 3, z0 + 4, "spruce_fence[west=true]")
    I.set(-14, gy + 1, z0 + 4, "spruce_planks")
    # трюфельные дубы
    for cx, cz, h in ((4, -18, 6), (-30, 4, 5), (24, 14, 7)):
        g = _t(I, cx, cz)
        I.organic_tree(cx, g + 1, cz, "oak_log", "oak_leaves", height=h + 1, trunk=2 if h >= 7 else 1,
                       lean=(1 if cx < 0 else -1, 0), seed=130 + cx, root_floor=("podzol", "rooted_dirt"), crown=0.6)
        for a, b in ((2, 1), (-1, 2), (-2, -1), (1, -2)):
            if (cx + a, cz + b) in TOP:
                I.set(cx + a, _t(I, cx + a, cz + b), cz + b, "podzol")
                I.set(cx + a, _t(I, cx + a, cz + b) + 1, cz + b, "brown_mushroom")
    # тропа из грязи к мостам и цветы
    for t in range(-40, 41):
        for x, z in ((t, 0), (0, t)):
            if (x, z) in TOP and I.get(x, _t(I, x, z), z) == "grass_block" and not I.has(x, _t(I, x, z) + 1, z):
                I.set(x, _t(I, x, z), z, "dirt_path" if abs(t) % 5 else "packed_mud")
    for (x, z), t in TOP.items():
        if I.get(x, t, z) == "grass_block" and not I.has(x, t + 1, z):
            r = I.rnd.random()
            if r < 0.12:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.14:
                I.set(x, t + 1, z, ("pink_tulip", "dandelion", "allium")[int(r * 1000) % 3])
            elif r < 0.145:
                I.set(x, t + 1, z, "pink_petals[flower_amount=3,facing=north]")
    # корыто-фонари: столбик, кадушка, фонарь
    for x, z in ((10, -14), (-4, 6), (26, 2), (-6, -16)):
        g = _t(I, x, z)
        I.set(x, g + 1, z, "barrel[facing=up]")
        I.set(x, g + 2, z, "spruce_fence"); I.set(x, g + 3, z, "lantern")


def stage4_secrets(I):
    g = I.barn_g
    # место 1 — «Под коньком сеновала»: на сеновале за стеной тюков лаз под самый конёк, окошко на холмы
    I.box(-23, g + 8, -7, -21, g + 9, -5, None)
    I.box(-23, g + 7, -7, -21, g + 7, -5, "spruce_planks")
    I.set(-24, g + 8, -6, "glass_pane")
    I.box(-20, g + 5, -9, -20, g + 6, -3, "hay_block[axis=z]")
    I.set(-20, g + 5, -6, None); I.set(-20, g + 6, -6, None)
    for y in range(g + 5, g + 8):
        I.set(-22, y, -8, "ladder[facing=south]")
    I.secret_spot(-22, g + 8, -6, "Под коньком сеновала", holo_dy=0.5)
    # «корневая лестница» под свинарником: ступени по кругу вниз от шахты, в обрамлении корней и глины
    sx, sz = SHAFT
    y0 = min(y for y in range(-40, 10) if I.get(sx, y, sz) and "ladder" in I.get(sx, y, sz)) - 1
    cx, cz = sx - 3, sz
    y = y0
    for k in range(0, 46):
        a = math.radians(k * 22)
        for rr in (3, 4):
            px, pz = cx + round(rr * math.cos(a)), cz + round(rr * math.sin(a))
            I.set(px, y, pz, "packed_mud" if k % 4 else "mud_bricks")
            for up in (1, 2, 3):
                I.air(px, y + up, pz)
        if k % 2:
            y -= 1
    I.cyl(cx, y, y0, cz, 1.5, "rooted_dirt")
    I.disk(cx, y - 1, cz, 2.8, "packed_mud")
    I.disk(cx + 3, y - 1, cz, 2.2, "mud_bricks")
    I.set(cx + 4, y, cz + 1, "mud_brick_wall"); I.set(cx + 4, y + 1, cz + 1, "lantern")
    I.set(cx + 2, y + 2, cz - 1, "hanging_roots")
    I.secret_spot(cx + 3, y, cz, "Дно корневой лестницы", holo_dy=1.0)
    # сундук — в сенном сарае, в «кормушке-тайнике» под нижними тюками у задней стены
    I.box(-23, g + 1, -4, -22, g + 2, -3, None)
    I.box(-21, g + 1, -4, -21, g + 2, -3, "hay_block[axis=y]")
    I.set(-23, g + 3, -4, "hay_block[axis=y]"); I.set(-22, g + 3, -4, "hay_block[axis=y]")
    I.secret_chest(-23, g + 1, -3, "east", items=[("gold_nugget", 9, "Монетки свинопаса"),
                                                ("carrot_on_a_stick", 1, "Удочка-погонялка"),
                                                ("brown_dye", 4)], holo_dy=1.0)
    # табличка — снаружи сарая, на балке подъёмника под самой стрехой (видно только со сеновала)
    I.secret_sign(-11, g + 8, -5, "spruce_wall_sign[facing=south]", "Сено для хрюш")
    # трюфель: сундук зарыт под подзолом у корней трюфельного дуба — копать там, где грибы
    tx, tz = 5, -16
    tg = _t(I, tx, tz)
    I.set(tx, tg, tz, "podzol"); I.set(tx, tg + 1, tz, "brown_mushroom")
    I.air(tx, tg - 1, tz)
    I.secret_chest(tx, tg - 2, tz, "north", items=[("brown_mushroom", 6, "Чёрный трюфель"),
                                                  ("golden_carrot", 4, "Морковка-лакомство"),
                                                  ("saddle", 1, "Седло для борова")], holo_dy=0.9)
    I.mob_spawn(6, _t(I, 6, 13) + 1, 13)


def stage5_extra(I):
    # островки: стог, морковная грядка, корыто
    for cx, cy, cz, r, what in ((-50, -2, 20, 4, "hay"), (44, 6, -30, 3.5, "carrot"), (10, -12, 46, 3, "trough"),
                                (-36, 14, -42, 3, "mud")):
        I.disk(cx, cy, cz, r, "grass_block")
        I.disk(cx, cy - 1, cz, r - 0.5, "dirt")
        I.disk(cx, cy - 2, cz, r - 1.5, "pink_terracotta")
        I.set(cx, cy - 3, cz, "terracotta")
        if what == "hay":
            I.box(cx - 1, cy + 1, cz - 1, cx + 1, cy + 1, cz + 1, "hay_block[axis=y]")
            I.set(cx, cy + 2, cz, "hay_block[axis=x]")
        elif what == "carrot":
            I.set(cx, cy, cz, "water")
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)):
                I.set(cx + a, cy, cz + b, "farmland[moisture=7]"); I.set(cx + a, cy + 1, cz + b, "carrots[age=5]")
        elif what == "trough":
            I.box(cx - 1, cy + 1, cz, cx + 1, cy + 1, cz, "water_cauldron[level=3]")
        else:
            I.disk(cx, cy, cz, r - 1, "mud")
    # висячие корни и травяные кочки снизу
    for (x, z), t in TOP.items():
        if (x * 13 + z * 7) % 37 == 0:
            yb = min(y for y in range(-40, t) if I.has(x, y, z))
            for k in range(1, 3 + (x % 3)):
                I.set(x, yb - k, z, "rooted_dirt" if k < 2 + (x % 3) else "hanging_roots")
    # рыхлые кучевые облака над хутором
    for cx, cy, cz in ((-20, 26, 40), (36, 30, 20), (-46, 22, -10)):
        I.ball(cx, cy, cz, 3.4, "white_wool", squash=0.5)
        I.ball(cx + 3, cy + 1, cz - 1, 2.2, "white_wool", squash=0.5)
    # низ: «блин» наращиваем в рваный конус, НЕ трогая корневую лестницу под свинарником;
    # снизу — корни и розово-бурые терракотовые сталактиты, камешки
    I.deepen(R=30, depth=34, keep=2, power=1.05, wobble=5,
             palette=("coarse_dirt", "terracotta", "brown_terracotta", "pink_terracotta", "stone"), seed=13,
             avoid=((SHAFT[0] - 3, SHAFT[1], 6.5), (5, -16, 2)))
    I.underside(rock=("terracotta", "brown_terracotta", "pink_terracotta"), wall="mud_brick_wall", tip="hanging_roots",
                hang=("hanging_roots",), light="pearlescent_froglight", density=0.06, maxlen=6, seed=13)
    I.pebbles(12, ("pink_terracotta", "coarse_dirt", "terracotta", "mud"), rmin=38, rmax=62, seed=13)
