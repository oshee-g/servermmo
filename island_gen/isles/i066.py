"""Остров 66 — Скелет-иссушитель. Обломок незер-крепости, вырванный из Нижнего мира: чёрный базальтовый утёс,
во дворе-цитадели бродит иссушитель, к четырём угловым башням тянутся арочные галереи, под островом — лавовый корень."""
import math

NAME = "Цитадель Чёрных Черепов"
BRIDGE = dict(deck="nether_bricks", slab="nether_brick_slab[type=bottom]", edge="cracked_nether_bricks",
              rail="nether_brick_fence", post="chiseled_nether_bricks", light="soul_lantern")

TOWERS = [(19, 19), (-19, 19), (-19, -19), (19, -19)]
POOLS = [(-15, 2, 3.2), (14, -3, 2.6), (2, 21, 2.4)]


def _shore(I):
    wob = I.noise(661, 0.08, 0.22, 5)
    def r_at(x, z):
        a = math.atan2(z, x)
        # четыре «бастиона» на диагоналях под башнями
        bast = 4.5 * max(0.0, math.cos(2 * (a - math.pi / 4))) ** 6
        return 27 + bast + 3.0 * wob(x, z)
    return r_at


def stage1_island(I):
    r_at = _shore(I)
    rough = I.noise(662, 0.05, 0.14, 6)
    spike = I.noise(663, 0.15, 0.4, 4)

    def inside(x, z):
        return math.hypot(x, z) <= r_at(x, z)

    def top(x, z):
        d = math.hypot(x, z) / r_at(x, z)
        t = 1 + 0.8 * rough(x, z)
        if d > 0.86:
            t -= (d - 0.86) * 14
        return round(t)

    def bottom(x, z):
        d = math.hypot(x, z) / r_at(x, z)
        depth = 8 + 34 * (1 - d) ** 1.6 + 6 * max(0.0, spike(x, z))
        return round(-depth)

    def layers(x, y, z, dep):
        if dep == 0:
            k = rough(x * 1.7, z * 1.7)
            if k > 0.35:
                return "soul_soil"
            if k < -0.45:
                return "crimson_nylium"
            return "netherrack"
        if dep < 3:
            return "netherrack"
        if (x * 3 + y * 7 + z * 5) % 23 == 0:
            return "nether_quartz_ore"
        if (x + 2 * y - z) % 31 == 0:
            return "nether_gold_ore"
        if y < -22:
            return "basalt[axis=y]" if (x + z) % 3 else "magma_block"
        if y < -10:
            return "blackstone" if spike(x, z) > -0.2 else "smooth_basalt"
        return "netherrack"

    I.landmass(inside, top, bottom, layers)
    # ровная площадка под цитадель
    for x in range(-9, 10):
        for z in range(-9, 10):
            I.box(x, -2, z, x, 0, z, "netherrack")
            I.clear(x, 1, z, x, 4, z)
    # лавовые озерца, вырезанные в породе
    for cx, cz, r in POOLS:
        for x in range(-4, 5):
            for z in range(-4, 5):
                if math.hypot(x, z) <= r:
                    t = I.top(cx + x, cz + z)
                    I.clear(cx + x, 1, cz + z, cx + x, 4, cz + z)
                    I.box(cx + x, -3, cz + z, cx + x, -2, cz + z, "magma_block")
                    I.box(cx + x, -1, cz + z, cx + x, 0, cz + z, "lava")
                elif math.hypot(x, z) <= r + 1.3:
                    I.box(cx + x, -3, cz + z, cx + x, 1, cz + z, "blackstone")
    # лавовое ядро-корень, светящееся снизу сквозь решётку магмы
    for y in range(-40, -26):
        rr = (y + 41) * 0.28
        I.disk(0, y, 0, rr, "magma_block" if y % 3 else "shroomlight", keep=False)


def _gallery(I, sx, sz):
    """Арочная галерея от угла двора к башне: идёт по диагонали на высоте 7."""
    for u in range(5, 22):
        for w in range(5, 22):
            s = (u + w) / 2.0
            p = abs(u - w) / math.sqrt(2)
            if not (7 <= s <= 17.5) or p > 2.4:
                continue
            x, z = sx * u, sz * w
            I.set(x, 7, z, "nether_bricks" if p < 1.6 else "red_nether_bricks")
            I.set(x, 6, z, "nether_brick_slab[type=top]")
            if p >= 1.6:
                I.set(x, 8, z, "nether_brick_fence")
            if p < 0.8 and round(s) % 4 == 0:
                g = I.top(x, z, ymax=5) or 0
                I.box(x, g + 1, z, x, 5, z, "nether_brick_wall")
                I.set(x, 5, z, "chiseled_nether_bricks")


def _tower(I, cx, cz, h):
    I.cyl(cx, -3, h, cz, 4.2, "nether_bricks", hollow=True)
    I.cyl(cx, -3, 0, cz, 3.2, "blackstone")
    for y in range(1, h + 1, 4):
        for a in range(8):
            ang = a * math.pi / 4
            I.set(cx + round(4 * math.cos(ang)), y + 2, cz + round(4 * math.sin(ang)), "nether_brick_fence")
    I.disk(cx, h, cz, 4.2, "polished_blackstone_bricks")
    for a in range(16):
        ang = a * math.pi / 8
        x, z = cx + round(4.6 * math.cos(ang)), cz + round(4.6 * math.sin(ang))
        I.set(x, h, z, "nether_bricks")
        if a % 2 == 0:
            I.set(x, h + 1, z, "red_nether_brick_wall")
    # спиральная лестница из плит внутри
    for y in range(1, h):
        ang = y * 0.7
        I.set(cx + round(2.4 * math.cos(ang)), y, cz + round(2.4 * math.sin(ang)), "nether_brick_slab[type=top]")
    I.set(cx, 1, cz, "chiseled_nether_bricks")
    I.cyl(cx, 2, h - 1, cz, 0.4, "iron_chain[axis=y]")
    # проём в стене внизу (с внутренней стороны)
    dx, dz = (-1 if cx > 0 else 1), (-1 if cz > 0 else 1)
    for k in range(3, 6):
        I.clear(cx + dx * k // 1, 1, cz + dz * k, cx + dx * k, 3, cz + dz * k)
    I.clear(cx + dx * 3, 1, cz + dz * 2, cx + dx * 3, 3, cz + dz * 2)
    # вход с галереи на высоте 7
    I.clear(cx + dx * 3, 8, cz + dz * 3, cx + dx * 4, 9, cz + dz * 4)
    I.set(cx + dx * 3, 7, cz + dz * 3, "nether_bricks")


def stage2_buildings(I):
    # двор-цитадель: стены 15x15, ворота на четыре стороны
    I.box(-8, 0, -8, 8, 0, 8, "polished_blackstone_bricks")
    for x in range(-7, 8):
        for z in range(-7, 8):
            if (x + z) % 2 == 0 and abs(x) < 7 and abs(z) < 7:
                I.set(x, 0, z, "cracked_polished_blackstone_bricks")
    I.walls(-8, 1, -8, 8, 6, 8, "nether_bricks")
    I.walls(-8, 7, -8, 8, 7, 8, "red_nether_bricks")
    for i in range(-8, 9, 2):
        for (x, z) in ((i, -8), (i, 8), (-8, i), (8, i)):
            I.set(x, 8, z, "nether_brick_wall")
    for i in range(-6, 7, 3):
        for (x, z) in ((i, -8), (i, 8), (-8, i), (8, i)):
            I.box(x, 3, z, x, 4, z, "nether_brick_fence")
    gates = {(0, -8): "north", (0, 8): "south", (-8, 0): "west", (8, 0): "east"}
    for (gx, gz), f in gates.items():
        ax = 1 if gz in (-8, 8) else 0
        for k in (-1, 0, 1):
            x, z = gx + k * ax, gz + k * (1 - ax)
            I.clear(x, 1, z, x, 4, z)
            I.set(x, 1, z, f"crimson_fence_gate[facing={f},in_wall=false,open=false,powered=false]")
            I.set(x, 5, z, "nether_brick_stairs[facing=%s,half=top,shape=straight,waterlogged=false]" % f)
        I.set(gx, 6, gz, "chiseled_nether_bricks")
    # крыша-навес по периметру двора (тень и вид крепости)
    for x in range(-7, 8):
        for z in range(-7, 8):
            if max(abs(x), abs(z)) >= 5:
                I.set(x, 6, z, "nether_brick_slab[type=top]")
    for (x, z) in ((-5, -5), (5, -5), (-5, 5), (5, 5), (0, -5), (0, 5), (-5, 0), (5, 0)):
        I.box(x, 1, z, x, 5, z, "red_nether_brick_wall")
    # алтарь-трон иссушителя в центре
    I.box(-1, 1, -1, 1, 1, 1, "polished_blackstone")
    I.set(0, 2, 0, "gilded_blackstone")
    for (x, z) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        I.set(x, 2, z, "polished_blackstone_wall")
    # галереи и башни
    for (cx, cz), h in zip(TOWERS, (15, 13, 17, 12)):
        _tower(I, cx, cz, h)
        _gallery(I, 1 if cx > 0 else -1, 1 if cz > 0 else -1)
    # лестница со двора на кровлю стен
    for k in range(6):
        I.set(-7 + k, 1 + k, -6, "nether_brick_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]")
        I.set(-7 + k, k, -6, "nether_bricks")
    # кузня черепов у западного озера
    I.box(-21, 1, -5, -17, 1, -1, "blackstone")
    I.walls(-21, 2, -5, -17, 4, -1, "polished_blackstone_bricks")
    I.clear(-17, 2, -3, -17, 3, -3)
    I.box(-21, 5, -5, -17, 5, -1, "blackstone_slab[type=bottom]")
    I.set(-20, 2, -4, "blast_furnace[facing=east,lit=true]")
    I.set(-20, 2, -2, "smithing_table")
    I.set(-19, 2, -4, "anvil[facing=north]")
    I.set(-20, 6, -3, "polished_blackstone_wall")
    I.set(-20, 7, -3, "soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")


def stage3_decor(I):
    rnd = I.rnd
    # черепа на столбах ограды двора
    for i in range(-8, 9, 4):
        for (x, z) in ((i, -8), (i, 8), (-8, i), (8, i)):
            if abs(i) != 0:
                I.set(x, 9, z, f"wither_skeleton_skull[powered=false,rotation={rnd.randrange(16)}]")
    # грядки адского нароста на душевном песке во дворе
    for (bx, bz) in ((-6, 3), (3, -6), (3, 3)):
        I.box(bx, 0, bz, bx + 2, 0, bz + 2, "soul_sand")
        for x in range(bx, bx + 3):
            for z in range(bz, bz + 3):
                I.set(x, 1, z, f"nether_wart[age={rnd.randrange(2, 4)}]")
    # души-лампы на цепях под навесом
    for (x, z) in ((-6, -6), (6, -6), (-6, 6), (6, 6), (0, -6), (0, 6), (-6, 0), (6, 0)):
        I.set(x, 5, z, "iron_chain[axis=y]")
        I.set(x, 4, z, "soul_lantern[hanging=true,waterlogged=false]")
    # растительность Незера по поверхности
    for x in range(-34, 35):
        for z in range(-34, 35):
            if max(abs(x), abs(z)) < 10:
                continue
            t = I.top(x, z)
            if t is None or (x, t + 1, z) in I.v.d:
                continue
            b = I.get(x, t, z)
            r = rnd.random()
            if b == "crimson_nylium":
                if r < 0.25:
                    I.set(x, t + 1, z, "crimson_roots")
                elif r < 0.32:
                    I.set(x, t + 1, z, "crimson_fungus")
            elif b == "soul_soil" and r < 0.05:
                I.set(x, t + 1, z, "soul_fire")
            elif b == "netherrack" and r < 0.03:
                I.set(x, t + 1, z, "bone_block[axis=%s]" % "xyz"[rnd.randrange(3)])
    # кости гигантского скелета у южного озера — рёбра из костных блоков
    for k in range(5):
        x = -6 + k * 2
        I.line(x, 1, 13, x, 4, 16, "bone_block[axis=y]")
        I.line(x, 4, 16, x, 1, 19, "bone_block[axis=y]")
    I.line(-7, 1, 16, 4, 1, 16, "bone_block[axis=x]")
    I.set(6, 1, 16, "wither_skeleton_skull[powered=false,rotation=4]")
    # базальтовые шипы
    for (x, z, h) in ((24, 2, 5), (-3, -25, 6), (-25, 9, 4), (10, -22, 7), (-12, 24, 5)):
        g = I.top(x, z)
        if g is not None:
            I.box(x, g + 1, z, x, g + h, z, "basalt[axis=y]")
            I.set(x, g + h + 1, z, "polished_basalt[axis=y]")
    # обрывки знамён крепости на стенах
    for (x, z, f) in ((-3, -9, "north"), (3, -9, "north"), (-3, 9, "south"), (3, 9, "south")):
        I.set(x, 5, z, f"black_wall_banner[facing={f}]")
    # плачущий обсидиан — остатки портала у восточного озера
    for (x, y, z) in ((18, 1, -8), (18, 2, -8), (18, 3, -8), (19, 4, -8), (20, 1, -8), (20, 2, -8)):
        I.set(x, y, z, "crying_obsidian" if y % 2 else "obsidian")
    I.set(19, 1, -8, "obsidian")
    # паутина в башнях
    for (cx, cz) in TOWERS:
        I.set(cx + 1, 9, cz - 1, "cobweb")
        I.set(cx - 2, 5, cz + 1, "cobweb")
    # огни в бойницах башен
    for (cx, cz) in TOWERS:
        I.set(cx, 2, cz, "soul_lantern[hanging=false,waterlogged=false]")


def stage4_secrets(I):
    # по плану на этом острове секреток нет; иссушитель — в крытом дворе-цитадели
    I.set_biome("nether_wastes")
    I.set_biome("soul_sand_valley", -9, -10, -9, 9, 12, 9)
    I.mob_spawn(3, 1, 0)


def stage5_extra(I):
    # корень: базальтовые сталактиты и висячие лозы под островом
    for k in range(26):
        ang = k * 2.39996
        rr = 6 + (k * 7) % 20
        x, z = round(rr * math.cos(ang)), round(rr * math.sin(ang))
        y0 = None
        for y in range(-48, 0):
            if I.has(x, y, z):
                y0 = y
                break
        if y0 is None:
            continue
        ln = 3 + (k * 5) % 7
        for y in range(y0 - ln, y0):
            I.set(x, y, z, "blackstone" if (y - y0) % 3 else "basalt[axis=y]")
        if k % 3 == 0:
            for y in range(y0 - ln - 4, y0 - ln):
                I.set(x, y, z, "weeping_vines_plant")
            I.set(x, y0 - ln - 5, z, "weeping_vines")
    # три обломка крепости на спутниках
    for (cx, cy, cz, r) in ((46, -6, 8, 5), (-12, -10, 50, 4), (-48, 4, -30, 6)):
        for y in range(0, 7):
            I.disk(cx, cy - y, cz, r * (1 - y / 7.0), "netherrack" if y < 2 else "blackstone")
        I.disk(cx, cy, cz, r - 0.8, "crimson_nylium")
        I.box(cx - 1, cy + 1, cz - 1, cx + 1, cy + 1, cz + 1, "nether_bricks")
        I.box(cx - 1, cy + 2, cz, cx - 1, cy + 4, cz, "nether_bricks")
        I.set(cx - 1, cy + 5, cz, "cracked_nether_bricks")
        I.box(cx + 1, cy + 2, cz, cx + 1, cy + 3, cz, "nether_brick_fence")
        I.set(cx, cy + 2, cz - 1, "soul_lantern[hanging=false,waterlogged=false]")
        I.set(cx + 2, cy + 1, cz + 2, "crimson_fungus")
        I.set(cx - 2, cy + 1, cz - 2, "crimson_roots")
    # обрушившийся пролёт галереи, повисший на цепях к северо-востоку
    for x in range(30, 38):
        I.set(x, 5, -30, "nether_bricks")
        I.set(x, 5, -31, "nether_brick_slab[type=bottom]")
        I.set(x, 6, -29, "nether_brick_fence")
    for y in range(6, 14):
        I.set(31, y, -30, "iron_chain[axis=y]")
        I.set(36, y, -30, "iron_chain[axis=y]")
    I.set(31, 14, -30, "nether_brick_wall")
    I.set(36, 14, -30, "nether_brick_wall")
    I.set(31, 15, -30, "wither_skeleton_skull[powered=false,rotation=8]")
    # облака пепла: базальтовая «сажа» из серых пластин, висящая клочьями
    for (cx, cy, cz) in ((-40, 22, 20), (30, 26, 40), (8, 30, -44)):
        for i in range(-5, 6):
            for j in range(-3, 4):
                if (i * i) / 30 + (j * j) / 10 <= 1:
                    I.set(cx + i, cy, cz + j, "gray_wool")
                    if (i * i) / 12 + (j * j) / 4 <= 1:
                        I.set(cx + i, cy + 1, cz + j, "light_gray_wool")
