"""Остров 56 — Пиглин. Обломок Незера, вырванный порталом в небо: багровая скала из незеррака и базальта,
на ней полуразрушенный бастион пиглинов с золотой казной, бартерный круг, лавовый ров и свиные стяги."""
import math

NAME = "Бастион Златобивней"
BRIDGE = dict(deck="polished_blackstone_bricks", slab="blackstone_slab[type=bottom]", edge="gilded_blackstone",
              rail="polished_blackstone_wall", post="cracked_polished_blackstone_bricks", light="shroomlight")


def _shape(x, z):
    """Скала-клык: овал с тремя зубцами-выступами (как обломанный бивень)."""
    a = math.atan2(z, x)
    r = 27 + 4 * math.cos(3 * a + 0.6) + 2.5 * math.sin(5 * a)
    return r


def stage1_island(I):
    wob = I.noise(1, 0.08, 0.2)
    deep = I.noise(2, 0.05, 0.12)
    for x in range(-40, 41):
        for z in range(-40, 41):
            d = math.hypot(x, z)
            R = _shape(x, z) + 2 * wob(x, z)
            if d > R:
                continue
            k = d / R
            top = int(1 + 2.5 * (1 - k) + wob(x * 1.3, z) * 1.2)
            # перевёрнутый клык вниз: смещён к +x, рваный
            bot = int(-6 - 34 * (1 - k) ** 1.6 - 6 * deep(x, z) * (1 - k))
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "crimson_nylium" if wob(x * 2, z * 2) > -0.35 else "netherrack"
                elif dep < 3:
                    b = "netherrack"
                elif y < bot + 3:
                    b = "basalt[axis=y]"
                elif (x * 3 + y * 7 + z * 5) % 23 == 0:
                    b = "nether_gold_ore"
                elif (x + 2 * z - y) % 31 == 0:
                    b = "nether_quartz_ore"
                elif y < -20:
                    b = "blackstone"
                elif deep(x, y) > 0.55:
                    b = "magma_block"
                else:
                    b = "netherrack"
                I.set(x, y, z, b)
    # плоское плато бастиона в центре
    for x in range(-11, 12):
        for z in range(-11, 12):
            for y in range(1, 6):
                I.air(x, y, z)
            I.set(x, 0, z, "polished_blackstone_bricks" if (x + z) % 5 else "cracked_polished_blackstone_bricks")
    # лавовый ров вокруг бастиона (кольцо r 13..15), берега — базальт
    for x in range(-17, 18):
        for z in range(-17, 18):
            d = math.hypot(x, z)
            if 12.6 < d < 15.4 and not (abs(x) <= 1 or abs(z) <= 1):
                for y in range(-3, 6):
                    I.air(x, y, z)
                I.set(x, -3, z, "basalt[axis=y]")
                I.set(x, -2, z, "lava")
                I.set(x, -1, z, "lava")
            elif 11.6 < d <= 12.6 or 15.4 <= d < 16.4:
                I.set(x, 0, z, "polished_basalt[axis=y]")
    for x in range(-17, 18):
        for z in range(-17, 18):
            if I.get(x, -1, z) == "lava":
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    for yy in (-2, -1):
                        if not I.has(x + dx, yy, z + dz):
                            I.set(x + dx, yy, z + dz, "basalt[axis=y]")
    # лавовые жилы-трещины в нижнем клыке
    for y in range(-20, -8):
        I.set(9, y, -4, "lava") if I.has(9, y, -4) and I.has(9, y - 1, -4) else None
    for y in range(-20, -8):
        if I.get(9, y, -4) == "lava":
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if not I.has(9 + dx, y, -4 + dz):
                    I.set(9 + dx, y, -4 + dz, "blackstone")
            if not I.has(9, y - 1, -4):
                I.set(9, y - 1, -4, "blackstone")


def _tower(I, cx, cz, h, broken):
    for y in range(1, h + 1):
        for x in range(cx - 2, cx + 3):
            for z in range(cz - 2, cz + 3):
                edge = abs(x - cx) == 2 or abs(z - cz) == 2
                corner = abs(x - cx) == 2 and abs(z - cz) == 2
                if not edge:
                    continue
                if broken and y > h - 3 and (x + z + y) % 3 == 0:
                    continue
                if corner:
                    I.set(x, y, z, "polished_basalt[axis=y]")
                elif y % 4 == 0:
                    I.set(x, y, z, "gilded_blackstone")
                else:
                    I.set(x, y, z, "blackstone" if (x * y + z) % 4 else "cracked_polished_blackstone_bricks")
    # зубцы
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            if (abs(x - cx) == 2 or abs(z - cz) == 2) and (x + z) % 2 == 0 and not broken:
                I.set(x, h + 1, z, "polished_blackstone_brick_wall")


def stage2_buildings(I):
    # четыре угловые башни бастиона: две целые, две обрушенные
    _tower(I, -9, -9, 10, False)
    _tower(I, 9, 9, 8, True)
    _tower(I, 9, -9, 12, False)
    _tower(I, -9, 9, 6, True)
    # стены между башнями с проёмами-воротами на осях
    for a in range(-7, 8):
        for y in range(1, 5):
            gate = abs(a) <= 1 and y <= 3
            if gate:
                continue
            blk = "polished_blackstone_bricks" if y < 4 else "polished_blackstone_brick_slab[type=bottom]"
            if (a * 7 + y) % 9 == 0:
                blk = "cracked_polished_blackstone_bricks"
            for (x, z) in ((a, -10), (a, 10), (-10, a), (10, a)):
                if y == 4 and (x == 10 and a > 3):
                    continue  # обвал
                I.set(x, y, z, blk)
    # арки ворот: золотые перемычки
    for (x, z) in ((0, -10), (0, 10), (-10, 0), (10, 0)):
        I.set(x, 4, z, "gold_block")
    # центральный зал казны — ступенчатый зиккурат
    for lvl, r in enumerate((5, 4, 3)):
        y = 1 + lvl * 2
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                ed = abs(x) == r or abs(z) == r
                if ed:
                    I.set(x, y, z, "polished_blackstone")
                    I.set(x, y + 1, z, "blackstone" if (x + z) % 3 else "gilded_blackstone")
    # внутренности казны пустые, вход с юга
    for y in range(1, 3):
        I.air(0, y, 5)
        I.air(0, y, 4) if False else None
    I.set(0, 3, 5, "chiseled_polished_blackstone")
    # крыша зиккурата и золотой шпиль-кабан
    for x in range(-3, 4):
        for z in range(-3, 4):
            I.set(x, 7, z, "polished_blackstone_bricks")
    I.set(0, 8, 0, "gold_block"); I.set(0, 9, 0, "gold_block"); I.set(0, 10, 0, "raw_gold_block")
    I.set(1, 9, 0, "gilded_blackstone"); I.set(-1, 9, 0, "gilded_blackstone")
    I.set(0, 11, 0, "lightning_rod[facing=up]")
    # пол казны: золото кучками
    for (x, z, b) in ((-2, -2, "gold_block"), (2, -2, "raw_gold_block"), (-2, 2, "gold_block"), (2, 1, "gilded_blackstone"),
                      (-1, -3, "gold_block"), (3, 0, "raw_gold_block")):
        I.set(x, 1, z, b)
    # бартерный круг снаружи у западных ворот: каменный диск с золотыми спицами
    for x in range(-24, -15):
        for z in range(-5, 6):
            d = math.hypot(x + 20, z)
            if d <= 4.3:
                I.set(x, 1, z, "polished_blackstone" if d > 3 else "crimson_planks")
                if abs(z) == round(abs(x + 20)) or z == 0 or x == -20:
                    I.set(x, 1, z, "gold_block" if d > 1 else "lodestone")
    # казарма-навес у восточного края: багровые доски
    for x in range(16, 23):
        for z in range(-12, -5):
            I.set(x, 0, z, "crimson_planks")
            if x in (16, 22) and z in (-12, -6):
                for y in range(1, 5):
                    I.set(x, y, z, "crimson_stem[axis=y]")
            I.set(x, 5, z, "crimson_slab[type=bottom]" if (x + z) % 2 else "nether_wart_block")
    # мост-кладка через ров на осях
    for a in range(11, 18):
        for b in (-1, 0, 1):
            for (x, z) in ((a, b), (-a, b), (b, a), (b, -a)):
                I.set(x, 0, z, "polished_blackstone_bricks")
                for yy in (-1, -2):
                    if not I.has(x, yy, z) or "lava" in I.get(x, yy, z):
                        I.set(x, yy, z, "blackstone")


def stage3_decor(I):
    # свиные стяги на башнях (баннеры в цвет пиглинов)
    for (x, y, z, f) in ((-9, 8, -12, "north"), (9, 10, -12, "north"), (-12, 6, -9, "west"), (12, 9, -9, "east")):
        I.set(x, y, z, f"red_wall_banner[facing={f}]")
    # грибы и корни по нилию
    for x in range(-40, 41):
        for z in range(-40, 41):
            t = I.top(x, z)
            if t is None:
                continue
            b = I.get(x, t, z)
            if b == "crimson_nylium" and not I.has(x, t + 1, z):
                r = I.rnd.random()
                if r < 0.10:
                    I.set(x, t + 1, z, "crimson_roots")
                elif r < 0.13:
                    I.set(x, t + 1, z, "crimson_fungus")
                elif r < 0.145:
                    I.set(x, t + 1, z, "fire")
    # огромные багровые грибы-деревья вне стен
    for (cx, cz, h) in ((-22, 14, 7), (20, 17, 6), (-15, -22, 8)):
        t = I.top(cx, cz) or 1
        for y in range(t + 1, t + h + 1):
            I.set(cx, y, cz, "crimson_stem[axis=y]")
        for x in range(-3, 4):
            for z in range(-3, 4):
                if abs(x) + abs(z) <= 4:
                    I.set(cx + x, t + h, cz + z, "nether_wart_block")
                    if abs(x) + abs(z) == 4:
                        I.set(cx + x, t + h - 1, cz + z, "nether_wart_block")
                        if (x + z) % 2 == 0:
                            I.set(cx + x, t + h - 2, cz + z, "weeping_vines")
        I.set(cx, t + h + 1, cz, "shroomlight")
        I.set(cx + 1, t + h - 1, cz, "shroomlight")
    # грядки адского нароста на песке душ у казармы
    for x in range(17, 22):
        for z in (-3, -2):
            I.set(x, 0, z, "soul_sand")
            I.set(x, 1, z, f"nether_wart[age={(x % 4)}]")
    # жаровни: костры душ у ворот
    for (x, z) in ((2, -11), (-2, -11), (2, 11), (-2, 11), (11, 2), (11, -2), (-11, 2), (-11, -2)):
        I.set(x, 1, z, "soul_campfire[lit=true]" if (x + z) % 2 else "campfire[lit=true]")
    # цепи и фонари в казне
    for (x, z) in ((-2, 0), (2, 0)):
        I.set(x, 6, z, "iron_chain[axis=y]"); I.set(x, 5, z, "lantern[hanging=true]")
    # трофеи: черепа визер-скелетов на зубцах
    I.set(-11, 11, -9, "wither_skeleton_skull[rotation=4]")
    I.set(11, 13, -7, "piglin_head[rotation=12]")
    I.set(-9, 11, -11, "piglin_head[rotation=0]")
    # мишени-тренажёр арбалетчиков
    for z in (-9, -7, -5):
        I.set(22, 1, z, "target"); I.set(22, 2, z, "carved_pumpkin[facing=west]")
    # бочки и наковальни в казарме
    I.set(18, 1, -11, "smithing_table"); I.set(19, 1, -11, "chipped_anvil[facing=east]")
    I.set(20, 1, -11, "barrel[facing=up]"); I.set(21, 1, -11, "barrel[facing=up]")
    I.set(17, 1, -7, "crimson_trapdoor[facing=east,half=bottom,open=false]")
    # золотые самородки-россыпь: светящиеся рамки с золотом на стенах
    I.summon("item_frame", 0.5, 2.5, -10.03, '{Facing:2b,Item:{id:"minecraft:golden_sword",count:1},Fixed:1b}')
    I.summon("item_frame", -10.03, 2.5, 4.5, '{Facing:4b,Item:{id:"minecraft:crossbow",count:1},Fixed:1b}')
    I.summon("armor_stand", -19.5, 2, 0.5, '{ShowArms:1b,NoGravity:1b,Rotation:[90f,0f],equipment:{head:{id:"minecraft:golden_helmet",count:1},chest:{id:"minecraft:golden_chestplate",count:1},mainhand:{id:"minecraft:gold_ingot",count:1}}}')


def stage4_secrets(I):
    # 1) табличка: в глубине обрушенной башни (-9,9) — под каменной плитой провал, вниз по лестнице
    for y in range(-4, 1):
        I.air(-9, y, 9)
        I.set(-9, y, 10, "ladder[facing=north]") if False else None
    for y in range(-4, 1):
        I.set(-9, y, 8, "ladder[facing=south]") if False else None
    for y in range(-4, 0):
        I.set(-9, y, 9, "ladder[facing=north]")
    I.set(-9, 0, 9, "crimson_trapdoor[facing=north,half=top,open=false]")
    I.air(-10, -4, 9); I.air(-11, -4, 9)
    I.secret_sign(-11, -4, 9, "crimson_wall_sign[facing=east]", "Золото — честь")
    # 2) сундук: в лавовом рву за стенкой магмы — нишу видно только с мостков; лаз под мостом восточного моста
    for x in (13, 14, 15):
        I.air(x, -1, 3) if False else None
    I.air(14, -1, 2); I.air(14, -1, 3) if False else None
    I.set(14, -2, 2, "blackstone")
    I.secret_chest(14, -1, 2, "south", [("gold_ingot", 9, "Слиток бартера"), ("golden_carrot", 4), ("crying_obsidian", 2, "Слёзы портала")])
    I.set(13, -1, 2, "blackstone"); I.set(15, -1, 2, "blackstone"); I.set(14, -1, 3, "basalt[axis=y]")
    I.set(14, -1, 1, "air") if False else None
    # 3) сундук-бочка: в корнях снизу клыка — грот у вершины перевёрнутого конуса
    cx, cz = -6, -6
    yb = None
    for y in range(-48, 0):
        if I.has(cx, y, cz):
            yb = y; break
    gy = yb + 6
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            for y in range(gy, gy + 3):
                I.air(x, y, z)
            I.set(x, gy - 1, z, "blackstone")
    # спуск из грота наружу вниз: открытая сторона
    for y in range(gy, gy + 3):
        for x in range(cx + 3, cx + 12):
            I.air(x, y, cz)
    I.secret_chest(cx - 2, gy, cz - 2, "up", [("golden_apple", 1, "Дар Златобивня"), ("netherite_scrap", 1), ("music_disc_pigstep", 1)], block="barrel")
    I.set(cx, gy + 2, cz, "weeping_vines")
    # 4) секретное место: «Око над лавой» — на верхушке целой северо-восточной башни, внутрь по лестнице в стене
    for y in range(1, 13):
        I.set(9, y, -8, "ladder[facing=south]") if False else None
    for y in range(1, 13):
        I.set(10, y, -9, "ladder[facing=west]")
    I.air(11, 1, -9) if False else None
    I.secret_spot(9, 13, -9, "Око Златобивня над лавовым рвом")
    I.set(9, 12, -9, "polished_blackstone_bricks")
    for x in range(8, 11):
        for z in range(-10, -7):
            I.set(x, 12, z, "polished_blackstone_bricks") if (x, z) != (10, -9) else I.set(x, 12, z, "crimson_trapdoor[facing=west,half=top,open=false]")
    # моб: пиглин во дворе бастиона у казны
    I.mob_spawn(-6, 1, -5)


def stage5_extra(I):
    # базальтовые столбы-сталактиты под островом
    for (x, z, ln) in ((14, 10, 9), (-17, 6, 7), (5, -19, 11), (-10, -15, 8), (19, -4, 6), (-3, 20, 10)):
        y0 = None
        for y in range(-48, 3):
            if I.has(x, y, z):
                y0 = y; break
        if y0 is None:
            continue
        for y in range(y0 - ln, y0):
            I.set(x, y, z, "basalt[axis=y]")
            if y > y0 - ln + 3:
                for dx, dz in ((1, 0), (0, 1)):
                    I.set(x + dx, y, z + dz, "smooth_basalt")
        I.set(x, y0 - ln - 1, z, "magma_block")
    # обломки-спутники: кусок портала и золотой самородок
    for (cx, cy, cz, r, mat) in ((50, -6, -30, 4, "netherrack"), (-48, 4, 34, 3, "blackstone"), (30, 12, 50, 2.5, "crimson_nylium")):
        for x in range(-5, 6):
            for z in range(-5, 6):
                for y in range(-6, 2):
                    if math.sqrt(x * x + z * z + (y * 1.8 if y > 0 else y * 0.7) ** 2) <= r:
                        I.set(cx + x, cy + y, cz + z, mat if y > -2 else "basalt[axis=y]")
    # обломанная рамка портала на первом спутнике
    for y in range(2, 7):
        I.set(50, -6 + y, -32, "obsidian"); I.set(50, -6 + y, -28, "obsidian" if y < 5 else "crying_obsidian")
    I.set(50, 1, -31, "obsidian"); I.set(50, 1, -30, "crying_obsidian")
    I.set(-48, 6, 34, "gold_block"); I.set(-47, 6, 34, "raw_gold_block"); I.set(-48, 7, 34, "gilded_blackstone")
    I.set(30, 15, 50, "crimson_fungus")
    # пепельное облако из чёрного камня (плавающие частицы-«угли»)
    for i in range(40):
        a = i * 0.7
        x, z = int(math.cos(a) * (30 + i % 7)), int(math.sin(a) * (30 + i % 5))
        I.set(x, 18 + (i % 4), z, "smooth_basalt" if i % 3 else "polished_basalt[axis=y]")
    # по гайдам незер-строителей: незеррак не должен «торчать лицом» — открытые грани обрывов облицовываем
    # чернокамнем и базальтом; низ — плачущие лозы, шрумлайт в нишах, базальтовые сталактиты
    for (x, y, z), b in list(I.v.d.items()):
        if b != "netherrack":
            continue
        if any((x + a, y, z + c) not in I.v.d for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            h = (x * 7 + y * 3 + z * 11) % 10
            if h < 5:
                I.set(x, y, z, "blackstone" if h < 3 else "basalt[axis=y]")
            elif h == 5:
                I.set(x, y, z, "gilded_blackstone")
    I.underside(rock=("basalt[axis=y]", "blackstone", "netherrack"), wall="blackstone_wall", tip="weeping_vines",
                hang=("weeping_vines_plant", "weeping_vines"), light="shroomlight", density=0.06, maxlen=7, seed=56)
    I.pebbles(14, ("blackstone", "basalt[axis=y]", "magma_block", "netherrack"), rmin=40, rmax=64, seed=56)
    if not I.has(14, 0, 2):
        I.set(14, 1, 2, "polished_blackstone_slab[type=bottom]")    # козырёк над тайником
