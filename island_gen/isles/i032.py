"""Остров 32 — Наутилус. «Жемчужная Отмель Ныряльщиков»: круглая песчаная отмель с глубоким жемчужным
бассейном посередине, где живут наутилусы. Бассейн обступают рваные дюны-гряды из ракушечника и
известняка, между ними — пляж ныряльщиков за жемчугом, хижина ловцов на сваях, сушилки сетей."""
import math

NAME = "Жемчужная Отмель Ныряльщиков"
BRIDGE = dict(deck="smooth_quartz", slab="smooth_quartz_slab[type=bottom]", edge="brown_terracotta",
              rail="prismarine_wall", post="calcite", light="sea_lantern")

PR = 7.3      # радиус бассейна
PD = 8        # глубина бассейна (вода y=-1..-8)


def _spiral():
    """Точки осевой линии гребня: (x, z, theta, r)."""
    pts = []
    th = 0.0
    while th < 7.4:
        r = 10.0 * math.exp(0.135 * th)
        pts.append((r * math.cos(th + 0.6), r * math.sin(th + 0.6), th, r))
        th += 0.02
    return pts


def stage1_island(I):
    nz = I.noise(32)
    nb = I.noise(320, 0.07, 0.2)

    def rad(x, z):
        return 31 + 2.0 * nz(x, z) + 2.0 * math.cos(math.atan2(z, x) - 0.6)

    def inside(x, z):
        return math.hypot(x, z) <= rad(x, z)

    def top(x, z):
        d = math.hypot(x, z)
        return 0 if d < rad(x, z) - 3 else -1

    def bot(x, z):
        # закрученное остриё: дно смещается по спирали
        d = math.hypot(x, z)
        a = math.atan2(z, x)
        tw = 3 * math.sin(a * 1 + d * 0.18)
        return -int(6 + (rad(x, z) - d) * 1.15 + tw + 2 * nb(x, z))

    def layers(x, y, z, dep):
        if dep == 0:
            return "sand"
        if dep < 3:
            return "sandstone" if dep == 2 else "sand"
        if y < -22:
            return "dripstone_block" if (x * 7 + y * 3 + z) % 11 == 0 else "calcite"
        return ("smooth_sandstone", "calcite", "diorite")[(y // 3) % 3]

    I.landmass(inside, top, bot, layers)
    # жемчужный бассейн
    for x in range(-9, 10):
        for z in range(-9, 10):
            d = math.hypot(x, z)
            if d <= PR + 1.3:
                for y in range(-PD - 1, 1):
                    I.set(x, y, z, "prismarine_bricks" if d > PR + 0.4 or y == -PD - 1 else "water")
    for x in range(-9, 10):
        for z in range(-9, 10):
            d = math.hypot(x, z)
            if d <= PR + 0.4:
                I.set(x, -PD - 1, z, "sand" if (x + z) % 3 else "gravel")
                I.set(x, -PD - 2, z, "prismarine")
                I.air(x, 0, z)
    # обод бассейна — плиты из тёмного призмарина
    for x in range(-9, 10):
        for z in range(-9, 10):
            d = math.hypot(x, z)
            if PR + 0.4 < d <= PR + 1.6:
                I.set(x, 0, z, "dark_prismarine")
    # рваные дюны-гряды из ракушечника вокруг бассейна: несколько дуг разной высоты, с разрывами
    dn = I.noise(321, 0.06, 0.16)
    for x in range(-30, 31):
        for z in range(-30, 31):
            d = math.hypot(x, z)
            if not (PR + 3 < d < 27) or not I.has(x, 0, z):
                continue
            a = math.atan2(z, x)
            band = math.exp(-((d - 17 - 3 * math.sin(a * 2 + 1)) / 4.5) ** 2)
            h = round(band * (3 + 5 * max(0.0, dn(x, z) + 0.25 * math.sin(a * 3 - 0.7))))
            if math.hypot(x + 13, z - 3) < 6:
                h = max(h, 7 - round(math.hypot(x + 13, z - 3) * 0.6))         # дюна над тайной камерой
            for y in range(1, h + 1):
                I.set(x, y, z, "sand" if y == h else ("sandstone" if y > h - 3 else "smooth_sandstone"))
            if h >= 1:
                I.set(x, 0, z, "sandstone")
    # проходы через дюны на осях (к мостам)
    for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for t in range(PR + 2 if isinstance(PR, int) else 10, 36):
            for w in (-1, 0, 1):
                x, z = ax * t + (w if ax == 0 else 0), az * t + (w if az == 0 else 0)
                for y in range(1, 5):
                    if I.has(x, y, z):
                        I.air(x, y, z)
                pass

def _hut(I):
    # хижина ловцов жемчуга на сваях (юго-восток пляжа)
    cx, cz = 15, 16
    for px in (cx - 3, cx + 3):
        for pz in (cz - 3, cz + 3):
            I.box(px, 1, pz, px, 3, pz, "stripped_birch_log[axis=y]")
    I.box(cx - 3, 3, cz - 3, cx + 3, 3, cz + 3, "birch_planks")
    I.walls(cx - 3, 4, cz - 3, cx + 3, 6, cz + 3, "cyan_terracotta")
    I.clear(cx - 3, 4, cz, cx - 3, 5, cz)
    I.set(cx - 3, 4, cz, "birch_door[facing=west,half=lower,hinge=left]")
    I.set(cx - 3, 5, cz, "birch_door[facing=west,half=upper,hinge=left]")
    for z in range(cz - 2, cz + 3, 2):
        I.set(cx + 3, 5, z, "light_blue_stained_glass_pane")
    for i in range(5):
        for x in range(cx - 4 + i, cx + 5 - i):
            I.set(x, 7 + i, cz - 4 + i, "dark_prismarine_stairs[facing=south]")
            I.set(x, 7 + i, cz + 4 - i, "dark_prismarine_stairs[facing=north]")
        if i < 4:
            for z in range(cz - 3 + i, cz + 4 - i):
                I.set(cx - 4 + i, 7 + i, z, "dark_prismarine")
                I.set(cx + 4 - i, 7 + i, z, "dark_prismarine")
    I.box(cx, 11, cz - 1, cx, 11, cz + 1, "dark_prismarine_slab[type=bottom]")
    # лесенка с пляжа на крыльцо
    for i in range(3):
        I.set(cx - 4 - i, 3 - i, cz, "birch_stairs[facing=east]")
    # внутри: сушилка сетей, корзины жемчуга
    I.set(cx + 2, 4, cz - 2, "barrel[facing=up]"); I.set(cx + 2, 4, cz + 2, "white_bed[facing=north,part=foot]")
    I.set(cx - 1, 4, cz - 2, "cauldron"); I.set(cx, 4, cz - 2, "loom")
    I.set(cx, 6, cz, "sea_lantern")


def _museum(I):
    # кабинет находок ныряльщиков — круглая кальцитовая ротонда (север)
    cx, cz = -4, -20
    I.disk(cx, 0, cz, 4.5, "smooth_quartz")
    for i in range(10):
        a = i * math.pi / 5
        x, z = cx + round(4 * math.cos(a)), cz + round(4 * math.sin(a))
        I.box(x, 1, z, x, 5, z, "quartz_pillar[axis=y]")
    I.disk(cx, 6, cz, 4.5, "calcite")
    I.disk(cx, 7, cz, 3.2, "smooth_quartz_slab[type=bottom]")
    I.disk(cx, 7, cz, 1.5, "brown_terracotta")
    I.set(cx, 8, cz, "lightning_rod")
    # витрины — стеклянные колпаки на подставках
    for (dx, dz, item) in ((2, 0, "nautilus_shell"), (-2, 0, "heart_of_the_sea"), (0, 2, "prismarine_shard"), (0, -2, "turtle_scute")):
        I.set(cx + dx, 1, cz + dz, "chiseled_quartz_block")
        I.set(cx + dx, 2, cz + dz, "glass")
        I.summon("item_display", cx + dx + 0.5, 2.5, cz + dz + 0.5,
                 f'{{item:{{id:"minecraft:{item}",count:1}},transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.6f,0.6f,0.6f]}}}}')
    I.set(cx, 5, cz, "sea_lantern")


def _tower(I):
    # вышка для ныряния у восточного края бассейна
    x, z = 9, -4
    I.box(x, 1, z, x + 1, 7, z + 1, "stripped_birch_wood")
    I.clear(x, 1, z, x, 7, z)
    I.box(x - 1, 8, z - 1, x + 2, 8, z + 2, "birch_planks")
    I.set(x - 2, 8, z, "birch_slab[type=bottom]"); I.set(x - 3, 8, z, "birch_slab[type=bottom]")
    I.box(x, 1, z, x, 7, z, "ladder[facing=east]")
    I.set(x + 1, 1, z, "stripped_birch_wood")
    for (a, b) in ((x + 2, z - 1), (x + 2, z + 2), (x - 1, z + 2)):
        I.set(a, 9, b, "birch_fence")
    I.set(x + 2, 10, z + 2, "sea_lantern")


def stage2_buildings(I):
    _hut(I); _museum(I); _tower(I)
    # причал-мосток из кварца над пляжем к бассейну (юг)
    for z in range(8, 14):
        I.set(-3, 0, z, "smooth_quartz_slab[type=top]") if I.get(-3, 0, z) == "sand" else None
    # ступени, спускающиеся в воду (запад)
    for i in range(4):
        I.set(-8 + i, -1 - i, -1, "prismarine_brick_slab[type=top]")
    # сушилка сетей: столбы и полотнища паутины-сетей между ними
    for x in range(-20, -13, 3):
        I.box(x, 1, 12, x, 4, 12, "stripped_birch_log[axis=y]")
    for x in range(-20, -13):
        I.set(x, 4, 12, "birch_fence") if x % 3 != 1 else None
        if x % 3:
            I.set(x, 3, 12, "cobweb")
    # лодочный сарайчик-навес с перевёрнутой лодкой из плит
    I.box(-22, 1, -6, -22, 3, -6, "birch_fence"); I.box(-22, 1, -12, -22, 3, -12, "birch_fence")
    I.box(-17, 1, -6, -17, 3, -6, "birch_fence"); I.box(-17, 1, -12, -17, 3, -12, "birch_fence")
    I.box(-23, 4, -13, -16, 4, -5, "cyan_terracotta")
    I.box(-21, 1, -10, -18, 1, -8, "dark_oak_slab[type=top]")
    I.box(-20, 2, -10, -19, 2, -8, "dark_oak_slab[type=bottom]")


def stage3_decor(I):
    r = I.rnd
    # бассейн: ламинарии, морская трава, жемчужины-огурцы
    for x in range(-7, 8):
        for z in range(-7, 8):
            if math.hypot(x, z) > PR - 0.2:
                continue
            k = r.random()
            if k < 0.18 and math.hypot(x, z) > 2.5:
                ln = r.randint(2, 6)
                for y in range(-PD, -PD + ln):
                    I.set(x, y, z, "kelp_plant")
                I.set(x, -PD + ln, z, "kelp[age=25]")
            elif k < 0.35:
                I.set(x, -PD, z, "seagrass")
            elif k < 0.40:
                I.set(x, -PD, z, f"sea_pickle[pickles={r.randint(1, 4)},waterlogged=true]")
    for (x, z) in ((1, 1), (-1, -2), (2, -1)):
        I.set(x, -PD, z, "brain_coral_block" if (x + z) % 2 else "horn_coral_block")
        I.set(x, -PD + 1, z, "fire_coral[waterlogged=true]" if x > 0 else "tube_coral[waterlogged=true]")
    # плавник на пляже
    I.line(20, 1, -10, 25, 1, -7, "stripped_oak_log[axis=x]")
    I.line(-12, 1, 22, -9, 1, 25, "stripped_birch_log[axis=z]")
    # фонари пляжа: кальцитовая «чаша-ракушка» с морским фонарём
    for (x, z) in ((10, 10), (-11, 8), (12, -14), (-14, -2), (2, 24), (24, 2)):
        y = I.top(x, z)
        if y is None or y > 1:
            continue
        I.set(x, y + 1, z, "calcite_wall" if False else "diorite_wall")
        I.set(x, y + 2, z, "sea_lantern")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            I.set(x + dx, y + 2, z + dz, "smooth_quartz_slab[type=bottom]")
    # ракушки и пляжная трава
    for x in range(-32, 33):
        for z in range(-32, 33):
            y = I.top(x, z)
            if y is None or y > 0 or I.get(x, y, z) != "sand" or I.has(x, y + 1, z):
                continue
            k = r.random()
            if k < 0.03:
                I.set(x, y + 1, z, "dead_bush")
            elif k < 0.045:
                I.set(x, y + 1, z, "white_carpet")
            elif k < 0.055:
                I.set(x, y + 1, z, "turtle_egg[eggs=1]" if False else "decorated_pot[facing=north]")
    # пальмочки: стволы с наклоном и шапкой листьев
    for (x, z, dx) in ((-24, 6, 1), (6, 26, -1), (23, -3, 0)):
        y = I.top(x, z)
        if y is None:
            continue
        for i in range(6):
            I.set(x + (dx * i) // 3, y + 1 + i, z, "jungle_log[axis=y]")
        tx, ty = x + (dx * 5) // 3, y + 6
        for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2), (3, 1), (-3, -1), (1, -3), (-1, 3)):
            I.set(tx + a, ty + (0 if abs(a) + abs(b) < 3 else -1), z + b, "jungle_leaves")
        I.set(tx, ty + 1, z, "jungle_leaves")
        I.set(tx + 1, ty - 1, z, "cocoa[age=2,facing=west]")


def stage4_secrets(I):
    # Тайная камера ныряльщиков: в западной стене бассейна на глубине -5 узкий проход, который поднимается
    # заполненной водой шахтой в сухую замурованную камеру под дюной. Снаружи — сплошная стена.
    x0 = -int(PR) - 1
    for x in range(x0 - 4, x0 + 1):
        I.set(x, -5, 3, "water"); I.set(x, -6, 3, "prismarine_bricks"); I.set(x, -4, 3, "prismarine_bricks")
        I.set(x, -5, 2, "prismarine_bricks"); I.set(x, -5, 4, "prismarine_bricks")
    sx = x0 - 5
    I.set(sx, -6, 3, "prismarine_bricks")
    for y in range(-5, 0):
        I.set(sx, y, 3, "water")
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (dx, dz) != (1, 0) or y > -5:
                I.set(sx + dx, y, 3 + dz, "prismarine_bricks")
    # сухая камера
    I.box(sx - 3, 0, 0, sx + 1, 4, 6, "calcite")
    I.clear(sx - 2, 0, 1, sx, 2, 5)
    I.set(sx, -1, 3, "water")
    I.box(sx - 2, -1, 1, sx, -1, 5, "smooth_quartz", keep=False)
    I.set(sx, -1, 3, "water")
    I.secret_chest(sx - 2, 0, 3, "east", [("nautilus_shell", 3, "Перламутровая камера"), ("heart_of_the_sea", 1, "Сердце отмели"),
                                         ("prismarine_crystals", 8), ("diamond_spear", 1, "Острога ловца жемчуга")])
    I.set(sx - 2, 0, 1, "sea_pickle[pickles=3,waterlogged=false]")
    # наутилус — в жемчужном бассейне
    I.mob_spawn(0, -4, 0)


def _stage5_body(I):
    # песчаные отмели-спутники с камнями ракушечника и пучками морской травы
    for (cx, cy, cz, r) in ((46, -8, 20, 3.4), (-44, 6, -34, 2.8), (18, 14, -50, 2.4)):
        I.cyl(cx, cy - 3, cy - 1, cz, r, "smooth_sandstone")
        I.cyl(cx, cy - 6, cy - 4, cz, r * 0.55, "calcite")
        I.disk(cx, cy, cz, r * 0.9, "sand")
        I.set(cx + 1, cy + 1, cz, "sandstone"); I.set(cx - 1, cy + 1, cz + 1, "sandstone_slab[type=bottom]")
    # капли воды-кристаллы: сталактиты из кальцита и дрипстоуна под днищем
    for i in range(60):
        a = i * 2.39996
        d = 4 + (i * 29 % 24)
        x, z = int(math.cos(a) * d), int(math.sin(a) * d)
        ys = [y for y in range(-48, 0) if I.has(x, y, z)]
        if not ys:
            continue
        yb = min(ys)
        ln = 1 + i % 4
        for k in range(1, ln + 1):
            th = "base" if k == 1 and ln > 2 else "middle" if k < ln else "tip"
            I.set(x, yb - k, z, f"pointed_dripstone[vertical_direction=down,thickness={th}]")
    # облачка морской пены — рыхлые, неровные
    for (cx, cy, cz, r) in ((-30, 22, 30, 3.2), (-26, 23, 33, 2.4), (-34, 21, 27, 2.0)):
        I.ball(cx, cy, cz, r, "white_stained_glass", squash=0.5)


def stage5_extra(I):
    _stage5_body(I)
    I.prop_falling()   # подпорки под висящий песок/гравий
    # низ: срезаем известняковый «барабан» (бассейн защищён), конус ракушечника, натёчные сталактиты
    I.taper(R=32, depth=42, keep=2, power=1.05, wobble=3, only={"calcite", "diorite", "smooth_sandstone", "sandstone"}, seed=32)
    I.deepen(R=30, depth=38, keep=2, power=1.05, wobble=5, palette=("smooth_sandstone", "calcite", "diorite", "calcite", "tuff"), seed=32)
    I.underside(rock=("calcite", "smooth_sandstone", "diorite"), wall="sandstone_wall",
                tip="pointed_dripstone[vertical_direction=down,thickness=tip]", hang=("dead_tube_coral_block",),
                light="sea_lantern", density=0.05, maxlen=6, seed=32)
    I.pebbles(12, ("sandstone", "calcite", "sand", "smooth_sandstone"), rmin=40, rmax=64, seed=32)
    I.prop_falling()
