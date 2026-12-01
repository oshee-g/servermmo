"""Остров 58 — Пчела. Шестиугольный «медовый» остров-сота: террасы-ячейки, снизу стекают
медовые сталактиты. В центре — гигантский соломенный улей-колпак, у края — пасека с цветочным
лугом за живой изгородью (вотчина пчёл), домик пасечника с дымарём и медогонкой."""
import math

NAME = "Медовые Соты"
BRIDGE = dict(deck="honeycomb_block", slab="birch_slab[type=bottom]", edge="yellow_terracotta",
              rail="birch_fence", post="stripped_birch_log[axis=y]", light="ochre_froglight")

HIVE = (-9, -8)        # центр гигантского улья-колпака
HUT = (13, 12)         # домик пасечника
MEADOW = (17, -12)     # пчелиный луг (арена)
POND = (-12, 13)       # медовый пруд


def hexd(x, z):
    """Шестиугольная «дистанция» — форма соты (плоские грани по оси X)."""
    ax, az = abs(x), abs(z)
    return max(az, az * 0.5 + ax * 0.866)


def surf(x, z):
    """Террасы-ячейки: каждые 8 блоков от центра — ступенька в 1 блок."""
    return 3 - int(hexd(x, z) // 8)


def stage1_island(I):
    edge = I.noise(1, 0.08, 0.2, 5)
    drip = I.noise(2, 0.15, 0.35, 6)
    R = 30

    def inside(x, z):
        return hexd(x, z) <= R + edge(x, z) * 1.6

    def bot(x, z):
        h = hexd(x, z)
        cone = -(R - h) * 1.25 - 3
        # «капли» мёда — отдельные вытянутые сосульки
        if drip(x, z) > 0.55:
            cone -= (drip(x, z) - 0.55) * 30
        return max(-46, cone)

    def layer(x, y, z, d):
        if d == 0:
            return "grass_block"
        if d <= 2:
            return "dirt" if (x + z) % 5 else "rooted_dirt"
        if y < -22:
            return "honeycomb_block" if (x * 3 + y + z) % 4 else "honey_block"
        band = (y + int(edge(x, z) * 2)) % 6
        return ("yellow_terracotta", "stone", "stone", "calcite", "andesite", "stone")[band]

    I.landmass(inside, surf, bot, layer)

    # медовый пруд — шестигранная чаша
    px, pz = POND
    for x in range(px - 5, px + 6):
        for z in range(pz - 5, pz + 6):
            h = hexd(x - px, z - pz)
            t = I.top(x, z)
            if t is None:
                continue
            edge = any(I.top(x + a, z + c) is None or hexd(x + a - px, z + c - pz) > 4.4
                       for a in (-2, -1, 0, 1, 2) for c in (-2, -1, 0, 1, 2))
            if h <= 3.2 and not edge:
                for y in range(t - 2, t + 1):
                    I.set(x, y, z, "water")
                I.set(x, t - 3, z, "clay")
            elif h <= 4.4:
                I.set(x, t, z, "mud_bricks" if (x + z) % 2 else "packed_mud")
    # бортик: вода не должна вытекать через низкие края чаши
    for x in range(px - 6, px + 7):
        for z in range(pz - 6, pz + 7):
            for y in range(-5, 8):
                if I.get(x, y, z) != "water":
                    continue
                for a, c, d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
                    if not I.has(x + a, y + c, z + d):
                        I.set(x + a, y + c, z + d, "mud_bricks")


def skep_r(y):
    """Профиль соломенного колпака: раздувается к середине, сужается к макушке."""
    k = (y - 3) / 14.0
    return 7.2 * math.sin(min(1.0, max(0.0, k)) * math.pi * 0.62 + 0.55)


def stage2_buildings(I):
    hx, hz = HIVE
    # --- гигантский улей-колпак: кольца соломы и воска чередуются ---
    for y in range(3, 18):
        r = skep_r(y)
        mat = "hay_block[axis=y]" if (y // 2) % 2 == 0 else "honeycomb_block"
        I.disk(hx, y, hz, r, mat, hollow=True)
        if y in (3, 9, 14):
            I.disk(hx, y, hz, r - 1, "stripped_birch_wood[axis=y]")
    I.disk(hx, 18, hz, 2.2, "honeycomb_block")
    I.disk(hx, 19, hz, 1.0, "hay_block[axis=y]")
    I.set(hx, 20, hz, "honey_block")
    # вход-леток (на юг, к центру острова)
    for y in (4, 5, 6):
        for dx in (-1, 0, 1):
            I.air(hx + dx, y, hz + 7)
            I.air(hx + dx, y, hz + 6)
    I.box(hx - 2, 3, hz + 8, hx + 2, 3, hz + 9, "honeycomb_block")   # прилётная доска
    # внутри — стены из ульев-ячеек
    for y in (4, 5, 6, 7, 8):
        for a in range(0, 360, 30):
            r = skep_r(y) - 1
            x = hx + round(math.cos(math.radians(a)) * r)
            z = hz + round(math.sin(math.radians(a)) * r)
            if z >= hz + 5 and abs(x - hx) <= 1:
                continue
            fac = "south" if z < hz else "north"
            I.set(x, y, z, f"beehive[facing={fac},honey_level={(a // 30 + y) % 6}]")
    # внутренняя лестница к короне (вдоль северной стены)
    for y in range(4, 15):
        I.set(hx, y, hz - 4, "honeycomb_block")
        I.set(hx, y, hz - 3, "ladder[facing=south]")
    I.air(hx, 9, hz - 3); I.set(hx, 9, hz - 3, "ladder[facing=south]")
    for x in range(hx - 1, hx + 2):
        for z in range(hz - 3, hz):
            I.air(x, 9, z); I.air(x, 14, z)
    # медогонка — центральная восковая колонна с котлом
    I.set(hx, 4, hz, "cauldron")
    I.set(hx + 2, 4, hz + 1, "composter[level=8]")
    I.set(hx - 2, 4, hz + 1, "barrel[facing=up]")

    # --- домик пасечника: шестигранный, из берёзы, с дымарём ---
    cx, cz = HUT
    base = I.top(cx, cz)
    for y in range(base + 1, base + 5):
        for x in range(cx - 4, cx + 5):
            for z in range(cz - 4, cz + 5):
                h = hexd(x - cx, z - cz)
                if 3.2 < h <= 4.3:
                    corner = h > 4.0
                    I.set(x, y, z, "stripped_birch_log[axis=y]" if corner else
                          ("birch_planks" if y != base + 3 else "yellow_stained_glass_pane"))
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            h = hexd(x - cx, z - cz)
            if h <= 4.3:
                I.set(x, base, z, "birch_planks")
            for k, (lim, b) in enumerate(((4.6, "orange_terracotta"), (3.4, "orange_terracotta"),
                                          (2.2, "terracotta"), (1.1, "honeycomb_block"))):
                if h <= lim and (k == 3 or h > lim - 1.2):
                    I.set(x, base + 5 + k, z, b)
    # дверь (на запад, к улью)
    I.air(cx - 4, base + 1, cz); I.air(cx - 4, base + 2, cz)
    I.set(cx - 4, base + 1, cz, "birch_door[facing=west,half=lower,hinge=left]")
    I.set(cx - 4, base + 2, cz, "birch_door[facing=west,half=upper,hinge=left]")
    # дымоход-дымарь из кирпича
    for y in range(base + 1, base + 10):
        I.set(cx + 2, y, cz + 2, "bricks")
    I.set(cx + 2, base + 10, cz + 2, "campfire[lit=true]")
    # мебель: верстак-медогонка, коптильня, полки с бутылями
    I.set(cx + 2, base + 1, cz - 2, "smoker[facing=west]")
    I.set(cx + 1, base + 1, cz - 3, "crafting_table")
    I.set(cx - 1, base + 1, cz - 3, "chiseled_bookshelf[facing=south]")
    I.set(cx - 2, base + 1, cz + 3, "brewing_stand")
    I.set(cx, base + 1, cz + 3, "birch_slab[type=bottom]")
    I.set(cx, base + 2, cz + 3, "honey_block")
    I.set(cx + 1, base + 1, cz + 2, "yellow_bed[facing=west,part=foot]")
    I.set(cx, base + 1, cz + 2, "yellow_bed[facing=west,part=head]")
    I.set(cx, base + 4, cz, "iron_chain")
    I.set(cx, base + 3, cz, "lantern[hanging=true]")

    # --- пасека: живая изгородь вокруг пчелиного луга ---
    mx, mz = MEADOW
    for x in range(mx - 8, mx + 9):
        for z in range(mz - 7, mz + 8):
            h = hexd(x - mx, z - mz)
            t = I.top(x, z)
            if t is None:
                continue
            if 6.4 < h <= 7.4:
                gate = abs(z - mz) <= 1 and x < mx
                if not gate:
                    I.set(x, t + 1, z, "flowering_azalea_leaves" if (x + z) % 3 == 0 else "azalea_leaves")
                    I.set(x, t + 2, z, "azalea_leaves")
            elif h <= 6.4:
                I.set(x, t, z, "moss_block" if (x * z) % 7 == 0 else "grass_block")
    I.set(mx - 7, I.top(mx - 7, mz) + 1, mz, "birch_fence_gate[facing=east]")
    # ульи на столбиках
    for i, (dx, dz) in enumerate(((-3, -3), (3, -3), (4, 2), (-2, 4), (0, -5), (5, -1))):
        x, z = mx + dx, mz + dz
        t = I.top(x, z)
        I.set(x, t + 1, z, "birch_fence")
        I.set(x, t + 2, z, f"beehive[facing={('west', 'south', 'north', 'east', 'south', 'west')[i]},honey_level={i % 6}]")
        I.set(x, t + 3, z, "birch_slab[type=bottom]")


def stage3_decor(I):
    r = I.rnd
    flowers = ["dandelion", "poppy", "cornflower", "oxeye_daisy", "allium", "azure_bluet", "orange_tulip",
               "pink_tulip", "lily_of_the_valley", "blue_orchid"]
    for x in range(-34, 35):
        for z in range(-34, 35):
            t = I.top(x, z)
            if t is None or I.get(x, t, z) not in ("grass_block", "moss_block") or I.has(x, t + 1, z):
                continue
            mx, mz = MEADOW
            inmead = hexd(x - mx, z - mz) <= 6.4
            k = r.random()
            if inmead and k < 0.55:
                I.set(x, t + 1, z, flowers[(x * 7 + z * 3) % len(flowers)])
            elif k < 0.07:
                I.set(x, t + 1, z, "pink_petals[facing=north,flower_amount=4]")
            elif k < 0.11:
                I.set(x, t + 1, z, "wildflowers[facing=east,flower_amount=3]")
            elif k < 0.2:
                I.set(x, t + 1, z, "short_grass")
            elif k < 0.24:
                I.set(x, t + 1, z, flowers[r.randrange(len(flowers))])
    # подсолнухи-«маяки» вдоль тропы улей -> домик
    for i in range(6):
        x, z = -2 + i * 2, -1 + i * 2
        t = I.top(x, z)
        if t is not None and not I.has(x, t + 1, z):
            I.set(x, t + 1, z, "sunflower[half=lower]")
            I.set(x, t + 2, z, "sunflower[half=upper]")
    # тропа из сотовых плиток
    for i in range(-2, 12):
        for x, z in ((-4 + i, 1 + i), (-3 + i, 1 + i)):
            t = I.top(x, z)
            if t is not None and I.get(x, t, z) == "grass_block":
                I.set(x, t, z, "dirt_path")
    # медовые фонари: охряная лягушачья лампа в клетке из берёзовых заборов
    for (x, z) in ((5, -6), (-20, 4), (24, 6), (-4, 22), (2, -22)):
        t = I.top(x, z)
        if t is None:
            continue
        I.set(x, t + 1, z, "stripped_birch_log[axis=y]")
        I.set(x, t + 2, z, "birch_fence")
        I.set(x, t + 3, z, "ochre_froglight")
        I.set(x, t + 4, z, "honeycomb_block")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            I.set(x + dx, t + 3, z + dz, "birch_trapdoor[facing=north,half=top,open=false]".replace(
                "north", {(1, 0): "east", (-1, 0): "west", (0, 1): "south", (0, -1): "north"}[(dx, dz)]))
    # пруд: кувшинки и капельница
    px, pz = POND
    for dx, dz in ((0, 0), (1, -2), (-2, 1), (2, 1)):
        t = I.top(px + dx, pz + dz, solid_only=False)
        if I.get(px + dx, t, pz + dz) == "water":
            I.set(px + dx, t + 1, pz + dz, "lily_pad")
    # липы — пчелиные деревья (берёза с цветущей кроной и диким гнездом)
    for (x, z, hgt) in ((-22, -12, 6), (22, 18, 5), (-24, 20, 7)):
        t = I.top(x, z)
        if t is None:
            continue
        for y in range(t + 1, t + hgt + 1):
            I.set(x, y, z, "birch_log[axis=y]")
        I.ball(x, t + hgt + 1, z, 2.6, "flowering_azalea_leaves", keep=True, squash=0.8)
        I.set(x + 1, t + hgt - 1, z, "bee_nest[facing=east,honey_level=5]")
    # медовые капли на краях террас
    for x in range(-30, 31, 3):
        for z in range(-30, 31, 4):
            t = I.top(x, z)
            if t is not None and r.random() < 0.12 and I.get(x, t, z) == "grass_block" and not I.has(x, t + 1, z):
                I.set(x, t + 1, z, "bush")
    # улей внутри: свечи-соты у стен
    hx, hz = HIVE
    for (dx, dz) in ((-3, 1), (3, 1), (2, -2), (-2, -2)):
        I.set(hx + dx, 4, hz + dz, "yellow_candle[candles=3,lit=true]")


def stage4_secrets(I):
    # 1) табличка: в погребе под полом домика пасечника, вход — люк под кроватью-изголовьем
    cx, cz = HUT
    b = next(y for y in range(12, -12, -1) if I.get(cx - 2, y, cz - 1) == "birch_planks")
    I.box(cx - 3, b - 3, cz - 1, cx - 1, b - 1, cz + 1, None)
    I.box(cx - 3, b - 4, cz - 1, cx - 1, b - 4, cz + 1, "packed_mud")
    I.set(cx - 2, b, cz - 1, "birch_trapdoor[facing=south,half=top,open=false]")
    for y in range(b - 3, b):
        I.set(cx - 2, y, cz - 1, "ladder[facing=south]")
    I.set(cx - 3, b - 1, cz + 1, "shroomlight")
    I.set(cx - 1, b - 3, cz + 1, "barrel[facing=up]")
    I.set(cx - 1, b - 3, cz - 1, "honey_block")
    I.secret_sign(cx - 2, b - 2, cz + 1, "birch_wall_sign[facing=north]", "Мёд под полом")

    # 2) сундук: «маточник» в короне улья — по лестнице внутри, в ячейке из медовых блоков
    hx, hz = HIVE
    I.box(hx - 1, 15, hz - 1, hx + 1, 15, hz + 1, "honeycomb_block")
    I.set(hx + 1, 16, hz, "honey_block"); I.set(hx - 1, 16, hz, "honey_block")
    I.air(hx, 16, hz); I.air(hx, 17, hz)
    I.secret_chest(hx, 16, hz, "south", items=[("honey_bottle", 6, "Маточное молочко"),
                                              ("honeycomb", 12, "Королевский воск"),
                                              ("bee_spawn_egg", 1, "Яйцо пчелиной матки")])

    # 3) сундук: в восковой «капле» под южным краем, спуск по лестнице в узком лазе за кустами азалии
    sx, sz = 2, 26
    t = I.top(sx, sz)
    for y in range(t - 9, t + 1):
        I.air(sx, y, sz)
        I.set(sx, y, sz - 1, "honeycomb_block")
        I.set(sx, y, sz, "ladder[facing=south]")
    for dx, dz in ((1, 0), (-1, 0), (1, 1), (-1, 1), (0, 1)):
        I.set(sx + dx, t + 1, sz + dz, "flowering_azalea_leaves")
    I.set(sx - 1, t + 1, sz - 1, "azalea")
    I.box(sx - 2, t - 13, sz - 2, sx + 2, t - 10, sz + 3, "honeycomb_block", keep=False)
    I.box(sx - 1, t - 12, sz - 1, sx + 1, t - 10, sz + 2, None)
    I.set(sx, t - 10, sz, "ladder[facing=south]")
    I.set(sx + 1, t - 12, sz + 2, "ochre_froglight")
    I.box(sx - 1, t - 12, sz + 3, sx + 1, t - 11, sz + 3, "yellow_stained_glass")   # окошко в небо снизу
    I.secret_chest(sx - 1, t - 12, sz + 1, "east", items=[("honey_block", 4, "Застывший нектар"),
                                                        ("golden_carrot", 3, "Пыльца-морковь"),
                                                        ("glass_bottle", 8)])

    # 4) место: «Медовая капля» — сотовый балкон, висящий на западном обрыве; вход щелью в изгороди
    ex = min(x for x in range(-40, 0) if I.top(x, -2) is not None)
    et = I.top(ex, -2)
    I.box(ex - 3, et - 4, -4, ex - 1, et - 4, 0, "honeycomb_block")
    I.box(ex - 3, et - 3, -4, ex - 3, et - 3, 0, "birch_fence")
    I.set(ex - 2, et - 5, -2, "honey_block"); I.set(ex - 2, et - 6, -2, "honey_block")
    for y in range(et - 3, et + 1):
        I.air(ex, y, -2); I.air(ex - 1, y, -2)
        I.set(ex + 1, y, -2, "ladder[facing=west]") if y < et else None
    I.set(ex - 1, et - 3, -4, "bee_nest[facing=west,honey_level=5]")
    I.secret_spot(ex - 2, et - 3, -2, "Медовая капля над бездной", holo_dy=1.0)

    # моб: пчела на цветочном лугу пасеки
    mx, mz = MEADOW
    I.mob_spawn(mx, I.top(mx, mz) + 1, mz)
    I.air(mx, I.top(mx, mz) + 1, mz)
    I.set_biome("flower_forest")


def stage5_extra(I):
    # островки-соты: маленькие шестигранники с цветами и диким гнездом
    for (cx, cz, r, h) in ((48, -30, 5, 6), (-46, -36, 4, 3), (-52, 28, 6, 8), (40, 44, 3, 2), (8, -54, 4, 5)):
        for x in range(cx - r - 1, cx + r + 2):
            for z in range(cz - r - 1, cz + r + 2):
                hd = hexd(x - cx, z - cz)
                if hd > r:
                    continue
                depth = int((r - hd) * 1.6) + 1
                for y in range(h - depth, h + 1):
                    I.set(x, y, z, "grass_block" if y == h else ("honeycomb_block" if y < h - 2 else "dirt"))
                if hd < r - 0.5 and (x + z) % 2 == 0:
                    I.set(x, h + 1, z, ("dandelion", "allium", "cornflower", "azure_bluet")[(x * 5 + z) % 4])
        I.set(cx, h + 1, cz, "birch_log[axis=y]")
        I.set(cx, h + 2, cz, "birch_log[axis=y]")
        I.set(cx, h + 3, cz, "bee_nest[facing=south,honey_level=3]")
        I.disk(cx, h + 4, cz, 1.5, "flowering_azalea_leaves")
    # медовые сталактиты по нижней кромке: висят цепочками капель
    for (x, z) in ((-14, -20), (16, -16), (20, 10), (-18, 8), (0, -12), (10, 20)):
        b = None
        for y in range(-46, 5):
            if I.has(x, y, z):
                b = y; break
        if b is None:
            continue
        for k in range(1, 6):
            I.set(x, b - k, z, "honey_block" if k % 2 else "honeycomb_block")
        I.set(x, b - 6, z, "pointed_dripstone[vertical_direction=down,thickness=tip]")
    # пыльцевые облачка из жёлтого стекла
    for (cx, cy, cz) in ((-30, 22, 10), (34, 26, -6), (0, 30, 34)):
        for i in range(-4, 5):
            for j in range(-2, 3):
                if abs(i) + abs(j) * 2 <= 5:
                    I.set(cx + i, cy, cz + j, "yellow_stained_glass" if (i + j) % 3 else "white_stained_glass")
                    if abs(i) < 3 and j == 0:
                        I.set(cx + i, cy + 1, cz + j, "white_stained_glass")
    # летающие «соты-обломки»
    for (x, y, z) in ((36, 4, 12), (-38, 6, -4), (-8, 10, 40), (14, 2, -40)):
        I.box(x, y, z, x + 1, y + 1, z + 1, "honeycomb_block")
        I.set(x, y + 2, z, "honey_block")
    # низ: «медовые» сталактиты (жёлтая терракота, соты, мёд на конце), корни, огоньки
    I.underside(rock=("yellow_terracotta", "calcite", "honeycomb_block"), wall="sandstone_wall", tip="honey_block",
                hang=("hanging_roots",), light="ochre_froglight", density=0.05, maxlen=6, seed=58)
    I.pebbles(12, ("honeycomb_block", "yellow_terracotta", "calcite", "moss_block"), rmin=40, rmax=64, seed=58)
