"""Остров 23 — Лиса. «Лисья Тайга» по мотивам русских сказок: остров поделён на две половины — зелёную
тайгу рыжей лисы с ягодниками и подзолом и снежную тайгу песца. Посередине — исполинская ель, под её
вывернутыми корнями — лисья нора. По сказке «Лиса и заяц» стоят подтаявшая ледяная избушка лисы
(лужа у порога, сосульки) и лубяная избушка зайца из коры и мочала. Колобок сидит на пне у тропы,
разорённый курятник усыпан перьями, вокруг — мшистые валуны, грибы, папоротник."""
import math

NAME = "Лисья Тайга"
BRIDGE = dict(deck="spruce_planks", slab="spruce_slab[type=bottom]", edge="orange_terracotta",
              rail="spruce_fence", post="stripped_spruce_log[axis=y]", light="redstone_lamp[lit=true]")

SURF = {}
SPRUCE = (0, 0)
ICE_HUT = (-15, -10)
BAST_HUT = (14, 10)
COOP = (16, -12)
KOLOBOK = (-6, 16)


def _s(x, z):
    return SURF.get((x, z), 0)


def _snowy(x, z):
    return x + 0.4 * z < -3


def stage1_island(I):
    I.set_biome("taiga")
    I.set_biome("snowy_taiga", -40, -48, -40, -3, 60, 40)
    edge, rough, low = I.noise(231, 0.05, 0.13), I.noise(232, 0.08, 0.2), I.noise(233, 0.03, 0.07)
    for x in range(-34, 35):
        for z in range(-34, 35):
            a = math.atan2(z, x)
            R = 27 + 2.5 * math.cos(2 * a - 0.8) + 2 * edge(x, z)
            d = math.hypot(x, z)
            if d > R:
                continue
            k = d / R
            top = round(2 + 2.2 * rough(x, z) + 2.5 * (1 - k))
            SURF[(x, z)] = top
            bot = round(-6 - 30 * (1 - k) ** 1.3 + 4 * low(x, z))
            snow = _snowy(x, z)
            for y in range(bot, top + 1):
                dep = top - y
                if dep == 0:
                    if snow:
                        b = "snow_block" if rough(x * 2, z * 2) > -0.2 else "packed_ice"
                    else:
                        b = "podzol" if rough(x * 2, z * 2) > 0.1 else ("grass_block" if rough(x * 3, z) > -0.3 else "coarse_dirt")
                elif dep < 3:
                    b = "dirt"
                else:
                    b = ("stone", "stone", "andesite", "granite", "stone")[(y + x) % 5]
                I.set(x, y, z, b)


def stage2_buildings(I):
    # ---------- исполинская ель с вывернутыми корнями и норой ----------
    sx, sz = SPRUCE
    g = _s(sx, sz)
    H = 34
    for y in range(g - 2, g + H):
        r = 2.4 if y < g + 3 else (1.6 if y < g + 20 else 1.0)
        I.disk(sx, y, sz, r, "spruce_log[axis=y]")
    for k in range(6, H + 1):                                # ярусы кроны
        r = (H - k) * 0.33 + 1.0
        if k % 3 == 0:
            r += 1.2
        I.disk(sx, g + k, sz, r, "spruce_leaves", keep=True)
    I.set(sx, g + H + 1, sz, "spruce_leaves"); I.set(sx, g + H + 2, sz, "spruce_leaves")
    # корни: дуги наружу, под ними — проходы
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for k in range(2, 8):
            x, z = sx + round(dx * k), sz + round(dz * k)
            y = g + round(2.5 * math.sin(k / 8 * math.pi)) - (1 if k > 6 else 0)
            I.set(x, y, z, "spruce_wood[axis=y]")
            I.set(x, y + 1, z, "rooted_dirt") if k in (3, 4) else None
            if k < 6:
                I.set(x + (1 if dz else 0), y, z + (1 if dx else 0), "mangrove_roots") if k % 2 else None
    I.spruce_g = g
    # ---------- ледяная избушка лисы (подтаявшая) ----------
    ix, iz = ICE_HUT
    g = max(_s(ix + a, iz + b) for a in range(-3, 4) for b in range(-3, 4)) + 1
    for a in range(-3, 4):
        for b in range(-3, 4):
            for y in range(_s(ix + a, iz + b) + 1, g):
                I.set(ix + a, y, iz + b, "packed_ice")
    I.box(ix - 3, g, iz - 3, ix + 3, g, iz + 3, "packed_ice")
    I.walls(ix - 3, g + 1, iz - 3, ix + 3, g + 3, iz + 3, "ice")
    for (a, b) in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        I.box(ix + a, g + 1, iz + b, ix + a, g + 3, iz + b, "blue_ice")
    for k in range(3):
        I.box(ix - 4 + k, g + 4 + k, iz - 4, ix - 4 + k, g + 4 + k, iz + 4, "packed_ice")
        I.box(ix + 4 - k, g + 4 + k, iz - 4, ix + 4 - k, g + 4 + k, iz + 4, "packed_ice")
    I.box(ix - 1, g + 7, iz - 4, ix + 1, g + 7, iz + 4, "snow_block")
    for b in range(-3, 4):
        for k in range(3):
            I.set(ix - 3 + k, g + 4 + k, iz + b, "packed_ice") if abs(b) == 3 else None
        I.box(ix - 3, g + 4, iz - 3, ix + 3, g + 6, iz - 3, "ice") if b == 0 else None
        I.box(ix - 3, g + 4, iz + 3, ix + 3, g + 6, iz + 3, "ice") if b == 0 else None
    # подтаяла: дыры, лужа, оплывший угол
    I.set(ix + 3, g + 3, iz + 3, None); I.set(ix + 3, g + 2, iz + 3, None); I.set(ix + 2, g + 3, iz + 3, None)
    I.set(ix + 1, g + 6, iz, None)
    I.box(ix, g + 1, iz + 3, ix, g + 2, iz + 3, None)
    I.set(ix, g, iz + 4, "ice")
    for (a, b) in ((1, 4), (-1, 4), (0, 5), (1, 5)):
        x, z = ix + a, iz + b
        I.set(x, _s(x, z), z, "ice")
    I.set(ix - 2, g + 1, iz - 1, "white_bed[facing=north,part=foot]"); I.set(ix - 2, g + 1, iz - 2, "white_bed[facing=north,part=head]")
    I.set(ix + 2, g + 1, iz - 2, "cauldron")
    I.ice_g = g
    # ---------- лубяная избушка зайца ----------
    bx, bz = BAST_HUT
    g = max(_s(bx + a, bz + b) for a in range(-3, 4) for b in range(-3, 4)) + 1
    for a in range(-3, 4):
        for b in range(-3, 4):
            for y in range(_s(bx + a, bz + b) + 1, g):
                I.set(bx + a, y, bz + b, "cobblestone")
    I.box(bx - 3, g, bz - 3, bx + 3, g, bz + 3, "spruce_planks")
    I.walls(bx - 3, g + 1, bz - 3, bx + 3, g + 3, bz + 3, "stripped_birch_log[axis=y]")
    for y in (g + 1, g + 3):                               # перевязь мочалом
        for a in range(-3, 4):
            I.set(bx + a, y, bz - 3, "stripped_birch_log[axis=x]"); I.set(bx + a, y, bz + 3, "stripped_birch_log[axis=x]")
    for k in range(4):
        I.box(bx - 4, g + 4 + k, bz - 4 + k, bx + 4, g + 4 + k, bz - 4 + k, "birch_stairs[facing=south]")
        I.box(bx - 4, g + 4 + k, bz + 4 - k, bx + 4, g + 4 + k, bz + 4 - k, "birch_stairs[facing=north]")
        if k < 3:
            I.box(bx - 3, g + 4 + k, bz - 3 + k + 1, bx - 3, g + 4 + k, bz + 3 - k - 1, "stripped_birch_log[axis=y]")
            I.box(bx + 3, g + 4 + k, bz - 3 + k + 1, bx + 3, g + 4 + k, bz + 3 - k - 1, "stripped_birch_log[axis=y]")
    I.box(bx - 4, g + 8, bz, bx + 4, g + 8, bz, "birch_slab[type=bottom]")
    I.set(bx - 3, g + 1, bz, "birch_door[facing=west,half=lower,hinge=left]")
    I.set(bx - 3, g + 2, bz, "birch_door[facing=west,half=upper,hinge=left]")
    I.set(bx + 3, g + 2, bz, "glass_pane"); I.set(bx, g + 2, bz + 3, "glass_pane")
    I.set(bx + 2, g + 1, bz + 2, "barrel[facing=up]"); I.set(bx + 2, g + 1, bz - 2, "furnace[facing=west]")
    I.set(bx, g + 3, bz, "lantern[hanging=true]")
    I.box(bx - 2, g + 1, bz + 2, bx - 1, g + 1, bz + 2, "white_carpet")
    I.summon("item_frame", bx + 2.97 - 0.0, g + 2.5, bz - 0.5, '{Facing:4b,Item:{id:"minecraft:carrot",count:1}}')
    # морковная грядка у избушки зайца
    for x in range(bx - 3, bx + 4):
        for z in (bz + 5, bz + 6):
            if (x, z) in SURF:
                I.set(x, _s(x, z), z, "farmland[moisture=7]")
                I.set(x, _s(x, z) + 1, z, "carrots[age=7]")
    # ---------- разорённый курятник ----------
    cx, cz = COOP
    g = _s(cx, cz) + 1
    for (a, b) in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        I.box(cx + a, g, cz + b, cx + a, g + 1, cz + b, "spruce_fence")
    I.box(cx - 2, g + 2, cz - 2, cx + 2, g + 2, cz + 2, "spruce_slab[type=bottom]")
    I.set(cx + 1, g + 2, cz, None); I.set(cx - 1, g + 2, cz + 1, None)            # дыры в крыше
    I.box(cx - 1, g, cz - 1, cx + 1, g, cz - 1, "hay_block[axis=x]")
    I.set(cx, g, cz + 1, "spruce_trapdoor[facing=south,half=bottom,open=true]")
    for (a, b) in ((0, 3), (-3, 1), (3, 0), (1, 4), (-2, -3)):
        x, z = cx + a, cz + b
        I.set(x, _s(x, z) + 1, z, "white_carpet")                 # перья


def stage3_decor(I):
    # ели и пихты на обеих половинах
    for (x, z, h) in ((-20, 4, 11), (-24, -14, 9), (-8, -22, 10), (-26, 14, 8), (8, -20, 10), (22, 2, 9),
                      (20, 20, 11), (-12, 24, 8), (26, -10, 8), (4, 24, 9)):
        t = _s(x, z)
        I.conifer(x, t + 1, z, "spruce_log", "spruce_leaves", height=h + 2, trunk=2 if h >= 11 else 1,
                  seed=230 + x * 3 + z, snow=_snowy(x, z))
    # мшистые валуны
    for (x, z, r) in ((10, -2, 1.8), (-4, -12, 1.5), (18, 14, 1.4), (-20, 18, 1.6)):
        t = _s(x, z)
        I.ball(x, t + 1, z, r, "mossy_cobblestone", squash=0.8)
        I.set(x, t + 1 + round(r), z, "moss_carpet")
    # колобок на пне у тропы
    kx, kz = KOLOBOK
    t = _s(kx, kz)
    I.disk(kx, t + 1, kz, 1.2, "spruce_log[axis=y]")
    I.set(kx, t + 2, kz, "spruce_log[axis=y]")
    I.ball(kx, t + 4, kz, 1.3, "yellow_terracotta")
    I.set(kx, t + 4, kz + 2, "orange_terracotta")
    # тропинка лисьих следов: коричневые ковры-отпечатки от норы к курятнику
    sx, sz = SPRUCE
    for i in range(18):
        t2 = i / 17
        x = round(sx + 7 + (COOP[0] - 3 - sx - 7) * t2 + (1 if i % 2 else -1) * 0.6)
        z = round(sz - 2 + (COOP[1] + 3 - sz + 2) * t2)
        if (x, z) in SURF and not I.has(x, _s(x, z) + 1, z):
            I.set(x, _s(x, z) + 1, z, "brown_carpet" if i % 2 else "orange_carpet")
    # ягодники, папоротник, грибы, снег
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        b = I.get(x, t, z)
        r = I.rnd.random()
        if b in ("podzol", "grass_block", "coarse_dirt"):
            if r < 0.05:
                I.set(x, t + 1, z, "sweet_berry_bush[age=3]")
            elif r < 0.11:
                I.set(x, t + 1, z, "fern")
            elif r < 0.12:
                I.set(x, t + 1, z, "brown_mushroom")
            elif r < 0.125:
                I.set(x, t + 1, z, "red_mushroom")
            elif r < 0.14:
                I.set(x, t + 1, z, "large_fern[half=lower]"); I.set(x, t + 2, z, "large_fern[half=upper]")
        elif b == "snow_block" and r < 0.55:
            I.set(x, t + 1, z, "snow[layers=2]" if r < 0.15 else "snow[layers=1]")


def stage4_secrets(I):
    sx, sz = SPRUCE
    g = I.spruce_g
    # сундук — в глубине лисьей норы: вход между корнями, ход уходит вниз под ель
    path = [(sx + 3, g, sz), (sx + 4, g - 1, sz), (sx + 4, g - 2, sz + 1), (sx + 3, g - 3, sz + 2), (sx + 2, g - 4, sz + 3),
            (sx + 1, g - 4, sz + 3), (sx, g - 4, sz + 3)]
    for (x, y, z) in path:
        I.set(x, y, z, None); I.set(x, y + 1, z, None)
        I.set(x, y - 1, z, I.get(x, y - 1, z) or "rooted_dirt")
    I.box(sx - 2, g - 4, sz + 2, sx, g - 3, sz + 4, None)
    I.box(sx - 2, g - 5, sz + 2, sx, g - 5, sz + 4, "coarse_dirt")
    I.secret_chest(sx - 2, g - 4, sz + 4, "east", items=[("sweet_berries", 12, "Наворованные ягоды"),
                                                        ("feather", 9, "Куриные перья"),
                                                        ("egg", 3, "Яйца из курятника"),
                                                        ("rabbit_foot", 1, "Заячья лапка на удачу")])
    # место 1 — «Лисий дозор»: площадка в кроне исполинской ели, подъём по лианам вдоль ствола
    for y in range(g + 1, g + 18):
        I.set(sx, y, sz - 3, "vine[east=false,north=false,south=true,up=false,west=false]") if I.has(sx, y, sz - 2) else None
    for y in range(g + 1, g + 18):
        if not I.has(sx, y, sz - 2):
            I.set(sx, y, sz - 2, "spruce_log[axis=y]")
        I.set(sx, y, sz - 3, "vine[east=false,north=false,south=true,up=false,west=false]")
    for y in range(g + 6, g + 20):
        I.air(sx, y, sz - 3)
        I.set(sx, y, sz - 3, "vine[east=false,north=false,south=true,up=false,west=false]")
        for (a, b) in ((1, -3), (-1, -3), (0, -4)):
            if I.get(sx + a, y, sz + b) and "leaves" in I.get(sx + a, y, sz + b) and (a, b) == (0, -4):
                I.air(sx + a, y, sz + b)
    I.box(sx - 2, g + 18, sz - 5, sx + 2, g + 18, sz - 3, "spruce_planks")
    I.box(sx - 2, g + 19, sz - 5, sx + 2, g + 21, sz - 3, None)
    for x in range(sx - 2, sx + 3):
        I.set(x, g + 19, sz - 5, "spruce_fence")
    I.set(sx, g + 18, sz - 3, None)
    I.secret_spot(sx, g + 19, sz - 4, "Лисий дозор в кроне", holo_dy=0.6)
    # место 2 — «Ледяной погреб» под избушкой лисы: люк в полу, внизу грот с сосульками и окном
    ix, iz = ICE_HUT
    gi = I.ice_g
    I.set(ix + 1, gi, iz + 1, "spruce_trapdoor[facing=north,half=top,open=false]")
    for y in range(gi - 8, gi):
        I.set(ix + 1, y, iz + 1, "ladder[facing=north]")
        I.set(ix + 1, y, iz, I.get(ix + 1, y, iz) or "packed_ice")
    I.ball(ix + 1, gi - 10, iz + 3, 3.2, None, squash=0.8)
    I.ball(ix + 1, gi - 14, iz + 3, 2.6, "packed_ice", keep=True)
    I.set(ix + 1, gi - 9, iz + 1, "ladder[facing=north]")
    I.disk(ix + 1, gi - 12, iz + 3, 1.3, "light_blue_stained_glass")
    for (a, b) in ((2, 4), (0, 2), (2, 2)):
        I.set(ix + a, gi - 8, iz + b, "blue_ice")
    I.set(ix - 1, gi - 11, iz + 4, "sea_lantern")
    I.secret_spot(ix + 1, gi - 11, iz + 3, "Ледяной погреб лисы", holo_dy=0.6)
    # моб — лиса у норы
    I.mob_spawn(sx + 7, _s(sx + 7, sz - 3) + 1, sz - 3)


def stage5_extra(I):
    # висячие корни под островом и сосульки под снежной половиной
    for i in range(16):
        a = i * math.tau / 16
        for rr in (7, 15):
            x, z = round(math.cos(a) * rr), round(math.sin(a) * rr)
            bt = min((y for y in range(-48, 4) if I.has(x, y, z)), default=None)
            if bt is None:
                continue
            ln = 3 + (i + rr) % 5
            snow = _snowy(x, z)
            for k in range(1, ln):
                if bt - k < -47:
                    break
                I.set(x, bt - k, z, ("packed_ice" if snow else "rooted_dirt") if k < ln - 1 else ("ice" if snow else "dirt"))
            I.set(x, max(-48, bt - ln), z, "hanging_roots" if not snow else "blue_ice")
    # островки-кочки: рыжий (с ягодником) и снежный (с ёлочкой)
    for (x, y, z, r, snow) in ((40, 6, -16, 3.4, False), (-40, 10, 22, 3.0, True), (14, -8, 44, 3.6, False), (-30, 2, -40, 3.2, True)):
        I.ball(x, y - 1, z, r, "dirt", squash=0.7)
        I.disk(x, y + round(r * 0.7) - 1, z, r - 0.6, "snow_block" if snow else "podzol")
        tt = y + round(r * 0.7)
        if snow:
            I.box(x, tt, z, x, tt + 2, z, "spruce_log[axis=y]")
            I.disk(x, tt + 2, z, 1.6, "spruce_leaves", keep=True)
            I.set(x, tt + 3, z, "spruce_leaves")
        else:
            I.set(x, tt, z, "sweet_berry_bush[age=3]")
            I.set(x + 1, tt, z, "fern")
    # низ: наращиваем конус (избегая норы под елью и погреба под ледяной избушкой), корни и сосульки
    I.deepen(R=29, depth=38, keep=2, power=1.05, wobble=5, palette=("dirt", "stone", "andesite", "granite", "stone"),
             seed=23, avoid=((SPRUCE[0], SPRUCE[1] + 2, 6), (ICE_HUT[0] + 1, ICE_HUT[1] + 2, 6)))
    I.underside(rock=("stone", "granite", "dirt"), wall="cobblestone_wall", tip="hanging_roots",
                hang=("hanging_roots",), light=None, density=0.05, maxlen=6, edge_vines="vine", seed=23)
    I.pebbles(14, ("podzol", "stone", "snow_block", "spruce_leaves"), rmin=40, rmax=64, seed=23)
