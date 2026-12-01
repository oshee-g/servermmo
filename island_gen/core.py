"""Базовые примитивы: разреженная воксельная карта + упаковка в команды fill/setblock."""
import math


class Vox:
    def __init__(self):
        self.d = {}

    def set(self, x, y, z, b, keep=False):
        k = (int(x), int(y), int(z))
        if keep and k in self.d:
            return
        if b is None:
            self.d.pop(k, None)
        else:
            self.d[k] = b

    def get(self, x, y, z):
        return self.d.get((int(x), int(y), int(z)))


def emit_rel(d):
    """Словарь {(x,y,z): block} -> список команд с ~относительными координатами.
    Сжимает вертикальные и затем горизонтальные (по z) прогоны одинаковых блоков в fill."""
    cols = {}
    for (x, y, z), b in d.items():
        cols.setdefault((x, z), []).append((y, b))
    runs = []  # (x, z, y0, y1, b)
    for (x, z) in sorted(cols):
        items = sorted(cols[(x, z)])
        i = 0
        while i < len(items):
            y0, b = items[i]
            j = i
            while j + 1 < len(items) and items[j + 1][1] == b and items[j + 1][0] == items[j][0] + 1:
                j += 1
            runs.append((x, z, y0, items[j][0], b))
            i = j + 1
    # склейка соседних по z одинаковых вертикальных прогонов
    by = {}
    for r in runs:
        by[(r[0], r[2], r[3], r[4], r[1])] = r
    used = set()
    out = []
    for r in runs:
        x, z, y0, y1, b = r
        if (x, z, y0, y1) in used:
            continue
        z2 = z
        while (x, y0, y1, b, z2 + 1) in by and (x, z2 + 1, y0, y1) not in used and (z2 + 1 - z + 1) * (y1 - y0 + 1) <= 30000:
            z2 += 1
            used.add((x, z2, y0, y1))
        used.add((x, z, y0, y1))
        if z2 == z and y0 == y1:
            out.append(f"setblock ~{x} ~{y0} ~{z} {b}")
        else:
            out.append(f"fill ~{x} ~{y0} ~{z} ~{x} ~{y1} ~{z2} {b}")
    return out
