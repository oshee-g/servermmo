"""Остров 71 — Пиглин. Обломок Незера, вырванный порталом: чёрно-золотой бастион-торжище, где пиглины
меняют золото на диковины. Полумесяц из чернокамня вокруг лавового залива, ступенчатая крепость, грибные
багровые рощи, руины портала, висящие под островом базальтовые клыки."""
import math

NAME = "Золотой Торжок Пиглинов"
BRIDGE = dict(deck="polished_blackstone_bricks", slab="polished_blackstone_slab[type=bottom]",
              edge="gilded_blackstone", rail="blackstone_wall", post="crimson_hyphae[axis=y]", light="shroomlight")


def _shape(I):
    n1 = I.noise(1, 0.05, 0.13)
    def r_at(x, z):
        a = math.atan2(z, x)
        return 30 + 4 * math.sin(a * 3 + 0.7) + 3 * n1(x, z)
    def inside(x, z):
        d = math.hypot(x, z)
        if d > r_at(x, z):
            return False
        # лавовый залив-вырез на юго-западе (полумесяц)
        if math.hypot(x + 24, z - 22) < 11:
            return False
        return True
    return inside, r_at


def stage1_island(I):
    inside, r_at = _shape(I)
    n2 = I.noise(2, 0.08, 0.2)
    n3 = I.noise(3, 0.03, 0.09)
    def top(x, z):
        d = math.hypot(x, z) / r_at(x, z)
        h = 1.5 * n2(x, z) + (1 - d) * 3
        if math.hypot(x - 18, z + 14) < 9:   # базальтовый гребень
            h += 6 - math.hypot(x - 18, z + 14) * 0.6
        return round(h)
    def bot(x, z):
        d = math.hypot(x, z) / r_at(x, z)
        return round(-6 - (1 - d) ** 1.6 * 36 - 5 * n3(x, z))
    def layers(x, y, z, dep):
        k = (x * 7 + z * 13 + y * 5) % 23
        if dep == 0:
            if math.hypot(x - 18, z + 14) < 9:
                return "basalt[axis=y]" if k % 3 else "smooth_basalt"
            if n2(x * 1.3, z * 1.3) > 0.35:
                return "crimson_nylium"
            if n2(z, x) > 0.5:
                return "soul_soil"
            return "netherrack" if k % 4 else "blackstone"
        if dep < 4:
            return "netherrack" if k % 6 else "nether_gold_ore"
        if y < -20:
            return "basalt[axis=y]" if k % 5 else "magma_block"
        if k == 0:
            return "gilded_blackstone"
        return "blackstone" if (y // 3) % 2 else "polished_blackstone"
    I.landmass(inside, top, bot, layers)
    # лавовый залив внутри чаши на северо-западе (запертый)
    for x in range(-20, -7):
        for z in range(-20, -8):
            if math.hypot(x + 14, z + 14) < 5.5:
                t = I.top(x, z) or 0
                for y in range(-3, t + 1):
                    I.air(x, y, z)
                I.set(x, -4, z, "magma_block")
                I.set(x, -3, z, "lava")
                I.set(x, -2, z, "lava")
    for x in range(-21, -6):
        for z in range(-21, -7):
            d = math.hypot(x + 14, z + 14)
            if 5.5 <= d < 7.2:
                for y in range(-4, -1):
                    I.set(x, y, z, "blackstone")
                I.set(x, -1, z, "polished_blackstone_bricks")
    I.set_biome("crimson_forest", -40, -48, -40, 40, 60, 40)


def stage2_buildings(I):
    # ступенчатый бастион в центре: три яруса
    B, C, G = "polished_blackstone_bricks", "cracked_polished_blackstone_bricks", "gilded_blackstone"
    for x in range(-9, 10):
        for z in range(-9, 10):
            for y in range(-2, 1):
                I.set(x, y, z, "polished_blackstone")
    for lvl, (r, y0, h) in enumerate(((9, 1, 5), (6, 6, 4), (3, 10, 4))):
        for y in range(y0, y0 + h):
            for i in range(-r, r + 1):
                for (x, z) in ((i, -r), (i, r), (-r, i), (r, i)):
                    b = C if (x * 3 + y + z) % 7 == 0 else B
                    if y == y0 + h - 1 and (i % 2 == 0):
                        b = "polished_blackstone_brick_wall"
                    if (x * 5 + z * 3 + y) % 17 == 0:
                        b = G
                    I.set(x, y, z, b)
        I.box(-r + 1, y0 + h - 2, -r + 1, r - 1, y0 + h - 2, r - 1, "polished_blackstone_slab[type=top]")
        if lvl < 2:
            I.clear(-r + 1, y0 + h - 1, -r + 1, r - 1, y0 + h - 1, r - 1)
    # перекрытия этажей: пол яруса 2 и 3
    I.box(-8, 5, -8, 8, 5, 8, "polished_blackstone")
    I.box(-5, 9, -5, 5, 9, 5, "polished_blackstone")
    I.clear(-8, 1, -8, 8, 4, 8)
    I.clear(-5, 6, -5, 5, 8, 5)
    # арочные ворота по 4 сторонам (на нижнем ярусе)
    for s in (-9, 9):
        I.clear(-1, 1, s, 1, 3, s); I.clear(s, 1, -1, s, 3, 1)
        I.set(0, 3, s, "polished_blackstone_brick_wall"); I.set(s, 3, 0, "polished_blackstone_brick_wall")
        I.set(-2, 4, s, G); I.set(2, 4, s, G); I.set(s, 4, -2, G); I.set(s, 4, 2, G)
    # золотой алтарь обмена в центре
    I.box(-2, 1, -2, 2, 1, 2, "polished_blackstone_bricks")
    I.box(-1, 2, -1, 1, 2, 1, "gold_block")
    I.set(0, 3, 0, "raw_gold_block")
    for (x, z) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        I.set(x, 2, z, "iron_chain[axis=y]")
        I.set(x, 3, z, "lantern[hanging=false]")
    # винтовая лестница из ступеней по северо-восточному углу на 2-й ярус
    stairs = [(7, 1, 3, "west"), (7, 2, 2, "north"), (7, 3, 1, "north"), (7, 4, 0, "north")]
    for x, y, z, f in [(7, 1, 4, "north"), (7, 2, 3, "north"), (7, 3, 2, "north"), (7, 4, 1, "north")]:
        I.set(x, y, z, f"polished_blackstone_brick_stairs[facing={f}]")
        for yy in range(1, y):
            I.set(x, yy, z, "polished_blackstone_bricks")
    I.clear(6, 5, 0, 8, 5, 1)
    # на 2-м ярусе — лестница-трап к третьему
    for y in range(6, 10):
        I.set(4, y, -4, "ladder[facing=west]")
        I.set(5, y, -4, "polished_blackstone_bricks")
    I.air(4, 9, -4)
    # склад слитков на 2-м ярусе
    for (x, z) in ((-4, -4), (-4, -3), (-3, -4)):
        I.set(x, 6, z, "gold_block")
    I.set(-4, 7, -4, "raw_gold_block")
    for x in range(-4, 3):
        I.set(x, 6, 4, "barrel[facing=up]")
    I.set(3, 6, 4, "smithing_table")
    I.set(-4, 6, 2, "blast_furnace[facing=east]")
    # верхний ярус: трон вожака
    I.set(0, 10, 2, "gold_block")
    I.set(0, 11, 2, "polished_blackstone_stairs[facing=north]")
    I.set(-1, 10, 2, "gilded_blackstone"); I.set(1, 10, 2, "gilded_blackstone")
    I.set(0, 12, 3, "polished_blackstone_brick_wall"); I.set(0, 13, 3, "gold_block")
    # дымящие жаровни на зубцах
    for (x, z) in ((-9, -9), (9, -9), (-9, 9), (9, 9)):
        I.set(x, 6, z, "soul_campfire[lit=true]")
    # рыночные прилавки снаружи (навесы из багровых досок на хифах)
    for (cx, cz, f) in ((14, 6, "west"), (14, -4, "west"), (-4, 15, "north"), (6, 15, "north")):
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                I.set(cx + dx, 4, cz + dz, "crimson_slab[type=bottom]")
        for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            for y in range(1, 4):
                I.set(cx + dx, y, cz + dz, "crimson_hyphae[axis=y]")
        I.set(cx, 1, cz, "crimson_planks")
        I.set(cx, 2, cz, "crimson_trapdoor[facing=%s,half=bottom,open=false]" % f)
    # руины портала на базальтовом гребне
    px, pz = 19, -15
    base = (I.top(px, pz) or 4) + 1
    for i in range(4):
        I.set(px, base + i, pz - 2, "obsidian" if i != 2 else "crying_obsidian")
        I.set(px, base + i, pz + 2, "obsidian" if i < 3 else None)
    for dz in range(-2, 3):
        I.set(px, base, pz + dz, "obsidian")
    I.set(px, base + 4, pz - 2, "crying_obsidian"); I.set(px, base + 4, pz - 1, "obsidian")


def _fungus(I, x, z, h, cap):
    y0 = (I.top(x, z) or 0) + 1
    for y in range(y0, y0 + h):
        I.set(x, y, z, "crimson_stem[axis=y]")
    for dx in range(-cap, cap + 1):
        for dz in range(-cap, cap + 1):
            d = abs(dx) + abs(dz)
            if d <= cap + 1:
                I.set(x + dx, y0 + h, z + dz, "nether_wart_block", keep=True)
                if d >= cap and (dx * 3 + dz) % 2 == 0:
                    I.set(x + dx, y0 + h - 1, z + dz, "nether_wart_block", keep=True)
                    I.set(x + dx, y0 + h - 2, z + dz, "weeping_vines_plant", keep=True)
                    I.set(x + dx, y0 + h - 3, z + dz, "weeping_vines", keep=True)
    I.set(x, y0 + h + 1, z, "nether_wart_block")
    I.set(x + 1, y0 + h - 1, z, "shroomlight")


def stage3_decor(I):
    for (x, z, h, c) in ((-18, 4, 6, 2), (-12, 18, 5, 2), (8, 22, 7, 3), (22, 10, 5, 2), (-22, -4, 4, 1), (2, -22, 6, 2)):
        _fungus(I, x, z, h, c)
    # кучи золотых самородков: золото и сырое золото у ворот
    for (x, z) in ((3, 11), (-3, 11), (11, -3), (11, 3), (-11, 3)):
        y = (I.top(x, z) or 0) + 1
        I.set(x, y, z, "raw_gold_block" if (x + z) % 2 else "gold_block")
    # растительность незера
    for x in range(-34, 35):
        for z in range(-34, 35):
            t = I.top(x, z)
            if t is None or I.has(x, t + 1, z):
                continue
            b = I.get(x, t, z)
            r = I.rnd.random()
            if b == "crimson_nylium" and r < 0.22:
                I.set(x, t + 1, z, "crimson_roots" if r < 0.15 else "crimson_fungus")
            elif b == "soul_soil" and r < 0.06:
                I.set(x, t + 1, z, "soul_fire")
    # висящие цепи с фонарями на внешних углах бастиона
    for (x, z) in ((-10, -10), (10, -10), (-10, 10), (10, 10)):
        I.set(x, 4, z, "polished_blackstone_bricks")
        I.set(x, 3, z, "iron_chain[axis=y]")
        I.set(x, 2, z, "soul_lantern[hanging=true]")
    # знамёна торжища (черные с золотом) — на стенах второго яруса
    for (x, z, f) in ((0, -7, "north"), (0, 7, "south"), (-7, 0, "west"), (7, 0, "east")):
        I.set(x, 7, z, f"black_wall_banner[facing={f}]")
    I.set(0, 7, -6, "polished_blackstone_bricks"); I.set(0, 7, 6, "polished_blackstone_bricks")
    I.set(-6, 7, 0, "polished_blackstone_bricks"); I.set(6, 7, 0, "polished_blackstone_bricks")
    # кромка лавового залива — ограда из чернокаменной стены
    for a in range(0, 360, 12):
        x = round(-14 + 7.6 * math.cos(math.radians(a))); z = round(-14 + 7.6 * math.sin(math.radians(a)))
        t = I.top(x, z)
        if t is not None and not I.has(x, t + 1, z):
            I.set(x, t + 1, z, "blackstone_wall")
    # трофейная стойка с золотой бронёй у алтаря
    I.summon("armor_stand", 4.5, 1, -4.5, '{ShowArms:1b,equipment:{head:{id:"minecraft:golden_helmet",count:1},chest:{id:"minecraft:golden_chestplate",count:1},mainhand:{id:"minecraft:golden_sword",count:1}}}')
    I.set(-5, 1, 5, "chipped_anvil[facing=north]")
    I.set(5, 1, 5, "cauldron")
    I.set(-5, 1, -5, "lodestone")


def stage4_secrets(I):
    # 1) щель в базальтовом гребне под руинами портала: узкий лаз с востока, табличка в глубине
    sx, sz = 20, -11
    y = I.top(sx, sz) - 3
    for dx in (0, 1, 2):
        I.air(sx + dx, y, sz); I.air(sx + dx, y + 1, sz)
    I.set(sx, y - 1, sz, "basalt[axis=y]"); I.set(sx + 1, y - 1, sz, "basalt[axis=y]")
    I.set(sx - 1, y + 1, sz, "basalt[axis=y]")
    I.secret_sign(sx, y + 1, sz, "crimson_wall_sign[facing=east]", "Портал помнит")
    # 2) потайной шурф под прилавком менялы: люк в полу, лестница вниз, штрек на запад
    I.set(14, 1, -4, "crimson_trapdoor[facing=west,half=top,open=false]")
    I.set(15, 0, -4, "netherrack"); I.set(15, -1, -4, "netherrack"); I.set(15, -2, -4, "netherrack")
    for y in (0, -1, -2):
        I.air(14, y, -4)
        I.set(14, y, -4, "ladder[facing=west]")
    I.set(14, -3, -4, "blackstone")
    for x in (13, 12, 11):
        I.air(x, -2, -4); I.air(x, -1, -4); I.set(x, -3, -4, "blackstone")
    I.set(11, -2, -5, "nether_gold_ore"); I.set(10, -2, -4, "nether_gold_ore")
    I.secret_sign(11, -1, -4, "crimson_wall_sign[facing=east]", "Шахта менял")
    # 3) спутник-обломок на северо-востоке: к нему ведут базальтовые столбики для паркура,
    #    табличка спрятана под нависающей шляпкой островка, с внешней стороны
    for i, (x, z) in enumerate(((28, -20), (31, -22), (34, -24), (37, -26), (40, -28))):
        yy = 1 + (i % 2)
        for k in range(4):
            I.set(x, yy - k, z, "basalt[axis=y]" if k else "polished_basalt[axis=y]")
    cx, cy, cz = 44, 3, -30
    I.set(cx + 3, cy - 1, cz, "blackstone")
    I.set(cx + 3, cy - 2, cz + 1, "blackstone")
    I.secret_sign(cx + 3, cy - 1, cz + 1, "crimson_wall_sign[facing=south]", "Обломок Незера")
    # сундук: бочка под полом зала торжища, закрыта люком из багровых досок у восточной стены
    I.secret_chest(-6, -1, 6, "up", items=[("golden_carrot", 8, "Морковь бартера"),
                                          ("gilded_blackstone", 4, "Позолоченный камень бастиона"),
                                          ("piglin_head", 1, "Голова вожака менял"),
                                          ("gold_ingot", 12, "Слиток торжища")], block="barrel")
    I.set(-6, 0, 6, "crimson_trapdoor[facing=north,half=top,open=false]")
    # моб — у золотого алтаря на нижнем ярусе (стены бастиона не дают упасть)
    I.mob_spawn(4, 1, 0)


def stage5_extra(I):
    # базальтовые клыки под островом
    for (x, z, ln) in ((10, 8, 12), (-8, 12, 10), (14, -10, 14), (-6, -16, 9), (2, 4, 18), (-16, 0, 11), (20, 4, 8)):
        b = I.top(x, z, ymax=-1, ymin=-48)
        bot = min(y for y in range(-48, 20) if I.has(x, y, z))
        ln = min(ln, bot + 47)
        for i in range(ln):
            r = (1 - i / ln) * 2.2
            I.disk(x, bot - i, z, r, "basalt[axis=y]" if i % 4 else "blackstone")
        I.set(x, bot - ln, z, "magma_block")
    # островки-спутники: плавучие обломки бастиона
    for (cx, cy, cz, r) in ((44, 4, -30, 4), (-46, -6, -10, 3.5), (30, 10, 44, 3), (-30, 2, 46, 4.5)):
        for dy in range(0, 5):
            I.disk(cx, cy - dy, cz, r * (1 - dy / 5.5), "blackstone" if dy else "crimson_nylium")
        I.set(cx, cy + 1, cz, "gilded_blackstone")
        I.set(cx + 1, cy + 1, cz, "polished_blackstone_brick_wall")
        I.set(cx, cy + 2, cz, "crimson_fungus")
        I.set(cx - 1, cy + 1, cz, "crimson_roots")
    # летящие слитки-облака (полублоки золота нет — пятна из жёлтого стекла как искры)
    for (x, y, z) in ((36, 22, 0), (-38, 18, 20), (0, 26, -40), (20, 30, 30)):
        for dx in range(-3, 4):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) < 4:
                    I.set(x + dx, y, z + dz, "orange_stained_glass" if (dx + dz) % 2 else "yellow_stained_glass")
    # Бронзово-медный торговый штандарт отличает торжище от бастиона Златобивней.
    I.set(46, 7, -30, "waxed_exposed_copper")
    I.set(45, 7, -29, "yellow_concrete")
    I.set(43, 7, -29, "honeycomb_block")
    I.set(44, 7, -31, "exposed_chiseled_copper")
