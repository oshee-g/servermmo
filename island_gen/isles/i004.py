"""Остров 4 — Летучая мышь. «Нетопырья Звонница»: тёмная зубчатая скала в бледном лесу. На гребне стоит
заброшенная звонница с колоколом («нетопыри на колокольне»), из её подвала колодец с лестницей уходит
в чёрное нутро скалы — тёмную пещеру-гнездовье, где под сводом висят летучие мыши. По плато торчат
останцы-тор из чернокамня, растут кривые бледные дубы со свисающим мхом, у края — сторожка звонаря,
а под скалой вниз кроной растёт перевёрнутое дерево."""
import math

NAME = "Нетопырья Звонница"
BRIDGE = dict(deck="polished_deepslate", slab="polished_blackstone_slab[type=bottom]", edge="cracked_deepslate_bricks",
              rail="cobbled_deepslate_wall", post="pale_oak_log[axis=y]", light="soul_lantern[hanging=false]")

SURF = {}
TOWER = (0, -4)         # звонница на спине (центр 7x7)
CAVE = (0, -15, 1)      # центр пещеры-брюха
TORS = ((-14, 10, 9), (17, -12, 7), (22, 9, 5))   # останцы (x, z, высота)
STUMP = (-17, -14)                                # полый пень с тайником


def _s(x, z):
    return SURF.get((x, z), 0)


def stage1_island(I):
    I.set_biome("pale_garden")
    nz, nb, edge = I.noise(41, 0.06, 0.14), I.noise(42, 0.1, 0.22), I.noise(43, 0.04, 0.1)
    for x in range(-40, 41):
        for z in range(-34, 35):
            a = math.atan2(z, x)
            r = math.hypot(x / 31, z / 24) + 0.09 * edge(x, z) + 0.04 * math.sin(5 * a + 1.3)
            if r > 1:
                continue
            ridge = max(0.0, 1 - abs(z + 2 - 0.15 * x) / 14)               # косой гребень с звонницей
            top = round(2 + 4 * ridge * (1 - r) + 1.2 * nb(x, z) - (1 if r > 0.9 else 0))
            bot = max(-47, round(-4 - 40 * (1 - r) ** 1.05 + 3 * nz(x, z)))
            SURF[(x, z)] = top
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "pale_moss_block" if nb(x * 2, z * 2) > -0.2 else "podzol"
                elif dep == 1:
                    b = "coarse_dirt"
                elif y < bot + 3:
                    b = "blackstone"
                else:
                    b = ("deepslate", "tuff", "deepslate", "cobbled_deepslate", "deepslate")[(y * 3 + x + z) % 5]
                I.set(x, y, z, b)
    # останцы-тор: стопки неровных глыб чернокамня (асимметричные, разной высоты)
    for (tx, tz, h) in TORS:
        g = _s(tx, tz)
        y = g + 1
        k = 0
        while y < g + h:
            r = 2.4 - k * 0.35 + 0.5 * nb(tx + k, tz)
            ox, oz = (k % 2) * (1 if tx > 0 else -1), (k // 2) % 2
            for a in range(-3, 4):
                for c in range(-3, 4):
                    if math.hypot(a, c * 1.2) <= r:
                        for yy in (y, y + 1):
                            I.set(tx + ox + a, yy, tz + oz + c, "blackstone" if (a + c + yy) % 4 else "polished_blackstone")
            y += 2
            k += 1
    # пещера-брюхо: вырезаем только там, где снизу остаётся толща (дно не прорвётся)
    cx, cy, cz = CAVE
    orig = set(I.v.d.keys())
    for x in range(-8, 9):
        for z in range(-9, 12):
            for y in range(cy - 7, cy + 7):
                if ((x / 7.5) ** 2 + ((z - cz) / 9.5) ** 2 + ((y - cy) / 6.5) ** 2) < 1:
                    if all((x, y - k, z) in orig for k in (1, 2, 3)) and (x, y + 3, z) in orig:
                        I.air(x, y, z)
    # пол пещеры — гуано и тёмный туф
    for x in range(-8, 9):
        for z in range(-9, 12):
            for y in range(cy - 8, cy + 6):
                if I.has(x, y, z) and not I.has(x, y + 1, z) and (x, y + 1, z) in orig:
                    I.set(x, y, z, "coarse_dirt" if (x + z) % 3 else "rooted_dirt")


def stage2_buildings(I):
    tx, tz = TOWER
    g = max(_s(tx + a, tz + b) for a in range(-3, 4) for b in range(-3, 4)) + 1
    I.tower_floor = g
    # фундамент
    for a in range(-4, 5):
        for b in range(-4, 5):
            for y in range(_s(tx + a, tz + b), g):
                I.set(tx + a, y, tz + b, "cobbled_deepslate")
    I.box(tx - 3, g, tz - 3, tx + 3, g, tz + 3, "deepslate_tiles")
    # ствол башни
    I.walls(tx - 3, g + 1, tz - 3, tx + 3, g + 13, tz + 3, "deepslate_bricks")
    for a in (-3, 3):
        for b in (-3, 3):
            I.box(tx + a, g + 1, tz + b, tx + a, g + 14, tz + b, "polished_blackstone_bricks")
    # трещины и выбоины — башня заброшена
    for (a, y, b) in ((-3, 4, 1), (3, 7, -1), (1, 9, 3), (-1, 5, -3), (3, 11, 2)):
        I.set(tx + a, g + y, tz + b, "cracked_deepslate_bricks")
    I.set(tx + 3, g + 6, tz - 2, None); I.set(tx - 3, g + 8, tz + 2, None)    # дыры, куда залетают мыши
    # вход с юга (от хвоста), стрельчатый
    I.box(tx, g + 1, tz - 3, tx, g + 3, tz - 3, None)
    I.set(tx - 1, g + 3, tz - 3, "deepslate_brick_stairs[facing=east,half=top]")
    I.set(tx + 1, g + 3, tz - 3, "deepslate_brick_stairs[facing=west,half=top]")
    # звонный ярус: стрельчатые проёмы на 4 стороны
    for (a, b) in ((0, -3), (0, 3), (-3, 0), (3, 0)):
        for y in range(g + 10, g + 13):
            I.set(tx + a, y, tz + b, None)
            if a == 0:
                I.set(tx - 1, y, tz + b, None) if y < g + 12 else None
                I.set(tx + 1, y, tz + b, None) if y < g + 12 else None
            else:
                I.set(tx + a, y, tz - 1, None) if y < g + 12 else None
                I.set(tx + a, y, tz + 1, None) if y < g + 12 else None
    I.box(tx - 2, g + 9, tz - 2, tx + 2, g + 9, tz + 2, "dark_oak_planks")
    I.box(tx - 2, g + 13, tz - 2, tx + 2, g + 13, tz + 2, "dark_oak_planks")
    I.box(tx - 2, g + 12, tz, tx + 2, g + 12, tz, "stripped_dark_oak_log[axis=x]")    # балка
    I.set(tx, g + 11, tz, "bell[attachment=ceiling,facing=north]")
    # лестница на звонный ярус вдоль восточной стены
    for y in range(g + 1, g + 10):
        I.set(tx + 2, y, tz + 2, "ladder[facing=west]")
    I.set(tx + 2, g + 9, tz + 2, "ladder[facing=west]")
    # шатёр-шпиль: ступенчатый, из тёмной черепицы, чуть кривой
    for k in range(7):
        r = 4 - k * 0.55
        y = g + 14 + k
        off = 1 if k >= 4 else 0
        I.disk(tx + off, y, tz, r, "deepslate_tiles" if k % 2 == 0 else "deepslate_tile_slab[type=top]")
    I.set(tx + 1, g + 21, tz, "lightning_rod[facing=up]")
    # колодец в брюхо: из подвала башни лестница вниз до самого пола пещеры (по каменному столбу)
    cx, cy, cz = CAVE
    floor = min(y for y in range(cy - 8, cy + 6) if not I.has(0, y + 1, 1) and I.has(0, y, 1))
    I.cave_floor = floor
    for y in range(floor + 1, g):
        I.set(tx, y, tz, None)
        I.set(tx, y, tz - 1, I.get(tx, y, tz - 1) or "cobbled_deepslate")
        I.set(tx, y, tz, "ladder[facing=south]")
    # каменный столб под лестницей внутри пещеры (на нём держится лестница)
    for y in range(floor + 1, cy + 7):
        if not I.has(tx, y, tz - 1):
            I.set(tx, y, tz - 1, "cobbled_deepslate")
    I.set(tx, g, tz, "dark_oak_trapdoor[facing=south,half=top,open=false]")
    # внутри башни: верёвка колокола — цепь до самого пола, старые скамьи
    for y in range(g + 2, g + 9):
        I.set(tx - 1, y, tz + 1, "iron_chain[axis=y]")
    I.set(tx - 2, g + 1, tz - 2, "dark_oak_stairs[facing=east]")
    I.set(tx - 2, g + 1, tz - 1, "dark_oak_stairs[facing=east]")
    I.set(tx - 2, g + 1, tz + 2, "cobweb"); I.set(tx + 1, g + 8, tz - 2, "cobweb")
    I.set(tx + 1, g + 1, tz + 2, "soul_lantern[hanging=false]")

    # сторожка звонаря у головы — низкий домик со «складчатой» крышей-перепонкой
    hx, hz = (-12, -5)
    hg = max(_s(hx + a, hz + b) for a in range(-3, 4) for b in range(-2, 3)) + 1
    for a in range(-3, 4):
        for b in range(-2, 3):
            for y in range(_s(hx + a, hz + b), hg):
                I.set(hx + a, y, hz + b, "cobbled_deepslate")
    I.box(hx - 3, hg, hz - 2, hx + 3, hg, hz + 2, "pale_oak_planks")
    I.walls(hx - 3, hg + 1, hz - 2, hx + 3, hg + 3, hz + 2, "pale_oak_planks")
    for a in (-3, 3):
        for b in (-2, 2):
            I.box(hx + a, hg + 1, hz + b, hx + a, hg + 3, hz + b, "pale_oak_log[axis=y]")
    for a in range(-4, 5):                                       # крыша зубцами, как край перепонки
        h = 4 + (1 if a % 2 == 0 else 0)
        I.box(hx + a, hg + h, hz - 3, hx + a, hg + h, hz + 3, "dark_oak_slab[type=bottom]" if h == 4 else "dark_oak_planks")
    I.set(hx + 3, hg + 1, hz, "pale_oak_door[facing=east,half=lower,hinge=left]")
    I.set(hx + 3, hg + 2, hz, "pale_oak_door[facing=east,half=upper,hinge=left]")
    I.set(hx - 2, hg + 2, hz - 2, "gray_stained_glass_pane"); I.set(hx, hg + 2, hz + 2, "gray_stained_glass_pane")
    I.set(hx - 2, hg + 1, hz + 1, "composter[level=7]")                # гуано
    I.set(hx - 1, hg + 1, hz + 1, "composter[level=4]")
    I.set(hx - 2, hg + 1, hz - 1, "loom[facing=east]")
    I.set(hx + 1, hg + 3, hz, "lantern[hanging=true]")
    I.summon("item_frame", hx + 0.5, hg + 2.5, hz - 1.97, '{Facing:3b,Item:{id:"minecraft:bat_spawn_egg",count:1}}')


def stage3_decor(I):
    # бледные дубы: кривые, наклонённые от ветра, с висячим бледным мхом под каждым облачком кроны
    for i, (x, z, h) in enumerate(((-22, 2, 7), (24, 0, 6), (-26, -1, 5), (26, -1, 6), (14, -6, 5))):
        t = _s(x, z)
        tips = I.organic_tree(x, t + 1, z, "pale_oak_log", "pale_oak_leaves", height=h - 1, trunk=1,
                              lean=(1 if x > 0 else -1, -1), seed=40 + i, root_floor=("pale_moss_block", "podzol"), crown=0.5)
        for (ex, ey, ez) in tips:
            for (a, b) in ((2, 0), (-2, 1), (0, -2), (1, 2)):
                yy = ey - 1
                if I.get(ex + a, yy + 1, ez + b) == "pale_oak_leaves[persistent=true]" and not I.has(ex + a, yy, ez + b):
                    ln = 1 + (ex + ez + a) % 3
                    for k in range(ln):
                        I.set(ex + a, yy - k, ez + b, "pale_hanging_moss[tip=true]" if k == ln - 1 else "pale_hanging_moss[tip=false]")
    # трава, мох, мёртвые кусты, бледные цветы
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        b = I.get(x, t, z)
        r = I.rnd.random()
        if b == "pale_moss_block":
            if r < 0.09:
                I.set(x, t + 1, z, "pale_moss_carpet[bottom=true,east=none,north=none,south=none,west=none]")
            elif r < 0.11:
                I.set(x, t + 1, z, "closed_eyeblossom")
            elif r < 0.12:
                I.set(x, t + 1, z, "white_tulip")
        elif b == "podzol" and r < 0.08:
            I.set(x, t + 1, z, "dead_bush")
        elif b == "podzol" and r < 0.11:
            I.set(x, t + 1, z, "short_dry_grass")
    # чёрные свечи-огарки и паутина на останцах (старые молельные камни звонаря)
    for (tx, tz, h) in TORS:
        top = max(y for y in range(0, 30) if I.has(tx, y, tz))
        I.set(tx, top + 1, tz, "black_candle[candles=3,lit=false]", keep=True)
        I.set(tx + 1, _s(tx + 1, tz + 3) + 1, tz + 3, "cobweb", keep=True)
    # пещера: висячие корни, паутина, сталактиты под сводом (ни одного источника света)
    cx, cy, cz = CAVE
    for x in range(-8, 9):
        for z in range(-9, 12):
            for y in range(cy + 6, cy - 7, -1):
                if not I.has(x, y, z) and I.has(x, y + 1, z) and I.get(x, y + 1, z) != "ladder[facing=south]":
                    h = (x * 7 + z * 11) % 9
                    if h == 0:
                        I.set(x, y, z, "pointed_dripstone[vertical_direction=down,thickness=tip]")
                    elif h == 3:
                        I.set(x, y, z, "hanging_roots")
                    elif h == 6 and abs(x) > 2:
                        I.set(x, y, z, "cobweb")
                    break
        # кривые фонарные столбы-«виселицы»: стена → забор → рука-калитка → цепь → фонарь душ под колпаком-люком
    for (x, z, f) in ((-18, 0, "east"), (19, 0, "west"), (-27, -6, "east"), (27, -7, "west")):
        t = _s(x, z)
        I.set(x, t + 1, z, "cobbled_deepslate_wall"); I.set(x, t + 2, z, "dark_oak_fence"); I.set(x, t + 3, z, "dark_oak_fence")
        I.set(x, t + 4, z, "dark_oak_fence")
        dx = 1 if f == "east" else -1
        I.set(x + dx, t + 4, z, f"dark_oak_fence_gate[facing=north,open=false]")
        I.set(x + dx, t + 3, z, "iron_chain[axis=y]")
        I.set(x + dx, t + 2, z, "soul_lantern[hanging=true]")
        I.set(x + dx, t + 5, z, "dark_oak_trapdoor[facing=north,half=bottom,open=false]")


def stage4_secrets(I):
    # табличка 1: внутри полого мёртвого пня-исполина — трещина в коре затянута паутиной
    px, pz = STUMP
    g = _s(px, pz)
    for y in range(g + 1, g + 5):
        I.disk(px, y, pz, 2.4, "pale_oak_wood[axis=y]", hollow=True)
    I.disk(px, g + 5, pz, 2.4, "pale_oak_wood[axis=y]")                    # сломанная «крышка» пня
    I.set(px + 1, g + 5, pz + 1, None)                                        # дыра, через неё свет
    I.disk(px, g + 1, pz, 1.3, "rooted_dirt")
    I.set(px + 2, g + 1, pz, "cobweb"); I.set(px + 2, g + 2, pz, "cobweb")
    I.set(px, g + 4, pz, "pale_hanging_moss[tip=true]")
    I.secret_sign(px - 1, g + 2, pz, "pale_oak_wall_sign[facing=east]", "Слышу всё")
    # табличка 2: в пещере, на карнизе под самым сводом — подъём по строительным лесам за корнями
    cx, cy, cz = CAVE
    fl = I.cave_floor
    lx, lz = 5, 6
    top = max(y for y in range(fl, cy + 7) if not I.has(lx, y, lz))
    for y in range(fl + 1, top - 1):
        I.set(lx, y, lz, "scaffolding[distance=0,bottom=false,waterlogged=false]")
    I.box(lx + 1, top - 2, lz - 1, lx + 2, top - 2, lz + 1, "tuff")
    I.box(lx + 1, top - 1, lz - 1, lx + 2, top, lz + 1, None)
    I.set(lx + 2, top - 1, lz + 1, "cobweb")
    I.secret_sign(lx + 2, top - 1, lz, "pale_oak_wall_sign[facing=west]", "Вниз головой")
    # сундук: под восточным обрывом — спуск по лиане с кромки в нишу на нижней стороне скалы
    wz = 4
    wx = max(x for x in range(0, 45) if (x, wz) in SURF) - 2
    t = _s(wx, wz)
    bot = min(y for y in range(-48, t + 1) if I.has(wx, y, wz))
    ny = bot - 1
    I.box(wx - 1, ny - 2, wz - 1, wx + 1, ny - 2, wz + 1, "blackstone")
    I.box(wx - 1, ny - 1, wz - 1, wx + 1, ny, wz + 1, None)
    I.box(wx - 1, ny - 1, wz + 2, wx + 1, ny, wz + 2, "blackstone")
    for y in range(ny, t + 1):
        I.set(wx, y, wz - 2, "vine[east=false,north=false,south=true,up=false,west=false]") if not I.has(wx, y, wz - 2) else None
    I.set(wx, ny - 1, wz - 1, None)
    for xx in (wx - 2, wx + 2):                                  # бока ниши
        I.box(xx, ny - 1, wz - 1, xx, ny, wz + 2, "blackstone")
    I.secret_chest(wx + 1, ny - 1, wz + 1, "west", items=[("bat_spawn_egg", 1, "Нетопырь-подкидыш"),
                                                         ("phantom_membrane", 3, "Обрывки перепонки"),
                                                         ("echo_shard", 1, "Эхо колокола")])
    # моб: летучая мышь — на полу тёмного брюха
    mf = max(y for y in range(cy - 9, cy + 6) if I.has(2, y, 4) and not I.has(2, y + 1, 4) and not I.has(2, y + 2, 4))
    I.mob_spawn(2, mf + 1, 4)


def stage5_extra(I):
    # сталактиты из-под краёв скалы
    for side in (1, -1):
        for (ax, z) in ((10, 2), (15, -4), (21, 3), (26, -2), (33, 4)):
            x = ax * side
            bt = min((y for y in range(-48, 6) if I.has(x, y, z)), default=None)
            if bt is None:
                continue
            ln = 3 + (ax * 3) % 5
            for k in range(1, ln):
                I.set(x, bt - k, z, "dripstone_block" if k < ln - 1 else "tuff")
            I.set(x, bt - ln, z, "pointed_dripstone[vertical_direction=down,thickness=tip]")
    # перевёрнутое бледное дерево: растёт вниз кроной из-под западного края
    x, z = -24, -2
    bt = min(y for y in range(-48, 6) if I.has(x, y, z))
    I.box(x, bt - 7, z, x, bt - 1, z, "pale_oak_log[axis=y]")
    I.set(x + 1, bt - 5, z, "pale_oak_log[axis=x]"); I.set(x - 1, bt - 6, z + 1, "pale_oak_log[axis=z]")
    I.ball(x, bt - 9, z, 3.0, "pale_oak_leaves", squash=0.7)
    I.ball(x + 2, bt - 7, z, 1.8, "pale_oak_leaves", keep=True)
    I.set(x - 1, bt - 12, z, "pale_hanging_moss[tip=true]")
    # обломок старой колокольни — висит рядом с островом
    I.box(-30, -10, 30, -27, -4, 33, "deepslate_bricks")
    I.box(-29, -9, 31, -28, -5, 32, None)
    I.box(-30, -11, 30, -27, -11, 33, "cobbled_deepslate")
    I.set(-31, -8, 31, "cracked_deepslate_bricks"); I.set(-26, -6, 32, "cracked_deepslate_bricks")
    I.set(-28, -3, 31, "deepslate_tile_slab[type=bottom]"); I.set(-29, -3, 32, "deepslate_tile_slab[type=bottom]")
    for y in range(-14, -11):
        I.set(-29, y, 31, "pointed_dripstone[vertical_direction=down,thickness=tip]" if y == -14 else "tuff")
    # разъеденный низ: сланцевые сталактиты с капельниками, паутина и висячие корни, редкие огоньки душ
    I.underside(rock=("deepslate", "cobbled_deepslate", "tuff"), wall="cobbled_deepslate_wall",
                tip="pointed_dripstone[vertical_direction=down,thickness=tip]", hang=("hanging_roots", "cobweb"),
                light=None, density=0.07, maxlen=8, seed=4)
    I.pebbles(16, ("blackstone", "deepslate", "tuff", "pale_moss_block"), rmin=44, rmax=64, seed=4)
