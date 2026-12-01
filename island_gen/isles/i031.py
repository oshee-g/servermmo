"""Остров 31 — Перевал Семи Дорог. Стоянка Странствующего торговца: перекрёсток караванных дорог на
четырёхлопастном плато с красными каньонными слоями, синий торговый шатёр, крытый фургон на холме,
загон для лам, лоток саженцев и лагерь торговца у костра."""
import math

NAME = "Перевал Семи Дорог"
BRIDGE = dict(deck="packed_mud", slab="mud_brick_slab[type=bottom]", edge="stripped_spruce_wood",
              rail="spruce_fence", post="spruce_log[axis=y]", light="lantern")

_BANDS = ["orange_terracotta", "terracotta", "yellow_terracotta", "red_terracotta", "terracotta",
          "brown_terracotta", "white_terracotta", "orange_terracotta", "light_gray_terracotta"]


def _rad(I, x, z):
    a = math.atan2(z, x)
    return 29 + 5 * math.cos(4 * a) + 2.5 * I._n31(x, z)


def _hill(x, z):
    # холм под фургоном (северо-восток)
    d = math.hypot(x - 15, z + 14)
    return max(0, int(6 - d * 0.75))


def stage1_island(I):
    I._n31 = I.noise(31)
    nb = I.noise(77, 0.08, 0.25)

    def inside(x, z):
        return math.hypot(x, z) <= _rad(I, x, z)

    def top(x, z):
        d, r = math.hypot(x, z), _rad(I, x, z)
        t = _hill(x, z)
        if r - d < 2.2 and abs(x) > 2 and abs(z) > 2:
            t -= 1
        return t

    def bot(x, z):
        d, r = math.hypot(x, z), _rad(I, x, z)
        return -int(5 + (r - d) * 1.05 + 4 * nb(x, z))

    def layers(x, y, z, dep):
        if dep == 0:
            return "grass_block"
        if dep < 3:
            return "coarse_dirt" if (x * 3 + z) % 7 == 0 else "dirt"
        if y < -26:
            return "smooth_red_sandstone" if (x + z) % 5 else "red_sandstone"
        return _BANDS[(-y + (1 if nb(x, z) > 0.3 else 0)) % len(_BANDS)]

    I.landmass(inside, top, bot, layers)
    # дороги: крест по осям и кольцо, как колеи от колёс
    for x in range(-34, 35):
        for z in range(-34, 35):
            d = math.hypot(x, z)
            road = abs(x) <= 1 or abs(z) <= 1 or 12.4 <= d <= 14.2
            y = I.top(x, z)
            if road and y is not None and I.get(x, y, z) == "grass_block":
                I.set(x, y, z, "dirt_path" if (x + z) % 9 else "packed_mud")
    # площадь перекрёстка
    for x in range(-4, 5):
        for z in range(-4, 5):
            if math.hypot(x, z) <= 4.4:
                I.set(x, 0, z, "mud_bricks" if (x + z) % 2 else "packed_mud")
    # овраг-ручей с запада на юг (сухой, с галькой)
    for t in range(0, 24):
        x, z = -24 + t * 0.4, 6 + t * 0.9
        for dx in (-1, 0, 1):
            xx, zz = int(x + dx), int(z)
            if I.has(xx, 0, zz) and abs(xx) > 2 and abs(zz) > 2:
                I.air(xx, 0, zz)
                I.set(xx, -1, zz, "gravel" if dx else "cobblestone")


def _tent(I):
    # синий торговый шатёр с жёлтыми полосами (северо-запад)
    x0, z0 = -15, -11
    I.box(x0 - 4, 0, z0 - 3, x0 + 4, 0, z0 + 3, "spruce_planks")
    for px, pz in ((x0 - 4, z0 - 3), (x0 + 4, z0 - 3), (x0 - 4, z0 + 3), (x0 + 4, z0 + 3), (x0, z0 - 3), (x0, z0 + 3)):
        I.box(px, 1, pz, px, 3 if (px, pz) not in ((x0, z0 - 3), (x0, z0 + 3)) else 5, pz, "stripped_spruce_log[axis=y]")
    # двускатная крыша-полотно
    for i in range(4):
        y = 4 + (3 - i) * 0 + i
        for x in range(x0 - 5, x0 + 6):
            col = "blue_wool" if x % 2 else "yellow_wool"
            I.set(x, 4 + i, z0 - 4 + i, col)
            I.set(x, 4 + i, z0 + 4 - i, col)
    for x in range(x0 - 5, x0 + 6):
        I.set(x, 8, z0, "light_blue_wool")
    # фестоны по краю
    for x in range(x0 - 5, x0 + 6, 2):
        I.set(x, 3, z0 - 4, "blue_carpet") if False else None
        I.set(x, 3, z0 + 4, "light_blue_stained_glass_pane")
    # прилавок из бочек и ящиков
    for x in range(x0 - 3, x0 + 4):
        I.set(x, 1, z0 + 2, "barrel[facing=up]" if x % 3 else "spruce_slab[type=top]")
    I.set(x0 - 2, 2, z0 + 2, "emerald_block")
    I.set(x0 + 2, 2, z0 + 2, "flower_pot")
    I.set(x0, 2, z0 + 2, "potted_cactus")
    # задняя стенка с полками товаров
    for x in range(x0 - 3, x0 + 4):
        I.set(x, 1, z0 - 3, "spruce_shelf[facing=south]" if x % 2 else "chiseled_bookshelf[facing=south]" if False else "spruce_shelf[facing=south]")
        I.set(x, 2, z0 - 3, "blue_wool" if x % 2 else "loom" if x == x0 else "blue_wool")
    I.set(x0 + 3, 1, z0 - 1, "cartography_table")
    I.set(x0 - 3, 1, z0 - 1, "brewing_stand")
    I.set(x0 - 3, 1, z0, "lime_carpet")
    I.set(x0 - 2, 1, z0, "lime_carpet")
    I.set(x0 + 1, 7, z0, "lantern[hanging=true]") if False else I.set(x0 + 1, 7, z0, "light_blue_wool")
    I.set(x0 + 1, 6, z0, "lantern[hanging=true]")


def _wagon(I):
    # крытый фургон на холме (северо-восток)
    cx, cz = 15, -14
    gy = I.top(cx, cz)
    by = gy + 2
    I.box(cx - 3, by, cz - 1, cx + 3, by, cz + 1, "spruce_planks")
    for x in (cx - 2, cx + 2):
        for z in (cz - 2, cz + 2):
            I.set(x, by - 1, z, "stripped_dark_oak_wood")
            I.set(x, by - 2 + 1, z, "stripped_dark_oak_wood")
        # колёса — диски из люков
        for dz, f in ((-2, "north"), (2, "south")):
            I.set(x, by, cz + dz, f"dark_oak_trapdoor[facing={f},open=true]")
    I.box(cx - 2, by - 1, cz, cx + 2, by - 1, cz, "dark_oak_fence")
    # дуги тента
    for x in range(cx - 3, cx + 4):
        I.set(x, by + 1, cz - 2, "white_wool"); I.set(x, by + 1, cz + 2, "white_wool")
        I.set(x, by + 2, cz - 2, "white_wool"); I.set(x, by + 2, cz + 2, "white_wool")
        I.set(x, by + 3, cz - 1, "white_wool"); I.set(x, by + 3, cz + 1, "white_wool")
        I.set(x, by + 3, cz, "light_gray_wool" if x % 2 else "white_wool")
    I.set(cx - 3, by + 1, cz, "barrel[facing=west]")
    I.set(cx - 3, by + 2, cz, "spruce_trapdoor[facing=west,open=true]") if False else None
    I.set(cx + 1, by + 1, cz, "chest[facing=west]")
    I.set(cx - 1, by + 1, cz, "white_bed[facing=east,part=foot]") if False else I.set(cx - 1, by + 1, cz, "blue_carpet")
    # оглобли
    I.line(cx + 4, by - 1, cz - 1, cx + 7, by - 2, cz - 1, "spruce_fence")
    I.line(cx + 4, by - 1, cz + 1, cx + 7, by - 2, cz + 1, "spruce_fence")
    I.set(cx + 5, by - 2, cz, "hay_block[axis=x]")


def _corral(I):
    # загон для лам (юго-восток)
    x1, z1, x2, z2 = 8, 17, 21, 26
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if x in (x1, x2) or z in (z1, z2):
                if not (z == z1 and x == 14):
                    I.set(x, 1, z, "spruce_fence" if (x + z) % 4 else "spruce_log[axis=y]")
    I.set(14, 1, z1, "spruce_fence_gate[facing=north]")
    I.box(18, 1, 23, 20, 1, 25, "hay_block[axis=x]")
    I.box(19, 2, 24, 20, 2, 25, "hay_block[axis=z]")
    I.set(10, 1, 24, "water_cauldron[level=3]"); I.set(11, 1, 24, "water_cauldron[level=2]")
    I.set(10, 1, 19, "composter")
    # навес из шерсти лам (разноцветные ковры-попоны)
    for x in range(17, 22):
        for z in range(22, 27):
            I.set(x, 4, z, ["red_wool", "lime_wool", "orange_wool"][(x + z) % 3])
    for px, pz in ((17, 22), (21, 22), (17, 26), (21, 26)):
        I.box(px, 1, pz, px, 3, pz, "spruce_log[axis=y]")


def _camp(I):
    # лагерь торговца — арена моба (юго-запад), огорожен обозными ящиками и забором
    cx, cz = -14, 14
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 5, cz + 6):
            if max(abs(x - cx), abs(z - cz)) == 5:
                if (x - cx, z - cz) == (5, 0):
                    I.set(x, 1, z, "spruce_fence_gate[facing=east]")
                elif (x + z) % 3 == 0:
                    I.set(x, 1, z, "barrel[facing=up]"); I.set(x, 2, z, "spruce_fence")
                else:
                    I.set(x, 1, z, "spruce_fence")
            elif I.get(x, 0, z) is not None:
                I.set(x, 0, z, "rooted_dirt" if (x * z) % 5 == 0 else "podzol")
    I.set(cx, 0, cz, "cobblestone")
    I.set(cx, 1, cz + 2, "campfire[lit=true,facing=north]")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        I.set(cx + dx, 0, cz + 2 + dz, "cobblestone_slab[type=top]") if False else I.set(cx + dx, 0, cz + 2 + dz, "cobblestone")
    # спальный мешок, сумки
    I.set(cx - 3, 1, cz - 2, "blue_carpet"); I.set(cx - 3, 1, cz - 1, "blue_carpet"); I.set(cx - 3, 1, cz - 3, "white_carpet")
    I.set(cx + 3, 1, cz - 3, "barrel[facing=north]"); I.set(cx + 3, 2, cz - 3, "lantern")
    I.set(cx - 3, 1, cz + 3, "decorated_pot[facing=east]")
    # шест с вымпелом торговца
    I.box(cx + 3, 1, cz + 3, cx + 3, 5, cz + 3, "stripped_spruce_log[axis=y]")
    I.set(cx + 3, 6, cz + 3, "blue_banner[rotation=4]")


def _milestone(I):
    # указательный столб в центре перекрёстка с табличками-стрелками
    I.box(0, 1, 0, 0, 1, 0, "mud_brick_wall")
    I.box(0, 2, 0, 0, 6, 0, "stripped_spruce_log[axis=y]")
    names = (("east", 1, 0, "Мост → восток"), ("west", -1, 0, "← Мост запад"), ("south", 0, 1, "Мост ↓ юг"), ("north", 0, -1, "Мост ↑ север"))
    for i, (f, dx, dz, t) in enumerate(names):
        y = 3 + i % 2 * 2
        I.set(dx, y, dz, f'spruce_wall_sign[facing={f}]{{front_text:{{messages:["","{t}","",""]}}}}')
    I.set(0, 7, 0, "lantern")


def _well(I):
    cx, cz = 7, 7
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            I.set(x, 0, z, "mud_bricks")
            if max(abs(x - cx), abs(z - cz)) == 2:
                I.set(x, 1, z, "mud_brick_wall" if (x + z) % 2 else "mud_brick_slab[type=bottom]")
    I.box(cx - 1, -4, cz - 1, cx + 1, -1, cz + 1, "mud_bricks")
    I.box(cx, -3, cz, cx, 0, cz, "water")
    I.set(cx - 1, 0, cz, "water"); I.set(cx + 1, 0, cz, "water"); I.set(cx, 0, cz - 1, "water"); I.set(cx, 0, cz + 1, "water")
    for dx, dz in ((-2, -2), (2, 2)):
        I.box(cx + dx, 2, cz + dz, cx + dx, 3, cz + dz, "spruce_fence")
    I.line(cx - 2, 4, cz - 2, cx + 2, 4, cz + 2, "spruce_slab[type=bottom]")
    I.set(cx, 3, cz, "iron_chain[axis=y]")
    I.set(cx, 2, cz, "bucket" if False else "cauldron")


def stage2_buildings(I):
    _tent(I); _wagon(I); _corral(I); _camp(I); _milestone(I); _well(I)
    # лоток саженцев (северо-запад у дороги) — ступенчатые полки с горшками
    for i, plant in enumerate(("potted_oak_sapling", "potted_cherry_sapling", "potted_jungle_sapling", "potted_acacia_sapling",
                               "potted_azalea_bush", "potted_mangrove_propagule", "potted_bamboo", "potted_fern")):
        x, z = -9 + i, -21
        I.set(x, 1, z, "spruce_planks"); I.set(x, 2, z - 1, "spruce_planks"); I.set(x, 1, z - 1, "spruce_planks")
        I.set(x, 2, z, plant)
        I.set(x, 3, z - 1, ["potted_blue_orchid", "potted_allium", "potted_red_tulip", "potted_cornflower"][i % 4])
    I.box(-10, 1, -22, -10, 4, -22, "spruce_log[axis=y]"); I.box(-1, 1, -22, -1, 4, -22, "spruce_log[axis=y]")
    I.box(-10, 5, -23, -1, 5, -20, "green_wool")


def stage3_decor(I):
    r = I.rnd
    # трава и цветы по лугу
    for x in range(-34, 35):
        for z in range(-34, 35):
            y = I.top(x, z)
            if y is None or I.get(x, y, z) != "grass_block" or I.has(x, y + 1, z):
                continue
            k = r.random()
            if k < 0.22:
                I.set(x, y + 1, z, "short_grass")
            elif k < 0.26:
                I.set(x, y + 1, z, r.choice(("dandelion", "cornflower", "oxeye_daisy", "azure_bluet")))
            elif k < 0.28:
                I.set(x, y + 1, z, "short_dry_grass")
    # дорожные фонари-«посохи»: шест, загнутая перекладина, фонарь на цепи
    for (x, z, dx, dz) in ((3, 9, -1, 0), (-3, -9, 1, 0), (9, -3, 0, 1), (-9, 3, 0, -1), (3, 20, -1, 0), (-20, -3, 0, 1)):
        y = I.top(x, z)
        I.box(x, y + 1, z, x, y + 3, z, "stripped_spruce_log[axis=y]")
        I.set(x, y + 4, z, "spruce_fence")
        I.set(x + dx, y + 4, z + dz, "spruce_fence")
        I.set(x + dx, y + 3, z + dz, "lantern[hanging=true]")
    # обозные ящики вдоль дорог
    for (x, z) in ((4, -18), (5, -18), (4, -19), (-18, 4), (-18, 5), (22, 3)):
        y = I.top(x, z)
        I.set(x, y + 1, z, "barrel[facing=north]" if (x + z) % 2 else "spruce_planks")
    I.set(4, 2, -18, "lantern")
    # колесо, потерянное у кольцевой дороги
    I.set(-11, 1, 8, "dark_oak_trapdoor[facing=north,half=bottom]")
    # костяк кактусов в горшках и пустынные кусты у загона
    for (x, z) in ((18, 12), (6, 24), (23, 8)):
        y = I.top(x, z)
        I.set(x, y, z, "sand"); I.set(x, y + 1, z, "cactus"); I.set(x, y + 2, z, "cactus_flower")
    # две акации-«зонтика», под которыми отдыхают караваны
    for (cx, cz, h) in ((-22, -2, 6), (20, 4, 5)):
        y = I.top(cx, cz)
        I.box(cx, y + 1, cz, cx, y + h - 2, cz, "acacia_log[axis=y]")
        I.line(cx, y + h - 2, cz, cx + 2, y + h, cz + 1, "acacia_log[axis=y]")
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if abs(dx) + abs(dz) <= 4:
                    I.set(cx + 2 + dx, y + h + 1, cz + 1 + dz, "acacia_leaves")
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                I.set(cx + 2 + dx, y + h + 2, cz + 1 + dz, "acacia_leaves")
    # витрина изумрудов
    I.summon("item_frame", -13.5, 2.5, -13.97, '{Facing:3b,Item:{id:"minecraft:emerald",count:1},Fixed:1b,Invisible:0b}')
    I.summon("item_frame", -16.5, 2.5, -13.97, '{Facing:3b,Item:{id:"minecraft:lead",count:1},Fixed:1b}')


def stage4_secrets(I):
    # погреб под полом шатра: люк в половицах за прилавком, лестница вниз, табличка на стене погреба
    x0, z0 = -15, -11
    I.box(x0 + 1, -4, z0 - 2, x0 + 3, -1, z0, "terracotta")
    I.clear(x0 + 2, -3, z0 - 1, x0 + 2, -1, z0 - 1)
    I.clear(x0 + 1, -3, z0 - 1, x0 + 1, -2, z0 - 1)
    I.set(x0 + 2, 0, z0 - 1, "spruce_trapdoor[facing=north,half=top]")
    I.set(x0 + 2, -1, z0 - 2, "terracotta")
    I.set(x0 + 2, -1, z0 - 1, "ladder[facing=south]") if False else None
    I.box(x0 + 2, -3, z0 - 1, x0 + 2, -1, z0 - 1, "ladder[facing=south]")
    I.set(x0 + 1, -3, z0 - 1, "barrel[facing=up]")
    I.secret_sign(x0 + 1, -2, z0 - 1, "spruce_wall_sign[facing=east]", "Тайный погреб")
    # торговец — в своём лагере у костра
    I.mob_spawn(-14, 1, 13)


def stage5_extra(I):
    # островки-спутники с потерянными грузами каравана
    def islet(cx, cy, cz, r, cap):
        for x in range(-r - 1, r + 2):
            for z in range(-r - 1, r + 2):
                d = math.hypot(x, z)
                if d <= r:
                    depth = int((r - d) * 1.6) + 1
                    for y in range(cy - depth, cy + 1):
                        I.set(cx + x, y, cz + z, cap if y == cy else ("orange_terracotta" if (y % 2) else "terracotta"))
    islet(44, -6, -30, 4, "grass_block")
    I.set(44, -5, -30, "barrel[facing=east]"); I.set(45, -5, -30, "barrel[facing=up]"); I.set(43, -5, -29, "spruce_planks")
    islet(-46, 4, 22, 3, "packed_mud")
    I.box(-46, 5, 22, -46, 7, 22, "stripped_spruce_log[axis=y]")
    I.set(-46, 8, 22, "lantern")
    islet(30, 10, 46, 3, "grass_block")
    I.set(30, 11, 46, "hay_block[axis=y]"); I.set(31, 11, 46, "hay_block[axis=x]")
    islet(-38, -12, -40, 5, "coarse_dirt")
    I.set(-38, -11, -40, "dark_oak_trapdoor[facing=north,half=bottom]"); I.set(-36, -11, -41, "decorated_pot[cracked=true,facing=south]")
    # висячие корни и каменные «сосульки» из красного песчаника под днищем
    r = I.rnd
    for i in range(70):
        a = i * 2.39996
        d = 3 + (i * 37 % 26)
        x, z = int(math.cos(a) * d), int(math.sin(a) * d)
        cols = [y for y in range(-48, 0) if I.has(x, y, z)]
        if not cols:
            continue
        yb = min(cols)
        ln = 2 + (i * 13) % 6
        for k in range(1, ln + 1):
            if i % 3 == 0:
                I.set(x, yb - k, z, "hanging_roots" if k == 1 else None) if k == 1 else None
            else:
                I.set(x, yb - k, z, "red_sandstone_wall" if k < ln else "pointed_dripstone[vertical_direction=down,thickness=tip]")
    # летящая пыль-облачка из песчаных плит под краями
    for (x, y, z) in ((0, -20, 34), (34, -18, 0), (-33, -22, -4), (5, -25, -33)):
        I.box(x - 2, y, z - 1, x + 2, y, z + 1, "smooth_sandstone_slab[type=bottom]")
    # --- доработка по гайдам о лагерях: походная кухня-навес (котлы на цепях, три костра в ряд) ---
    kx, kz = 15, 14
    kt = I.top(kx, kz) or 1
    for (a, c) in ((-3, -1), (3, -1), (-3, 2), (3, 2)):
        h = 4 if c < 0 else 3                                   # односкатный навес
        I.box(kx + a, kt + 1, kz + c, kx + a, kt + h, kz + c, "dark_oak_fence")
    for x in range(kx - 4, kx + 5):
        I.set(x, kt + 5, kz - 1, "dark_oak_slab[type=bottom]"); I.set(x, kt + 4, kz, "dark_oak_slab[type=top]")
        I.set(x, kt + 4, kz + 1, "dark_oak_slab[type=bottom]"); I.set(x, kt + 4, kz + 2, "dark_oak_slab[type=bottom]")
    for i, x in enumerate((kx - 2, kx, kx + 2)):
        I.set(x, kt + 1, kz + 1, "campfire[lit=true,signal_fire=false]")
        I.set(x, kt + 3, kz + 1, "iron_chain[axis=y]")
        I.set(x, kt + 2, kz + 1, "lantern[hanging=true]")
    for x in (kx - 2, kx + 2):
        I.set(x, kt + 3, kz, "iron_chain[axis=y]")
    I.set(kx - 4, kt + 1, kz + 3, "barrel[facing=up]"); I.set(kx + 4, kt + 1, kz + 3, "smoker[facing=north]")
    for x in range(kx - 2, kx + 3):                              # лавки-брёвна у кухни
        I.set(x, kt + 1, kz + 4, "stripped_spruce_log[axis=x]")
    # низ: срезаем терракотовый «барабан», наращиваем полосатый конус, сталактиты из песчаника
    I.taper(R=33, depth=40, keep=2, power=1.05, wobble=3,
            only={"terracotta", "orange_terracotta", "brown_terracotta", "white_terracotta", "red_terracotta",
                  "light_gray_terracotta", "yellow_terracotta"}, seed=31)
    I.deepen(R=31, depth=38, keep=2, power=1.05, wobble=5, palette=tuple(_BANDS[:5]), seed=31)
    I.underside(rock=("terracotta", "orange_terracotta", "red_sandstone"), wall="red_sandstone_wall",
                tip="pointed_dripstone[vertical_direction=down,thickness=tip]", hang=("hanging_roots",), light=None,
                density=0.05, maxlen=6, seed=31)
    I.pebbles(12, ("orange_terracotta", "red_sand", "terracotta", "coarse_dirt"), rmin=40, rmax=64, seed=31)
    I.prop_falling()
