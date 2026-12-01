"""Превью: python preview.py 5 12 ...  -> previews/i005.png (слева вид сверху, справа изометрия с юго-востока, снизу изометрия с северо-запада).
Красные кресты = секретки (на виде сверху), синий крест = точка моба."""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8")
import os, sys, zlib, struct, hashlib
from api import block_name, is_attached
from build import build, available

HERE = os.path.dirname(os.path.abspath(__file__))
COL = [("water", (50, 90, 220)), ("lava", (240, 110, 20)), ("ice", (160, 200, 250)), ("snow", (245, 248, 252)), ("powder_snow", (240, 245, 250)),
       ("grass_block", (95, 160, 60)), ("moss", (90, 140, 50)), ("leaves", (60, 125, 45)), ("cherry_leaves", (240, 170, 200)), ("pale_oak_leaves", (190, 195, 185)),
       ("azalea", (95, 150, 60)), ("mycelium", (130, 110, 130)), ("podzol", (110, 80, 40)), ("dirt", (125, 90, 60)), ("mud", (70, 60, 55)),
       ("sand", (220, 210, 160)), ("red_sand", (190, 100, 40)), ("terracotta", (160, 90, 70)), ("sandstone", (215, 200, 150)), ("gravel", (130, 125, 120)),
       ("deepslate", (75, 75, 80)), ("tuff", (110, 110, 100)), ("calcite", (225, 225, 220)), ("andesite", (135, 135, 135)), ("diorite", (200, 200, 200)),
       ("granite", (155, 105, 85)), ("cobble", (115, 115, 115)), ("stone", (125, 125, 125)), ("basalt", (80, 80, 85)), ("blackstone", (45, 40, 45)),
       ("netherrack", (110, 50, 50)), ("nether_brick", (60, 30, 35)), ("crimson", (150, 40, 60)), ("warped", (40, 140, 130)), ("soul", (85, 65, 50)),
       ("end_stone", (220, 220, 160)), ("purpur", (170, 125, 170)), ("obsidian", (25, 15, 40)), ("prismarine", (90, 160, 150)), ("sculk", (20, 50, 60)),
       ("copper", (190, 110, 80)), ("oxidized", (80, 160, 130)), ("weathered", (100, 150, 110)), ("exposed", (160, 120, 90)), ("gold", (240, 200, 60)),
       ("iron", (210, 210, 210)), ("diamond", (100, 230, 225)), ("emerald", (40, 200, 90)), ("amethyst", (150, 100, 200)), ("quartz", (235, 230, 225)),
       ("glass", (190, 220, 235)), ("wool", (230, 230, 230)), ("concrete", (180, 180, 180)), ("brick", (150, 75, 60)), ("bamboo", (180, 190, 80)),
       ("spruce", (100, 75, 45)), ("dark_oak", (65, 45, 25)), ("birch", (215, 205, 160)), ("jungle", (160, 115, 80)), ("acacia", (170, 90, 50)),
       ("mangrove", (115, 50, 45)), ("cherry", (225, 175, 170)), ("pale_oak", (225, 215, 210)), ("oak", (160, 130, 80)), ("hay", (210, 180, 50)),
       ("glowstone", (250, 220, 120)), ("lantern", (250, 200, 100)), ("torch", (255, 220, 100)), ("clay", (160, 165, 180)), ("dripstone", (135, 105, 85)),
       ("magma", (180, 70, 30)), ("bone", (230, 225, 200)), ("honey", (240, 170, 40)), ("slime", (110, 200, 90)), ("coral", (230, 100, 140)),
       ("mushroom", (170, 60, 50)), ("cactus", (80, 140, 60)), ("pumpkin", (220, 130, 30)), ("melon", (120, 160, 40)), ("flower", (230, 80, 140)),
       ("tulip", (230, 100, 80)), ("poppy", (220, 30, 30)), ("dandelion", (250, 220, 40)), ("grass", (100, 170, 60)), ("fern", (80, 150, 60)), ("resin", (230, 120, 40))]
DYES = {"white": (235, 235, 235), "orange": (240, 130, 40), "magenta": (200, 80, 190), "light_blue": (100, 180, 230), "yellow": (250, 215, 50),
        "lime": (120, 200, 40), "pink": (240, 150, 175), "gray": (70, 75, 80), "light_gray": (155, 155, 150), "cyan": (25, 140, 150),
        "purple": (120, 40, 170), "blue": (50, 60, 160), "brown": (115, 75, 45), "green": (85, 110, 30), "red": (165, 40, 35), "black": (25, 25, 30)}


def color(b):
    n = block_name(b)
    for d in sorted(DYES, key=len, reverse=True):
        if n.startswith(d + "_") and any(k in n for k in ("wool", "concrete", "terracotta", "glass", "carpet", "candle", "banner", "bed", "shulker")):
            return DYES[d]
    for k, c in sorted(COL, key=lambda t: -len(t[0])):
        if k in n:
            return c
    h = hashlib.md5(n.encode()).digest()
    return (h[0] // 2 + 60, h[1] // 2 + 60, h[2] // 2 + 60)


def png(path, w, h, px):
    raw = b"".join(b"\x00" + bytes(c for p in px[y * w:(y + 1) * w] for c in p) for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
                chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def render(I, path):
    d = I.v.d
    S = 3                       # px на блок в виде сверху
    TW = 145 * S
    K = 3
    IW, IH = 2 * 145 * K + 20, 145 * K + 110 * K + 20  # изометрия
    W, H = TW + IW, max(TW, IH) * 2 - 0
    H = max(TW, IH * 2)
    px = [(30, 32, 40)] * (W * H)
    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            px[y * W + x] = c
    # вид сверху
    tops = {}
    for (x, y, z), b in d.items():
        if (x, z) not in tops or y > tops[(x, z)][0]:
            tops[(x, z)] = (y, b)
    for (x, z), (y, b) in tops.items():
        c = shade(color(b), 0.55 + (y + 48) / 108 * 0.6)
        for i in range(S):
            for j in range(S):
                put((x + 72) * S + i, (z + 72) * S + j, c)
    def cross_(x, z, c):
        for k in range(-4, 5):
            put((x + 72) * S + 1 + k, (z + 72) * S + 1 + k, c); put((x + 72) * S + 1 + k, (z + 72) * S + 1 - k, c)
    for s in I.secrets:
        cross_(s["x"], s["z"], {"sign": (255, 40, 40), "chest": (255, 160, 0), "spot": (255, 60, 255)}[s["kind"]])
    if I.mob:
        cross_(I.mob[0], I.mob[2], (40, 160, 255))
    # две изометрии
    for view in (0, 1):
        oy = view * IH
        zb = {}
        for (x, y, z), b in d.items():
            if view == 1:
                x, z = -x, -z
            if all(((x + dx, y + dy, z + dz) if view == 0 else (-(x + dx), y + dy, -(z + dz))) in d for dx, dy, dz in ((1, 0, 0), (0, 1, 0), (0, 0, 1))):
                continue
            u = (x - z) * K + IW // 2
            v = (x + z) * K // 2 - y * K + 145 * K // 2 + 62 * K + oy
            depth = x + z + y * 1.01
            for (du, dv, f) in [(a, b, 1.0 if b < K // 2 + 1 else (0.8 if a < K else 0.62)) for a in range(2 * K) for b in range(2 * K)]:
                if (du < K) == (dv >= K // 2 + 1) and False:
                    continue
                key = (u + du, v + dv)
                if key not in zb or zb[key][0] < depth:
                    zb[key] = (depth, shade(color(b), f))
        for (u, v), (_, c) in zb.items():
            put(TW + u, v, c)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    png(path, W, H, px)


if __name__ == "__main__":
    nums = available() if sys.argv[1:] == ["all"] else [int(a) for a in sys.argv[1:]]
    for n in nums:
        I = build(n)
        p = os.path.join(HERE, "previews", f"i{n:03d}.png")
        render(I, p)
        print(p)
