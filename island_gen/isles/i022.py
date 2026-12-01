"""Остров 22 — Эндермит. «Сбой телепорта»: островок из камня Края, где сломался телепорт. Кубические куски
земли вырваны и висят чуть выше и вбок от своих ям, а на дне ям — обсидиан с фиолетовыми искрами. В центре
лежит исполинская треснувшая жемчужина Края: из трещин сочится фиолетовый свет, внутри — гнездо эндермитов.
Вокруг — рощи хоруса, разрушенные пурпурные врата с чёрным «зеркалом» портала, светящиеся стержни,
дорожка из кирпича Края. Снизу остров «рассыпается» — рваный низ с отлетевшими кубиками."""
import math

NAME = "Сбой Телепорта"
BRIDGE = dict(deck="end_stone_bricks", slab="end_stone_brick_slab[type=bottom]", edge="purpur_block",
              rail="end_stone_brick_wall", post="purpur_pillar[axis=y]", light="crying_obsidian")

SURF = {}
PEARL = (2, 1)
PEARL_R = 7
GATE = (-15, -10)
# вырванные кубы: (x, z, размер, смещение по x, по y, по z)
CUBES = [(-15, 7, 6, 2, 8, -1), (12, -13, 5, -1, 9, 2), (15, 9, 6, 1, 7, 1), (-5, -19, 5, 2, 10, 0), (-22, -3, 4, 0, 5, 2)]


def _s(x, z):
    return SURF.get((x, z), 0)


def stage1_island(I):
    I.set_biome("end_highlands")
    edge, rough, low, crack = I.noise(221, 0.05, 0.13), I.noise(222, 0.1, 0.24), I.noise(223, 0.03, 0.07), I.noise(224, 0.15, 0.4)
    for x in range(-34, 35):
        for z in range(-34, 35):
            a = math.atan2(z, x)
            R = 26 + 2.5 * math.sin(3 * a + 0.7) + 2 * edge(x, z)
            d = math.hypot(x, z)
            if d > R:
                continue
            k = d / R
            top = round(1 + 1.2 * rough(x, z))
            SURF[(x, z)] = top
            # рваный низ: ступенчатые «пиксели» разной глубины
            cell = ((x // 3) * 7 + (z // 3) * 13) % 9
            bot = round(-2 - 36 * (1 - k) ** 1.5 + 3 * low(x, z)) - cell
            for y in range(bot, top + 1):
                b = "end_stone"
                if y < top - 2 and crack(x + y, z - y) > 0.6:
                    b = "obsidian" if y < -10 else "end_stone_bricks"
                I.set(x, y, z, b)
    # вырванные кубы: вырезаем куб земли и переносим его выше со смещением
    I.cube_pos = []
    for (cx, cz, s, ox, oy, oz) in CUBES:
        t = _s(cx, cz)
        blocks = {}
        for x in range(cx, cx + s):
            for z in range(cz, cz + s):
                for y in range(t - s + 1, t + 1):
                    b = I.get(x, y, z)
                    if b:
                        blocks[(x, y, z)] = b
                        I.air(x, y, z)
                I.set(x, t - s, z, "obsidian")                       # дно ямы
                SURF[(x, z)] = t - s
        for (x, y, z), b in blocks.items():
            I.set(x + ox, y + oy, z + oz, b)
        I.cube_pos.append((cx + ox, t + oy, cz + oz, s))
        # «искры» на дне ямы
        I.set(cx + s // 2, t - s + 1, cz + s // 2, "end_rod[facing=up]")


def stage2_buildings(I):
    # ---------- треснувшая жемчужина Края ----------
    px, pz = PEARL
    cy = 3
    crack = I.noise(225, 0.2, 0.45)
    for x in range(px - PEARL_R - 1, px + PEARL_R + 2):
        for y in range(cy - PEARL_R - 1, cy + PEARL_R + 2):
            for z in range(pz - PEARL_R - 1, pz + PEARL_R + 2):
                d = math.dist((x, y, z), (px, cy, pz))
                if d > PEARL_R:
                    continue
                if d < PEARL_R - 1.6:
                    if y >= 1:
                        I.air(x, y, z)
                    continue
                c = crack(x * 1.3 + y, z * 1.3 - y)
                if abs(c) < 0.07:
                    b = "crying_obsidian" if (x + y + z) % 2 else "amethyst_block"          # светящаяся трещина
                elif c > 0.35:
                    b = "dark_prismarine"
                elif c < -0.35:
                    b = "black_concrete"
                else:
                    b = "cyan_terracotta" if (x + z) % 3 else "warped_wart_block"
                I.set(x, y, z, b)
    # большой скол — вход в гнездо со стороны врат
    for y in range(1, 5):
        for k in range(PEARL_R - 2, PEARL_R + 2):
            for w in (-1, 0, 1):
                I.air(px - k, y, pz - k // 2 + w)
    # пол гнезда
    I.disk(px, 0, pz, PEARL_R - 1.5, "obsidian")
    I.disk(px, 1, pz, 2.4, "end_stone_bricks")
    # осколки скорлупы вокруг
    for (a, b) in ((-9, -2), (-8, 3), (9, 5), (6, -8), (-3, 9)):
        x, z = px + a, pz + b
        t = _s(x, z)
        I.set(x, t + 1, z, "cyan_terracotta"); I.set(x + 1, t + 1, z, "black_concrete")
        I.set(x, t + 2, z, "dark_prismarine_slab[type=bottom]")

    # ---------- разрушенные пурпурные врата ----------
    gx, gz = GATE
    t = _s(gx, gz)
    for a in (-4, 4):
        h = 9 if a < 0 else 6                                 # правая колонна обломана
        for y in range(t + 1, t + h + 1):
            I.set(gx + a, y, gz, "purpur_pillar[axis=y]")
        I.set(gx + a, t + h + 1, gz, "purpur_block")
    I.box(gx - 4, t + 10, gz, gx, t + 10, gz, "purpur_slab[type=bottom]")
    I.box(gx - 5, t + 10, gz, gx - 3, t + 10, gz, "purpur_block")
    for x in range(gx - 3, gx + 4):                            # чёрное «зеркало» портала — частично осыпалось
        for y in range(t + 1, t + 9):
            if (x * 5 + y * 3) % 7 < 5 and not (x > gx + 1 and y > t + 5):
                I.set(x, y, gz, "black_stained_glass")
    I.box(gx - 5, t, gz - 2, gx + 5, t, gz + 2, "purpur_block")
    for x in (gx - 5, gx + 5):
        I.set(x, t + 1, gz - 2, "purpur_stairs[facing=north]"); I.set(x, t + 1, gz + 2, "purpur_stairs[facing=south]")
    # обломки колонны на земле
    for k in range(3):
        I.set(gx + 6 + k, _s(gx + 6 + k, gz + 2) + 1, gz + 2, "purpur_pillar[axis=x]")

    # ---------- маленькая обсерватория искателя жемчуга ----------
    ox, oz = 14, 2
    t = _s(ox, oz)
    I.cyl(ox, t + 1, t + 5, oz, 3.2, "end_stone_bricks", hollow=True)
    I.disk(ox, t, oz, 3.2, "purpur_block")
    for k in range(3):
        I.disk(ox, t + 6 + k, oz, 3.6 - k * 1.2, "purpur_block" if k < 2 else "purpur_slab[type=bottom]")
    I.set(ox - 3, t + 1, oz, None); I.set(ox - 3, t + 2, oz, None)
    I.set(ox + 3, t + 3, oz, "magenta_stained_glass"); I.set(ox, t + 3, oz + 3, "magenta_stained_glass")
    I.set(ox + 1, t + 1, oz + 1, "ender_chest[facing=west]")
    I.set(ox + 1, t + 1, oz - 1, "lectern[facing=west,has_book=true]")
    I.set(ox, t + 5, oz, "end_rod[facing=down]")
    I.summon("item_frame", ox + 2.97, t + 2.5, oz + 0.5, '{Facing:4b,Item:{id:"minecraft:ender_pearl",count:1}}')
    I.box(ox, t + 9, oz, ox, t + 10, oz, "end_rod[facing=up]")


def stage3_decor(I):
    _glitch_junk(I)
    # рощи хоруса
    def chorus(x, z, h, arms):
        t = _s(x, z)
        if I.get(x, t, z) != "end_stone" or I.has(x, t + 1, z):
            return
        for y in range(t + 1, t + h + 1):
            I.set(x, y, z, "chorus_plant[down=true,up=true,north=false,south=false,east=false,west=false]")
        I.set(x, t + h + 1, z, "chorus_flower[age=5]")
        for (dx, dz, y0, ln) in arms:
            fe = {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(dx, dz)]
            back = {"east": "west", "west": "east", "south": "north", "north": "south"}[fe]
            props = dict(down="false", up="true", north="false", south="false", east="false", west="false")
            props[back] = "true"
            I.set(x + dx, t + y0, z + dz, "chorus_plant[" + ",".join(f"{k}={v}" for k, v in props.items()) + "]")
            for k in range(1, ln):
                I.set(x + dx, t + y0 + k, z + dz, "chorus_plant[down=true,up=true,north=false,south=false,east=false,west=false]")
            I.set(x + dx, t + y0 + ln, z + dz, "chorus_flower[age=5]")
    chorus(-8, 14, 5, [(1, 0, 2, 3), (-1, 0, 3, 2)])
    chorus(-20, 6, 4, [(0, 1, 2, 2)])
    chorus(20, -4, 6, [(0, -1, 3, 3), (1, 0, 2, 2)])
    chorus(8, 18, 4, [(-1, 0, 2, 3)])
    chorus(-10, -22, 5, [(0, 1, 3, 2), (1, 0, 2, 2)])
    chorus(22, 14, 3, [])
    # дорожка из кирпича Края от врат к жемчужине и стержни-фонари
    gx, gz = GATE
    px, pz = PEARL
    n = 24
    for i in range(n + 1):
        x = round(gx + (px - PEARL_R - gx) * i / n)
        z = round(gz + 2 + (pz - gz - 2) * i / n + 1.5 * math.sin(i * 0.5))
        if (x, z) in SURF:
            I.set(x, _s(x, z), z, "end_stone_bricks" if i % 4 else "purpur_block")
    for (x, z) in ((-8, -4), (-4, 8), (8, -6), (20, 6), (-18, 14)):
        t = _s(x, z)
        if I.has(x, t + 1, z):
            continue
        I.set(x, t + 1, z, "purpur_pillar[axis=y]"); I.set(x, t + 2, z, "end_rod[facing=up]")
    # фиолетовые «искры» глюка: аметистовые почки и пурпурное стекло на земле
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z) or I.get(x, t, z) != "end_stone":
            continue
        r = I.rnd.random()
        if r < 0.012:
            I.set(x, t + 1, z, "small_amethyst_bud[facing=up]")
        elif r < 0.018:
            I.set(x, t + 1, z, "amethyst_cluster[facing=up]")


def _glitch_junk(I):
    """Вещи, затянутые сбоем телепорта из других мест: вросли в камень под странными углами."""
    junk = [
        (-2, 14, ["red_bed[facing=east,part=foot]", "red_bed[facing=east,part=head]"], (1, 0)),
        (10, -4, ["bookshelf", "bookshelf"], (0, 1)),
        (-12, -14, ["crafting_table"], None),
        (18, -16, ["barrel[facing=east]", "barrel[facing=up]"], (0, 1)),
        (-24, 10, ["purple_shulker_box[facing=up]"], None),
        (6, 22, ["flower_pot", "potted_wither_rose"], (1, 0)),
        (-16, 18, ["anvil[facing=east]"], None),
        (24, 2, ["jukebox"], None),
        (-6, -8, ["oak_door[facing=north,half=lower,hinge=left]", "oak_door[facing=north,half=upper,hinge=left]"], "up"),
        (14, 14, ["magenta_glazed_terracotta[facing=south]", "magenta_glazed_terracotta[facing=east]"], (0, 1)),
        (-26, -10, ["cake[bites=3]"], None),
        (2, -22, ["bell[attachment=floor,facing=west]"], None),
    ]
    for (x, z, blocks, step) in junk:
        if (x, z) not in SURF:
            continue
        t = _s(x, z)
        for i, b in enumerate(blocks):
            if step == "up":
                I.set(x, t + 1 + i, z, b)
            elif step is None:
                I.set(x, t + 1, z, b)
            else:
                I.set(x + step[0] * i, _s(x + step[0] * i, z + step[1] * i) + 1, z + step[1] * i, b)
        # вокруг — пятно обсидиановой «гари» и аметистовые искры
        for (a, c) in ((1, 1), (-1, 0), (0, -1)):
            if (x + a, z + c) in SURF and not I.has(x + a, _s(x + a, z + c) + 1, z + c):
                I.set(x + a, _s(x + a, z + c), z + c, "crying_obsidian" if (x + a) % 2 else "obsidian")
    # обелиски из кирпича Края с пурпурными ступенями
    for (x, z, h) in ((-20, -18, 6), (22, -10, 5), (-2, 24, 7)):
        if (x, z) not in SURF:
            continue
        t = _s(x, z)
        I.box(x, t + 1, z, x, t + h, z, "end_stone_bricks")
        for (a, c, f) in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
            I.set(x + a, t + 1, z + c, f"purpur_stairs[facing={f}]")
            I.set(x + a, t + 2, z + c, f"end_stone_brick_stairs[facing={f}]") if h > 5 else None
        I.set(x, t + h + 1, z, "end_rod[facing=up]")
    # «битые пиксели» сбоя: зависшие в воздухе квадратики стекла и камня над островом
    pix = ("magenta_stained_glass", "purple_stained_glass", "end_stone", "black_stained_glass", "purpur_block")
    for i in range(70):
        a = i * 2.39996
        r = 4 + (i * 7) % 22
        x, z = round(math.cos(a) * r), round(math.sin(a) * r)
        if (x, z) not in SURF:
            continue
        y = _s(x, z) + 3 + (i * 5) % 7
        if not I.has(x, y, z):
            I.set(x, y, z, pix[i % 5])
            if i % 3 == 0 and not I.has(x + 1, y, z):
                I.set(x + 1, y, z, pix[(i + 2) % 5])
    # осыпи кирпича Края у края ям
    for (cx, cz, s0, ox, oy, oz) in CUBES:
        for k in range(s0 + 1):
            for (x, z) in ((cx - 1, cz + k), (cx + s0, cz + k - 1)):
                if (x, z) in SURF and not I.has(x, _s(x, z) + 1, z) and (x + z + k) % 2 == 0:
                    I.set(x, _s(x, z) + 1, z, "end_stone_brick_slab[type=bottom]")


def stage4_secrets(I):
    # сундук — внутри самого высокого вырванного куба: подъём по «лестнице» из парящих плит рядом
    (cx, cy, cz, s) = I.cube_pos[3]
    I.box(cx + 1, cy - s + 2, cz + 1, cx + s - 2, cy - 1, cz + s - 2, None)
    I.set(cx, cy - s + 2, cz + 1, None); I.set(cx, cy - s + 3, cz + 1, None)
    I.secret_chest(cx + s - 2, cy - s + 2, cz + 1, "west", items=[("ender_pearl", 4, "Жемчуг, который не долетел"),
                                                                  ("chorus_fruit", 6, "Плод сбоя"),
                                                                  ("popped_chorus_fruit", 3)])
    steps = 6
    base_y = _s(cx - 6, cz + 1)
    for k in range(steps):
        x, z = cx - 6 + k, cz + 1
        y = base_y + 1 + round((cy - s + 1 - base_y) * (k + 1) / steps)
        I.set(x, y, z, "end_stone_brick_slab[type=top]" if k % 2 else "purpur_slab[type=top]")
    # секретное место — «Изнанка телепорта»: со дна одной из ям (под нависающим кубом) лаз вниз сквозь остров
    (cx0, cz0, s0, ox, oy, oz) = CUBES[2]
    t = _s(cx0 + 1, cz0 + 1)
    hx, hz = cx0 + 1, cz0 + 1
    bt = min(y for y in range(-48, t) if I.has(hx, y, hz))
    for y in range(bt, t + 1):
        I.set(hx, y, hz, "ladder[facing=north]")
        I.set(hx, y, hz - 1, I.get(hx, y, hz - 1) or "obsidian")
    I.set(hx, t + 1, hz, None)
    py = bt - 3
    I.box(hx - 2, py, hz - 2, hx + 2, py, hz + 2, "obsidian")
    I.box(hx - 1, py, hz - 1, hx + 1, py, hz + 1, "purple_stained_glass")
    for y in range(py + 1, bt):
        I.set(hx, y, hz, "ladder[facing=north]")
        I.set(hx, y, hz - 1, "obsidian")
    for (a, b) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        I.set(hx + a, py + 1, hz + b, "end_rod[facing=up]")
    I.secret_spot(hx + 1, py + 1, hz + 1, "Изнанка телепорта", holo_dy=0.8)
    # моб — эндермит в гнезде внутри треснувшей жемчужины
    px, pz = PEARL
    I.mob_spawn(px + 2, 1, pz + 2)


def stage5_extra(I):
    # отлетевшие кубики под островом и вокруг
    for (x, y, z, s) in ((6, -30, 4, 2), (-8, -26, -6, 3), (14, -20, -10, 2), (-16, -18, 12, 2), (2, -38, -2, 2),
                         (40, 4, 20, 3), (-38, 10, -26, 4), (26, 16, -40, 2), (-30, -6, 38, 3)):
        I.box(x, y, z, x + s - 1, y + s - 1, z + s - 1, "end_stone")
        I.set(x, y + s, z, "end_rod[facing=up]") if s > 2 else None
    # мини-жемчужины
    for (x, y, z) in ((34, 12, -12), (-28, 20, 22), (10, 26, 40)):
        I.ball(x, y, z, 1.6, "cyan_terracotta")
        I.set(x, y + 1, z, "dark_prismarine"); I.set(x, y, z + 1, "black_concrete")
    # фиолетовые искры-стекляшки
    for (x, y, z) in ((24, 8, 24), (-24, 4, -30), (30, -4, -26), (-34, 14, 6), (0, 18, -38)):
        I.set(x, y, z, "magenta_stained_glass")
        I.set(x + 1, y + 1, z, "purple_stained_glass")
