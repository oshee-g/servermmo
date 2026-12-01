"""Остров 14 — Спрут. «Чернильный Провал»: морская скала с чёрными базальтовыми утёсами на севере и светлым
пляжем на юге. Посреди острова — глубокий круглый провал с тёмной водой, где живут спруты. Над ним —
промысел «на свет»: два деревянных портала с гирляндами висячих фонарей (спрутов ловят ночью, приманивая
огнями), лодки на шлюпбалках. На краю — кран с водолазным колоколом, на пляже — разбитый парусник
и лагерь уцелевших моряков. Низ острова оброс мёртвыми кораллами и ракушками."""
import math

NAME = "Чернильный Провал"
BRIDGE = dict(deck="dark_oak_planks", slab="dark_oak_slab[type=bottom]", edge="blue_terracotta",
              rail="dark_oak_fence", post="stripped_dark_oak_log[axis=y]", light="sea_lantern")

SURF = {}
POOL = (0, 2)
POOL_R = 7.6
POOL_BOT = -11
SHIP = (16, 16)


def _s(x, z):
    return SURF.get((x, z), 0)


def stage1_island(I):
    I.set_biome("deep_ocean")
    I.set_biome("beach", 0, -48, 6, 40, 60, 40)
    edge, rough, low = I.noise(141, 0.05, 0.13), I.noise(142, 0.1, 0.25), I.noise(143, 0.03, 0.08)
    for x in range(-36, 37):
        for z in range(-36, 37):
            a = math.atan2(z, x)
            R = 28 + 3 * math.sin(2 * a + 1.1) + 2.5 * edge(x, z)
            d = math.hypot(x, z)
            if d > R:
                continue
            k = d / R
            zb = 5 + 6 * math.sin(x * 0.14 + 0.5) + 2 * edge(x * 1.7, 3)    # извилистая граница пляжа
            north = max(0.0, (zb - z) / 30)                     # к северу — утёсы
            cliff = 3 + 26 * north ** 0.85 * min(1.0, (1 - k) * 3.2) + 3 * rough(x, z) * min(1.0, north * 3)
            beach = 1 + round(0.6 * rough(x, z))
            top = round(max(beach, cliff)) if z < zb else beach
            SURF[(x, z)] = top
            bot = round(-6 - 30 * (1 - k) ** 1.3 + 4 * low(x, z))
            for y in range(bot, top + 1):
                dep = top - y
                if top <= 2 and dep < 3:
                    b = "sand" if dep < 2 else "sandstone"
                elif dep == 0:
                    b = "grass_block" if top < 10 and rough(x * 2, z * 2) > 0 else ("basalt[axis=y]" if (x + z) % 3 else "smooth_basalt")
                elif y > -4:
                    b = ("blackstone", "basalt[axis=y]", "deepslate", "smooth_basalt")[(y + x) % 4]
                else:
                    b = ("deepslate", "tuff", "deepslate", "cobbled_deepslate", "calcite")[(y * 2 + z) % 5]
                I.set(x, y, z, b)
    # провал-пасть
    px, pz = POOL
    for x in range(px - 11, px + 12):
        for z in range(pz - 11, pz + 12):
            d = math.hypot(x - px, z - pz) + 0.8 * edge(x * 2, z * 2)
            if d <= POOL_R:
                I.set(x, POOL_BOT - 1, z, "black_concrete" if (x + z) % 2 else "deepslate")
                for y in range(POOL_BOT, 1):
                    I.set(x, y, z, "water")
                for y in range(1, 30):
                    I.air(x, y, z)
            elif d <= POOL_R + 1.8:
                t = _s(x, z)
                for y in range(POOL_BOT - 1, max(t, 1) + 1):
                    I.set(x, y, z, I.get(x, y, z) if y < -2 else ("smooth_basalt" if y < max(t, 1) else "basalt[axis=y]"))
                for y in range(POOL_BOT, 1):
                    if not I.has(x, y, z):
                        I.set(x, y, z, "deepslate")
                SURF[(x, z)] = max(t, 1)
    for (x, z) in list(SURF):
        for y in range(POOL_BOT, 1):
            if I.get(x, y, z) == "water":
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not I.has(x + a, y, z + b):
                        I.set(x + a, y, z + b, "deepslate")


def stage2_buildings(I):
    px, pz = POOL
    # ---------- разбитый парусник на пляже ----------
    sx, sz = SHIP
    g = 2
    L = 11
    for i in range(-L, L + 1):
        w = 3.4 * math.sqrt(max(0.0, 1 - (i / (L + 1)) ** 2))
        for y in range(0, 6):
            hw = w * (0.45 + 0.11 * y)
            for j in range(-4, 5):
                if abs(j) <= hw:
                    x, z = sx + i, sz + j
                    edge = abs(j) > hw - 1
                    if y == 0 or edge:
                        b = "dark_oak_planks" if (i + y) % 4 else "stripped_dark_oak_log[axis=x]"
                        if edge and y in (2, 3) and (i % 6 == 0):
                            b = "dark_oak_planks" if i < 0 else None             # пробоины в борту
                        I.set(x, g + y, z, b)
            if y == 5:
                for j in range(-3, 4):
                    if abs(j) <= hw:
                        I.set(sx + i, g + 5, sz + j, "spruce_planks" if (i % 5) else "spruce_trapdoor[facing=north,half=top,open=false]")
    # корма с каютой, бушприт
    I.box(sx - L + 1, g + 6, sz - 2, sx - L + 4, g + 8, sz + 2, "dark_oak_planks")
    I.box(sx - L + 2, g + 6, sz - 1, sx - L + 3, g + 7, sz + 1, None)
    I.set(sx - L + 4, g + 7, sz, "glass_pane")
    I.box(sx - L + 1, g + 9, sz - 2, sx - L + 4, g + 9, sz + 2, "dark_oak_slab[type=bottom]")
    I.line(sx + L, g + 5, sz, sx + L + 5, g + 8, sz, "dark_oak_fence")
    # мачта (сломанная, наклонена)
    mx, mz = sx + 2, sz
    for y in range(g + 6, g + 20):
        I.set(mx + (y - g - 6) // 6, y, mz, "stripped_spruce_log[axis=y]")
    I.box(mx - 4, g + 15, mz, mx + 5, g + 15, mz, "spruce_fence")
    for y in range(g + 10, g + 15):                                # порванный парус
        for x in range(mx - 3, mx + 5):
            if (x * 3 + y) % 7 not in (0, 1):
                I.set(x, y, mz + 1, "white_wool" if (x + y) % 5 else "light_gray_wool")
    I.ship_mast = (mx, mz)
    # носовая фигура — русалка из бирюзы
    I.set(sx + L + 1, g + 4, sz, "cyan_terracotta"); I.set(sx + L + 1, g + 5, sz, "prismarine")

    # ---------- кран с водолазным колоколом на краю провала ----------
    cx, cz = px - 10, pz + 4
    t = _s(cx, cz)
    I.box(cx - 1, t + 1, cz - 1, cx + 1, t + 1, cz + 1, "stone_bricks")
    I.box(cx, t + 2, cz, cx, t + 13, cz, "stripped_dark_oak_log[axis=y]")
    for k in range(9):
        I.set(cx + k, t + 13 + (1 if k < 2 else 0), cz - k // 3, "dark_oak_planks")
    bxs, bzs = cx + 8, cz - 2
    I.box(bxs, t + 4, bzs, bxs, t + 12, bzs, "iron_chain[axis=y]")
    I.line(cx, t + 12, cz, cx + 3, t + 4, cz, "iron_chain[axis=y]")      # растяжка
    bell_y = 3
    for y in range(bell_y, bell_y + 4):                               # колокол: медный купол со стеклом
        r = 2.4 - max(0, y - bell_y - 1) * 0.6
        I.disk(bxs, y, bzs, r, "waxed_copper_block" if y > bell_y + 1 else "waxed_cut_copper", hollow=y < bell_y + 3)
    for (a, b) in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        I.set(bxs + a, bell_y + 1, bzs + b, "glass")
    I.set(bxs, bell_y + 2, bzs, "sea_lantern")
    # лебёдка
    I.set(cx + 1, t + 2, cz, "dark_oak_log[axis=x]"); I.set(cx + 2, t + 2, cz, "grindstone[face=floor,facing=east]")

    # ---------- лагерь уцелевших моряков ----------
    for (x, z, col) in ((6, 24, "blue_wool"), (-6, 22, "white_wool")):
        t = _s(x, z)
        for k in range(3):
            I.box(x - 2 + k, t + 1 + k, z - 2, x - 2 + k, t + 1 + k, z + 2, col)
            I.box(x + 2 - k, t + 1 + k, z - 2, x + 2 - k, t + 1 + k, z + 2, col)
        I.box(x - 1, t + 1, z - 2, x + 1, t + 2, z + 2, None)
        I.set(x, t + 1, z - 2, None)
        I.set(x, t + 3, z, col)
        I.set(x - 1, t + 1, z + 1, "barrel[facing=up]")
    I.set(0, _s(0, 26) + 1, 26, "campfire[lit=true]")
    for (x, z) in ((1, 27), (-1, 25), (2, 25)):
        I.set(x, _s(x, z) + 1, z, "spruce_log[axis=x]") if (x, z) != (2, 25) else I.set(x, _s(x, z) + 1, z, "barrel[facing=up]")

    _weather_ship(I)

def _weather_ship(I):
    # старение парусника по гайду о кораблекрушениях: смешанные доски-заплаты, мох и подтёки в тени, нижний пояс
    # занесён песком, пушка торчит из пробоины, сломанный якорь в песке, порванный парус на медных цепях
    sx, sz = SHIP
    for (x, y, z), b in list(I.v.d.items()):
        if abs(x - sx) <= 12 and abs(z - sz) <= 5 and 2 <= y <= 8 and b in ("dark_oak_planks",):
            h = (x * 7 + y * 11 + z * 5) % 13
            if h == 0:
                I.set(x, y, z, "spruce_planks")
            elif h == 1:
                I.set(x, y, z, "oak_planks")
            elif h == 2 and z < sz:
                I.set(x, y, z, "mossy_cobblestone" if y == 2 else "stripped_dark_oak_wood[axis=y]")
    for x in range(sx - 11, sx + 12):                      # песок занёс нижний пояс
        for z in (sz - 4, sz - 3, sz + 3, sz + 4):
            if (x, z) in SURF and not I.has(x, 2, z):
                I.set(x, 2, z, "sand"); I.set(x, 1, z, "sandstone")
    for (dx, dz) in ((-6, -3), (0, -3), (6, 3)):           # иллюминаторы
        I.set(sx + dx, 4, sz + dz, "dark_oak_trapdoor[facing=" + ("north" if dz < 0 else "south") + ",half=bottom,open=true]")
    I.set(sx - 6, 5, sz + 3, "iron_block"); I.set(sx - 6, 5, sz + 4, "polished_blackstone_stairs[facing=south,half=bottom]")
    ax, az = sx + 16, sz - 4                               # якорь
    if (ax, az) in SURF:
        t = _s(ax, az)
        I.set(ax, t + 1, az, "iron_block"); I.set(ax, t + 2, az, "iron_bars"); I.set(ax + 1, t + 1, az, "iron_trapdoor[facing=east,half=bottom,open=true]")
        I.line(ax, t + 3, az, sx + 11, 6, sz, "iron_chain[axis=x]")


def stage3_decor(I):
    px, pz = POOL
    mx, mz = I.ship_mast
    # промысел «на свет»: два портала-арки над провалом с гирляндами висячих фонарей
    for (ax, az, along) in ((px - 1, pz, "x"), (px, pz + 2, "z")):
        span = 9
        for s_ in (-span, span):
            x, z = (ax + s_, az) if along == "x" else (ax, az + s_)
            g = max(1, _s(x, z))
            I.box(x, g + 1, z, x, g + 9, z, "stripped_dark_oak_log[axis=y]")
            I.set(x, g + 1, z + (1 if along == "x" else 0), "dark_oak_fence")
        for k in range(-span, span + 1):
            x, z = (ax + k, az) if along == "x" else (ax, az + k)
            yb = 10 + round(1.5 * (1 - (k / span) ** 2))
            I.set(x, yb, z, f"stripped_dark_oak_log[axis={along}]")
            if k % 2 == 0 and abs(k) < span:
                drop = 2 + (k * 3) % 3
                for d in range(1, drop):
                    I.set(x, yb - d, z, "iron_chain[axis=y]")
                I.set(x, yb - drop, z, "sea_lantern" if k % 4 == 0 else "lantern[hanging=true]")
    # лодки на шлюпбалках у западного края провала
    for (bx, bz) in ((px - 11, pz - 3), (px - 11, pz + 4)):
        g = max(1, _s(bx, bz))
        I.box(bx, g + 1, bz, bx, g + 6, bz, "dark_oak_fence")
        I.set(bx + 1, g + 6, bz, "dark_oak_fence"); I.set(bx + 2, g + 6, bz, "dark_oak_fence")
        I.set(bx + 2, g + 5, bz, "iron_chain[axis=y]")
        for k in range(-2, 3):
            I.set(bx + 2 + k, g + 4, bz, "spruce_slab[type=top]")
            if abs(k) < 2:
                I.set(bx + 2 + k, g + 5, bz - 1, "spruce_trapdoor[facing=north,half=bottom,open=true]")
                I.set(bx + 2 + k, g + 5, bz + 1, "spruce_trapdoor[facing=south,half=bottom,open=true]")
    # обломки корабля на пляже, бочки, канаты
    for (x, z, b) in ((10, 6, "barrel[facing=east]"), (24, 10, "dark_oak_planks"), (22, 24, "barrel[facing=up]"),
                      (4, 14, "dark_oak_slab[type=bottom]"), (27, 18, "spruce_trapdoor[facing=north,half=bottom,open=false]")):
        if (x, z) in SURF:
            I.set(x, _s(x, z) + 1, z, b)
    # трава и пляжная зелень, мох на утёсах
    for (x, z), t in SURF.items():
        if I.has(x, t + 1, z):
            continue
        b = I.get(x, t, z)
        r = I.rnd.random()
        if b == "sand" and r < 0.03:
            I.set(x, t + 1, z, "dead_bush")
        elif b == "sand" and r < 0.05:
            I.set(x, t + 1, z, "short_dry_grass")
        elif b == "grass_block":
            if r < 0.1:
                I.set(x, t + 1, z, "short_grass")
            elif r < 0.12:
                I.set(x, t + 1, z, "fern")
        elif b in ("basalt[axis=y]", "smooth_basalt") and r < 0.05:
            I.set(x, t + 1, z, "glow_lichen[down=true]")
    # водоросли в провале
    for x in range(px - 8, px + 9):
        for z in range(pz - 8, pz + 9):
            if I.get(x, POOL_BOT, z) == "water" and (x * 5 + z * 3) % 6 == 0:
                for k in range(3 + (x + z) % 5):
                    if I.get(x, POOL_BOT + k + 1, z) != "water":
                        break
                    I.set(x, POOL_BOT + k, z, "kelp_plant")
                if I.get(x, POOL_BOT, z) == "kelp_plant":
                    y = POOL_BOT
                    while I.get(x, y + 1, z) == "kelp_plant":
                        y += 1
                    I.set(x, y, z, "kelp")
            elif I.get(x, POOL_BOT, z) == "water" and (x + z * 7) % 9 == 0:
                I.set(x, POOL_BOT, z, "sea_pickle[pickles=2,waterlogged=true]")
    # чернильные пятна: чёрный бетон на камнях вокруг провала
    for (x, z) in ((px + 9, pz + 1), (px - 9, pz - 2), (px + 2, pz - 10), (px - 3, pz + 9), (px + 7, pz + 7)):
        if (x, z) in SURF:
            I.set(x, _s(x, z), z, "black_concrete")
            I.set(x + 1, _s(x + 1, z), z, "black_concrete") if (x + 1, z) in SURF else None
    # маяк-фонари на утёсах из обломков рей
    for (x, z) in ((-14, -16), (10, -20), (-22, -6)):
        t = _s(x, z)
        I.box(x, t + 1, z, x, t + 3, z, "dark_oak_fence")
        I.set(x, t + 4, z, "sea_lantern")


def stage4_secrets(I):
    # по плану секреток нет — только моб: спрут в глубоком провале
    px, pz = POOL
    spot = next((px + a, POOL_BOT + 4, pz + c) for a in range(-4, 5) for c in range(-4, 5)
                if all(I.get(px + a, POOL_BOT + 4 + k, pz + c) == "water" for k in (0, 1)))
    I.mob_spawn(*spot)


def stage5_extra(I):
    # мёртвые кораллы и ракушки под островом
    corals = ("dead_brain_coral_block", "dead_tube_coral_block", "dead_horn_coral_block", "dead_fire_coral_block", "dead_bubble_coral_block")
    for i in range(14):
        a = i * math.tau / 14
        for rr in (8, 16):
            x, z = round(math.cos(a) * rr), round(math.sin(a) * rr)
            bt = min((y for y in range(-48, 3) if I.has(x, y, z)), default=None)
            if bt is None:
                continue
            ln = 2 + (i + rr) % 5
            for k in range(1, ln + 1):
                if bt - k < -47:
                    break
                I.set(x, bt - k, z, corals[(i + k) % 5])
            I.set(x + 1, bt - 1, z, "bone_block[axis=y]")
    # обломки и бочки, парящие вокруг
    for (x, y, z, b) in ((40, 4, 10, "barrel[facing=up]"), (-38, 8, 20, "dark_oak_planks"), (30, -6, -36, "barrel[facing=north]"),
                         (-20, 14, 44, "spruce_trapdoor[facing=north,half=bottom,open=false]")):
        I.set(x, y, z, b)
        I.set(x, y - 1, z, "dark_oak_slab[type=top]")
        I.set(x + 1, y - 1, z, "dark_oak_slab[type=top]")
    # чернильное облако — сгусток чёрного стекла, выпущенный спрутом
    for (x, y, z, r) in ((-30, 22, -34, 4.0), (-24, 26, -38, 3.0), (-34, 18, -40, 2.6)):
        I.ball(x, y, z, r, "black_stained_glass", squash=0.8)
    # кекуры-столбы
    for (x, z, h) in ((44, -10, 12), (38, -24, 7), (-44, -4, 9)):
        for y in range(-8, h - 8):
            I.disk(x, y, z, 2.0 - (y + 8) * 0.07, "basalt[axis=y]" if y % 3 else "blackstone")
    # низ: срезаем базальтовый «барабан», сталактиты базальта с мёртвыми кораллами и костями
    I.taper(R=31, depth=36, keep=3, power=1.15, wobble=3,
            only={"blackstone", "basalt", "deepslate", "smooth_basalt", "tuff", "cobbled_deepslate", "calcite", "sandstone"}, seed=14)
    I.deepen(R=30, depth=38, keep=2, power=1.1, wobble=5, palette=("basalt[axis=y]", "deepslate", "blackstone", "tuff", "calcite"),
             seed=14, avoid=((-12, 6, 4),))
    I.underside(rock=("smooth_basalt", "deepslate", "blackstone"), wall="blackstone_wall", tip="dead_tube_coral_block",
                hang=("bone_block[axis=y]", "dead_brain_coral_block"), light="sea_lantern", density=0.05, maxlen=6, seed=14)
    I.pebbles(14, ("basalt[axis=y]", "blackstone", "dead_fire_coral_block", "sand"), rmin=40, rmax=64, seed=14)
    I.prop_falling()
