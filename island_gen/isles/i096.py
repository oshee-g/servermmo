"""Остров 96 — Радужные водопады. Шесть цветных террас-лепестков спускаются от вершины к краю, по каждой бежит
кольцевой ручей; снизу остров расслоен радугой, а с краёв свисают застеклённые водопады-трубки. Над островом —
радуга из витражного стекла."""
import math

NAME = "Радужные Каскады"
BRIDGE = dict(deck="white_glazed_terracotta", slab="smooth_quartz_slab[type=bottom]", edge="light_blue_terracotta",
              rail="light_blue_stained_glass_pane", post="white_concrete", light="pearlescent_froglight")

COLORS = ["red", "orange", "yellow", "lime", "light_blue", "purple"]
RAD = [6, 11, 16, 21, 26, 33]          # внешние радиусы террас (без лепестковой волны)
HGT = [15, 12, 9, 6, 3, 0]             # верх каждой террасы
FLOW = {"red": "poppy", "orange": "orange_tulip", "yellow": "dandelion", "lime": "lily_of_the_valley",
        "light_blue": "blue_orchid", "purple": "allium"}


def _petal(x, z):
    """Радиус, «приведённый» к лепестковой форме: шесть выпуклых лепестков."""
    a = math.atan2(z, x)
    return math.hypot(x, z) / (1.0 + 0.10 * math.cos(6 * a))


def _tier(x, z):
    r = _petal(x, z)
    for i, R in enumerate(RAD):
        if r < R:
            return i
    return None


def stage1_island(I):
    edge = I.noise(3, 0.08, 0.2)
    under = I.noise(9, 0.05, 0.14)
    I.T = {}
    for x in range(-40, 41):
        for z in range(-40, 41):
            r = _petal(x, z)
            outer = RAD[-1] + (edge(x, z) * 1.6 if abs(x) > 2 and abs(z) > 2 else 0)
            if r >= outer:
                continue
            k = _tier(x, z)
            if k is None:
                k = 5
            top = HGT[k]
            depth = (outer - r) * 1.15 + 3 + under(x, z) * 3
            if r < 9:
                depth += (9 - r) * 1.6
            bot = int(-depth)
            I.T[(x, z)] = top
            for y in range(max(bot, -46), top + 1):
                dt = top - y
                if dt == 0:
                    b = COLORS[k] + "_terracotta"
                elif dt == 1:
                    b = "white_terracotta" if (x + z) % 5 else "calcite"
                elif y >= -2:
                    b = "calcite"
                else:
                    # радужные пласты снизу острова
                    b = COLORS[(-y // 4) % 6] + "_terracotta"
                    if (x * 3 + z * 7 + y) % 23 == 0:
                        b = "smooth_quartz"
                I.set(x, y, z, b)
    # кольцевые ручьи на каждой террасе (с перемычками на осях для мостов)
    for (x, z), top in I.T.items():
        k = _tier(x, z)
        if k is None or k == 0:
            continue
        r = _petal(x, z)
        if RAD[k - 1] + 1.5 <= r < RAD[k - 1] + 2.5 and abs(x) > 2 and abs(z) > 2:
            I.set(x, top, z, "water")
            I.set(x, top - 1, z, COLORS[k] + "_concrete")
    # чаша-купальня на вершине
    I.disk(0, 15, 0, 3.2, "water")
    I.disk(0, 14, 0, 3.2, "white_concrete")
    I.disk(0, 15, 0, 4.4, "white_glazed_terracotta[facing=north]", keep=True)


def _stairs_on_axes(I):
    for sx, sz, face in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
        t = 40
        while t > 4:
            x, z = sx * t, sz * t
            ox, oz = sx * (t + 1), sz * (t + 1)
            if (x, z) in I.T and (ox, oz) in I.T and I.T[(x, z)] - I.T[(ox, oz)] > 1:
                lo, hi = I.T[(ox, oz)], I.T[(x, z)]
                for i in range(hi - lo):
                    px, pz = sx * (t - i), sz * (t - i)
                    for w in (-1, 0, 1):
                        qx, qz = px + (w if sz else 0), pz + (w if sx else 0)
                        y = lo + 1 + i
                        for yy in range(y + 1, hi + 2):
                            I.air(qx, yy, qz)
                        I.set(qx, y, qz, "quartz_stairs[facing=%s]" % face)
                        I.set(qx, y - 1, qz, "smooth_quartz")
            t -= 1


def stage2_buildings(I):
    _stairs_on_axes(I)
    # Радуга из витражного стекла над островом (дуга вдоль оси X, наклонена к северу)
    rain = ["red", "orange", "yellow", "lime", "light_blue", "blue", "purple"]
    for a10 in range(0, 181, 1):
        a = math.radians(a10)
        for i, c in enumerate(rain):
            R = 30 - i
            x = round(R * math.cos(a))
            y = round(R * math.sin(a) * 0.95) + 2
            z = -6 + round(i * 0.3)
            if y > 1 and (x, z) not in I.T or (x, z) in I.T and y > I.T[(x, z)] + 1:
                I.set(x, y, z, c + "_stained_glass")
    # Павильон над купальней: шесть колонн и купол из кварца
    for i in range(6):
        a = i * math.pi / 3 + math.pi / 6
        px, pz = round(5.3 * math.cos(a)), round(5.3 * math.sin(a))
        for y in range(16, 21):
            I.set(px, y, pz, COLORS[i] + "_concrete" if y in (16, 20) else "quartz_pillar[axis=y]")
    for y in range(21, 25):
        rr = 5.6 - (y - 21) * 1.5
        I.disk(0, y, 0, rr, "smooth_quartz", hollow=True)
        if y == 21:
            I.disk(0, y, 0, rr - 1, "white_stained_glass", keep=True)
    I.set(0, 25, 0, "beacon")
    I.set(0, 24, 0, "diamond_block")
    # Красильня на юго-восточном лепестке
    cx, cz, fy = 15, 12, HGT[3] + 1
    I.box(cx - 3, fy - 1, cz - 3, cx + 3, fy - 1, cz + 3, "white_terracotta")
    I.walls(cx - 3, fy, cz - 3, cx + 3, fy + 3, cz + 3, "birch_planks")
    for y in range(fy, fy + 4):
        for px, pz in ((cx - 3, cz - 3), (cx + 3, cz - 3), (cx - 3, cz + 3), (cx + 3, cz + 3)):
            I.set(px, y, pz, "stripped_birch_log[axis=y]")
    I.clear(cx - 2, fy, cz - 2, cx + 2, fy + 3, cz + 2)
    I.set(cx - 3, fy, cz, None); I.set(cx - 3, fy + 1, cz, None)
    for i, c in enumerate(["red", "orange", "yellow", "lime", "light_blue", "purple", "magenta"]):
        I.box(cx - 4 + i, fy + 4, cz - 4, cx - 4 + i, fy + 4, cz + 4, c + "_wool")
    I.set(cx - 3, fy + 2, cz - 1, "light_blue_stained_glass"); I.set(cx - 3, fy + 2, cz + 1, "pink_stained_glass")
    for i, dz in enumerate((-2, 0, 2)):
        I.set(cx + 2, fy, cz + dz, "water_cauldron[level=3]")
    I.set(cx, fy, cz + 2, "barrel[facing=up]"); I.set(cx - 1, fy, cz + 2, "barrel[facing=up]")
    I.set(cx, fy, cz - 2, "loom[facing=south]")
    I.set(cx + 1, fy + 3, cz, "lantern[hanging=true]")
    # мостики-радужки через ручей у северо-западного лепестка
    for i, c in enumerate(COLORS[1:], start=1):
        r = RAD[i - 1] + 2
        x, z = -round(r * 0.7), -round(r * 0.7)
        for d in (-1, 0, 1):
            I.set(x + d, HGT[i] + 1, z - d, c + "_carpet")
            I.set(x + d, HGT[i], z - d, "smooth_quartz_slab[type=top]")


def stage3_decor(I):
    # цветы своего цвета на каждой террасе
    for (x, z), top in I.T.items():
        k = _tier(x, z)
        if k is None or I.has(x, top + 1, z) or not I.get(x, top, z) or "terracotta" not in I.get(x, top, z):
            continue
        if I.rnd.random() < 0.11:
            I.set(x, top, z, "moss_block")
            I.set(x, top + 1, z, FLOW[COLORS[k]])
    # кувшинки на ручьях
    for (x, z), top in I.T.items():
        if I.get(x, top, z) == "water" and I.rnd.random() < 0.12:
            I.set(x, top + 1, z, "lily_pad")
    # «призмы»: фонари-кристаллы на каждой террасе (стекло цвета террасы + стержень)
    for k in range(1, 6):
        for j in range(3):
            a = math.radians(40 + j * 120 + k * 17)
            r = (RAD[k - 1] + RAD[k]) / 2 + 1
            x, z = round(r * math.cos(a)), round(r * math.sin(a))
            if abs(x) < 3 or abs(z) < 3 or (x, z) not in I.T or I.has(x, I.T[(x, z)] + 1, z):
                continue
            y = I.T[(x, z)] + 1
            I.set(x, y, z, "quartz_pillar[axis=y]")
            I.set(x, y + 1, z, COLORS[k] + "_stained_glass")
            I.set(x, y + 2, z, "end_rod[facing=up]")
    # брызги у купальни
    for a in range(0, 360, 45):
        x, z = round(4.4 * math.cos(math.radians(a))), round(4.4 * math.sin(math.radians(a)))
        I.set(x, 16, z, "sea_pickle[pickles=3,waterlogged=false]" if False else "white_candle[candles=3,lit=true]")


def stage4_secrets(I):
    # Табличка — в погребе красильни: люк в полу под бочками, лесенка вниз, ниша с табличкой
    cx, cz, fy = 15, 12, HGT[3] + 1
    I.set(cx - 1, fy - 1, cz + 1, "birch_trapdoor[facing=north,half=top,open=false]")
    I.box(cx - 3, fy - 5, cz - 1, cx + 1, fy - 2, cz + 3, "calcite")
    I.clear(cx - 2, fy - 4, cz, cx, fy - 2, cz + 2)
    for y in range(fy - 4, fy - 1):
        I.set(cx - 1, y, cz + 1, None)
    I.set(cx - 1, fy - 2, cz + 1, None)
    for y in range(fy - 4, fy - 1):
        I.set(cx - 1, y, cz + 2, "calcite")
        I.set(cx - 1, y, cz + 1, "ladder[facing=north]")
    I.set(cx - 2, fy - 4, cz, "purple_glazed_terracotta[facing=east]")
    I.set(cx, fy - 4, cz, "lime_glazed_terracotta[facing=west]")
    I.secret_sign(cx - 1, fy - 3, cz - 1 + 0, "birch_wall_sign[facing=south]", "краски на дне")
    I.set(cx - 1, fy - 3, cz - 2, "calcite")
    I.set(cx + 1, fy - 3, cz + 1, "orange_candle[candles=2,lit=true]") if False else None
    # Сундук — на дне купальни на вершине, под кувшинкой
    I.set(7, 14, 7, "white_concrete")
    I.secret_chest(7, 15, 7, "south,waterlogged=true", [("prismarine_crystals", 7, "Капли радуги"),
                   ("light_blue_dye", 16, "Небесная краска"), ("music_disc_otherside", 1, "Песнь водопадов")])
    I.set(7, 16, 7, "lily_pad")
    for dx, dz in ((-1, 0), (1, 0), (0, -1)):
        I.set(7 + dx, 15, 7 + dz, "white_terracotta")
    I.set(7, 17, 7, "light_blue_concrete")


def stage5_extra(I):
    # застеклённые водопады-трубки, свисающие с краёв: каждая своего цвета, кончается стеклянной каплей
    tubes = [(24, 18, "red"), (-25, 16, "orange"), (-18, -24, "yellow"), (20, -22, "lime"), (-28, 6, "purple"), (6, 30, "magenta")]
    for tx, tz, c in tubes:
        top = None
        for y in range(4, -40, -1):
            if I.has(tx, y, tz):
                top = y
                break
        if top is None:
            continue
        # трубка идёт снизу острова вниз
        bot_land = top
        while I.has(tx, bot_land - 1, tz):
            bot_land -= 1
        L = 9 + (abs(tx) + abs(tz)) % 6
        for y in range(bot_land - L, bot_land):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                I.set(tx + dx, y, tz + dz, c + "_stained_glass")
            I.set(tx, y, tz, "water")
        I.ball(tx, bot_land - L - 1, tz, 1.6, c + "_stained_glass")
        I.set(tx, bot_land - L - 1, tz, "sea_lantern")
    # облака-барашки вокруг
    for cx, cy, cz, n in ((44, -8, -20, 6), (-46, -14, 26, 7), (10, -22, 48, 5), (-30, 4, -48, 5)):
        for i in range(n):
            I.ball(cx + i * 2 - n, cy + (i % 2), cz + (i % 3) - 1, 1.8 + (i % 3) * 0.6, "white_wool", squash=0.6, keep=True)
    # островки-капли: шесть цветных
    for i, c in enumerate(COLORS):
        a = math.radians(i * 60 + 20)
        x, z = round(50 * math.cos(a)), round(50 * math.sin(a))
        y = 6 - i * 3
        for d in range(5):
            I.disk(x, y - d, z, 3.3 - d * 0.7, c + "_terracotta")
        I.disk(x, y, z, 2.3, c + "_concrete")
        I.set(x, y + 1, z, "moss_block") if False else I.set(x, y + 1, z, c + "_stained_glass")
        I.set(x, y + 2, z, "end_rod[facing=up]")
