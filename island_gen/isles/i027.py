"""Остров 27 — Аксолотль. Туфовый купол-пещера, внутри — пышная пещерная купель с глиняным дном, лозами светоягод
и большими каплелистами, где резвятся аксолотли; снаружи — хижина смотрителя с вёдрами-питомниками, сушилки сачков,
капельниковые сосульки под островом."""
import math

NAME = "Купель Розовых Жабр"
BRIDGE = dict(deck="polished_deepslate", slab="cobbled_deepslate_slab[type=bottom]", edge="tuff_bricks",
              rail="deepslate_tile_wall", post="chiseled_deepslate", light="verdant_froglight")

SURF = {}
DOME_R, CAV_R, CAV_H, CAV_Y = 13.0, 10.5, 9.0, 1


def _cav(x, y, z):
    return (x * x + z * z) / CAV_R ** 2 + ((y - CAV_Y) / CAV_H) ** 2 < 1


def stage1_island(I):
    I.set_biome("lush_caves")
    e1, e2 = I.noise(3, 0.04, 0.1), I.noise(4, 0.1, 0.22)
    for x in range(-36, 37):
        for z in range(-36, 37):
            d = math.hypot(x * 0.92, z)
            r = 27 + 3 * e1(x, z)
            if d > r:
                continue
            top = 1 + round(1.4 * e2(x, z)) - (1 if d > r - 4 else 0)
            dd = math.hypot(x, z)
            if dd < DOME_R:
                top = max(top, round(2 + 15 * math.sqrt(1 - (dd / DOME_R) ** 2)))
            bot = round(-8 - 24 * (1 - d / r) ** 1.6 + 2 * e1(z, x))
            SURF[(x, z)] = top
            for y in range(bot, top + 1):
                dep = top - y
                if dd < DOME_R and y > 2:
                    b = "calcite" if (y + round(math.atan2(z, x) * 4)) % 5 == 0 else ("tuff" if dep < 3 else "deepslate")
                elif dep == 0:
                    b = "moss_block" if e2(x * 2, z * 2) > -0.3 else "tuff"
                elif dep < 3:
                    b = "tuff" if dep == 1 else "smooth_basalt"
                elif y < bot + 3:
                    b = "blackstone"
                else:
                    b = "deepslate"
                I.set(x, y, z, b)
    # грот
    for x in range(-11, 12):
        for z in range(-11, 12):
            for y in range(-9, 11):
                if _cav(x, y, z):
                    d = math.hypot(x, z)
                    if y <= -2:
                        I.set(x, y, z, "water" if d <= 8.5 else "polished_deepslate")
                    else:
                        I.air(x, y, z)
    # вход-туннель с юга
    for z in range(8, 19):
        for x in range(-1, 2):
            for y in range(-1, 3):
                I.air(x, y, z)
            I.set(x, -2, z, "deepslate_tiles")
    for z in range(8, 19, 2):
        I.set(-1, 3, z, "tuff_bricks"); I.set(1, 3, z, "tuff_bricks"); I.set(0, 3, z, "polished_tuff")


def _s(I, x, z):
    return SURF.get((x, z), 0)


def stage2_buildings(I):
    # хижина смотрителя аксолотлей (x 15..23, z 4..11)
    f = max(_s(I, x, z) for x in range(15, 24) for z in range(4, 12)) + 1
    for x in range(15, 24):
        for z in range(4, 12):
            for y in range(_s(I, x, z), f):
                I.set(x, y, z, "cobbled_deepslate")
            I.set(x, f, z, "polished_deepslate")
    I.walls(15, f + 1, 4, 23, f + 4, 11, "deepslate_bricks")
    for x, z in ((15, 4), (23, 4), (15, 11), (23, 11)):
        I.box(x, f + 1, z, x, f + 4, z, "deepslate_tiles")
    for x in (17, 21):
        I.set(x, f + 2, 4, "black_stained_glass"); I.set(x, f + 3, 4, "black_stained_glass")
        I.set(x, f + 2, 11, "cyan_stained_glass"); I.set(x, f + 3, 11, "black_stained_glass")
    for k in range(0, 4):
        I.walls(15 + k, f + 5 + k, 4 + k, 23 - k, f + 5 + k, 11 - k, "deepslate_tile_slab[type=bottom]" if k == 3 else "deepslate_tiles")
    I.box(18, f + 8, 7, 20, f + 8, 8, "deepslate_tile_slab[type=bottom]")
    I.box(22, f + 5, 10, 22, f + 10, 10, "polished_blackstone_bricks")
    I.set(22, f + 11, 10, "polished_blackstone_brick_wall")
    I.set(15, f + 1, 7, "dark_oak_door[facing=west,half=lower,hinge=right]")
    I.set(15, f + 2, 7, "dark_oak_door[facing=west,half=upper,hinge=right]")
    I.box(15, f + 1, 8, 15, f + 2, 8, "deepslate_bricks")
    I.set(17, f + 1, 10, "brewing_stand"); I.set(18, f + 1, 10, "water_cauldron[level=3]")
    I.set(19, f + 1, 10, "cauldron"); I.set(22, f + 1, 9, "lectern[facing=west]")
    I.set(22, f + 1, 5, "cartography_table"); I.set(21, f + 1, 5, "barrel[facing=up]")
    I.set(16, f + 1, 5, "chiseled_bookshelf[facing=east]"); I.set(16, f + 2, 5, "chiseled_bookshelf[facing=east]")
    I.box(18, f + 1, 6, 20, f + 1, 8, "black_carpet")
    I.set(19, f + 4, 7, "verdant_froglight")
    for item, z in zip(("axolotl_bucket", "tropical_fish_bucket", "clay_ball"), (6, 8, 10)):
        I.summon("glow_item_frame", 22.97, f + 2.5, z + 0.5,
                 f'{{Facing:4b,Item:{{id:"minecraft:{item}",count:1}}}}')
    I.summon("item_frame", 16.03, f + 3.5, 8.5, '{Facing:5b,Item:{id:"minecraft:bucket",count:1}}')
    # причал внутри грота
    for z in range(-9, -4):
        I.set(0, -1, z, "dark_oak_planks"); I.set(1, -1, z, "dark_oak_slab[type=bottom]")
    I.set(0, 0, -5, "dark_oak_fence"); I.set(0, 1, -5, "lantern")
    I.set(1, 0, -9, "dark_oak_fence")
    # ступени из туннеля к карнизу
    I.set(0, -1, 9, "deepslate_tile_slab[type=bottom]")
    # сушилки сачков и вёдер (запад)
    for zz in (-8, -2, 4):
        g = max(_s(I, x, zz) for x in range(-24, -15))
        for x in (-24, -16):
            I.box(x, _s(I, x, zz) + 1, zz, x, g + 3, zz, "dark_oak_fence")
        for x in range(-24, -15):
            I.set(x, g + 4, zz, "dark_oak_slab[type=bottom]")
            if x % 2 == 0 and -24 < x < -16:
                I.set(x, g + 3, zz, ("pink" if x % 4 else "cyan") + "_wall_banner[facing=south]")
    # шпиль-«маяк купели» на макушке купола
    t = _s(I, 0, 0)
    I.box(0, t + 1, 0, 0, t + 6, 0, "calcite")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        I.box(dx, t + 1, dz, dx, t + 2, dz, "polished_tuff")
        I.set(dx * 2, t + 1, dz * 2, "tuff_brick_wall")
    I.set(0, t + 7, 0, "sea_lantern"); I.set(0, t + 8, 0, "end_rod[facing=up]")

    # перила карниза вокруг купели (кроме причала и спуска)
    for x in range(-11, 12):
        for z in range(-11, 12):
            if I.get(x, -2, z) == "polished_deepslate" and not I.has(x, -1, z) and abs(x) > 1:
                if any(I.get(x + a, -2, z + b) == "water" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    I.set(x, -1, z, "deepslate_tile_wall")
    # портал туннеля: арка из туфа с мерцающей «каплей»
    g = _s(I, 0, 19)
    for x in (-2, 2):
        I.box(x, -1, 18, x, 4, 19, "tuff_bricks")
    I.box(-2, 4, 18, 2, 5, 19, "chiseled_tuff_bricks")
    I.box(-1, 3, 18, 1, 3, 19, "polished_tuff")
    I.set(0, 6, 19, "tuff_brick_wall")
    # беседка-ротонда смотрителей на севере (x -4..4, z -24..-18)
    cx, cz = -8, -20
    g = max(_s(I, cx + a, cz + b) for a in range(-3, 4) for b in range(-3, 4))
    I.disk(cx, g, cz, 3.4, "polished_tuff")
    for y in range(_s(I, cx, cz) - 2, g):
        I.disk(cx, y, cz, 3.4, "tuff", keep=True)
    for a in range(0, 360, 60):
        px, pz = cx + round(3 * math.cos(math.radians(a))), cz + round(3 * math.sin(math.radians(a)))
        I.box(px, g + 1, pz, px, g + 3, pz, "deepslate_brick_wall")
    I.disk(cx, g + 4, cz, 3.6, "deepslate_tile_slab[type=bottom]")
    I.disk(cx, g + 4, cz, 2.2, "deepslate_tiles")
    I.disk(cx, g + 5, cz, 1.2, "deepslate_tile_slab[type=bottom]")
    I.set(cx, g + 3, cz, "verdant_froglight")
    I.set(cx, g + 1, cz, "decorated_pot")


def stage3_decor(I):
    # свисающие светлые лозы и лишайник в гроте
    for x in range(-9, 10):
        for z in range(-9, 10):
            ys = [y for y in range(0, 12) if not I.has(x, y, z) and I.has(x, y + 1, z) and _cav(x, y, z)]
            if ys and (x * 3 + z * 7) % 6 == 0:
                y = ys[0]
                ln = 1 + (x * x + z) % 4
                for k in range(ln):
                    if y - k <= 0 or I.has(x, y - k, z):
                        break
                    last = k == ln - 1 or y - k - 1 <= 0
                    I.set(x, y - k, z, ("cave_vines[berries=true]" if (x + z) % 2 else "cave_vines") if last else "cave_vines_plant")
            elif ys and (x - z) % 7 == 0:
                I.set(x, ys[0], z, "glow_lichen[up=true]")
    # большие каплелисты у края купели — по ним аксолотли выбираются на карниз
    for a in range(0, 360, 40):
        x, z = round(8 * math.cos(math.radians(a))), round(8 * math.sin(math.radians(a)))
        if I.get(x, -2, z) == "water" and abs(x) > 1:
            yb = min(y for y in range(-9, -1) if I.get(x, y, z) == "water")
            for y in range(yb, -2):
                I.set(x, y, z, "big_dripleaf_stem[facing=north,waterlogged=true]")
            I.set(x, -2, z, "big_dripleaf[facing=north,tilt=none,waterlogged=true]")
    # морская трава и ламинарии в купели
    for x in range(-8, 9):
        for z in range(-8, 9):
            if I.get(x, -2, z) != "water":
                continue
            yb = min(y for y in range(-9, -1) if I.get(x, y, z) == "water")
            if (x * 5 + z * 3) % 7 == 0 and not (abs(x) < 2 and abs(z) < 2):
                I.set(x, yb, z, "tall_seagrass[half=lower]"); I.set(x, yb + 1, z, "tall_seagrass[half=upper]")
            elif (x + z * 4) % 11 == 0:
                for k in range(0, 4):
                    I.set(x, yb + k, z, "kelp_plant" if k < 3 else "kelp")
            elif (x * z) % 5 == 1:
                I.set(x, yb, z, "seagrass")
            I.set(x, yb - 1, z, "clay" if (x + z) % 3 else "gravel")
    # снаружи: лишайник, папоротник на мху, азалии
    for (x, z), t in SURF.items():
        b = I.get(x, t, z)
        if I.has(x, t + 1, z):
            continue
        r = I.rnd.random()
        if b == "moss_block":
            if r < 0.06:
                I.set(x, t + 1, z, "fern")
            elif r < 0.09:
                I.set(x, t + 1, z, "moss_carpet")
            elif r < 0.10:
                I.set(x, t + 1, z, "azalea")
        elif b in ("tuff", "calcite", "deepslate") and r < 0.07:
            I.set(x, t + 1, z, "glow_lichen[down=true]")
    # фонари-«жабры» вдоль тропы к туннелю и к мастерской
    for x, z in ((3, 20), (-3, 23), (13, 2), (25, -3), (-2, -20)):
        g = _s(I, x, z)
        I.set(x, g + 1, z, "polished_deepslate_wall")
        I.set(x, g + 2, z, "pink_glazed_terracotta[facing=north]")
        I.set(x + 1, g + 2, z, "pink_stained_glass_pane"); I.set(x - 1, g + 2, z, "pink_stained_glass_pane")
        I.set(x, g + 3, z, "verdant_froglight")
    # глиняные лужицы-отмели с каплелистами
    for cx, cz, r in ((-14, 15, 2.5), (8, -19, 3), (19, -12, 2)):
        for x in range(-3, 4):
            for z in range(-3, 4):
                if math.hypot(x, z) <= r and (cx + x, cz + z) in SURF:
                    I.set(cx + x, _s(I, cx + x, cz + z), cz + z, "clay" if math.hypot(x, z) < r - 1 else "moss_block")
                    if math.hypot(x, z) < r - 1 and (x + z) % 2 == 0:
                        I.set(cx + x, _s(I, cx + x, cz + z) + 1, cz + z, "small_dripleaf[facing=north,half=lower]")
                        I.set(cx + x, _s(I, cx + x, cz + z) + 2, cz + z, "small_dripleaf[facing=north,half=upper]")


def stage4_secrets(I):
    # табличка в подводной нише стенки купели
    I.air(7, -6, 0)
    I.secret_sign(7, -6, 0, "dark_oak_wall_sign[facing=west,waterlogged=true]", "розовые жабры")
    # лаз за занавесью корней с карниза: ступени вниз к тайной келье
    I.box(-10, -1, -3, -10, 0, -3, None)
    I.set(-10, 0, -3, "hanging_roots")
    for i, x in enumerate((-11, -12, -13)):
        I.box(x, -2 - i, -3, x, -1 - i, -3, None)
    I.box(-16, -5, -5, -14, -3, -1, None)
    I.set(-15, -3, -4, "glow_lichen[north=true]")
    I.secret_chest(-16, -5, -3, "east", [("axolotl_bucket", 1, "Лейка-люсик"), ("clay_ball", 12, "Глина купели"),
                                          ("glow_berries", 6), ("written_book", 1, "Дневник смотрителя")])
    I.mob_spawn(2, -4, 1)


def stage5_extra(I):
    # капельниковые сосульки под островом
    for a in range(0, 360, 30):
        rr = 8 + (a // 30) % 3 * 4
        x, z = round(rr * math.cos(math.radians(a + 7))), round(rr * math.sin(math.radians(a + 7)))
        bt = min((y for y in range(-40, 5) if I.has(x, y, z)), default=None)
        if bt is None:
            continue
        ln = 4 + (a * 7) % 6
        for k in range(1, ln + 1):
            b = "dripstone_block" if k < ln - 1 else "moss_block"
            I.set(x, bt - k, z, b)
            if k < ln // 2:
                I.set(x + 1, bt - k, z, "deepslate"); I.set(x, bt - k, z + 1, "deepslate")
        I.set(x, bt - ln - 1, z, "pointed_dripstone[vertical_direction=down,thickness=tip]")
    # глыбы-спутники с мерцанием
    for cx, cy, cz, r in ((46, -4, -18, 3.5), (-44, 6, 30, 2.5), (20, 14, 50, 3), (-30, -16, -46, 4)):
        I.ball(cx, cy, cz, r, "deepslate", squash=0.6)
        I.disk(cx, cy + 2, cz, r - 1, "moss_block")
        I.set(cx, cy + 3, cz, "glow_lichen[down=true]")
        I.line(cx, cy - 2, cz, cx + 1, cy - 2 - int(r * 2), cz, "tuff")
        I.set(cx + 1, cy - 3 - int(r * 2), cz, "sea_lantern")
    # пузыри воздуха из купели в небе
    for cx, cy, cz in ((-20, 28, -30), (34, 22, 30), (0, 34, 46)):
        I.ball(cx, cy, cz, 2, "cyan_stained_glass", hollow=True)
        I.set(cx, cy, cz, "glowstone")
    # --- доработка по гайдам о пышных пещерах ---
    # спороцветы под сводом грота (сыплют споры), пара азалиевых деревьев у кромки острова
    for (x, z) in ((3, -4), (-5, 2), (2, 6), (-3, -7)):
        top = max((y for y in range(-2, 14) if not I.has(x, y, z) and I.has(x, y + 1, z) and _cav(x, y, z)), default=None)
        if top is not None:
            I.set(x, top, z, "spore_blossom")
    for i, (x, z) in enumerate(((-18, 14), (16, -16))):
        t = _s(I, x, z)
        I.organic_tree(x, t + 1, z, "oak_log", "azalea_leaves" if i else "flowering_azalea_leaves", height=4,
                       lean=(1, -1) if i else (-1, 1), seed=270 + i, root_floor=("moss_block", "rooted_dirt"), crown=0.55)
    # низ: из «блина» — в рваный конус из сланца и туфа; снизу висят светоягоды и корни, лишайник
    I.taper(R=29, depth=40, keep=2, power=1.05, wobble=2,
            only={"deepslate", "tuff", "smooth_basalt", "blackstone", "calcite"}, seed=27)
    I.deepen(R=28, depth=36, keep=2, power=1.05, wobble=5, palette=("tuff", "deepslate", "smooth_basalt", "deepslate", "blackstone"), seed=27)
    I.underside(rock=("deepslate", "tuff", "moss_block"), wall="cobbled_deepslate_wall", tip="hanging_roots",
                hang=("cave_vines[berries=true]", "hanging_roots"), light="verdant_froglight", density=0.06, maxlen=6,
                edge_vines="vine", seed=27)
    I.pebbles(12, ("deepslate", "moss_block", "tuff", "clay"), rmin=40, rmax=62, seed=27)
