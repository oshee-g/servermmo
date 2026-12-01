"""Остров 73 — Пчела. Остров-сота: шестиугольные ячейки-террасы разной высоты, каждая засажена своим
цветом цветов; в центре — исполинский улей из сотовых блоков, рядом гигантский подсолнух-маяк,
медовые лотки-желоба; снизу остров стекает медовой каплей-сосулькой из мёда и сот."""
import math

NAME = "Медовые Соты Цветущего Роя"
BRIDGE = dict(deck="honeycomb_block", slab="birch_slab[type=bottom]", edge="yellow_terracotta",
              rail="birch_fence", post="stripped_birch_log[axis=y]", light="ochre_froglight")

S3 = math.sqrt(3)
CELL = 6.2
# (q, r) -> (высота, цветы, почва) — каждая ячейка-сота задана вручную
CELLS = {
    (0, 0): (2, None, "honeycomb_block"),
    (1, 0): (1, "dandelion", "grass_block"), (1, -1): (3, "poppy", "grass_block"),
    (0, -1): (1, "cornflower", "grass_block"), (-1, 0): (2, "allium", "grass_block"),
    (-1, 1): (0, "oxeye_daisy", "grass_block"), (0, 1): (1, "pink_petals", "grass_block"),
    (2, -1): (0, "blue_orchid", "moss_block"), (2, 0): (2, "orange_tulip", "grass_block"),
    (2, -2): (4, "lilac", "grass_block"), (1, -2): (2, "azure_bluet", "grass_block"),
    (0, -2): (0, "lily_of_the_valley", "grass_block"), (-1, -1): (3, "red_tulip", "grass_block"),
    (-2, 0): (1, "wildflowers", "grass_block"), (-2, 1): (3, "peony", "grass_block"),
    (-2, 2): (0, "torchflower", "grass_block"), (-1, 2): (2, "white_tulip", "grass_block"),
    (0, 2): (0, "pink_tulip", "grass_block"), (1, 1): (3, "rose_bush", "grass_block"),
    (-2, -0): (1, "wildflowers", "grass_block"),
}


def _cell(x, z):
    """пиксель -> осевые координаты шестиугольника (pointy-top) + расстояние до центра ячейки"""
    q = (S3 / 3 * x - z / 3) / CELL
    r = (2 / 3 * z) / CELL
    cx, cz = q, -q - r
    rx, ry, rz = round(cx), round(r), round(cz)
    dx, dy, dz = abs(rx - cx), abs(ry - r), abs(rz - cz)
    if dx > dy and dx > dz:
        rx = -ry - rz
    elif dy > dz:
        ry = -rx - rz
    return rx, ry


def _center(q, r):
    return CELL * S3 * (q + r / 2), CELL * 1.5 * r


def stage1_island(I):
    n = I.noise(31, 0.06, 0.15)
    def info(x, z):
        c = _cell(x, z)
        return c, CELLS.get(c)
    def inside(x, z):
        return info(x, z)[1] is not None
    def top(x, z):
        c, v = info(x, z)
        return v[0]
    def bot(x, z):
        d = math.hypot(x, z)
        return round(-4 - max(0, 1 - d / 30) ** 1.4 * 40 - 2 * n(x, z))
    def layers(x, y, z, dep):
        c, v = info(x, z)
        cx, cz = _center(*c)
        # кромка ячейки — восковая рамка
        ed = math.hypot(x - cx, z - cz)
        if dep == 0:
            if ed > CELL - 1.2 and c != (0, 0):
                return "honeycomb_block" if (x + z) % 2 else "yellow_terracotta"
            return v[2]
        if y < -8 and math.hypot(x, z) < 12:
            return "honey_block" if (x * 3 + y + z * 5) % 4 else "honeycomb_block"
        if dep < 3:
            return "dirt" if v[2] == "grass_block" else "rooted_dirt"
        return ("calcite", "dripstone_block", "stone", "terracotta")[(y // 4) % 4]
    I.landmass(inside, top, bot, layers)
    I.set_biome("flower_forest", -40, -48, -40, 40, 60, 40)


def stage2_buildings(I):
    # ИСПОЛИНСКИЙ УЛЕЙ: шестиугольная башня-купол из сот и улейных блоков
    y0 = 3
    for y in range(y0, y0 + 13):
        R = 5.2 if y < y0 + 8 else 5.2 - (y - y0 - 7) * 0.9
        for x in range(-7, 8):
            for z in range(-7, 8):
                # шестиугольная форма через max-метрику
                hx = max(abs(x) * S3 / 2 + abs(z) / 2, abs(z))
                if hx <= R and hx > R - 1.1:
                    b = "honeycomb_block"
                    if (y - y0) % 4 == 0:
                        b = "stripped_birch_wood[axis=y]" if False else "birch_planks"
                    if (y - y0) % 4 == 2 and (x + z) % 3 == 0:
                        b = "beehive[facing=%s,honey_level=5]" % ("south" if z > 0 else "north")
                    I.set(x, y, z, b)
                elif hx <= R - 1.1 and y == y0:
                    I.set(x, y, z, "honey_block" if (x + z) % 2 else "honeycomb_block")
    # входы-летки на 4 сторонах
    for (x, z) in ((0, -5), (0, 5), (-4, 0), (4, 0)):
        I.clear(x, y0 + 1, z, x, y0 + 2, z)
    I.set(0, y0 + 3, -5, "birch_trapdoor[facing=north,half=top,open=false]") if False else None
    # внутри: медовый колодец (котлы с мёдом) и соты-полки
    I.set(0, y0 + 1, 0, "honey_block"); I.set(0, y0 + 2, 0, "honey_block"); I.set(0, y0 + 3, 0, "honeycomb_block")
    I.set(1, y0 + 1, 1, "cauldron"); I.set(-1, y0 + 1, 1, "cauldron")
    I.set(1, y0 + 1, -2, "bee_nest[facing=east,honey_level=3]")
    I.set(-2, y0 + 1, -1, "bee_nest[facing=west,honey_level=4]")
    for y in range(y0 + 4, y0 + 10):
        I.set(0, y, 0, "honeycomb_block" if y % 2 else "honey_block")
    I.set(0, y0 + 10, 0, "ochre_froglight")
    # МЕДОВЫЕ ЖЕЛОБА: лотки из берёзовых полублоков от улья к краям, на столбиках
    for (dx, dz) in ((1, 0), (0, 1), (-1, 0)):
        for i in range(7, 19):
            x, z = dx * i, dz * i
            t = I.top(x, z) or 0
            I.set(x, t + 3, z, "birch_slab[type=bottom]")
            if i % 4 == 3:
                for y in range(t + 1, t + 3):
                    I.set(x, y, z, "birch_fence")
            if i == 18:
                I.set(x, t + 1, z, "cauldron")
    # ГИГАНТСКИЙ ПОДСОЛНУХ-МАЯК в ячейке (2,-2)
    sx, sz = [round(v) for v in _center(2, -2)]
    t = I.top(sx, sz)
    for y in range(t + 1, t + 15):
        I.set(sx, y, sz, "green_terracotta" if y % 3 else "moss_block")
    for (dx, dy) in ((1, 5), (-1, 8), (1, 11)):
        I.set(sx + dx, t + dy, sz, "azalea_leaves"); I.set(sx + dx * 2, t + dy + 1, sz, "azalea_leaves")
    fy = t + 15
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            d = math.hypot(dx, dz)
            if d < 1.9:
                I.set(sx + dx, fy, sz + dz, "brown_terracotta")
            elif d < 2.9:
                I.set(sx + dx, fy, sz + dz, "orange_terracotta")
            elif d < 4.4 and (math.atan2(dz, dx) * 8 / math.pi) % 2 < 1.4:
                I.set(sx + dx, fy, sz + dz, "yellow_wool")
    # домик пасечника в ячейке (-2,1): берёзовый, с крышей-сотой
    hx, hz = [round(v) for v in _center(-2, 1)]
    t = I.top(hx, hz)
    I.box(hx - 3, t + 1, hz - 2, hx + 3, t + 4, hz + 2, "birch_planks")
    I.clear(hx - 2, t + 1, hz - 1, hx + 2, t + 3, hz + 1)
    for (x, z) in ((hx - 3, hz - 2), (hx + 3, hz - 2), (hx - 3, hz + 2), (hx + 3, hz + 2)):
        for y in range(t + 1, t + 5):
            I.set(x, y, z, "stripped_birch_log[axis=y]")
    for i, y in enumerate(range(t + 5, t + 8)):
        I.box(hx - 3 + i, y, hz - 2, hx + 3 - i, y, hz + 2, "yellow_terracotta" if i % 2 else "orange_terracotta")
    I.clear(hx + 3, t + 1, hz, hx + 3, t + 2, hz)
    I.set(hx + 3, t + 1, hz, "birch_door[facing=east,half=lower,hinge=left,open=false]")
    I.set(hx + 3, t + 2, hz, "birch_door[facing=east,half=upper,hinge=left,open=false]")
    I.set(hx, t + 2, hz - 2, "glass_pane[east=true,west=true]"); I.set(hx, t + 2, hz + 2, "glass_pane[east=true,west=true]")
    I.set(hx - 2, t + 1, hz - 1, "crafting_table"); I.set(hx - 2, t + 1, hz + 1, "barrel[facing=up]")
    I.set(hx - 1, t + 1, hz - 1, "honey_block"); I.set(hx, t + 1, hz + 1, "yellow_bed[facing=west,part=head]")
    I.set(hx + 1, t + 1, hz + 1, "yellow_bed[facing=west,part=foot]")
    I.set(hx - 2, t + 3, hz, "lantern[hanging=true]")


def stage3_decor(I):
    # цветы по сотам — каждая ячейка своего цвета
    for x in range(-36, 37):
        for z in range(-36, 37):
            c = _cell(x, z)
            v = CELLS.get(c)
            if not v or not v[1]:
                continue
            t = I.top(x, z)
            if t is None or I.has(x, t + 1, z) or I.get(x, t, z) not in ("grass_block", "moss_block"):
                continue
            r = I.rnd.random()
            f = v[1]
            if r < 0.55:
                if f in ("lilac", "peony", "rose_bush"):
                    if r < 0.3:
                        I.set(x, t + 1, z, f + "[half=lower]"); I.set(x, t + 2, z, f + "[half=upper]")
                elif f in ("pink_petals", "wildflowers"):
                    I.set(x, t + 1, z, f"{f}[facing=north,flower_amount={1 + int(r * 7) % 4}]")
                else:
                    I.set(x, t + 1, z, f)
            elif r < 0.62:
                I.set(x, t + 1, z, "short_grass")
    # гнёзда на коротких берёзках у краёв
    for (x, z, f) in ((-20, -12, "south"), (22, 12, "west"), (-6, 24, "north"), (14, -24, "east")):
        t = I.top(x, z)
        if t is None:
            continue
        for y in range(t + 1, t + 5):
            I.set(x, y, z, "birch_log[axis=y]")
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                for dy in (5, 6):
                    if abs(dx) + abs(dz) < (4 if dy == 5 else 2):
                        I.set(x + dx, t + dy, z + dz, "birch_leaves", keep=True)
        fx, fz = {"south": (0, 1), "west": (-1, 0), "north": (0, -1), "east": (1, 0)}[f]
        I.set(x + fx, t + 3, z + fz, f"bee_nest[facing={f},honey_level=2]")
    # свечи на восковых рамках центральной соты
    for (x, z) in ((5, 3), (-5, 3), (5, -3), (-5, -3)):
        I.set(x, 4, z, "yellow_candle[candles=3,lit=true]") if not I.has(x, 4, z) else None


def stage4_secrets(I):
    # табличка — в полости внутри стены улья пасечника? нет: в «воске» под сотой (1,1) —
    # вход через занавесь лиан на её отвесной стенке со стороны ячейки (0,1)
    cx, cz = [round(v) for v in _center(1, 1)]
    t = I.top(cx, cz)
    # прорезь в боку террасы (1,1) с юго-запада, завешенная лианами
    for k in range(0, 4):
        x, z = cx - 3 + k, cz + 3
        I.air(x, t - 1, z); I.air(x, t - 2, z)
    I.set(cx - 4, t - 2, cz + 3, "vine[east=false,north=false,south=false,up=false,west=true]") if False else None
    I.set(cx - 3, t - 1, cz + 3, "vine[east=false,north=false,south=true,up=false,west=false]") if False else None
    I.secret_sign(cx + 1, t - 1, cz + 3, "birch_wall_sign[facing=west]", "Восковой ход")
    # место 1: медовая капля изнутри — камера внутри медовой сосульки под островом,
    #  вниз ведёт лестница из люка в полу домика пасечника
    hx, hz = [round(v) for v in _center(-2, 1)]
    ht = I.top(hx - 1, hz) if False else 3
    I.set(hx - 1, ht, hz, "birch_trapdoor[facing=north,half=top,open=false]")
    for y in range(ht - 1, -14, -1):
        I.air(hx - 1, y, hz)
        I.set(hx - 1, y, hz, "ladder[facing=east]")
        I.set(hx - 2, y, hz, "honeycomb_block")
    I.set(hx - 1, ht, hz, "birch_trapdoor[facing=north,half=top,open=false]")
    for x in range(hx - 4, hx + 3):
        for z in range(hz - 3, hz + 4):
            for y in range(-17, -13):
                if math.hypot(x - hx, z - hz) < 3.3:
                    I.air(x, y, z)
    for x in range(hx - 4, hx + 3):
        for z in range(hz - 3, hz + 4):
            if math.hypot(x - hx, z - hz) < 3.3:
                I.set(x, -18, z, "honey_block")
    I.set(hx - 1, -14, hz, "ladder[facing=east]")
    I.set(hx + 2, -16, hz, "orange_stained_glass"); I.set(hx, -16, hz + 3, "orange_stained_glass")
    I.set(hx, -17, hz, "ochre_froglight")
    I.secret_spot(hx, -16, hz, "Медовая капля изнутри", holo_dy=0.5)
    # место 2: на диске гигантского подсолнуха — подъём по лианам на стебле
    sx, sz = [round(v) for v in _center(2, -2)]
    t = I.top(sx, sz - 1)
    st = I.top(sx, sz)
    for y in range(t + 1, st + 1):
        if not I.has(sx, y, sz - 1):
            I.set(sx, y, sz - 1, "vine[east=false,north=false,south=true,up=false,west=false]")
    I.secret_spot(sx, st + 1, sz, "Лепесток над цветущим роем", holo_dy=0.5)
    # моб: пчела — у летки исполинского улья, среди сот
    I.mob_spawn(0, 4, -2)


def stage5_extra(I):
    # медовые потёки по краям сосульки
    for a in range(0, 360, 30):
        x = round(14 * math.cos(math.radians(a))); z = round(14 * math.sin(math.radians(a)))
        b = min((y for y in range(-48, 20) if I.has(x, y, z)), default=None)
        if b is None:
            continue
        ln = 3 + (a // 30) % 4
        for i in range(1, ln + 1):
            I.set(x, b - i, z, "honey_block")
    # «рой» — кружащие соты-островки
    for (cx, cy, cz, r) in ((42, 6, 10, 3), (-40, 0, -24, 3.5), (10, 12, -46, 2.5), (-24, 8, 44, 3)):
        for dy in range(4):
            for x in range(-4, 5):
                for z in range(-4, 5):
                    if max(abs(x) * S3 / 2 + abs(z) / 2, abs(z)) <= r - dy * 0.7:
                        I.set(cx + x, cy - dy, cz + z, "honeycomb_block" if dy == 0 else "honey_block")
        I.set(cx, cy + 1, cz, "bee_nest[facing=south,honey_level=5]")
        I.set(cx + 1, cy + 1, cz, "yellow_candle[candles=2,lit=false]")
    # летящая пыльца — облачка жёлтого стекла
    for (x, y, z) in ((-30, 20, 6), (28, 24, -14), (4, 28, 30), (-14, 30, -30)):
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if dx * dx + dz * dz <= 9 and (dx + dz) % 2 == 0:
                    I.set(x + dx, y, z + dz, "yellow_stained_glass")
                    I.set(x + dx, y + 1, z + dz, "white_stained_glass") if abs(dx) + abs(dz) < 2 else None
