"""Остров 10 — Чешуйница. Изъеденное книгохранилище: остров — древний каменный массив из кладки крепости,
повёрнутый квадрат с отвесными стенами и низом-перевёрнутым зиккуратом. Всю толщу насквозь проели ходы
чешуйниц — круглые тоннели, выходящие дырами на обрывы. Наверху — полуразрушенная библиотека: длинный зал
с обвалившейся крышей, стеллажи, объеденные до дыр, кафедры с раскрытыми книгами, обрывки страниц на полу,
круглая башня архива и «книжный колодец» во дворе. В сердце массива, где сходятся ходы, — гнездо из
заражённого камня. Вокруг парят обломки стеллажей и каменные глыбы, тоже проеденные насквозь."""
import math

NAME = "Изъеденное Книгохранилище"
BRIDGE = dict(deck="cracked_stone_bricks", slab="stone_brick_slab[type=bottom]", edge="chiseled_stone_bricks",
              rail="iron_bars", post="stone_bricks", light="sea_lantern")

ROT = math.radians(20)
CU, SU = math.cos(ROT), math.sin(ROT)
SURF = {}
TOWER = (-14, 11)
WELL = (12, 12)
NEST = (2, -14, -3)
WORMS = [
    # ходы чешуйниц: ломаные в толще (x, y, z)
    [(-26, -4, -6), (-14, -6, -4), (-4, -10, -3), (2, -14, -3)],
    [(24, -6, 10), (14, -9, 4), (6, -12, 0), (2, -14, -3)],
    [(4, -3, -27), (3, -8, -16), (2, -12, -8), (2, -14, -3)],
    [(-18, -16, 20), (-8, -15, 8), (2, -14, -3)],
    [(20, -18, -16), (10, -16, -10), (2, -14, -3)],
    [(-22, -12, -20), (-12, -11, -14), (-6, -13, -8)],
    [(-6, -3, 26), (-4, -6, 16), (-2, -9, 8)],
    [(26, -3, -4), (18, -2, -2), (12, -4, 2)],
]


def _s(x, z):
    return SURF.get((x, z), 0)


def _uv(x, z):
    return x * CU + z * SU, -x * SU + z * CU


def _worm_cells(pts, r=1.45):
    cells = set()
    for (a, b) in zip(pts, pts[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), abs(b[2] - a[2])) * 2) + 1
        for i in range(n + 1):
            t = i / n
            cx, cy, cz = (a[k] + (b[k] - a[k]) * t for k in range(3))
            cy += 0.8 * math.sin(t * 6 + cx * 0.3)
            for x in range(int(cx - 2), int(cx + 3)):
                for y in range(int(cy - 2), int(cy + 3)):
                    for z in range(int(cz - 2), int(cz + 3)):
                        if (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= r * r:
                            cells.add((x, y, z))
    return cells


def stage1_island(I):
    I.set_biome("old_growth_spruce_taiga")
    edge, rough = I.noise(101, 0.06, 0.16), I.noise(102, 0.1, 0.25)
    for x in range(-36, 37):
        for z in range(-36, 37):
            u, v = _uv(x, z)
            m = max(abs(u), abs(v)) + 0.9 * edge(x, z)
            # скруглённые углы квадрата
            if abs(u) > 17 and abs(v) > 17 and math.hypot(abs(u) - 17, abs(v) - 17) > 6:
                continue
            if m > 23:
                continue
            top = 1 + (1 if rough(x, z) > 0.45 else 0)
            # перевёрнутый зиккурат: каждые 4 блока вниз — уступ внутрь на 3
            depth = int(max(0.0, 23 - m) / 2) * 4 + 9
            bot = max(-46, top - depth)
            SURF[(x, z)] = top
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    b = "grass_block" if rough(x * 2, z * 2) > -0.2 else "moss_block"
                elif dep < 3:
                    b = "dirt"
                else:
                    ring = (top - y) % 4 == 0
                    h = (x * 13 + y * 7 + z * 5) % 11
                    if ring:
                        b = "chiseled_stone_bricks" if h == 0 else "polished_andesite"
                    else:
                        b = ("stone_bricks", "stone_bricks", "cracked_stone_bricks", "mossy_stone_bricks", "stone",
                             "stone_bricks", "cobblestone", "stone_bricks", "cracked_stone_bricks", "andesite", "stone_bricks")[h]
                I.set(x, y, z, b)
    # ходы чешуйниц — насквозь
    I.worm = set()
    for w in WORMS:
        for c in _worm_cells(w):
            if I.has(*c):
                I.air(*c)
                I.worm.add(c)
    # стенки ходов — заражённый камень (выглядит как обычный, но в нём живут чешуйницы)
    inf = {"stone_bricks": "infested_stone_bricks", "cracked_stone_bricks": "infested_cracked_stone_bricks",
           "mossy_stone_bricks": "infested_mossy_stone_bricks", "stone": "infested_stone",
           "cobblestone": "infested_cobblestone", "chiseled_stone_bricks": "infested_chiseled_stone_bricks"}
    for (x, y, z) in list(I.worm):
        for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + a, y + b, z + c)
            bl = I.get(*q)
            if bl in inf and (x * 3 + y + z) % 3 == 0:
                I.set(*q, inf[bl])
    # гнездо: полость, где сходятся ходы
    nx, ny, nz = NEST
    I.ball(nx, ny, nz, 4.8, None, squash=0.7)
    for x in range(nx - 6, nx + 7):
        for y in range(ny - 5, ny + 5):
            for z in range(nz - 6, nz + 7):
                d = math.dist((x, y, z), (nx, (ny + (y - ny) * 0.3), nz))
                if 4.6 < math.dist((x, (y - ny) / 0.7 + ny, z), (nx, ny, nz)) < 6 and I.has(x, y, z):
                    I.set(x, y, z, ("infested_stone", "infested_cobblestone", "infested_mossy_stone_bricks", "infested_deepslate")[(x + y * 2 + z) % 4])
    I.disk(nx, ny - 3, nz, 3.6, "gravel")
    for x in range(nx - 4, nx + 5):
        for z in range(nz - 4, nz + 5):
            if I.get(x, ny - 3, z) == "gravel" and not I.has(x, ny - 4, z):
                I.set(x, ny - 4, z, "infested_stone")


def stage2_buildings(I):
    # ---------- длинный зал библиотеки (по оси x), крыша частично обвалилась ----------
    x0, x1, z0, z1 = -11, 11, -7, 3
    g = 2
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            for y in range(_s(x, z) + 1, g):
                I.set(x, y, z, "stone_bricks")
            I.set(x, g - 1, z, "stone_bricks")
            for y in range(g, g + 12):
                I.air(x, y, z)
    I.box(x0, g, z0, x1, g, z1, "polished_andesite")
    for x in range(x0, x1 + 1):                                  # шахматный узор пола
        for z in range(z0, z1 + 1):
            if (x + z) % 2 == 0:
                I.set(x, g, z, "stone_bricks")
    I.walls(x0, g + 1, z0, x1, g + 7, z1, "stone_bricks")
    # контрфорсы и стрельчатые окна
    for x in range(x0, x1 + 1, 4):
        for z in (z0 - 1, z1 + 1):
            I.box(x, g, z, x, g + 5, z, "chiseled_stone_bricks" if x % 8 == 0 else "stone_bricks")
            I.set(x, g + 6, z, "stone_brick_stairs[facing=" + ("south" if z < z0 else "north") + "]")
        if x + 2 <= x1:
            for z in (z0, z1):
                I.box(x + 2, g + 2, z, x + 2, g + 5, z, "iron_bars")
    # торцы с розетками
    I.box(x1, g + 1, -3, x1, g + 3, -1, None)                      # вход с востока
    I.set(x1, g + 4, -2, "chiseled_stone_bricks")
    # фронтоны и остатки двускатной крыши: целая только западная половина
    for k in range(6):
        za, zb = z0 + k, z1 - k
        if za > zb:
            break
        for x in (x0, x1):
            I.box(x, g + 8 + k, za, x, g + 8 + k, zb, "stone_bricks")
        for x in range(x0, 1 + (k * 2 - 6)):
            I.set(x, g + 8 + k, za, "deepslate_tile_stairs[facing=south]")
            I.set(x, g + 8 + k, zb, "deepslate_tile_stairs[facing=north]")
    # обвалившиеся балки — торчат из стен
    for (x, y, z) in ((3, 9, -6), (5, 10, -5), (7, 8, 2), (2, 11, 1)):
        I.set(x, g + y - 2, z, "stripped_dark_oak_log[axis=z]")
    # обломки крыши на полу
    for (x, z) in ((4, -3), (6, 0), (8, -4), (5, 1)):
        I.set(x, g + 1, z, "deepslate_tile_slab[type=bottom]")
    I.set(7, g + 1, -1, "deepslate_tiles"); I.set(7, g + 2, -1, "deepslate_tile_stairs[facing=east]")
    # стеллажи рядами: многие изъедены — дыры вместо книг
    for z in (-5, -2, 1):
        for x in range(x0 + 2, x1 - 2):
            if x % 5 == 0:
                continue
            for y in range(g + 1, g + 4):
                h = (x * 7 + y * 3 + z * 11) % 9
                if h < 3:
                    continue                                  # проедено насквозь
                b = "bookshelf" if h > 4 else "chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=false,slot_5_occupied=true]"
                I.set(x, y, z, b)
    # кафедры с раскрытыми книгами в проходах
    for (x, z, f) in ((-10, -4, "east"), (-10, 0, "east"), (0, -7 + 1, "south")):
        I.set(x, g + 1, z, f"lectern[facing={f},has_book=true]")
    I.set(-9, g + 1, 2, "white_candle[candles=3,lit=false]")
    for (x, y, z) in ((-6, 5, -3), (3, 5, 0), (9, 5, -4)):
        I.set(x, g + y, z, "cobweb")
    I.set(-5, g + 7, -2, "iron_chain[axis=y]"); I.set(-5, g + 6, -2, "lantern[hanging=true]")

    # ---------- круглая башня архива ----------
    tx, tz = TOWER
    for y in range(1, 22):
        I.disk(tx, y, tz, 4.2, "stone_bricks" if y % 5 else "chiseled_stone_bricks", hollow=y > 1)
    for (y, a, b) in ((4, 4, 0), (9, 0, 4), (14, -4, 0), (19, 0, -4)):
        I.set(tx + a, y, tz + b, "iron_bars"); I.set(tx + a, y + 1, tz + b, "iron_bars")
    I.set(tx + 4, 2, tz, None); I.set(tx + 4, 3, tz, None)
    I.set(tx + 4, 2, tz, "spruce_door[facing=east,half=lower,hinge=left]")
    I.set(tx + 4, 3, tz, "spruce_door[facing=east,half=upper,hinge=left]")
    # спиральная лестница из плит вокруг центрального столба-стеллажа
    for y in range(2, 21):
        I.set(tx, y, tz, "bookshelf" if y % 3 else "chiseled_stone_bricks")
        a = (y - 2) * math.pi / 4
        for rr in (1.6, 2.6):
            I.set(round(tx + math.cos(a) * rr), y, round(tz + math.sin(a) * rr), "stone_brick_slab[type=top]")
    for y in (8, 15):
        for a in range(0, 360, 30):
            x, z = round(tx + math.cos(math.radians(a)) * 3), round(tz + math.sin(math.radians(a)) * 3)
            if not I.has(x, y, z):
                I.set(x, y, z, "bookshelf")
    I.disk(tx, 21, tz, 3.4, "spruce_planks")
    for k in range(6):                                          # конический шпиль с проломом
        I.disk(tx, 22 + k, tz, 4.6 - k * 0.8, "deepslate_tiles", hollow=k < 5)
    I.set(tx + 3, 23, tz + 1, None); I.set(tx + 2, 24, tz + 2, None)
    I.set(tx, 28, tz, "lightning_rod[facing=up]")
    I.tower = (tx, tz)


def _rampart(I):
    """Полуразрушенная крепостная стена по краю массива; на осях мостов — проломы."""
    for (x, z), t in SURF.items():
        u, v = _uv(x, z)
        m = max(abs(u), abs(v))
        if not (20.2 <= m <= 21.6) or abs(x) <= 2 or abs(z) <= 2:
            continue
        h = 2 + (x * 7 + z * 3) % 4
        if (x * 5 + z * 11) % 13 < 3:
            h = 0                                               # обвал
        for y in range(t + 1, t + 1 + h):
            I.set(x, y, z, "stone_bricks" if (x + y) % 5 else "mossy_stone_bricks")
        if h and (x + z) % 2 == 0:
            I.set(x, t + 1 + h, z, "stone_brick_wall")
    for (x, z), t in SURF.items():                              # осыпь у подножия обвалов
        u, v = _uv(x, z)
        if 18.5 < max(abs(u), abs(v)) < 20 and (x * 3 + z * 7) % 17 == 0:
            I.set(x, t + 1, z, "cobblestone_slab[type=bottom]")


def stage3_decor(I):
    _rampart(I)
    # обрывки страниц: белые и «пожелтевшие» ковры на полу зала и во дворе
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        r = I.rnd.random()
        b = I.get(x, t, z)
        if b in ("grass_block", "moss_block"):
            if r < 0.07:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.09:
                I.set(x, t + 1, z, "white_carpet")
            elif r < 0.10:
                I.set(x, t + 1, z, "fern")
            elif r < 0.105:
                I.set(x, t + 1, z, "moss_carpet")
    for x in range(-10, 11):
        for z in range(-6, 3):
            if not I.has(x, 3, z) and (x * 5 + z * 7) % 6 == 0:
                I.set(x, 3, z, "white_carpet" if (x + z) % 3 else "birch_pressure_plate")
    # ряд разбитых колонн вдоль аллеи к залу
    for i, x in enumerate(range(14, 24, 3)):
        h = (5, 2, 4, 1)[i]
        for z in (-6, 2):
            t = _s(x, z)
            I.box(x, t + 1, z, x, t + h, z, "stone_bricks" if i % 2 else "mossy_stone_bricks")
            I.set(x, t + h + 1, z, "stone_brick_slab[type=bottom]") if h > 2 else I.set(x + 1, t + 1, z, "cracked_stone_bricks")
    # ели над руинами
    for (x, z, h) in ((-20, -10, 9), (18, 16, 8), (-4, 18, 7), (20, -16, 8)):
        t = _s(x, z)
        I.conifer(x, t + 1, z, "spruce_log", "spruce_leaves", height=h + 3, trunk=2 if h >= 9 else 1, seed=100 + x - z)
    # старение зала по правилам руин: внизу и у проломов больше мха и трещин, дыры в кладке краями из плит/ступеней,
    # трава «затекает» с улицы через вход и обвал, в обвалившейся части выросло дерево
    for x in range(-11, 12):
        for z in (-7, 3):
            for y in range(3, 10):
                b0 = I.get(x, y, z)
                if b0 != "stone_bricks":
                    continue
                h = (x * 7 + y * 13 + z * 3) % 10
                low = y < 5
                if h < (4 if low else 2):
                    I.set(x, y, z, "mossy_stone_bricks" if low else "cracked_stone_bricks")
    for (x, y, z, f) in ((6, 6, -7, "south"), (-4, 7, 3, "north"), (9, 5, 3, "north")):      # «выпавший кирпич»
        I.set(x, y, z, f"stone_brick_stairs[facing={f},half=top]")
        I.set(x + 1, y, z, "stone_brick_slab[type=bottom]")
    for (x, z) in ((10, -2), (9, -3), (9, -1), (8, -2), (5, 0), (6, -1), (4, 1)):            # трава затекла внутрь
        if I.get(x, 2, z) in ("polished_andesite", "stone_bricks") and not I.has(x, 3, z):
            I.set(x, 2, z, "moss_block" if (x + z) % 2 else "grass_block")
            I.set(x, 3, z, "short_grass") if (x * z) % 3 == 0 else None
    I.organic_tree(6, 3, -3, "birch_log", "birch_leaves", height=8, lean=(1, 0), seed=1010, roots=True,
                   root_floor=("moss_block", "coarse_dirt"), crown=0.6)                  # береза, проросшая сквозь обвал
    for (x, y, z) in ((-10, 9, -6), (-10, 9, 2), (10, 9, -6)):
        I.set(x, y, z, "cobweb", keep=True)
    # лозы на стенах зала и мох на кладке обрывов
    for x in range(-11, 12, 3):
        for y in range(4, 9):
            if not I.has(x, y, -9):
                I.set(x, y, -9, "vine[east=false,north=false,south=true,up=false,west=false]") if I.has(x, y, -8) else None
    # стопки книг у колонн (как будто вынесли спасать)
    for (x, z) in ((15, -4), (16, 0), (21, -3)):
        t = _s(x, z)
        I.set(x, t + 1, z, "chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=false]")
        I.summon("item_display", x + 0.5, t + 2.2, z + 0.5,
                 '{item:{id:"minecraft:book",count:1},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.7f,0.7f,0.7f]}}')


def stage4_secrets(I):
    # табличка — в тупике хода чешуйниц, вход через дыру в восточном обрыве (по уступу зиккурата)
    w = WORMS[7]
    ex, ey, ez = w[-1]
    I.ball(ex, ey, ez, 1.8, None)
    I.set(ex - 1, ey - 2, ez, "gravel")
    I.set(ex - 2, ey - 1, ez, "stone_bricks")
    I.secret_sign(ex - 1, ey - 1, ez, "spruce_wall_sign[facing=east]", "Съели главу")
    sx, sy, sz = w[0]
    x = sx
    while not I.has(x, sy - 2, sz) and x > 10:
        x -= 1
    for k in range(4):
        I.set(x + k, sy - 2, sz, "stone_brick_slab[type=top]") if not I.has(x + k, sy - 2, sz) else None
    # сундук — на дне «книжного колодца» во дворе (стены колодца из стеллажей, лестница вниз)
    wx, wz = WELL
    t = _s(wx, wz)
    for y in range(t + 1, t + 3):
        I.disk(wx, y, wz, 2.2, "stone_bricks", hollow=True)
    I.disk(wx, t + 3, wz, 2.2, "stone_brick_slab[type=bottom]", hollow=True)
    for y in range(t - 9, t + 1):
        I.disk(wx, y, wz, 2.2, "bookshelf", hollow=True)
        I.disk(wx, y, wz, 1.2, None)
    I.disk(wx, t - 10, wz, 2.2, "mossy_stone_bricks")
    for y in range(t - 9, t + 3):
        I.set(wx, y, wz - 1, "ladder[facing=south]")
    I.set(wx - 1, t + 3, wz, "stone_bricks"); I.set(wx + 1, t + 3, wz, "stone_bricks")
    I.box(wx - 1, t + 4, wz, wx + 1, t + 4, wz, "stripped_spruce_log[axis=x]")
    I.set(wx, t + 3, wz, "iron_chain[axis=y]")
    I.set(wx, t - 9, wz + 2, None); I.set(wx, t - 8, wz + 2, None)        # ниша в стене колодца
    I.box(wx - 1, t - 9, wz + 3, wx + 1, t - 7, wz + 3, "mossy_stone_bricks")
    I.set(wx - 1, t - 9, wz + 2, "mossy_stone_bricks"); I.set(wx + 1, t - 9, wz + 2, "mossy_stone_bricks")
    I.set(wx, t - 7, wz + 2, "bookshelf")
    I.secret_chest(wx, t - 9, wz + 2, "north", items=[("book", 5, "Недоеденный том"),
                                                    ("paper", 9, "Обглоданные страницы"),
                                                    ("enchanted_book", 1, "Последняя целая книга")])
    # моб — чешуйница в гнезде, где сходятся ходы
    nx, ny, nz = NEST
    fy = max(y for y in range(ny - 6, ny + 2) if I.has(nx, y, nz) and not I.has(nx, y + 1, nz))
    I.mob_spawn(nx, fy + 1, nz)


def stage5_extra(I):
    # обломки стеллажей парят вокруг
    for (x, y, z, k) in ((40, 6, 14, 0), (-34, 10, -30, 1), (10, 16, -44, 2), (-42, -2, 26, 3)):
        I.box(x - 1, y, z, x + 1, y + 2, z, "bookshelf")
        I.box(x - 1, y - 1, z - 1, x + 1, y - 1, z + 1, "dark_oak_planks")
        I.set(x - 1 + k % 3, y + 1, z, None)
        I.set(x, y + 3, z, "white_carpet")
    # каменные глыбы, проеденные насквозь
    for (x, y, z, r) in ((-30, -10, 40, 4.0), (44, -14, -20, 3.5), (32, 14, 36, 3.0)):
        I.ball(x, y, z, r, "stone_bricks", squash=0.8)
        for k in range(-round(r) - 1, round(r) + 2):
            I.air(x + k, y, z); I.air(x + k, y + 1, z)
        I.set(x, y + round(r * 0.8), z, "moss_carpet")
    # сталактиты-«капли кладки» с нижних ступеней зиккурата
    for (x, z) in ((0, 0), (5, 5), (-5, 4), (4, -6), (-6, -5), (9, 0), (-9, 1), (0, 9)):
        bt = min((y for y in range(-48, 2) if I.has(x, y, z)), default=None)
        if bt is None:
            continue
        ln = 3 + (abs(x) + abs(z)) % 5
        for k in range(1, ln):
            if bt - k < -47:
                break
            I.set(x, bt - k, z, "cobblestone" if k < ln - 1 else "cobblestone_wall")
    # летящие листы бумаги
    for (x, y, z) in ((24, 20, 6), (-18, 24, 18), (6, 28, -22), (30, 12, -30), (-26, 18, -10)):
        I.set(x, y, z, "white_stained_glass_pane")
    # низ зиккурата: короткие «капли кладки» и корни, проросшие сквозь ступени; камешки-обломки кладки
    I.underside(rock=("stone_bricks", "cracked_stone_bricks", "mossy_stone_bricks"), wall="stone_brick_wall",
                tip="hanging_roots", hang=("hanging_roots", "vine[east=false,north=true,south=false,up=false,west=false]"),
                light=None, density=0.05, maxlen=5, seed=10)
    I.pebbles(16, ("stone_bricks", "cracked_stone_bricks", "cobblestone", "bookshelf"), rmin=38, rmax=64, seed=10)
