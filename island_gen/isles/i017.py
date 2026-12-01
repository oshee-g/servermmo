"""Остров 17 — Медный голем. «Медная Сортировочная»: медный рудник и склад, где големы раскладывают добычу
по медным сундукам. Весь остров окрашен градиентом патины — на востоке медь свежая, рыжая, к западу всё
зеленее, до полностью окисленной. На востоке — ступенчатый карьер с медной рудой и рельсами, в центре —
сортировочный зал с рядами медных сундуков и рамками-метками, рядом громоотводная башня (молнии
очищают медь), на западе — «Поле громоотводов»: патиновые громоотводы и лампы на постаментах разной высоты.
Здания связаны медными трубами-решётками. Под островом висят зелёные патиновые сосульки."""
import math

NAME = "Медная Сортировочная"
BRIDGE = dict(deck="waxed_cut_copper", slab="waxed_cut_copper_slab[type=bottom]", edge="waxed_exposed_copper",
              rail="waxed_copper_bars", post="waxed_weathered_copper", light="waxed_copper_bulb[lit=true,powered=false]")

SURF = {}
HALL = (2, -2)
TOWER = (-4, 16)
QUARRY = (19, 6)
GARDEN = (-20, -6)
STAGES = ("", "exposed_", "weathered_", "oxidized_")


def _s(x, z):
    return SURF.get((x, z), 0)


def stage_at(x, z=0):
    """Стадия окисления по долготе: восток свежий (0) -> запад окисленный (3)."""
    v = (14 - x + 2.5 * math.sin(z * 0.3)) / 10
    return max(0, min(3, int(v + 1)))


def cu(kind, x, z=0, props=""):
    st = STAGES[stage_at(x, z)]
    names = {
        "block": f"waxed_{st}copper" if st else "waxed_copper_block",
        "cut": f"waxed_{st}cut_copper",
        "cut_slab": f"waxed_{st}cut_copper_slab",
        "cut_stairs": f"waxed_{st}cut_copper_stairs",
        "chiseled": f"waxed_{st}chiseled_copper",
        "grate": f"waxed_{st}copper_grate",
        "bars": f"waxed_{st}copper_bars",
        "chain": f"waxed_{st}copper_chain",
        "bulb": f"waxed_{st}copper_bulb",
        "lantern": f"waxed_{st}copper_lantern",
        "chest": f"waxed_{st}copper_chest",
        "trapdoor": f"waxed_{st}copper_trapdoor",
        "door": f"waxed_{st}copper_door",
        "rod": f"waxed_{st}lightning_rod",
    }
    return names[kind] + (f"[{props}]" if props else "")


def stage1_island(I):
    I.set_biome("stony_peaks")
    I.set_biome("plains", -40, -48, -40, 6, 60, 40)
    edge, rough, low, vein = I.noise(171, 0.05, 0.13), I.noise(172, 0.1, 0.24), I.noise(173, 0.03, 0.07), I.noise(174, 0.12, 0.3)
    for x in range(-36, 37):
        for z in range(-34, 35):
            a = math.atan2(z, x)
            R = 28 + 3 * math.cos(a * 2 - 0.4) + 2.5 * edge(x, z)
            d = math.hypot(x, z)
            if d > R:
                continue
            k = d / R
            top = round(2 + 1.5 * rough(x, z) + 10 * max(0.0, (-x - 4) / 26) ** 1.2 * min(1.0, (1 - k) * 3))
            SURF[(x, z)] = top
            bot = round(-6 - 30 * (1 - k) ** 1.3 + 4 * low(x, z))
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "grass_block" if x < 8 and rough(x * 2, z * 2) > -0.3 else ("andesite" if rough(x * 2, z) > 0 else "stone")
                elif dep < 3 and x < 8:
                    b = "dirt"
                elif vein(x + y, z - y) > 0.55:
                    b = "copper_ore" if y > -14 else "deepslate_copper_ore"
                elif vein(x - y, z + y) > 0.62:
                    b = "raw_copper_block"
                else:
                    b = ("stone", "andesite", "stone", "tuff", "calcite")[(y * 3 + x) % 5] if y > -14 else "deepslate"
                I.set(x, y, z, b)
    # ступенчатый карьер на востоке
    qx, qz = QUARRY
    for x in range(qx - 11, qx + 12):
        for z in range(qz - 9, qz + 10):
            d = math.hypot((x - qx) / 1.15, z - qz)
            if d > 9.5 or (x, z) not in SURF:
                continue
            floor = -10 + int(d / 2.2) * 2                 # уступы по 2 блока
            t = _s(x, z)
            if floor >= t:
                continue
            for y in range(floor + 1, t + 1):
                I.air(x, y, z)
            I.set(x, floor, z, "gravel" if (x + z) % 3 == 0 else ("copper_ore" if (x * z) % 4 == 0 else "stone"))
            SURF[(x, z)] = floor


def _pipe(I, pts, y):
    """Медная труба из решёток на столбиках-цепях."""
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(z1 - z0))
        for i in range(n + 1):
            x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n)
            if (x, z) not in SURF:
                continue
            I.set(x, y, z, cu("grate", x, z))
            if i % 5 == 0:
                for yy in range(_s(x, z) + 1, y):
                    I.set(x, yy, z, cu("chain", x, z, "axis=y"))


def stage2_buildings(I):
    # ---------- сортировочный зал ----------
    hx, hz = HALL
    g = max(_s(hx + a, hz + b) for a in range(-8, 9) for b in range(-6, 7)) + 1
    for a in range(-8, 9):
        for b in range(-6, 7):
            for y in range(_s(hx + a, hz + b) + 1, g):
                I.set(hx + a, y, hz + b, "polished_andesite")
    for x in range(hx - 8, hx + 9):
        for z in range(hz - 6, hz + 7):
            I.set(x, g, z, cu("cut", x, z) if (x + z) % 2 else "polished_andesite")
            on_wall = x in (hx - 8, hx + 8) or z in (hz - 6, hz + 6)
            if on_wall:
                for y in range(g + 1, g + 6):
                    window = y in (g + 2, g + 3) and (x % 3 == 0 or z % 3 == 0) and x not in (hx - 8, hx + 8)
                    I.set(x, y, z, cu("grate", x, z) if window else cu("cut", x, z))
    for a in (-8, 8):
        for b in (-6, 6):
            I.box(hx + a, g + 1, hz + b, hx + a, g + 6, hz + b, cu("chiseled", hx + a, hz + b))
    # ступенчатая крыша-«пила» (как у фабрики): зубцы с окнами-решётками
    for i, x in enumerate(range(hx - 8, hx + 9)):
        ph = i % 4
        for z in range(hz - 6, hz + 7):
            I.set(x, g + 6 + ph, z, cu("cut_slab", x, z, "type=bottom") if ph < 3 else cu("grate", x, z))
        if ph == 3:
            for y in range(g + 6, g + 9):
                for z in range(hz - 6, hz + 7):
                    I.set(x, y, z, cu("grate", x, z))
    # ворота
    I.box(hx + 8, g + 1, hz - 1, hx + 8, g + 3, hz + 1, None)
    I.set(hx + 8, g + 1, hz - 2, cu("door", hx + 8, hz, "facing=east,half=lower,hinge=right,open=true"))
    I.set(hx + 8, g + 2, hz - 2, cu("door", hx + 8, hz, "facing=east,half=upper,hinge=right,open=true"))
    # ряды медных сундуков с метками (рамками)
    items = ("raw_copper", "copper_ingot", "lightning_rod", "copper_bulb", "spyglass", "brush", "copper_nugget", "poisonous_potato")
    k = 0
    for z in (hz - 4, hz + 4):
        for x in range(hx - 6, hx + 6, 2):
            f = "south" if z < hz else "north"
            I.set(x, g + 1, z, cu("chest", x, z, f"facing={f},type=single"))
            I.set(x, g + 2, z + (-1 if z < hz else 1), cu("cut", x, z))
            I.summon("item_frame", x + 0.5, g + 2.5, (z + 0.03) if z < hz else (z + 0.97),
                     '{Facing:%db,Item:{id:"minecraft:%s",count:1}}' % (3 if z < hz else 2, items[k % len(items)]))
            k += 1
    # центральный приёмный сундук и конвейер-плиты
    I.set(hx, g + 1, hz, "chest[facing=east,type=single]")
    I.box(hx - 6, g + 1, hz - 1, hx + 6, g + 1, hz - 1, "waxed_cut_copper_slab[type=bottom]")
    I.box(hx - 6, g + 1, hz + 1, hx + 6, g + 1, hz + 1, "waxed_cut_copper_slab[type=bottom]")
    for x in range(hx - 6, hx + 7, 4):
        I.set(x, g + 5, hz, cu("lantern", x, hz, "hanging=true"))
    I.hall = (hx, hz, g)
    # водостоки по гайду «industrial»: с углов крыши медные цепи-трубы до бочек-кадок на земле
    for (a, b) in ((-9, -7), (9, -7), (-9, 7), (9, 7)):
        x, z = hx + a, hz + b
        if (x, z) not in SURF:
            continue
        for y in range(_s(x, z) + 2, g + 7):
            I.set(x, y, z, cu("chain", x, z, "axis=y"))
        I.set(x, _s(x, z) + 1, z, "water_cauldron[level=2]")
        I.set(x - (1 if a > 0 else -1), g + 7, z, cu("cut_slab", x, z, "type=top"))
    # «патина-заплаты»: на крыше пятна на стадию старше — неравномерное окисление, как на настоящей кровле
    for (x, y, z), bl in list(I.v.d.items()):
        if g + 6 <= y <= g + 9 and abs(x - hx) <= 8 and abs(z - hz) <= 6 and "cut_copper_slab" in bl:
            if (x * 7 + z * 13) % 9 == 0:
                st = min(3, stage_at(x, z) + 1)
                I.set(x, y, z, f"waxed_{STAGES[st]}cut_copper_slab[type=bottom]")

    # ---------- громоотводная башня ----------
    tx, tz = TOWER
    t = _s(tx, tz)
    for y in range(t + 1, t + 22):
        r = 3.2 - (y - t) * 0.06
        I.disk(tx, y, tz, r, cu("block", tx - (y - t) // 3, tz) if y % 4 else cu("chiseled", tx, tz), hollow=y > t + 1)
    for y in (t + 6, t + 12, t + 18):
        for (a, b) in ((3, 0), (-3, 0), (0, 3), (0, -3)):
            I.set(tx + a, y, tz + b, cu("bulb", tx + a, tz + b, "lit=true,powered=false"))
    I.set(tx + 3, t + 2, tz, None); I.set(tx + 3, t + 3, tz, None)
    I.set(tx + 3, t + 2, tz, cu("door", tx + 3, tz, "facing=east,half=lower,hinge=left"))
    I.set(tx + 3, t + 3, tz, cu("door", tx + 3, tz, "facing=east,half=upper,hinge=left"))
    for y in range(t + 2, t + 21):
        I.set(tx, y, tz - 2, "ladder[facing=south]")
        I.set(tx, y, tz - 3, I.get(tx, y, tz - 3) or "waxed_copper_block")
    I.disk(tx, t + 21, tz, 2.6, "waxed_cut_copper")
    I.set(tx, t + 21, tz - 2, "ladder[facing=south]")
    I.disk(tx, t + 22, tz, 2.8, "waxed_copper_bars", hollow=True)
    I.set(tx, t + 22, tz, "waxed_chiseled_copper")
    for y in range(t + 23, t + 27):
        I.set(tx, y, tz, "waxed_lightning_rod[facing=up]" if y == t + 26 else "waxed_copper_chain[axis=y]")
    I.tower = (tx, tz, t)

    # ---------- трубы между зданиями ----------
    _pipe(I, [(hx - 8, hz + 3), (tx + 3, hz + 6), (tx + 3, tz - 1)], g + 4)
    _pipe(I, [(hx + 8, hz - 4), (QUARRY[0] - 8, QUARRY[1] - 9)], g + 4)
    # ---------- кузня «рождения»: медный блок + резная тыква на постаменте ----------
    fx, fz = 14, -16
    t = _s(fx, fz)
    I.box(fx - 1, t + 1, fz - 1, fx + 1, t + 1, fz + 1, "polished_andesite")
    I.set(fx, t + 2, fz, "waxed_copper_block"); I.set(fx, t + 3, fz, "carved_pumpkin[facing=east]")
    I.set(fx, t + 4, fz, "waxed_lightning_rod[facing=up]")


def stage3_decor(I):
    # рельсы по уступам карьера и вагонетки-бочки
    qx, qz = QUARRY
    for i in range(36):
        a = i * math.tau / 36
        x, z = round(qx + math.cos(a) * 6.8 * 1.15), round(qz + math.sin(a) * 6.8)
        t = _s(x, z)
        if (x, z) in SURF and not I.has(x, t + 1, z):
            I.set(x, t + 1, z, "rail[shape=north_south]" if abs(math.cos(a)) > 0.7 else "rail[shape=east_west]")
    for (x, z) in ((qx - 2, qz + 1), (qx + 3, qz - 2)):
        I.set(x, _s(x, z) + 1, z, "barrel[facing=up]")
    I.set(qx, _s(qx, qz) + 1, qz, "crafter[crafting=false,orientation=up_east,triggered=false]")
    # медные фонари вдоль дорожек
    for (x, z) in ((12, 4), (12, -8), (-10, 6), (-12, -14), (6, 12), (-2, -16)):
        t = _s(x, z)
        I.box(x, t + 1, z, x, t + 2, z, cu("chain", x, z, "axis=y"))
        I.set(x, t + 3, z, cu("chiseled", x, z)); I.set(x, t + 4, z, cu("lantern", x, z, "hanging=false"))
    # трава, мох на западе (патина + зелень), гравий на востоке
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        b = I.get(x, t, z)
        r = I.rnd.random()
        if b == "grass_block":
            if r < 0.08:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.10 and x < -8:
                I.set(x, t + 1, z, "moss_carpet")
            elif r < 0.11:
                I.set(x, t + 1, z, "orange_tulip" if x > 0 else "blue_orchid")
        elif b in ("stone", "andesite") and r < 0.04:
            I.set(x, t + 1, z, "copper_torch") if r < 0.01 else I.set(x, t + 1, z, "stone_button[face=floor,facing=north,powered=false]")
    # кусты-«медные деревца»: стволы из цепей, кроны из решёток (бирюзовые на западе)
    for (x, z) in ((-12, 18), (-26, 6), (8, 20)):
        t = _s(x, z)
        I.box(x, t + 1, z, x, t + 3, z, cu("chain", x, z, "axis=y"))
        I.ball(x, t + 5, z, 1.8, cu("grate", x, z))
        I.set(x, t + 5, z, cu("bulb", x, z, "lit=true,powered=false"))


def stage4_secrets(I):
    # ---------- поле громоотводов: медные мачты разной высоты на постаментах, окисление растёт к западу ----------
    gx, gz = GARDEN
    spots = ((0, 0, 5), (-4, 3, 3), (3, -4, 4), (-6, -3, 2), (-2, -7, 6), (4, 4, 3), (-8, 2, 4))
    for (a, b, h) in spots:
        x, z = gx + a, gz + b
        t = _s(x, z)
        I.set(x, t + 1, z, "polished_andesite")
        for k in range(h):
            I.set(x, t + 2 + k, z, cu("chain", x, z, "axis=y") if k % 2 else cu("cut", x, z))
        I.set(x, t + 2 + h, z, cu("bulb", x, z, "lit=true,powered=false"))
        I.set(x, t + 3 + h, z, cu("rod", x, z, "facing=up"))
    for i in range(24):                                   # дорожка-кольцо
        a = i * math.tau / 24
        x, z = round(gx + math.cos(a) * 9), round(gz + math.sin(a) * 9)
        if (x, z) in SURF:
            I.set(x, _s(x, z), z, "mossy_cobblestone" if i % 3 else "waxed_oxidized_cut_copper")
    # секретное место — грот под карьером: на нижнем уступе за рельсами шахтный ствол с лестницей,
    # внизу — пещерка с висящими глыбами сырой меди и окном вниз
    qx, qz = QUARRY
    x, z = qx, qz - 1
    fl = _s(x, z)
    for y in range(fl - 9, fl + 1):
        I.set(x, y, z, "ladder[facing=north]")
        I.set(x, y, z + 1, I.get(x, y, z + 1) or "stone")
    I.set(x, fl + 1, z, "waxed_copper_trapdoor[facing=north,half=bottom,open=false]")
    cy = fl - 12
    I.ball(x, cy, z, 3.4, None, squash=0.8)
    I.ball(x, cy - 4, z, 2.6, "deepslate", keep=True)
    I.disk(x, cy - 2, z, 1.4, "orange_stained_glass")
    for (a, b) in ((2, 1), (-2, -1), (1, -2)):
        I.set(x + a, cy + 2, z + b, "raw_copper_block"); I.set(x + a, cy + 1, z + b, "waxed_copper_chain[axis=y]")
    I.set(x - 2, cy - 1, z + 1, "waxed_copper_bulb[lit=true,powered=false]")
    for y in range(cy + 1, fl - 9):
        I.set(x, y, z, "ladder[facing=north]"); I.set(x, y, z + 1, I.get(x, y, z + 1) or "stone")
    I.secret_spot(x, cy - 1, z, "Медная жила изнутри", holo_dy=0.7)
    # табличка — за статуей «звезды» в саду: между двумя валунами-патиной узкий проход к нише в холме
    sx, sz = gx - 6, gz - 3
    t = _s(sx, sz)
    I.box(sx - 4, t + 1, sz - 2, sx - 2, t + 3, sz + 2, "mossy_cobblestone")
    I.box(sx - 3, t + 1, sz, sx - 2, t + 2, sz, None)
    I.set(sx - 4, t + 2, sz, "waxed_oxidized_copper")
    I.secret_sign(sx - 3, t + 2, sz, "warped_wall_sign[facing=east]", "Молния здесь")
    # сундук — на верхней площадке громоотводной башни, в медном сундуке у парапета
    tx, tz, t0 = I.tower
    I.secret_chest(tx + 1, t0 + 22, tz + 1, "west", items=[("copper_ingot", 12, "Слитки после грозы"),
                                                         ("lightning_rod", 2, "Громоотвод-оберег"),
                                                         ("honeycomb", 4, "Воск от патины")],
                   block="waxed_copper_chest")
    # моб — медный голем у сундуков, во дворе сортировочного зала
    hx, hz, g = I.hall
    I.mob_spawn(hx + 10, _s(hx + 10, hz + 3) + 1, hz + 3)
    for b in (2, 4):
        x, z = hx + 11, hz + b
        I.set(x, _s(x, z) + 1, z, cu("chest", x, z, "facing=west,type=single"))


def stage5_extra(I):
    # патиновые сосульки снизу (бирюзовые на западе, рыжие на востоке)
    for i in range(16):
        a = i * math.tau / 16
        for rr in (7, 15):
            x, z = round(math.cos(a) * rr), round(math.sin(a) * rr)
            bt = min((y for y in range(-48, 3) if I.has(x, y, z)), default=None)
            if bt is None:
                continue
            ln = 3 + (i + rr) % 5
            for k in range(1, ln):
                if bt - k < -47:
                    break
                I.set(x, bt - k, z, cu("block", x, z) if k < ln - 1 else cu("chain", x, z, "axis=y"))
            I.set(x, max(-48, bt - ln), z, cu("rod", x, z, "facing=down"))
    # глыбы сырой меди парят вокруг
    for (x, y, z, r) in ((42, 6, -16, 3.2), (-40, 12, 26, 2.8), (20, -8, 46, 3.6), (-34, -2, -40, 2.4)):
        I.ball(x, y, z, r, "raw_copper_block", squash=0.85)
        I.ball(x + 1, y + 1, z, r * 0.5, "copper_ore", keep=False)
        I.set(x, y + round(r) + 1, z, "waxed_lightning_rod[facing=up]")
    # грозовое облачко над башней
    tx, tz, t = I.tower
    for (a, b, r) in ((0, 0, 3.4), (3, 1, 2.6), (-3, -1, 2.4)):
        I.ball(tx + a, t + 38, tz + b, r, "light_gray_wool", squash=0.6)
    I.set(tx, t + 35, tz, "waxed_copper_chain[axis=y]")
    # низ: наращиваем рваный конус с медными жилами, сталактиты из сырой меди с патиновыми концами
    qx, qz = QUARRY
    I.deepen(R=30, depth=38, keep=2, power=1.1, wobble=5, palette=("stone", "andesite", "copper_ore", "tuff", "deepslate"),
             seed=17, avoid=((qx, qz - 1, 5),))
    I.underside(rock=("raw_copper_block", "stone", "tuff"), wall="cobblestone_wall", tip="waxed_oxidized_lightning_rod[facing=down]",
                hang=("waxed_weathered_copper_chain[axis=y]",), light="waxed_copper_bulb[lit=true,powered=false]",
                density=0.05, maxlen=6, seed=17)
    I.pebbles(14, ("raw_copper_block", "copper_ore", "stone", "waxed_oxidized_copper"), rmin=40, rmax=64, seed=17)
    I.prop_falling()
