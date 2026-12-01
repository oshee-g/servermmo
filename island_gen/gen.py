"""Сборка датапака: python gen.py [путь_к_миру]  (по умолчанию ../server/world)
Команды в игре:
  /function islands:start      - построить все острова змейкой перед собой (встать на Y≈170-185, смотреть куда строить)
  /function islands:stop       - прервать постройку
  /function islands:tp/NN      - телепорт к острову NN (1..100)
  /function islands:mobs       - координаты точек мобов
  /function islands:secrets    - список всех секреток (для админа)
  /function islands:clear_old  - удалить острова старой версии v3 (по старой метке isl_anchor)
  /function islands:clear_new  - удалить острова этой версии (если надо перестроить)
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8")
import json, math, os, shutil, sys
from api import block_name, is_attached, is_gravity
from build import build, available
from core import emit_rel
from plan import ISLANDS

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "server", "world")
OUT = os.path.join(WORLD, "datapacks", "floating_islands")
FN = os.path.join(OUT, "data", "islands", "function")
CHUNK = 12000          # команд в одном файле-тике
RISE = 0.7             # подъём каждого следующего острова
GAP = 26               # минимальный зазор между островами (по краям основных масс)
ROW = 10               # островов в ряду змейки
AN = "@e[type=marker,tag=isl2_anchor,limit=1]"


def write(rel, text):
    p = os.path.join(FN, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf8", newline="\n") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def phase(b):
    n = block_name(b)
    if n in ("water", "lava", "bubble_column") or "waterlogged=true" in b and n in ("seagrass",):
        return 3
    if n in ("kelp", "kelp_plant", "seagrass", "tall_seagrass", "sea_pickle") or "coral" in n and not n.endswith("_block"):
        return 4                # водные растения — после воды
    if is_attached(b):
        return 2
    if is_gravity(b):
        return 1
    return 0


def emit_ordered(d):
    groups = [{} for _ in range(5)]
    for k, b in d.items():
        groups[phase(b)][k] = b
    out = []
    for g, part in enumerate(groups):
        if g == 1:  # сыпучие: строго снизу вверх, без склейки колонок
            for (x, y, z), b in sorted(part.items(), key=lambda t: (t[0][1], t[0][0], t[0][2])):
                out.append(f"setblock ~{x} ~{y} ~{z} {b}")
        else:
            out += emit_rel(part)
    return out


def main_extent(I):
    """Радиус основной массы (этапы 1-3) и полный радиус с островками."""
    r_main = r_all = 0
    for (x, y, z) in I.v.d:
        r = math.hypot(x, z)
        r_all = max(r_all, r)
        if I.stage_of.get((x, y, z), 0) <= 3:
            r_main = max(r_main, r)
    return r_main, r_all


def edge_point(I, dx, dz):
    """Крайняя проходимая точка основной массы в направлении (dx,dz) около оси. -> (dist, y_пола)"""
    best = None
    for (x, y, z), b in I.v.d.items():
        if I.stage_of.get((x, y, z), 0) > 3:
            continue
        along, perp = x * dx + z * dz, abs(x * dz - z * dx)
        if perp > 1 or is_attached(b) or block_name(b) in ("water", "lava"):
            continue
        if any((x, y + k, z) in I.v.d and not is_attached(I.v.d[(x, y + k, z)]) for k in (1, 2)):
            continue
        if best is None or along > best[0] or (along == best[0] and y > best[1]):
            best = (along, y + 1)
    return best or (10, 1)


ROTS = [0, 90, 180, -90]   # #rot 0..3: смотрит на юг, запад, север, восток


def layout(isl, yaw):
    """Змейка в мировых осях для заданного поворота взгляда. Ряды по ROW островов «влево-вправо», ряды уходят вперёд.
    Возвращает центры (X, Y, Z) относительно метки и связи для мостов."""
    fw = (-round(math.sin(math.radians(yaw))), round(math.cos(math.radians(yaw))))
    lf = (round(math.cos(math.radians(yaw))), round(math.sin(math.radians(yaw))))
    nums = sorted(isl)
    pos, conn = {}, {}
    for idx, n in enumerate(nums):
        I = isl[n]
        ly = round((n - 1) * RISE)
        if idx == 0:
            f0 = int(I.r_all) + 12
            pos[n] = (fw[0] * f0, ly, fw[1] * f0); continue
        p = nums[idx - 1]; P = isl[p]
        row, prow = idx // ROW, (idx - 1) // ROW
        if row == prow:
            sgn = 1 if row % 2 == 0 else -1
            d = (lf[0] * sgn, lf[1] * sgn)
        else:
            d = fw
        ea = edge_point(P, d[0], d[1])
        eb = edge_point(I, -d[0], -d[1])
        dy = abs((pos[p][1] + ea[1]) - (ly + eb[1]))
        gap = max(GAP, 2 * dy + 8)
        dist = int(math.ceil(max(ea[0] + eb[0] + gap, P.r_all + I.r_all + 6)))
        q = pos[p]
        pos[n] = (q[0] + d[0] * dist, ly, q[2] + d[1] * dist)
        conn[n] = (p, d, ea, eb)
    return pos, conn


def bridge_blocks(pa, pb, d, ea, eb, A, B):
    """Блоки моста в координатах относительно метки. Первая половина палитра A, вторая — B."""
    out = {}
    x0, y0 = pa[0] + d[0] * (ea[0] + 1), pa[1] + ea[1]
    z0 = pa[2] + d[1] * (ea[0] + 1)
    x1, z1 = pb[0] - d[0] * (eb[0] + 1), pb[2] - d[1] * (eb[0] + 1)
    y1 = pb[1] + eb[1]
    L = abs((x1 - x0) * d[0] + (z1 - z0) * d[1])
    px, pz = d[1], d[0]  # перпендикуляр
    for t in range(L + 1):
        f = t / max(1, L)
        P = A if f < 0.5 else B
        h2 = round((y0 + (y1 - y0) * f) * 2)  # уровень пола в полублоках
        cx, cz = x0 + d[0] * t, z0 + d[1] * t
        yb = h2 // 2
        for w in (-1, 0, 1):
            X, Z = cx + px * w, cz + pz * w
            if h2 % 2 == 0:
                out[(X, yb - 1, Z)] = P["deck"]
            else:
                out[(X, yb, Z)] = P["slab"]
                out[(X, yb - 1, Z)] = P["deck"]
            out[(X, yb - 2, Z)] = P["edge"] if w else P["deck"]
        sag = int(round(2.5 * math.sin(math.pi * f)))
        out[(cx, yb - 3 - sag, cz)] = P["edge"]
        for w in (-2, 2):
            X, Z = cx + px * w, cz + pz * w
            out[(X, yb - 1, Z)] = P["edge"]
            if t % 6 == 0:
                out[(X, yb, Z)] = P["post"]; out[(X, yb + 1, Z)] = P["post"]; out[(X, yb + 2, Z)] = P["light"]
            else:
                out[(X, yb, Z)] = P["rail"]
    return out


def chunked(lines, n=CHUNK):
    return [lines[i:i + n] for i in range(0, len(lines), n)] or [[]]


def split_box(x1, y1, z1, x2, y2, z2, s=32):
    for x in range(x1, x2 + 1, s):
        for y in range(y1, y2 + 1, s):
            for z in range(z1, z2 + 1, s):
                yield x, y, z, min(x + s - 1, x2), min(y + s - 1, y2), min(z + s - 1, z2)


def main():
    nums = available()
    if not nums:
        print("нет островов"); return
    isl = {}
    for n in nums:
        I = build(n)
        I.r_main, I.r_all = main_extent(I)
        isl[n] = I
        print(f"остров {n:3d}: блоков {len(I.v.d):6d}  радиус {I.r_main:.0f}/{I.r_all:.0f}")
    LAY = [layout(isl, yaw) for yaw in ROTS]
    pos, conn = LAY[0]
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    json.dump({"pack": {"pack_format": 121, "min_format": 1, "max_format": 999, "description": f"{len(isl)} летающих островов v4"}}, 
              open(os.path.join(OUT, "pack.mcmeta"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    order = sorted(isl)
    total_cmd = 0
    for k, n in enumerate(order):
        I = isl[n]; P = pos[n]; c = f"@e[type=marker,tag=isl2_c{n:03d},limit=1]"
        lines = emit_ordered(I.v.d)
        parts = chunked(lines)
        total_cmd += len(lines)
        for j, part in enumerate(parts):
            write(f"i/{n:03d}/b{j}.mcfunction", "\n".join(part))
        ext = 75
        # сущности
        ents = []
        for (x, y, z, e, s) in I.entities:
            ents.append(f"summon {e} ~{x:.3f} ~{y:.3f} ~{z:.3f} {s}".rstrip())
        if I.mob:
            mx, my, mz = I.mob
            ents.append(f'summon marker ~{mx + 0.5} ~{my} ~{mz + 0.5} {{Tags:["isl2","isl2_mob","isl2_mob{n:03d}"]}}')
        for (x1, y1, z1, x2, y2, z2, bm) in I.biomes:
            for bx in split_box(x1, y1, z1, x2, y2, z2):
                ents.append("fillbiome ~{} ~{} ~{} ~{} ~{} ~{} minecraft:{}".format(*bx, bm))
        write(f"i/{n:03d}/ents.mcfunction", "\n".join(ents) or "#")
        # цепочка расписания
        nxt = order[k + 1] if k + 1 < len(order) else None
        write(f"i/{n:03d}/go.mcfunction",
              f"execute unless score #run isl2 matches 1 run return 0\n"
              f'tellraw @a [{{"text":"[Острова] ","color":"gold"}},{{"text":"Строю остров {k + 1}/{len(order)}: {I.name}","color":"yellow"}}]\n'
              + "".join(f"execute if score #rot isl2 matches {r} at {AN} align xyz run summon marker ~{LAY[r][0][n][0]} ~{LAY[r][0][n][1]} ~{LAY[r][0][n][2]} {{Tags:[\"isl2\",\"isl2_c\",\"isl2_c{n:03d}\"]}}\n" for r in range(4)) +
              f"execute at {c} run forceload add ~-{ext} ~-{ext} ~{ext} ~{ext}\n"
              f"schedule function islands:i/{n:03d}/t0 60t\n")
        for j in range(len(parts)):
            tail = f"schedule function islands:i/{n:03d}/t{j + 1} 1t" if j + 1 < len(parts) else f"schedule function islands:i/{n:03d}/fin 5t"
            write(f"i/{n:03d}/t{j}.mcfunction", f"execute unless score #run isl2 matches 1 run return 0\nexecute at {c} run function islands:i/{n:03d}/b{j}\n{tail}")
        fin = [f"execute at {c} run function islands:i/{n:03d}/ents"]
        if n in conn:
            fin.append(f"function islands:br/{n:03d}/go")
        else:
            fin.append(f"execute at {c} run forceload remove ~-{ext} ~-{ext} ~{ext} ~{ext}")
        fin.append(f"scoreboard players set #done isl2 {n}")
        fin.append(f"schedule function islands:i/{nxt:03d}/go 10t" if nxt else "schedule function islands:done 20t")
        write(f"i/{n:03d}/fin.mcfunction", "\n".join(fin))
        # мост от предыдущего острова к этому (для каждого из 4 поворотов свой)
        if n in conn:
            p = conn[n][0]
            m = "@e[type=marker,tag=isl2_bm,limit=1]"
            gl = []
            for r in range(4):
                pr, cr = LAY[r]
                _, d, ea, eb = cr[n]
                bb = bridge_blocks(pr[p], pr[n], d, ea, eb, isl[p].bridge, I.bridge)
                cmds = [f"setblock ~{x} ~{y} ~{z} {b} keep" for (x, y, z), b in sorted(bb.items(), key=lambda t: (phase(t[1]), t[0][1]))]
                write(f"br/{r}/{n:03d}.mcfunction", "\n".join(cmds))
                write(f"brc/{r}/{n:03d}.mcfunction", "\n".join(f"setblock ~{x} ~{y} ~{z} air" for (x, y, z) in bb))
                mid = tuple((pr[p][i] + pr[n][i]) // 2 for i in range(3))
                gl.append(f'execute if score #rot isl2 matches {r} at {AN} align xyz positioned ~{mid[0]} ~{mid[1]} ~{mid[2]} run summon marker ~ ~ ~ {{Tags:["isl2","isl2_bm"]}}')
            write(f"br/{n:03d}/go.mcfunction", "\n".join(gl) +
                  f"\nexecute at {m} run forceload add ~-110 ~-110 ~110 ~110\nschedule function islands:br/{n:03d}/b 60t")
            write(f"br/{n:03d}/b.mcfunction",
                  "".join(f"execute if score #rot isl2 matches {r} at {AN} align xyz run function islands:br/{r}/{n:03d}\n" for r in range(4)) +
                  f"execute at {m} run forceload remove ~-110 ~-110 ~110 ~110\nkill {m}\n"
                  f"execute at {c} run forceload remove ~-{ext} ~-{ext} ~{ext} ~{ext}\n"
                  f"execute at @e[type=marker,tag=isl2_c{p:03d},limit=1] run forceload remove ~-{ext} ~-{ext} ~{ext} ~{ext}")
    first = order[0]
    # start: метка в центре блока; направление взгляда -> #rot (0 юг, 1 запад, 2 север, 3 восток)
    rots = [("-45..45", 0), ("45..135", 1), ("135..180", 2), ("-180..-135", 2), ("-135..-45", 3)]
    st = ['execute if score #run isl2 matches 1 run return run tellraw @s {"text":"[Острова] Постройка уже идёт (/function islands:stop)","color":"red"}',
          "scoreboard objectives add isl2 dummy",
          'execute if entity @e[type=marker,tag=isl2_anchor] run return run tellraw @s {"text":"[Острова] Острова v4 уже начаты/построены. Сначала /function islands:clear_new","color":"red"}',
          'execute align xyz positioned ~0.5 ~ ~0.5 run summon marker ~ ~ ~ {Tags:["isl2","isl2_anchor"]}']
    for rng, r in rots:
        st.append(f"execute if entity @s[y_rotation={rng}] run scoreboard players set #rot isl2 {r}")
    st += ["scoreboard players set #run isl2 1",
           f'tellraw @a {{"text":"[Острова] Начинаю постройку {len(order)} островов. Мир не выключать! Прогресс пишется в чат.","color":"gold"}}',
           f"function islands:i/{first:03d}/go"]
    write("start.mcfunction", "\n".join(st))
    write("stop.mcfunction", 'scoreboard players set #run isl2 0\ntellraw @a {"text":"[Острова] Постройка остановлена","color":"red"}')
    write("done.mcfunction", 'scoreboard players set #run isl2 0\ntellraw @a {"text":"[Острова] Все острова и мосты готовы! /function islands:tp/1","color":"gold","bold":true}')
    for n in order:
        I = isl[n]
        r = int(I.r_main) + 6
        write(f"tp/{n}.mcfunction",
              f"execute unless entity @e[type=marker,tag=isl2_c{n:03d}] run return run tellraw @s {{\"text\":\"Остров {n} ещё не построен\",\"color\":\"red\"}}\n"
              f"execute at @e[type=marker,tag=isl2_c{n:03d},limit=1] run tp @s ~ ~{int(I.r_main * 0.5) + 25} ~{r + 10} facing ~ ~ ~\n"
              f'tellraw @s [{{"text":"Остров {n}: ","color":"gold"}},{{"text":"{I.name}","color":"yellow"}}]')
    rows = ['tellraw @s {"text":"=== Точки мобов (X Y Z) ===","color":"gold"}']
    for n in order:
        if isl[n].mob:
            rows.append(f'execute if entity @e[tag=isl2_mob{n:03d}] run tellraw @s [{{"text":"{n}. {ISLANDS[n - 1]["mob"]}: ","color":"yellow"}},'
                        f'{{"entity":"@e[tag=isl2_mob{n:03d},limit=1]","nbt":"Pos","color":"white"}}]')
    write("mobs.mcfunction", "\n".join(rows))
    sec = ['tellraw @s {"text":"=== Секретки (локальные координаты от центра острова) ===","color":"gold"}']
    for n in order:
        for s in sorted(isl[n].secrets, key=lambda s: (s["kind"], s["num"])):
            kn = {"sign": "табличка", "chest": "сундук", "spot": "место"}[s["kind"]]
            sec.append(f'tellraw @s {{"text":"о.{n} {kn} №{s["num"]}: {s["x"]} {s["y"]} {s["z"]}","color":"gray"}}')
    write("secrets.mcfunction", "\n".join(sec))
    # удаление этой версии
    cl = ['tellraw @a {"text":"[Острова] Удаляю острова v4...","color":"gold"}']
    for k, n in enumerate(order):
        c = f"@e[type=marker,tag=isl2_c{n:03d},limit=1]"
        lines = []
        for bx in split_box(-73, -50, -73, 73, 62, 73):
            lines.append(f"execute at {c} run fill ~{bx[0]} ~{bx[1]} ~{bx[2]} ~{bx[3]} ~{bx[4]} ~{bx[5]} air")
        write(f"cl/{n:03d}/a.mcfunction", f"execute at {c} run forceload add ~-73 ~-73 ~73 ~73\nschedule function islands:cl/{n:03d}/b 60t")
        write(f"cl/{n:03d}/b.mcfunction", "\n".join(lines) + f"\nexecute at {c} run kill @e[type=!player,type=!marker,distance=..80]\n"
              f"kill @e[type=marker,tag=isl2_mob{n:03d}]\nexecute at {c} run forceload remove ~-73 ~-73 ~73 ~73\nkill {c}")
        cl.append(f"schedule function islands:cl/{n:03d}/a {20 + k * 80}t append")
    cl.append(f"schedule function islands:cl/bridges {40 + len(order) * 80}t append")
    write("cl/bridges.mcfunction", "".join(f"execute if score #rot isl2 matches {r} at {AN} align xyz run function islands:brc/{r}/{n:03d}\n" for n in conn for r in range(4)) +
          'kill @e[type=marker,tag=isl2]\ntellraw @a {"text":"[Острова] Острова v4 удалены","color":"green"}')
    write("clear_new.mcfunction", "\n".join(cl))
    write_clear_old()
    # карта для отчёта
    json.dump({n: dict(pos=pos[n], name=isl[n].name, secrets=isl[n].secrets, mob=isl[n].mob) for n in order},
              open(os.path.join(HERE, "layout.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(f"Готово: {len(order)} островов, команд блоков {total_cmd}, датапак {OUT}")


def write_clear_old():
    old = json.load(open(os.path.join(HERE, "data", "old_v3_centers.json")))
    A = "@e[type=marker,tag=isl_anchor,limit=1]"
    head = ['execute unless entity @e[type=marker,tag=isl_anchor] run return run tellraw @s {"text":"Старых островов v3 нет (метка isl_anchor не найдена)","color":"red"}',
            'tellraw @a {"text":"[Острова] Удаляю старые острова v3 (~2 часа, можно играть)","color":"gold"}']
    for k, dname in enumerate(("s", "n", "e", "w")):
        head.append(f"execute if score #dir isl matches {k} run function islands:old/{dname}/go")
        pts = old[dname]
        go = []
        for i, (X, Y, Z) in enumerate(pts):
            boxes = list(split_box(X - 56, Y - 50, Z - 56, X + 56, Y + 64, Z + 56, 29))
            if i:
                X0, Y0, Z0 = pts[i - 1]
                n = int(math.hypot(X - X0, Z - Z0) // 20) + 1
                for t in range(n + 1):
                    bx, bz = round(X0 + (X - X0) * t / n), round(Z0 + (Z - Z0) * t / n)
                    boxes.append((bx - 12, min(Y, Y0) - 16, bz - 12, bx + 12, max(Y, Y0) + 12, bz + 12))
            write(f"old/{dname}/a{i}.mcfunction", f"execute at {A} positioned ~{X} ~ ~{Z} run forceload add ~-60 ~-60 ~60 ~60\n"
                  f"schedule function islands:old/{dname}/b{i} 60t")
            write(f"old/{dname}/b{i}.mcfunction", "\n".join(f"execute at {A} run fill ~{b[0]} ~{b[1]} ~{b[2]} ~{b[3]} ~{b[4]} ~{b[5]} air" for b in boxes) +
                  f"\nexecute at {A} positioned ~{X} ~{Y} ~{Z} run kill @e[type=item,distance=..90]\n"
                  f"execute at {A} positioned ~{X} ~ ~{Z} run forceload remove ~-60 ~-60 ~60 ~60\n"
                  f'tellraw @a {{"text":"[Острова] старый остров {i + 1}/90 удалён","color":"gray"}}')
            go.append(f"schedule function islands:old/{dname}/a{i} {20 + i * 100}t append")
        go.append(f"schedule function islands:old_done {40 + len(pts) * 100}t append")
        write(f"old/{dname}/go.mcfunction", "\n".join(go))
    write("old_done.mcfunction", 'kill @e[type=marker,tag=isl_anchor]\nkill @e[tag=isl_mob]\ntellraw @a {"text":"[Острова] Старые острова v3 удалены","color":"green"}')
    write("clear_old.mcfunction", "\n".join(head))


if __name__ == "__main__":
    main()
