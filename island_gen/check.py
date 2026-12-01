"""Валидатор. python check.py 1 2 3   |   python check.py all   (all = + сравнение уникальности между островами)
Ошибки (ERR) обязательно исправлять. Предупреждения (WARN) — смотреть по смыслу."""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8")
import json, math, os, re, sys, traceback
from collections import Counter
from api import LIMIT_XZ, LIMIT_Y, is_attached, is_gravity, block_name
from build import build, available, module_path
from plan import ISLANDS

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCKS = json.load(open(os.path.join(HERE, "data", "blocks.json"), encoding="utf8"))
ENT = set(json.load(open(os.path.join(HERE, "data", "registries.json"), encoding="utf8"))["minecraft:entity_type"]["entries"])
ITEMS = set(json.load(open(os.path.join(HERE, "data", "registries.json"), encoding="utf8"))["minecraft:item"]["entries"])
BIOMES = set("""badlands bamboo_jungle basalt_deltas beach birch_forest cherry_grove cold_ocean crimson_forest dark_forest deep_cold_ocean
deep_dark deep_frozen_ocean deep_lukewarm_ocean deep_ocean desert dripstone_caves end_barrens end_highlands end_midlands eroded_badlands
flower_forest forest frozen_ocean frozen_peaks frozen_river grove ice_spikes jagged_peaks jungle lukewarm_ocean lush_caves mangrove_swamp
meadow mushroom_fields nether_wastes ocean old_growth_birch_forest old_growth_pine_taiga old_growth_spruce_taiga pale_garden plains river
savanna savanna_plateau small_end_islands snowy_beach snowy_plains snowy_slopes snowy_taiga soul_sand_valley sparse_jungle stony_peaks
stony_shore sunflower_plains swamp taiga the_end the_void warm_ocean warped_forest windswept_forest windswept_gravelly_hills
windswept_hills windswept_savanna wooded_badlands""".split())
COLD = {"snowy_plains", "ice_spikes", "snowy_taiga", "snowy_slopes", "frozen_peaks", "jagged_peaks", "grove", "frozen_ocean",
        "deep_frozen_ocean", "frozen_river", "snowy_beach"}
LIGHT = ("torch", "lantern", "glowstone", "shroomlight", "sea_lantern", "jack_o_lantern", "froglight", "campfire", "candle",
         "end_rod", "beacon", "magma_block", "lava", "redstone_lamp[lit=true", "glow_lichen", "crying_obsidian", "fire", "conduit",
         "sea_pickle", "light", "amethyst_cluster", "respawn_anchor", "copper_bulb[lit=true", "firefly_bush")
NONSOLID = ("water", "lava", "air", "light")


def parse(b):
    m = re.match(r"^([a-z0-9_]+)(\[([^\]]*)\])?(\{.*\})?$", b)
    if not m:
        return None, None, None
    props = {}
    if m.group(3):
        for kv in m.group(3).split(","):
            if "=" not in kv:
                return m.group(1), None, m.group(4)
            k, v = kv.split("=", 1)
            props[k.strip()] = v.strip()
    return m.group(1), props, m.group(4)


def valid_block(b):
    name, props, nbt = parse(b)
    if name is None:
        return f"не разобрать строку блока '{b}'"
    key = "minecraft:" + name
    if key not in BLOCKS:
        return f"нет такого блока '{name}'"
    if props is None:
        return f"битые свойства '{b}'"
    allowed = BLOCKS[key].get("properties", {})
    for k, v in props.items():
        if k not in allowed:
            return f"у '{name}' нет свойства '{k}' (есть: {', '.join(allowed)})"
        if v not in allowed[k]:
            return f"у '{name}' свойство {k}={v} недопустимо ({'/'.join(allowed[k])})"
    if nbt and nbt.count("{") != nbt.count("}"):
        return f"несбалансированные скобки NBT в '{b[:60]}'"
    return None


def solid(b):
    return b is not None and block_name(b) not in NONSOLID and not is_attached(b)


def check_island(n, I, verbose=True):
    err, warn = [], []
    d = I.v.d
    p = ISLANDS[n - 1]
    # 1. границы и блоки
    bad = {}
    for (x, y, z), b in d.items():
        if abs(x) > LIMIT_XZ or abs(z) > LIMIT_XZ or not (LIMIT_Y[0] <= y <= LIMIT_Y[1]):
            err.append(f"блок за границей острова: {x},{y},{z} {b}"); break
    for b in set(d.values()):
        e = valid_block(b)
        if e:
            bad[b] = e
    for b, e in list(bad.items())[:15]:
        err.append("блок: " + e)
    if len(bad) > 15:
        err.append(f"... и ещё {len(bad) - 15} неверных блоков")
    # 2. объём этапов
    cnt = Counter(I.stage_of.values())
    need = {1: 4000, 2: 600, 3: 250, 5: 250}
    names = {1: "остров", 2: "постройки", 3: "украшения", 4: "секретки", 5: "доп. наполнение"}
    for s, m in need.items():
        if cnt.get(s, 0) < m:
            err.append(f"этап {s} ({names[s]}): всего {cnt.get(s, 0)} блоков (< {m}) — слишком бедно")
    # 3. гравитация и опоры
    nofall = 0
    for (x, y, z), b in d.items():
        if is_gravity(b) and (x, y - 1, z) not in d:
            nofall += 1
            if nofall <= 3:
                err.append(f"сыпучий блок {block_name(b)} висит в воздухе: {x},{y},{z}")
    if nofall > 3:
        err.append(f"... всего висящих сыпучих блоков: {nofall}")
    # 4. жидкости не вытекают
    leak = 0
    for (x, y, z), b in d.items():
        nm = block_name(b)
        if nm in ("water", "lava") or "waterlogged=true" in b and nm not in ("water",):
            if "waterlogged=true" in b and nm not in ("water", "lava"):
                continue
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
                if (x + dx, y + dy, z + dz) not in d:
                    leak += 1
                    if leak <= 3:
                        err.append(f"{nm} вытечет: {x},{y},{z} -> пусто в {x + dx},{y + dy},{z + dz}")
                    break
    if leak > 3:
        err.append(f"... всего мест утечки жидкости: {leak}")
    # 5. секретки
    for k, nm in (("sign", "табличек"), ("chest", "сундуков"), ("spot", "красивых мест")):
        got = sorted(s["num"] for s in I.secrets if s["kind"] == k)
        if got != p[k + "_nums"]:
            err.append(f"секретки: {nm} {len(got)} из {len(p[k + '_nums'])} по плану (номера {p[k + '_nums']})")
    for s in I.secrets:
        x, y, z = s["x"], s["y"], s["z"]
        if s["kind"] in ("sign", "chest"):
            covered = any((x, yy, z) in d and solid(d[(x, yy, z)]) for yy in range(y + 1, LIMIT_Y[1] + 1))
            opn = 0
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if all((x + dx * k, y, z + dz * k) not in d for k in range(1, 7)):
                    opn += 1
            if not covered and opn >= 2:
                err.append(f"секретка {s['kind']} №{s['num']} в {x},{y},{z} видна с неба и с {opn} сторон — спрячь лучше")
            elif not covered or opn >= 3:
                warn.append(f"секретка {s['kind']} №{s['num']} в {x},{y},{z}: {'видна сверху' if not covered else f'открыта с {opn} сторон'}")
        if s["kind"] == "chest":
            if (x, y + 1, z) in d and solid(d[(x, y + 1, z)]) and "chest" in d[(x, y, z)]:
                err.append(f"сундук №{s['num']} не откроется: над ним твёрдый блок {d[(x, y + 1, z)]}")
        if math.hypot(x, z) < 4 and s["kind"] != "spot":
            warn.append(f"секретка №{s['num']} почти в центре острова — слишком очевидно?")
    # секретки не должны стоять вплотную друг к другу
    for a in I.secrets:
        for b in I.secrets:
            if a is not b and a["kind"] <= b["kind"] and math.dist((a["x"], a["y"], a["z"]), (b["x"], b["y"], b["z"])) < 6 and (a["kind"], a["num"]) < (b["kind"], b["num"]):
                warn.append(f"секретки {a['kind']}№{a['num']} и {b['kind']}№{b['num']} ближе 6 блоков друг к другу")
    # 6. моб
    if p["mob"]:
        if not I.mob:
            err.append("не задана точка моба (I.mob_spawn)")
        else:
            x, y, z = I.mob
            hab = p["habitat"]
            fb = d.get((x, y, z)); hb = d.get((x, y + 1, z)); below = d.get((x, y - 1, z))
            if hab.startswith("WATER"):
                if not fb or block_name(fb) != "water":
                    err.append(f"водный моб: точка {I.mob} должна быть В воде (сейчас {fb})")
                else:
                    seen, st = {(x, y, z)}, [(x, y, z)]
                    while st and len(seen) < 5000:
                        c = st.pop()
                        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                            q = (c[0] + dx, c[1] + dy, c[2] + dz)
                            if q not in seen and q in d and (block_name(d[q]) in ("water", "seagrass", "tall_seagrass", "kelp", "kelp_plant") or "waterlogged=true" in d[q]):
                                seen.add(q); st.append(q)
                    m = re.search(r">= (\d+)x(\d+)x(\d+)", hab)
                    want = int(m.group(1)) * int(m.group(2)) * int(m.group(3)) if m else 150
                    if len(seen) < want * 0.8:
                        err.append(f"водный моб: связный объём воды {len(seen)} блоков < требуемых ~{want}")
            elif hab.startswith("LAVA"):
                if not fb or block_name(fb) != "lava":
                    err.append(f"страйдер: точка {I.mob} должна быть в лаве (сейчас {fb})")
            else:
                if fb and not is_attached(fb) and block_name(fb) not in ("water", "light"):
                    err.append(f"точка моба {I.mob} внутри блока {fb}")
                if hb and not is_attached(hb):
                    err.append(f"над точкой моба {I.mob} блок {hb} — нет места для головы")
                if not below:
                    err.append(f"под точкой моба {I.mob} пусто — моб упадёт")
            if "SHADE" in hab:
                if not any((x, yy, z) in d and solid(d[(x, yy, z)]) for yy in range(y + 2, LIMIT_Y[1] + 1)):
                    err.append(f"нежить/боится дождя: над точкой моба {I.mob} нет крыши")
            if "COLD" in hab and not any(bm[6] in COLD for bm in I.biomes):
                err.append("моб требует снежный биом — вызови I.set_biome('snowy_plains') и т.п.")
            if "DARK" in hab:
                lit = [(q, b) for q, b in d.items() if math.dist(q, (x, y, z)) < 9 and any(l in b for l in LIGHT)]
                if lit:
                    err.append(f"летучей мыши нужна тьма: свет рядом {lit[0]}")
            m = re.search(r"set_biome\('([a-z_]+)'", hab)
            if m and not I.biomes:
                warn.append(f"для моба рекомендован биом ({m.group(1)}) — I.set_biome не вызван")
    elif I.mob:
        warn.append("у острова нет моба по плану, но точка задана")
    for bm in I.biomes:
        if bm[6] not in BIOMES:
            err.append(f"нет биома '{bm[6]}'")
    # 7. сущности
    for (x, y, z, e, s) in I.entities:
        if "minecraft:" + e not in ENT:
            err.append(f"нет сущности '{e}'")
        if s.count("{") != s.count("}"):
            err.append(f"битый SNBT у {e}")
    for s in I.secrets:
        pass
    for m in re.finditer(r'id:"minecraft:([a-z0-9_]+)"', " ".join(d[(s["x"], s["y"], s["z"])] for s in I.secrets if s["kind"] == "chest")):
        if "minecraft:" + m.group(1) not in ITEMS:
            err.append(f"в сундуке несуществующий предмет '{m.group(1)}'")
    # 8. мост
    br = I.bridge
    keys = ("deck", "slab", "edge", "rail", "post", "light")
    if not isinstance(br, dict) or any(k not in br for k in keys):
        err.append(f"нет BRIDGE = dict({', '.join(keys)}) в модуле (палитра половины моста)")
    else:
        for k in keys:
            e = valid_block(br[k])
            if e:
                err.append(f"BRIDGE[{k}]: {e}")
            elif any(t in br[k] for t in ("facing", "stairs", "door", "torch", "sign")) :
                err.append(f"BRIDGE[{k}]: нужен ненаправленный блок (мост поворачивается), а не '{br[k]}'")
    # 9. разнообразие блоков
    kinds = len({block_name(b) for b in d.values()})
    if kinds < 35:
        warn.append(f"всего {kinds} видов блоков — бедновато для «уникально до мелочей»")
    if verbose:
        tag = "OK" if not err else "ОШИБКИ"
        print(f"=== Остров {n} «{getattr(I, 'name', '')}»: {tag} | блоков {len(d)}, видов {kinds}, этапы "
              + ", ".join(f"{s}:{cnt.get(s, 0)}" for s in range(1, 6)) + f", сущностей {len(I.entities)}, секреток {len(I.secrets)}")
        for e in err:
            print("  ERR ", e)
        for w in warn:
            print("  WARN", w)
    return err, warn


def cross(built):
    """Уникальность между островами: палитры блоков и повторяющийся код."""
    print("\n=== Сравнение уникальности между островами ===")
    pal = {n: {block_name(b) for b in I.v.d.values()} for n, I in built.items()}
    shown = 0
    for a in pal:
        for b in pal:
            if a < b:
                j = len(pal[a] & pal[b]) / max(1, len(pal[a] | pal[b]))
                if j > 0.6:
                    print(f"  WARN палитры островов {a} и {b} совпадают на {j:.0%}"); shown += 1
    names = Counter(getattr(I, "name", "") for I in built.values())
    for nm, c in names.items():
        if c > 1:
            print(f"  ERR  название «{nm}» у {c} островов")
    # код: одинаковые нетривиальные строки в разных модулях
    lines = {}
    for n in built:
        src = open(module_path(n), encoding="utf8").read().splitlines()
        for ln in src:
            s = re.sub(r"\s+", " ", ln.strip())
            if len(s) > 45 and not s.startswith(("#", "def stage", "import", "from", "I.set_biome", '"""')):
                lines.setdefault(s, set()).add(n)
    rep = Counter()
    for s, ns in lines.items():
        if len(ns) > 1:
            for n in ns:
                rep[n] += 1
    for n, c in sorted(rep.items()):
        if c > 12:
            print(f"  WARN остров {n}: {c} строк кода дословно повторяются в других островах")
    hl = Counter()
    for I in built.values():
        for s in I.secrets:
            if s["kind"] == "spot":
                hl[s["title"]] += 1
    for t, c in hl.items():
        if c > 1:
            print(f"  ERR  название секретного места «{t}» повторяется {c} раз")
    print(f"  проверено пар: {len(pal) * (len(pal) - 1) // 2}")


def main():
    args = sys.argv[1:] or ["all"]
    nums = available() if args == ["all"] else [int(a) for a in args]
    built, total = {}, 0
    for n in nums:
        try:
            I = build(n)
        except Exception:
            print(f"=== Остров {n}: ПАДАЕТ при сборке"); traceback.print_exc(); total += 1
            continue
        e, w = check_island(n, I)
        total += len(e)
        built[n] = I
    if args == ["all"] and len(built) > 1:
        cross(built)
    print(f"\nИтого ошибок: {total}")


if __name__ == "__main__":
    main()
