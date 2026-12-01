"""Остров 91 — Обсерватория Звездочётов. Остров-полумесяц из ночного камня: на широкой части — купол
обсерватории с прорезью и медным телескопом, на рогах — армиллярная сфера и звёздная карта-пол (Большая Медведица).
Снизу — «созвездие» сталактитов со светящимися концами, вокруг — осколки-«планеты»."""
import math

NAME = "Полумесяц Звездочётов"
BRIDGE = dict(deck="polished_blackstone_bricks", slab="polished_blackstone_slab[type=bottom]",
              edge="gilded_blackstone", rail="polished_blackstone_wall", post="crying_obsidian",
              light="pearlescent_froglight")

MOON_OUT = 33          # радиус внешнего диска
BITE = (20, -4, 22)    # вырезающий диск полумесяца (cx, cz, r)


def _moon(x, z):
    if math.hypot(x, z) > MOON_OUT:
        return False
    return math.hypot(x - BITE[0], z - BITE[1]) > BITE[2]


def stage1_island(I):
    rim = I.noise(11, 0.07, 0.2)
    dip = I.noise(12, 0.03, 0.09)

    def inside(x, z):
        return _moon(x + rim(x, z) * 2.2, z)

    def top(x, z):
        return int(round(dip(x, z) * 1.3))

    def bot(x, z):
        r = math.hypot(x, z) / MOON_OUT
        return int(-6 - max(0.0, 1 - r) ** 1.6 * 34 + rim(x * 2, z * 2) * 3)

    def lay(x, y, z, d):
        if d == 0:
            return "grass_block" if (x * 7 + z * 3) % 11 else "moss_block"
        if d < 3:
            return "dirt"
        if y < -26:
            return "obsidian" if (x + y + z) % 5 == 0 else "blackstone"
        if y < -14:
            return "deepslate" if (x * y + z) % 4 else "cobbled_deepslate"
        return "tuff" if (x + z + y) % 6 else "calcite"
    I.landmass(inside, top, bot, lay)


def _dome(I, cx, cz, R):
    base = I.top(cx, cz) or 0
    I.disk(cx, base, cz, R + 1, "polished_deepslate")
    I.disk(cx, base, cz, R - 1, "black_concrete")
    # стена-барабан
    I.cyl(cx, base + 1, base + 3, cz, R, "deepslate_tiles", hollow=True)
    I.disk(cx, base + 4, cz, R, "chiseled_deepslate", hollow=True)
    # полусфера купола из тонированного стекла с золотыми «меридианами»
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            for y in range(0, R + 1):
                d = math.sqrt(x * x + y * y + z * z)
                if R - 1 < d <= R + 0.3:
                    if abs(x) <= 1 and z < R - 1 and z > -R:   # прорезь в куполе вдоль оси z
                        continue
                    ang = math.atan2(z, x)
                    mer = abs((ang * 6 / math.pi) - round(ang * 6 / math.pi)) < 0.08
                    I.set(cx + x, base + 5 + y, cz + z, "gold_block" if mer and y < R - 2 else
                          ("tinted_glass" if y % 3 else "black_stained_glass"))
    # створки прорези
    for z in range(-R + 1, R - 1):
        yy = int(math.sqrt(max(0, R * R - z * z)))
        I.set(cx - 2, base + 5 + yy, cz + z, "waxed_cut_copper")
        I.set(cx + 2, base + 5 + yy, cz + z, "waxed_cut_copper")
    # дверной проём на восток, к заливу полумесяца
    I.clear(cx + R - 1, base + 1, cz - 1, cx + R, base + 3, cz + 1)
    I.set(cx + R + 1, base, cz, "polished_deepslate")
    return base


def _telescope(I, cx, cz, base):
    # монтировка-колонна
    I.cyl(cx, base + 1, base + 2, cz, 1.2, "polished_basalt[axis=y]")
    I.set(cx, base + 3, cz, "lodestone")
    # труба телескопа — наклонная линия из меди к прорези
    for i in range(0, 11):
        x, y, z = cx, base + 4 + i * 0.75, cz + i * 0.55
        I.set(x, y, z, "waxed_copper_block" if i < 9 else "waxed_exposed_copper")
        if i < 7:
            I.set(x, y - 1, z + 1, "waxed_oxidized_cut_copper") if i % 3 == 0 else None
    I.set(cx, base + 12, cz + 6, "glass")           # объектив
    I.set(cx, base + 13, cz + 6, "lightning_rod[facing=up]")
    I.set(cx, base + 4, cz - 1, "waxed_copper_grate")  # окуляр
    # стул астронома и стол с картами
    I.set(cx - 2, base + 1, cz - 2, "dark_oak_stairs[facing=east]")
    I.set(cx + 2, base + 1, cz - 3, "cartography_table")
    I.set(cx + 3, base + 1, cz - 3, "lectern[facing=west]")
    I.set(cx + 3, base + 1, cz + 2, "bookshelf")
    I.set(cx + 3, base + 2, cz + 2, "chiseled_bookshelf[facing=west]")


def _armillary(I, cx, cy, cz, r):
    I.line(cx, cy - r - 4, cz, cx, cy - r, cz, "iron_chain[axis=y]")
    I.set(cx, cy - r - 5, cz, "polished_blackstone_bricks")
    I.set(cx, cy - r - 4, cz, "gilded_blackstone")
    for t in range(0, 360, 6):
        a = math.radians(t)
        c, s = math.cos(a) * r, math.sin(a) * r
        I.set(cx + c, cy + s, cz, "gold_block")                      # меридиан
        I.set(cx, cy + s, cz + c, "waxed_weathered_copper")          # второй меридиан
        I.set(cx + c, cy, cz + s, "raw_gold_block")                  # экватор
        I.set(cx + c * 0.92, cy + c * 0.38, cz + s * 0.92, "orange_terracotta")  # эклиптика
    I.ball(cx, cy, cz, 1.4, "sea_lantern")                            # «солнце» в центре


def stage2_buildings(I):
    base = _dome(I, -14, 2, 9)
    I.dome_base = base
    _telescope(I, -14, 2, base)
    # армиллярная сфера на северном роге
    _armillary(I, 8, 9, -26, 4)
    # пол-звёздная карта на южном роге
    I.carta = (6, 22)
    I.disk(6, 0, 22, 6, "black_concrete")
    I.disk(6, 0, 22, 6, "blue_glazed_terracotta", hollow=True)
    dipper = [(-4, -2), (-2, -1), (0, -1), (1, 1), (4, 1), (4, 3), (1, 3)]
    for i, (dx, dz) in enumerate(dipper):
        I.set(6 + dx, 0, 22 + dz, "yellow_concrete" if i != 3 else "white_concrete")
        if i:
            px, pz = dipper[i - 1]
            for k in range(1, 4):
                q = k / 4
                p = (round(6 + px + (dx - px) * q), round(22 + pz + (dz - pz) * q))
                if I.get(p[0], 0, p[1]) == "black_concrete":
                    I.set(p[0], 0, p[1], "gray_concrete")
    I.set(6 + 1, 0, 22 + 3, "white_concrete")
    I.set(6 + 4, 0, 22 + 3, "pearlescent_froglight")  # Полярная — ярче всех
    # домик звездочёта с крышей-трубой
    hx, hz = -6, -18
    I.box(hx - 3, 0, hz - 3, hx + 3, 0, hz + 3, "polished_deepslate")
    I.walls(hx - 3, 1, hz - 3, hx + 3, 4, hz + 3, "deepslate_bricks")
    for y in range(1, 5):
        for (x, z) in ((hx - 3, hz - 3), (hx + 3, hz - 3), (hx - 3, hz + 3), (hx + 3, hz + 3)):
            I.set(x, y, z, "polished_basalt[axis=y]")
    for i in range(4):
        I.box(hx - 3 + i, 5 + i, hz - 3 + i, hx + 3 - i, 5 + i, hz + 3 - i, "blackstone_slab[type=bottom]" if i == 3 else "polished_blackstone_bricks")
    I.clear(hx - 2 + 1, 6, hz - 2 + 1, hx + 2 - 1, 7, hz + 2 - 1)
    I.clear(hx, 1, hz + 3, hx, 2, hz + 3)
    I.set(hx, 1, hz + 3, "dark_oak_door[facing=south,half=lower]")
    I.set(hx, 2, hz + 3, "dark_oak_door[facing=south,half=upper]")
    for z in (hz - 1, hz + 1):
        I.set(hx - 3, 2, z, "purple_stained_glass_pane[north=true,south=true]")
        I.set(hx + 3, 2, z, "purple_stained_glass_pane[north=true,south=true]")
    I.set(hx - 2, 1, hz - 2, "dark_oak_planks"); I.set(hx - 2, 2, hz - 2, "brewing_stand")
    I.set(hx + 2, 1, hz - 2, "red_bed[facing=west,part=head]"); I.set(hx + 1, 1, hz - 2, "red_bed[facing=west,part=foot]")
    I.set(hx + 2, 1, hz + 2, "barrel[facing=up]")
    I.set(hx, 4, hz, "lantern[hanging=true]")
    # дорожка из гладкого базальта между постройками
    path = [(-5, 2), (-2, -2), (0, -8), (-3, -13), (-6, -15)]
    for (ax, az), (bx, bz) in zip(path, path[1:]):
        I.line(ax, 0, az, bx, 0, bz, "smooth_basalt")
    I.line(-5, 0, 2, 2, 0, 12, "smooth_basalt"); I.line(2, 0, 12, 4, 0, 16, "smooth_basalt")


def stage3_decor(I):
    # «звёздные фонари» — обсидиановые обелиски с end_rod-лучами
    for (x, z) in ((-27, 8), (-20, -16), (1, -3), (14, -25), (-1, 28), (-25, -4)):
        y = I.top(x, z) or 0
        I.set(x, y + 1, z, "crying_obsidian"); I.set(x, y + 2, z, "obsidian")
        I.set(x, y + 3, z, "end_rod[facing=up]")
        for f, (dx, dz) in (("east", (1, 0)), ("west", (-1, 0)), ("south", (0, 1)), ("north", (0, -1))):
            I.set(x + dx, y + 2, z + dz, f"end_rod[facing={f}]")
    # ночные цветы и трава
    for x in range(-33, 34):
        for z in range(-33, 34):
            y = I.top(x, z)
            if y is None or I.get(x, y, z) != "grass_block" or I.has(x, y + 1, z):
                continue
            r = I.rnd.random()
            if r < 0.07:
                I.set(x, y + 1, z, "short_grass")
            elif r < 0.09:
                I.set(x, y + 1, z, "closed_eyeblossom" if (x + z) % 2 else "open_eyeblossom")
            elif r < 0.10:
                I.set(x, y + 1, z, "blue_orchid")
            elif r < 0.105:
                I.set(x, y + 1, z, "firefly_bush")
    # кольцо из аметистовых «звёзд» вокруг карты
    cx, cz = I.carta
    for k in range(8):
        a = k * math.pi / 4
        x, z = round(cx + math.cos(a) * 8), round(cz + math.sin(a) * 8)
        y = I.top(x, z)
        if y is not None:
            I.set(x, y + 1, z, "amethyst_cluster[facing=up]")
    # глобус-кресло у армиллярной сферы
    I.set(4, 1, -24, "polished_blackstone_stairs[facing=east]")
    I.set(12, 1, -24, "polished_blackstone_stairs[facing=west]")
    # знамя звездочётов у купола
    I.set(-24, 1, -2, "polished_blackstone_wall"); I.set(-24, 2, -2, "polished_blackstone_wall")
    I.set(-24, 3, -2, "blue_banner[rotation=4]")
    I.set(-24, 1, 6, "polished_blackstone_wall"); I.set(-24, 2, 6, "polished_blackstone_wall")
    I.set(-24, 3, 6, "black_banner[rotation=4]")
    # звёздная пыль на полу купола — свечи
    b = I.dome_base
    for (x, z) in ((-19, -2), (-19, 6), (-9, 6), (-9, -2)):
        I.set(x, b + 1, z, "yellow_candle[candles=3,lit=true]")
    # «Ковш» — созвездие, вложенное в дёрн: звёзды-светокамни, линии из синей терракоты
    dipper = [(-28, -10), (-24, -12), (-20, -11), (-16, -13), (-15, -18), (-10, -19), (-9, -14)]
    def inlay(x, z, blk):
        y = I.top(x, z)
        if y is not None and I.get(x, y, z) in ("grass_block", "moss_block", "short_grass"):
            I.set(x, y, z, blk)
            if I.get(x, y + 1, z) in ("short_grass", "blue_orchid", "open_eyeblossom", "closed_eyeblossom", "firefly_bush"):
                I.air(x, y + 1, z)
    for (x0, z0), (x1, z1) in zip(dipper, dipper[1:]):
        n = max(abs(x1 - x0), abs(z1 - z0))
        for k in range(1, n):
            inlay(round(x0 + (x1 - x0) * k / n), round(z0 + (z1 - z0) * k / n), "blue_terracotta")
    for i, (x, z) in enumerate(dipper):
        inlay(x, z, "glowstone" if i != 3 else "sea_lantern")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            inlay(x + dx, z + dz, "light_blue_terracotta")
    # три подзорные трубы на треногах вдоль края полумесяца, смотрят в разные стороны
    for (x, z, f) in ((-30, 2, "west"), (-6, 29, "south"), (-12, -27, "north")):
        y = I.top(x, z)
        if y is None:
            continue
        I.set(x, y + 1, z, "spruce_fence"); I.set(x, y + 2, z, "spruce_fence")
        I.set(x, y + 3, z, "waxed_copper_block")
        I.set(x, y + 4, z, f"lightning_rod[facing={f}]")
        dx, dz = {"west": (-1, 0), "south": (0, 1), "north": (0, -1)}[f]
        I.set(x + dx, y + 3, z + dz, f"lightning_rod[facing={f}]")
        I.set(x - dx, y + 3, z - dz, "brown_carpet")
        I.set(x - dx * 2, y + 1, z - dz * 2, "spruce_stairs[facing=" + f + "]")
    # путевые камни-«планеты» по тропе: мелкие сферы разных пород
    for (x, z, blk) in ((-2, 14, "magma_block"), (2, 10, "blue_ice"), (-4, 6, "raw_copper_block"),
                        (-6, 0, "white_concrete"), (-3, -8, "red_sandstone"), (2, -14, "amethyst_block")):
        y = I.top(x, z)
        if y is not None:
            I.ball(x, y + 2, z, 1.3, blk, keep=True)
            I.set(x, y + 1, z, "polished_blackstone_wall")


def stage4_secrets(I):
    # 1) табличка под полом звёздной карты: люк рядом с «Полярной» ведёт в крошечную камеру
    cx, cz = I.carta
    I.set(cx + 4, 0, cz + 2, "spruce_trapdoor[facing=north,half=top,open=false]")
    for y in range(-3, 0):
        I.set(cx + 4, y, cz + 2, "ladder[facing=south]")
        I.set(cx + 4, y, cz + 1, "tuff")
    I.set(cx + 4, -4, cz + 2, "calcite")
    I.secret_sign(cx + 4, -3, cz + 3, "dark_oak_wall_sign[facing=north]", "Под Полярной")
    I.set(cx + 4, -3, cz + 4, "tuff")
    # 2) табличка в нише под северным рогом: спуск по лестнице, приставленной к внешнему обрыву
    x = 8
    zn = min(z for z in range(-40, 0) if I.has(x, 0, z))
    for y in range(-6, 1):
        I.set(x, y, zn, "blackstone", keep=True)
    for y in range(-5, 1):
        I.set(x, y, zn - 1, "ladder[facing=north]")
    I.set(x, -7, zn - 1, "polished_blackstone"); I.set(x, -7, zn, "polished_blackstone")
    I.set(x, -7, zn + 1, "polished_blackstone")
    I.clear(x, -6, zn, x, -5, zn + 1)
    I.set(x, -6, zn + 2, "blackstone"); I.set(x, -4, zn, "blackstone"); I.set(x, -4, zn + 1, "blackstone")
    I.secret_sign(x, -6, zn + 1, "crimson_wall_sign[facing=north]", "Рог Луны")
    # 3) «постамент» телескопа на самом деле бочка-ящик для карт
    b = I.dome_base
    I.secret_chest(-14, b + 3, 2, "up", items=[("spyglass", 1, "Подзорная труба первого звездочёта"),
                                              ("map", 1, "Карта небесных течений"),
                                              ("glow_ink_sac", 3, "Чернила звёздной росы")], block="barrel")
    # Три стенки прячут бочку под телескопическим постаментом, оставляя вход с севера.
    I.set(-15, b + 3, 2, "end_stone_bricks")
    I.set(-14, b + 3, 3, "end_stone_bricks")


def stage5_extra(I):
    # сталактиты-«созвездие» снизу: висячие конусы с концами-фроглайтами
    spikes = [(-10, 4, 9), (5, -18, 7), (-18, -12, 6), (-2, 20, 8), (-22, 14, 5), (10, 22, 4), (6, -28, 4)]
    for (x, z, L) in spikes:
        yb = None
        for y in range(-50, 5):
            if I.has(x, y, z):
                yb = y; break
        if yb is None:
            continue
        for i in range(L):
            r = max(0.0, 1.6 * (1 - i / L))
            I.disk(x, yb - 1 - i, z, r, "blackstone" if i % 2 else "deepslate", keep=True)
        I.set(x, yb - L - 1, z, "verdant_froglight")
    # планеты-спутники
    planets = [(-50, 6, -30, 4, "orange_terracotta", "red_terracotta"),
               (46, 14, 30, 3, "light_blue_terracotta", "white_terracotta"),
               (-44, -8, 40, 5, "magma_block", "netherrack"),
               (52, -4, -40, 2, "end_stone", "end_stone_bricks")]
    for (x, y, z, r, a, b) in planets:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if dx * dx + dy * dy + dz * dz <= r * r + 0.5:
                        I.set(x + dx, y + dy, z + dz, a if (dy + dx // 2) % 3 else b)
    # кольцо Сатурна у голубой планеты
    for t in range(0, 360, 8):
        a = math.radians(t)
        I.set(46 + math.cos(a) * 6, 14 + math.sin(a) * 1.5, 30 + math.sin(a) * 6, "smooth_quartz_slab[type=bottom]")
    # метеоритный хвост
    for i in range(14):
        I.set(-58 + i * 2, 30 - i, 55 - i, "magma_block" if i < 3 else ("blackstone" if i % 2 else "basalt[axis=y]"))
    # облако туманности
    for (x, y, z) in ((30, -20, -50), (-30, -26, 52)):
        I.ball(x, y, z, 4, "purple_stained_glass", squash=0.4)
