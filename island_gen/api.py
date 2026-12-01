"""API острова. Каждый модуль isles/iNNN.py получает объект Isle и строит остров в 5 этапов:

    stage1_island(I)    - рельеф самого острова (камень, земля, вода/лава, пещеры)
    stage2_buildings(I) - постройки
    stage3_decor(I)     - украшения (растительность, фонари, мелкие детали)
    stage4_secrets(I)   - секретки (I.secret_sign / I.secret_chest / I.secret_spot) + точка моба I.mob_spawn
    stage5_extra(I)     - дополнительное наполнение: островки-спутники вокруг, сталактиты, облака и т.п.

Система координат: x/z - локальные относительно центра острова (0,0), допустимо |x|,|z| <= 72.
y - относительно «уровня острова»: 0 = примерно верх основного рельефа; допустимо -48 <= y <= 60.
"""
import math, random
from core import Vox

LIMIT_XZ = 72
LIMIT_Y = (-48, 60)

ATTACHED_HINT = ("torch", "sign", "button", "lever", "ladder", "vine", "lantern", "carpet", "rail", "door", "bed",
                 "banner", "flower", "sapling", "grass", "fern", "bush", "mushroom", "petals", "candle", "pressure_plate",
                 "dripleaf", "lichen", "roots", "sprouts", "fungus", "lily", "kelp", "seagrass", "coral", "pickle",
                 "amethyst_cluster", "_bud", "chain", "head", "skull", "pot", "tripwire", "redstone_wire", "repeater",
                 "comparator", "cocoa", "wheat", "carrots", "potatoes", "beetroots", "berry", "cane", "cactus", "bamboo",
                 "azalea", "web", "frogspawn", "pointed_dripstone", "spore", "moss_carpet", "snow[", "hanging", "eyeblossom",
                 "torchflower", "pitcher", "leaf_litter", "firefly", "cactus_flower", "dead_bush", "short_dry_grass", "tall_dry_grass")


class Isle:
    def __init__(self, num, plan):
        self.n = num
        self.plan = plan
        self.v = Vox()
        self.stage = 0
        self.stage_of = {}
        self.rnd = random.Random(num * 100003 + 17)  # предрешённый сид: один и тот же остров всегда
        self.entities = []      # (x, y, z, entity_id, snbt)  - float координаты
        self.secrets = []       # dict(kind, num, x, y, z, ...)
        self.mob = None
        self.biomes = []        # (x1,y1,z1,x2,y2,z2,biome)
        self.bridge = None      # палитра моста, задаётся модулем (BRIDGE)
        self._queues = {"sign": list(plan["sign_nums"]), "chest": list(plan["chest_nums"]), "spot": list(plan["spot_nums"])}

    # ---------- блоки ----------
    def set(self, x, y, z, b, keep=False):
        x, y, z = int(round(x)), int(round(y)), int(round(z))
        if b is not None and b.endswith("_leaves"):
            b += "[persistent=true]"
        if keep and (x, y, z) in self.v.d:
            return
        self.v.set(x, y, z, b)
        if b is None:
            self.stage_of.pop((x, y, z), None)
        else:
            self.stage_of[(x, y, z)] = self.stage

    def taper(self, R, depth=30, keep=3, power=1.4, cx=0, cz=0, only=None, wobble=4, seed=0, tops=None):
        """Срезать «барабан»: всё, что ниже профиля перевёрнутого рваного конуса, удаляется.
        Профиль: низ = верх_колонки - keep - depth*(1-d/R)^power (+ рваность wobble).
        only — множество имён блоков, которые можно срезать (природные породы острова); остальное не трогается."""
        nz = self.noise(9000 + seed, 0.06, 0.18)
        cols = dict(tops) if tops else {}
        if not tops:
            for (x, y, z) in self.v.d:
                if (x, z) not in cols or y > cols[(x, z)]:
                    cols[(x, z)] = y
        cut = []
        for (x, y, z), b in self.v.d.items():
            d = math.hypot(x - cx, z - cz)
            if d > R * 1.08:
                continue                                  # спутники и дальние детали не трогаем
            if (x, z) not in cols:
                continue
            k = min(1.0, d / R)
            lim = cols[(x, z)] - keep - depth * (1 - k) ** power + wobble * nz(x, z)
            if y < lim and (only is None or block_name(b) in only):
                wet = False
                for (a, c, e) in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, 2, 0), (2, 0, 0), (-2, 0, 0), (0, 0, 2), (0, 0, -2)):
                    nb = self.v.d.get((x + a, y + c, z + e))
                    if nb and block_name(nb) in ("water", "lava"):
                        wet = True
                        break
                if not wet:
                    cut.append((x, y, z))
        for c in cut:
            self.v.d.pop(c, None)
            self.stage_of.pop(c, None)
        return len(cut)

    def deepen(self, R, depth=32, keep=3, power=1.3, palette=("stone", "andesite", "cobblestone"), cx=0, cz=0,
               wobble=4, seed=0, band=3, avoid=()):
        """Нарастить «блин» до рваного перевёрнутого конуса: под каждой колонкой в радиусе R достраиваем породу
        до профиля верх - keep - depth*(1-d/R)^power. palette — слои сверху вниз (каждые band блоков)."""
        nz = self.noise(9100 + seed, 0.06, 0.18)
        cols, bots = {}, {}
        for (x, y, z) in self.v.d:
            if math.hypot(x - cx, z - cz) > R * 1.02:
                continue
            if (x, z) not in cols or y > cols[(x, z)]:
                cols[(x, z)] = y
            if (x, z) not in bots or y < bots[(x, z)]:
                bots[(x, z)] = y
        added = 0
        for (x, z), top in cols.items():
            if any(math.hypot(x - ax, z - az) <= ar for (ax, az, ar) in avoid):
                continue                                   # не засыпать тайники/лазы/спирали под островом
            k = min(1.0, math.hypot(x - cx, z - cz) / R)
            target = round(min(top, 4) - keep - depth * (1 - k) ** power + wobble * nz(x, z))
            target = max(-47, target)
            for y in range(target, bots[(x, z)]):
                if not self.has(x, y, z):
                    self.set(x, y, z, palette[((bots[(x, z)] - y) // band + (x + z) % 2 * (1 if (y % 5 == 0) else 0)) % len(palette)])
                    added += 1
        return added

    def underside(self, rock=("stone", "cobblestone", "andesite"), wall="cobblestone_wall", tip=None,
                  hang=("hanging_roots",), light=None, density=0.06, maxlen=7, edge_vines=None, seed=0):
        """Разъеденный низ по правилам строителей: под нижними клетками — сталактиты разной длины
        (сверху полные блоки rock, ниже стена wall — тоньше, на конце tip), под частью — висячие корни/лозы hang,
        редкие огоньки light в нишах; edge_vines — блок лиан, свисающих с боков кромки."""
        rnd = random.Random(self.n * 15485863 + seed)
        bottom = {}
        for (x, y, z) in self.v.d:
            if (x, z) not in bottom or y < bottom[(x, z)]:
                bottom[(x, z)] = y
        cells = sorted(bottom.items())
        for (x, z), by in cells:
            if self.has(x, by - 1, z):
                continue
            r = rnd.random()
            rim = sum((x + a, z + c) not in bottom for a in (-2, 0, 2) for c in (-2, 0, 2))
            if rim and r < density * 0.35:
                ln = rnd.randint(1, 2)                       # на кромке — только короткие зубцы, без «занавеса»
                for k in range(1, ln + 1):
                    if by - k >= -47:
                        self.set(x, by - k, z, wall if k == ln else rock[0], keep=True)
            elif rim:
                pass
            elif r < density:
                ln = rnd.randint(2, maxlen)
                full = max(1, ln // 2)
                for k in range(1, ln + 1):
                    y = by - k
                    if y < -47:
                        break
                    if k <= full:
                        self.set(x, y, z, rock[(k + x) % len(rock)], keep=True)
                    elif k < ln or tip is None:
                        self.set(x, y, z, wall, keep=True)
                    else:
                        self.set(x, y, z, tip, keep=True)
                if ln >= 5 and rnd.random() < 0.5:        # «плечо» у основания толстых сталактитов
                    for (a, c) in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                        if rnd.random() < 0.5 and not self.has(x + a, by - 1, z + c):
                            self.set(x + a, by - 1, z + c, rock[0], keep=True)
            elif r < density + 0.05 and hang:
                ln = rnd.randint(1, 3)
                for k in range(1, ln + 1):
                    if by - k < -47:
                        break
                    hb = hang[rnd.randrange(len(hang))]
                    if hb == "hanging_roots" and k > 1:
                        break
                    self.set(x, by - k, z, hb, keep=True)
            elif light and r < density + 0.058:
                self.set(x, by, z, light)
        if edge_vines:
            # лианы на кромке: клетки, у которых сбоку пусто — свисают на 2-5 блоков
            tops = {}
            for (x, y, z) in self.v.d:
                if (x, z) not in tops or y > tops[(x, z)]:
                    tops[(x, z)] = y
            for (x, z), ty in tops.items():
                for (a, c, face) in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
                    if (x + a, z + c) in tops or rnd.random() > 0.12:
                        continue
                    props = dict(east="false", west="false", north="false", south="false", up="false")
                    props[face] = "true"
                    st = edge_vines + "[" + ",".join(f"{k}={v}" for k, v in props.items()) + "]" if edge_vines == "vine" else edge_vines
                    for k in range(rnd.randint(2, 5)):
                        y = ty - 1 - k
                        if self.has(x + a, y, z + c) or not self.has(x, y, z):
                            break
                        self.set(x + a, y, z + c, st)
                    break

    def pebbles(self, n, palette=("stone", "cobblestone", "andesite"), rmin=30, rmax=60, ymin=-30, ymax=20, seed=0):
        """«Камешки» 1-5 блоков вокруг/под островом — ощущение дрейфа. palette — блоки этого острова."""
        rnd = random.Random(self.n * 7919 + seed)
        for i in range(n):
            a = rnd.random() * math.tau
            r = rnd.uniform(rmin, rmax)
            x, z = round(math.cos(a) * r), round(math.sin(a) * r)
            y = rnd.randint(ymin, ymax)
            size = rnd.choice((1, 1, 2, 2, 3))
            for k in range(size):
                dx, dy, dz = (k % 2, -(k // 2), (k // 2) % 2) if size > 1 else (0, 0, 0)
                self.set(x + dx, y + dy, z + dz, palette[(i + k) % len(palette)], keep=True)

    def organic_tree(self, x, y, z, log, leaves, height=12, trunk=1, lean=(0, 0), seed=0, roots=True,
                     root_floor=("rooted_dirt", "coarse_dirt"), crown=1.0):
        """Органичное дерево по правилам строителей: расширение у корней, корни-дуги, ветви Y-развилками во все
        стороны, крона из отдельных округлых облачков у концов ветвей с просветами, лёгкий наклон.
        log — блок бревна без [axis] (например 'oak_log'), leaves — листва. Возвращает список концов ветвей."""
        rnd = random.Random(self.n * 104729 + seed * 31 + x * 7 + z)
        lx, lz = lean
        tips = []
        def L(ax):
            return f"{log}[axis={ax}]"
        # ствол (trunk=1 -> 1x1, 2 -> 2x2), с наклоном к вершине
        for k in range(height):
            t = k / max(1, height - 1)
            cx = x + round(lx * t * t * 3)
            cz = z + round(lz * t * t * 3)
            for a in range(trunk):
                for b in range(trunk):
                    self.set(cx + a, y + k, cz + b, L("y"))
            if k < 2 and trunk > 1:                      # расширение у основания
                for (a, b) in ((-1, 0), (trunk, 0), (0, -1), (0, trunk), (-1, trunk - 1), (trunk, trunk - 1)):
                    if rnd.random() < 0.7 - k * 0.3:
                        self.set(cx + a, y + k, cz + b, L("y"))
        top = (x + round(lx * 3), y + height, z + round(lz * 3))
        # корни-дуги
        if roots:
            for i in range(4 + trunk * 2):
                ang = i * math.tau / (4 + trunk * 2) + rnd.uniform(-0.3, 0.3)
                ln = rnd.randint(3, 4 + trunk * 2)
                for k in range(1, ln + 1):
                    rx = x + round(math.cos(ang) * (k + trunk / 2 - 0.5))
                    rz = z + round(math.sin(ang) * (k + trunk / 2 - 0.5))
                    ry = y + (1 if k < ln // 2 else 0) - (1 if k == ln else 0)
                    ax = "x" if abs(math.cos(ang)) > abs(math.sin(ang)) else "z"
                    self.set(rx, ry, rz, L(ax))
                    if k == ln and root_floor:
                        self.set(rx + 1, y - 1, rz, root_floor[i % len(root_floor)])
        # ветви: от верхней трети ствола, Y-развилки
        def branch(sx, sy, sz, ang, rise, length, depth):
            ex, ey, ez = sx, sy, sz
            for k in range(1, length + 1):
                ex = sx + round(math.cos(ang) * k)
                ez = sz + round(math.sin(ang) * k)
                ey = sy + round(rise * k)
                ax = "x" if abs(math.cos(ang)) > abs(math.sin(ang)) else "z"
                self.set(ex, ey, ez, L(ax if rise < 0.8 else "y"))
            if depth > 0:
                for s in (-1, 1):
                    branch(ex, ey, ez, ang + s * rnd.uniform(0.4, 0.8), rise + 0.2, max(2, length - 2), depth - 1)
            else:
                tips.append((ex, ey, ez))
        nb = 3 + trunk + rnd.randint(0, 1)
        for i in range(nb):
            ang = i * math.tau / nb + rnd.uniform(-0.4, 0.4)
            hy = y + round(height * rnd.uniform(0.55, 0.9))
            branch(top[0], hy, top[2], ang, rnd.uniform(0.3, 0.7), max(2, round(rnd.randint(3, 3 + trunk * 2) * crown)), 1 if crown > 0.7 else 0)
        tips.append(top)
        # крона: облачка у концов ветвей, приплюснутые, с неровным краем
        for (ex, ey, ez) in tips:
            r = (rnd.uniform(2.0, 3.0) + trunk * 0.4) * (0.55 + 0.45 * crown)
            for a in range(int(-r) - 1, int(r) + 2):
                for c in range(int(-r) - 1, int(r) + 2):
                    for b in range(-2, 3):
                        d = math.sqrt(a * a + c * c + (b * 1.6) ** 2)
                        if d <= r - rnd.random() * 0.8:
                            self.set(ex + a, ey + b + 1, ez + c, leaves, keep=True)
        return tips

    def conifer(self, x, y, z, log="spruce_log", leaves="spruce_leaves", height=12, trunk=1, seed=0, snow=False):
        """Органичная ель: ярусы-«юбки» неровной ширины с опущенными концами лап, из ствола торчат сучья,
        макушка тонкая, у основания корни-упоры. snow — снег на лапах."""
        rnd = random.Random(self.n * 3571 + seed * 13 + x * 5 + z)
        for k in range(height):
            for a in range(trunk):
                for b in range(trunk):
                    self.set(x + a, y + k, z + b, f"{log}[axis=y]")
        for (a, b) in ((-1, 0), (trunk, 0), (0, -1), (0, trunk)):
            if rnd.random() < 0.8:
                self.set(x + a, y, z + b, f"{log}[axis=y]")
        cx, cz = x + (trunk - 1) / 2, z + (trunk - 1) / 2
        k = 3
        while k < height + 1:
            t = k / height
            R = (1 - t) * (2.2 + trunk * 1.4 + height * 0.12) + 0.6
            R *= rnd.uniform(0.85, 1.15)
            for a in range(int(-R) - 2, int(R) + 3):
                for b in range(int(-R) - 2, int(R) + 3):
                    ang = math.atan2(b, a)
                    rr = R * (1 + 0.18 * math.sin(ang * 5 + k))       # лапы-лучи
                    d = math.hypot(a, b)
                    if d <= rr:
                        droop = 1 if d > rr - 1.2 and R > 2 else 0     # концы лап опущены
                        px, pz = round(cx + a), round(cz + b)
                        self.set(px, y + k - droop, pz, leaves, keep=True)
                        if snow and not droop and d > trunk:
                            self.set(px, y + k + 1, pz, "snow[layers=1]", keep=True)
            if R > 2.2:                                           # сучок, торчащий из яруса
                ang = rnd.random() * math.tau
                for q in range(1, int(R)):
                    ax = "x" if abs(math.cos(ang)) > abs(math.sin(ang)) else "z"
                    self.set(round(cx + math.cos(ang) * q), y + k, round(cz + math.sin(ang) * q), f"{log}[axis={ax}]")
            k += 2 if rnd.random() < 0.7 else 3
        for q in range(2):
            self.set(round(cx), y + height + q, round(cz), leaves)
        if snow:
            self.set(round(cx), y + height + 2, round(cz), "snow[layers=2]", keep=True)

    def prop_falling(self):
        """Подпереть висящие сыпучие блоки (песок/гравий/порошок): под каждым ставится устойчивый
        «родственник» (sand->sandstone, red_sand->red_sandstone, прочее -> tuff/stone). Вызывать в конце этапа."""
        sup = {"sand": "sandstone", "red_sand": "red_sandstone", "suspicious_sand": "sandstone",
               "gravel": "tuff", "suspicious_gravel": "tuff"}
        for (x, y, z), b in list(self.v.d.items()):
            if is_gravity(b) and (x, y - 1, z) not in self.v.d:
                self.set(x, y - 1, z, sup.get(block_name(b), "stone"))

    def air(self, x, y, z):
        """Явно вырезать блок (удаляет из карты: при постройке там просто ничего не ставится, т.е. воздух)."""
        self.set(x, y, z, None)

    def get(self, x, y, z):
        return self.v.get(int(round(x)), int(round(y)), int(round(z)))

    def has(self, x, y, z):
        return (int(round(x)), int(round(y)), int(round(z))) in self.v.d

    def box(self, x1, y1, z1, x2, y2, z2, b, keep=False):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self.set(x, y, z, b, keep)

    def clear(self, x1, y1, z1, x2, y2, z2):
        self.box(x1, y1, z1, x2, y2, z2, None)

    def walls(self, x1, y1, z1, x2, y2, z2, b):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.set(x, y, z1, b); self.set(x, y, z2, b)
            for z in range(min(z1, z2), max(z1, z2) + 1):
                self.set(x1, y, z, b); self.set(x2, y, z, b)

    def disk(self, cx, y, cz, r, b, keep=False, hollow=False):
        ri = int(math.ceil(r)) + 1
        for x in range(-ri, ri + 1):
            for z in range(-ri, ri + 1):
                d = math.hypot(x, z)
                if d <= r + 0.3 and (not hollow or d > r - 1.0):
                    self.set(cx + x, y, cz + z, b, keep)

    def cyl(self, cx, y1, y2, cz, r, b, hollow=False, keep=False):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.disk(cx, y, cz, r, b, keep=keep, hollow=hollow)

    def ball(self, cx, cy, cz, r, b, keep=False, squash=1.0, hollow=False):
        ri = int(math.ceil(r)) + 1
        for x in range(-ri, ri + 1):
            for y in range(-ri, ri + 1):
                for z in range(-ri, ri + 1):
                    d = math.sqrt(x * x + (y / squash) ** 2 + z * z)
                    if d <= r + 0.25 and (not hollow or d > r - 1.0):
                        self.set(cx + x, cy + y, cz + z, b, keep)

    def line(self, x1, y1, z1, x2, y2, z2, b, keep=False):
        n = int(max(abs(x2 - x1), abs(y2 - y1), abs(z2 - z1))) or 1
        prev = None
        for i in range(n + 1):
            t = i / n
            p = [round(x1 + (x2 - x1) * t), round(y1 + (y2 - y1) * t), round(z1 + (z2 - z1) * t)]
            if prev:
                c = list(prev)
                for ax in (1, 0, 2):
                    if c[ax] != p[ax]:
                        c[ax] = p[ax]
                        if c != p:
                            self.set(c[0], c[1], c[2], b, keep)
            self.set(p[0], p[1], p[2], b, keep)
            prev = p

    def top(self, x, z, ymax=LIMIT_Y[1], ymin=LIMIT_Y[0], solid_only=True):
        """Самый верхний блок в колонке (x,z) или None. solid_only - пропускать «прикреплённые» блоки и жидкости."""
        for y in range(ymax, ymin - 1, -1):
            b = self.v.d.get((int(x), y, int(z)))
            if b is None:
                continue
            if solid_only and (is_attached(b) or b.startswith(("water", "lava"))):
                continue
            return y
        return None

    def columns(self):
        return {(x, z) for (x, y, z) in self.v.d}

    # ---------- рельеф-помощник (по желанию; форму каждый остров задаёт своей функцией) ----------
    def noise(self, seed, fmin=0.04, fmax=0.16, n=6):
        r = random.Random(self.n * 7919 + seed)
        waves = [(r.uniform(fmin, fmax), r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(0, 6.28)) for _ in range(n)]
        def f(x, z):
            s = 0.0
            for fr, a, p, q in waves:
                ca, sa = math.cos(a), math.sin(a)
                s += math.sin((x * ca + z * sa) * fr + p) * math.cos((x * sa - z * ca) * fr * 0.7 + q)
            return s / n * 2
        return f

    def landmass(self, inside, top_y, bottom_y, layers):
        """Общий заполнитель: inside(x,z)->bool, top_y(x,z)->int, bottom_y(x,z)->int,
        layers(x,y,z,depth_from_top)->block. Сканирует квадрат LIMIT_XZ."""
        for x in range(-LIMIT_XZ, LIMIT_XZ + 1):
            for z in range(-LIMIT_XZ, LIMIT_XZ + 1):
                if not inside(x, z):
                    continue
                t, bt = int(top_y(x, z)), int(bottom_y(x, z))
                for y in range(bt, t + 1):
                    blk = layers(x, y, z, t - y)
                    if blk:
                        self.set(x, y, z, blk)

    # ---------- сущности ----------
    def summon(self, entity, x, y, z, snbt=""):
        """Декоративная сущность (armor_stand, item_frame, glow_item_frame, block_display, item_display, painting...).
        x,y,z - float в локальных координатах (угол блока = целое)."""
        self.entities.append((x, y, z, entity, snbt))

    def hologram(self, x, y, z, text, color="gold", view=0.12, scale=0.8):
        """Голограмма: text_display. view_range 0.12 ≈ видно с ~8 блоков (чтобы не выдавать секрет издалека)."""
        s = (f'{{text:{{text:"{esc(text)}",color:"{color}"}},billboard:"center",view_range:{view}f,'
             f'background:0,shadow:1b,see_through:0b,transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],'
             f'translation:[0f,0f,0f],scale:[{scale}f,{scale}f,{scale}f]}},Tags:["isl2","isl2_holo"]}}')
        self.summon("text_display", x, y, z, s)

    # ---------- секретки ----------
    def _take(self, kind):
        q = self._queues[kind]
        if not q:
            raise RuntimeError(f"Остров {self.n}: лишняя секретка '{kind}' — по плану их {len(self.plan[kind + '_nums'])}")
        return q.pop(0)

    def secret_sign(self, x, y, z, block, hint=""):
        """Секретная табличка с номером. block - полный блок таблички со стейтом, например
        'spruce_wall_sign[facing=east]', 'birch_sign[rotation=4]', 'warped_hanging_sign[rotation=0,attached=true]'.
        hint - необязательная 3-я строка (короткая фраза по теме острова, до 15 символов)."""
        num = self._take("sign")
        lines = ["✦ Секрет ✦", f"№ {num}", hint[:15], f"остров {self.n}"]
        msgs = ",".join(f'"{esc(t)}"' for t in lines)
        self.set(x, y, z, f"{block}{{front_text:{{messages:[{msgs}]}},is_waxed:1b}}")
        self.secrets.append(dict(kind="sign", num=num, x=int(x), y=int(y), z=int(z), hint=hint))
        return num

    def secret_chest(self, x, y, z, facing="north", items=(), block="chest", holo_dy=1.15):
        """Секретный сундук + голограмма над ним. block: chest/trapped_chest/barrel (у barrel facing=up/down/...).
        items: список (id, count[, name]) - тематичные трофеи острова (до 6)."""
        num = self._take("chest")
        inv = [f'{{Slot:0b,id:"minecraft:paper",count:1,components:{{"minecraft:custom_name":{{text:"Секретный сундук №{num}",color:"gold",italic:0b}}}}}}']
        for i, it in enumerate(items[:6]):
            iid, cnt = it[0], it[1]
            comp = ""
            if len(it) > 2:
                comp = f',components:{{"minecraft:custom_name":{{text:"{esc(it[2])}",color:"aqua",italic:0b}}}}'
            inv.append(f'{{Slot:{i + 2}b,id:"minecraft:{iid}",count:{cnt}{comp}}}')
        st = f"[facing={facing}]"
        self.set(x, y, z, f"{block}{st}{{Items:[{','.join(inv)}]}}")
        self.hologram(x + 0.5, y + holo_dy, z + 0.5, f"Секретный сундук №{num}", color="gold")
        self.secrets.append(dict(kind="chest", num=num, x=int(x), y=int(y), z=int(z)))
        return num

    def secret_spot(self, x, y, z, title, holo_dy=0.0):
        """Секретное красивое место: голограмма в точке (x+0.5, y+holo_dy, z+0.5). title - название места."""
        num = self._take("spot")
        self.hologram(x + 0.5, y + holo_dy, z + 0.5, f"✧ Секретное место №{num} ✧\n{title}", color="light_purple", view=0.15)
        self.secrets.append(dict(kind="spot", num=num, x=int(x), y=int(y), z=int(z), title=title))
        return num

    def mob_spawn(self, x, y, z):
        """Точка появления моба острова (ноги моба в блоке x,y,z). Ставит невидимый marker."""
        self.mob = (int(x), int(y), int(z))

    def set_biome(self, biome, x1=-LIMIT_XZ, y1=LIMIT_Y[0], z1=-LIMIT_XZ, x2=LIMIT_XZ, y2=LIMIT_Y[1], z2=LIMIT_XZ):
        """fillbiome для области (по умолчанию весь остров). Важно для снега/цвета травы/воды и выживания мобов."""
        self.biomes.append((x1, y1, z1, x2, y2, z2, biome))


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


NOT_ATTACHED = {"mushroom_stem", "flower_pot", "decorated_pot", "flowering_azalea_leaves", "azalea_leaves", "sea_lantern",
                "jack_o_lantern", "bedrock", "mangrove_roots", "muddy_mangrove_roots", "piston_head", "bamboo_planks",
                "bamboo_mosaic", "bamboo_slab", "bamboo_stairs", "bamboo_fence", "bamboo_fence_gate", "bamboo_mosaic_slab",
                "bamboo_mosaic_stairs", "chain", "iron_chain", "cactus", "candle_cake", "pale_hanging_moss_block"}


def block_name(b):
    return b.split("[")[0].split("{")[0]


def is_attached(b):
    """Блок, которому нужна опора/соседи (ставится вторым проходом, не считается «землёй»)."""
    name = block_name(b)
    if name in NOT_ATTACHED or name.endswith(("_block", "_planks", "_wood", "_log", "_leaves", "_slab", "_stairs", "_wall",
                                              "_fence", "_fence_gate", "_trapdoor", "_bars")) and not name.endswith(("_wall_sign", "_wall_banner", "_wall_torch", "_wall_head", "_wall_skull", "_wall_hanging_sign", "_wall_fan")):
        return False
    return any(h in name for h in ATTACHED_HINT)


GRAVITY = ("sand", "red_sand", "gravel", "suspicious_sand", "suspicious_gravel", "anvil", "chipped_anvil", "damaged_anvil",
           "dragon_egg", "scaffolding")


def is_gravity(b):
    n = block_name(b)
    return n in GRAVITY or n.endswith("_concrete_powder")
