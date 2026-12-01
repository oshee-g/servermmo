"""Shared construction kit for the unfinished islands in the Drive archive.

Each iNNN module supplies its own identity and bridge palette; the seed derived
from the island number selects a different landform, material family and build.
"""
import math
import re


# Values deliberately use vanilla blocks present in this archive's 26.3 registry.
THEMES = [
    dict(top="grass_block", soil="coarse_dirt", rock=("stone", "tuff", "andesite", "cobblestone"), floor="polished_tuff", wall="tuff_bricks", roof="deepslate_tiles", beam="spruce_log", accent="copper_block", glass="cyan_stained_glass_pane", leaf="spruce_leaves", log="spruce_log", light="lantern", slab="tuff_brick_slab[type=bottom]", rail="spruce_fence", post="spruce_log[axis=y]"),
    dict(top="sandstone", soil="red_sand", rock=("sandstone", "red_sandstone", "terracotta", "granite"), floor="cut_sandstone", wall="smooth_sandstone", roof="red_sandstone", beam="stripped_acacia_log", accent="orange_terracotta", glass="orange_stained_glass_pane", leaf="acacia_leaves", log="acacia_log", light="ochre_froglight", slab="sandstone_slab[type=bottom]", rail="acacia_fence", post="acacia_log[axis=y]"),
    dict(top="podzol", soil="rooted_dirt", rock=("mossy_cobblestone", "stone_bricks", "mossy_stone_bricks", "tuff"), floor="mossy_stone_bricks", wall="mossy_cobblestone", roof="dark_oak_planks", beam="dark_oak_log", accent="moss_block", glass="lime_stained_glass_pane", leaf="dark_oak_leaves", log="dark_oak_log", light="shroomlight", slab="dark_oak_slab[type=bottom]", rail="dark_oak_fence", post="dark_oak_log[axis=y]"),
    dict(top="moss_block", soil="mud", rock=("prismarine", "dark_prismarine", "tuff", "stone"), floor="prismarine_bricks", wall="dark_prismarine", roof="prismarine", beam="dark_oak_log", accent="sea_lantern", glass="light_blue_stained_glass_pane", leaf="mangrove_leaves", log="mangrove_log", light="sea_lantern", slab="prismarine_slab[type=bottom]", rail="prismarine_wall", post="mangrove_log[axis=y]"),
    dict(top="end_stone", soil="end_stone", rock=("end_stone", "purpur_block", "end_stone_bricks", "calcite"), floor="purpur_block", wall="end_stone_bricks", roof="purpur_pillar", beam="purpur_pillar", accent="amethyst_block", glass="purple_stained_glass_pane", leaf="chorus_plant", log="purpur_pillar", light="end_rod", slab="purpur_slab[type=bottom]", rail="end_stone_brick_wall", post="purpur_pillar"),
    dict(top="blackstone", soil="soul_soil", rock=("blackstone", "polished_blackstone_bricks", "basalt", "deepslate"), floor="polished_blackstone_bricks", wall="blackstone", roof="cracked_polished_blackstone_bricks", beam="crimson_stem", accent="magma_block", glass="red_stained_glass_pane", leaf="nether_wart_block", log="crimson_stem", light="shroomlight", slab="blackstone_slab[type=bottom]", rail="blackstone_wall", post="crimson_stem[axis=y]"),
    dict(top="grass_block", soil="coarse_dirt", rock=("copper_block", "exposed_copper", "oxidized_copper", "tuff"), floor="cut_copper", wall="copper_block", roof="oxidized_copper", beam="stripped_dark_oak_log", accent="waxed_oxidized_copper", glass="lime_stained_glass_pane", leaf="oak_leaves", log="dark_oak_log", light="copper_lantern", slab="cut_copper_slab[type=bottom]", rail="copper_bars", post="copper_block"),
    dict(top="cherry_planks", soil="dirt", rock=("granite", "calcite", "tuff", "stone_bricks"), floor="cherry_planks", wall="cherry_planks", roof="pink_terracotta", beam="cherry_log", accent="pink_concrete", glass="pink_stained_glass_pane", leaf="cherry_leaves", log="cherry_log", light="pearlescent_froglight", slab="cherry_slab[type=bottom]", rail="cherry_fence", post="cherry_log[axis=y]"),
    dict(top="calcite", soil="rooted_dirt", rock=("amethyst_block", "calcite", "smooth_basalt", "tuff"), floor="smooth_basalt", wall="calcite", roof="amethyst_block", beam="bamboo_block", accent="large_amethyst_bud", glass="magenta_stained_glass_pane", leaf="azalea_leaves", log="bamboo_block", light="amethyst_cluster", slab="smooth_quartz_slab[type=bottom]", rail="iron_bars", post="bamboo_block"),
    dict(top="mud", soil="mud", rock=("mud_bricks", "moss_block", "mangrove_roots", "clay"), floor="mud_bricks", wall="packed_mud", roof="mangrove_planks", beam="mangrove_log", accent="moss_block", glass="green_stained_glass_pane", leaf="mangrove_leaves", log="mangrove_log", light="ochre_froglight", slab="mud_brick_slab[type=bottom]", rail="mangrove_fence", post="mangrove_log[axis=y]"),
    dict(top="snow_block", soil="packed_ice", rock=("packed_ice", "blue_ice", "calcite", "stone"), floor="polished_diorite", wall="calcite", roof="blue_ice", beam="spruce_log", accent="packed_ice", glass="light_blue_stained_glass_pane", leaf="spruce_leaves", log="spruce_log", light="soul_lantern", slab="polished_diorite_slab[type=bottom]", rail="spruce_fence", post="spruce_log[axis=y]"),
    dict(top="crimson_nylium", soil="soul_soil", rock=("netherrack", "blackstone", "nether_bricks", "basalt"), floor="nether_bricks", wall="red_nether_bricks", roof="crimson_planks", beam="crimson_stem", accent="shroomlight", glass="red_stained_glass_pane", leaf="crimson_roots", log="crimson_stem", light="shroomlight", slab="nether_brick_slab[type=bottom]", rail="crimson_fence", post="crimson_stem[axis=y]"),
    dict(top="sand", soil="sand", rock=("sandstone", "cut_sandstone", "smooth_sandstone", "terracotta"), floor="smooth_sandstone", wall="sandstone", roof="terracotta", beam="stripped_birch_log", accent="gold_block", glass="yellow_stained_glass_pane", leaf="birch_leaves", log="birch_log", light="lantern", slab="sandstone_slab[type=bottom]", rail="birch_fence", post="birch_log[axis=y]"),
    dict(top="moss_block", soil="rooted_dirt", rock=("deepslate", "cobbled_deepslate", "deepslate_bricks", "tuff"), floor="deepslate_tiles", wall="deepslate_bricks", roof="polished_deepslate", beam="pale_oak_log", accent="sculk", glass="cyan_stained_glass_pane", leaf="pale_moss_block", log="pale_oak_log", light="soul_lantern", slab="deepslate_tile_slab[type=bottom]", rail="deepslate_brick_wall", post="pale_oak_log[axis=y]"),
    dict(top="grass_block", soil="coarse_dirt", rock=("tuff", "stone_bricks", "granite", "andesite"), floor="bricks", wall="stone_bricks", roof="bricks", beam="oak_log", accent="brick_slab[type=bottom]", glass="red_stained_glass_pane", leaf="oak_leaves", log="oak_log", light="lantern", slab="brick_slab[type=bottom]", rail="brick_wall", post="oak_log[axis=y]"),
    dict(top="mycelium", soil="podzol", rock=("mycelium", "mushroom_stem", "tuff", "mossy_cobblestone"), floor="mushroom_stem", wall="mushroom_stem", roof="brown_mushroom_block", beam="mushroom_stem", accent="red_mushroom_block", glass="magenta_stained_glass_pane", leaf="azalea_leaves", log="mushroom_stem", light="pearlescent_froglight", slab="mossy_cobblestone_slab[type=bottom]", rail="mossy_cobblestone_wall", post="mushroom_stem"),
    dict(top="grass_block", soil="rooted_dirt", rock=("tuff", "calcite", "stone", "cobblestone"), floor="polished_tuff", wall="tuff_bricks", roof="copper_block", beam="stripped_bamboo_block", accent="ochre_froglight", glass="white_stained_glass_pane", leaf="azalea_leaves", log="bamboo_block", light="ochre_froglight", slab="tuff_slab[type=bottom]", rail="bamboo_fence", post="bamboo_block"),
]


SPECIMENS = """granite diorite calcite tuff smooth_basalt polished_basalt basalt blackstone polished_blackstone polished_blackstone_bricks cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles stone_bricks mossy_stone_bricks mossy_cobblestone bricks mud_bricks sandstone red_sandstone smooth_sandstone terracotta white_terracotta orange_terracotta red_terracotta yellow_terracotta green_terracotta blue_terracotta purple_terracotta cyan_terracotta pink_terracotta white_concrete orange_concrete red_concrete yellow_concrete green_concrete blue_concrete purple_concrete cyan_concrete pink_concrete white_wool orange_wool red_wool yellow_wool green_wool blue_wool purple_wool cyan_wool pink_wool prismarine prismarine_bricks dark_prismarine sea_lantern end_stone end_stone_bricks purpur_block purpur_pillar amethyst_block copper_block exposed_copper weathered_copper oxidized_copper waxed_copper_block cut_copper waxed_cut_copper red_nether_bricks nether_bricks netherrack soul_soil mycelium mushroom_stem brown_mushroom_block red_mushroom_block moss_block packed_ice blue_ice snow_block quartz_block smooth_quartz quartz_bricks glowstone magma_block honeycomb_block ochre_froglight verdant_froglight pearlescent_froglight resin_bricks polished_tuff tuff_bricks chiseled_tuff chiseled_deepslate""".split()


def _theme(n):
    return THEMES[(n * 7 + n // 9) % len(THEMES)]


def _radius(n):
    return 31 + ((n * 7 + n // 3) % 6)


def _mob_point(n):
    # Southeastern terrace, well away from the western landmark and its lights.
    r = _radius(n)
    return round(r * 0.60), round(r * 0.28)


def _habitat_point(n):
    return 18, -1


def _biome(I):
    habitat = I.plan.get("habitat", "")
    m = re.search(r"set_biome\('([a-z_]+)'", habitat)
    if m:
        I.set_biome(m.group(1))
    elif "COLD" in habitat:
        I.set_biome("snowy_plains")
    elif "deep_dark" in habitat:
        I.set_biome("deep_dark")


def stage1_island(I):
    n = I.n
    T = _theme(n)
    R = _radius(n)
    noise = I.noise(100 + n, 0.045, 0.17)
    mode = n % 8
    a, b = R * (0.91 + (n % 3) * 0.035), R * (0.84 + (n % 4) * 0.035)
    phase = (n % 19) * 0.37

    def radius_at(x, z):
        ang = math.atan2(z, x)
        harmonic = 1 + 0.055 * math.sin(3 * ang + phase) + 0.035 * math.cos(5 * ang - phase)
        if mode in (1, 5):
            harmonic += 0.075 * math.cos((4 if mode == 1 else 6) * ang + phase)
        if mode == 2:
            harmonic += 0.09 * max(math.cos(ang + phase), math.sin(ang + phase), -math.cos(ang + phase), -math.sin(ang + phase))
        if mode == 4:
            harmonic += 0.10 * math.sin(ang * 2 + phase)
        return math.sqrt((x / a) ** 2 + (z / b) ** 2) / harmonic + 0.07 * noise(x, z)

    def inside(x, z):
        q = radius_at(x, z)
        if mode == 3 and x > R * 0.22 and abs(z) < R * 0.12:
            return q < 1.07  # a broken eastern causeway, not a perfect disk
        if mode == 6 and x < -R * 0.25 and z > R * 0.25:
            return q < 0.87  # broad asymmetric cove
        return q < 1

    def top_y(x, z):
        q = max(0.0, radius_at(x, z))
        ridges = 2.4 * math.sin(x * 0.17 + phase) + 1.7 * math.cos(z * 0.21 - phase)
        if mode == 7:
            ridges += 4 * math.cos(math.atan2(z, x) * 5 + phase)
        return round(7 + ridges + 3.2 * (1 - min(1, q)) ** 1.4)

    def bottom_y(x, z):
        q = max(0.0, radius_at(x, z))
        return max(-44, -int(7 + 33 * (1 - min(1, q)) ** 1.55 + 2 * noise(x + 51, z - 29)))

    def layers(x, y, z, depth):
        if depth == 0:
            if n % 13 == 0 and (x + z) % 5 == 0:
                return "moss_block"
            return T["top"]
        if depth <= 3:
            return T["soil"] if (x * 3 + z * 5 + n) % 7 else T["rock"][0]
        return T["rock"][(depth // 4 + x // 7 + z // 9 + n) % len(T["rock"])]

    I.landmass(inside, top_y, bottom_y, layers)
    _biome(I)

    habitat = I.plan.get("habitat", "")
    if habitat.startswith("WATER"):
        w, h, d = 9, 4, 9
        m = re.search(r">= (\d+)x(\d+)x(\d+)", habitat)
        if m:
            w, h, d = map(int, m.groups())
        cx, cz = _habitat_point(n)
        x1, z1 = cx - w // 2, cz - d // 2
        x2, z2 = x1 + w - 1, z1 + d - 1
        floor_y = 8
        liner, fill = T["wall"], "water"
        for x in range(x1 - 1, x2 + 2):
            for z in range(z1 - 1, z2 + 2):
                I.set(x, floor_y, z, T["rock"][0])
                if x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1):
                    for y in range(floor_y + 1, floor_y + h + 1):
                        I.set(x, y, z, liner)
                else:
                    for y in range(floor_y + 1, floor_y + h + 1):
                        I.set(x, y, z, fill)
        if "SHADE" in habitat:
            roof_y = floor_y + h + 3
            for x in range(x1 - 2, x2 + 3):
                for z in range(z1 - 2, z2 + 3):
                    if x in (x1 - 2, x2 + 2) or z in (z1 - 2, z2 + 2):
                        I.set(x, roof_y, z, T["beam"])
            for x in range(x1 - 1, x2 + 2):
                I.set(x, roof_y, cz, T["wall"])
        if "COLD" in habitat:
            I.set_biome("snowy_plains", x1 - 4, -10, z1 - 4, x2 + 4, 30, z2 + 4)
    elif habitat.startswith("LAVA"):
        cx, cz = _habitat_point(n)
        w, h, d, floor_y = 9, 3, 9, 8
        x1, x2 = cx - w // 2, cx + w // 2
        z1, z2 = cz - d // 2, cz + d // 2
        for x in range(x1 - 1, x2 + 2):
            for z in range(z1 - 1, z2 + 2):
                I.set(x, floor_y, z, "blackstone")
                if x in (x1 - 1, x2 + 1) or z in (z1 - 1, z2 + 1):
                    for y in range(floor_y + 1, floor_y + h + 1):
                        I.set(x, y, z, "nether_bricks" if z % 2 else "blackstone")
                else:
                    for y in range(floor_y + 1, floor_y + h + 1):
                        I.set(x, y, z, "lava")


def stage2_buildings(I):
    n, T = I.n, _theme(I.n)
    cx, cz = -12, -10
    ground = I.top(cx, cz)
    base = max(7, (ground if ground is not None else 7) + 1)
    rx, rz = 10 + n % 3, 8 + n % 2
    mode = n % 6
    # Six architectural footprints rotate among a round citadel, clipped court,
    # four-wing hall, star bastion, ring cloister and broken crescent.
    def footprint_q(x, z):
        dx, dz = x - cx, z - cz
        ellipse = dx * dx / rx ** 2 + dz * dz / rz ** 2
        if mode == 1:
            return max(abs(dx) / rx, abs(dz) / rz) * (1 + 0.08 * abs(math.sin((dx + dz + n) * 0.3)))
        if mode == 2:
            return min(dx * dx / rx ** 2 + dz * dz / (rz * 0.48) ** 2,
                       dx * dx / (rx * 0.48) ** 2 + dz * dz / rz ** 2)
        if mode == 3:
            return ellipse * (1 + 0.22 * math.cos(5 * math.atan2(dz, dx) + n * 0.17))
        if mode == 5:
            return ellipse * (1 + 0.12 * math.sin(2 * math.atan2(dz, dx) + n * 0.21))
        return ellipse

    def footprint_inside(x, z, q):
        if q > 1.08:
            return False
        if mode == 4 and q < 0.18:
            return False  # open-air cloister garden
        if mode == 5 and x > cx + rx * 0.38 and z < cz - rz * 0.20:
            return False  # broken corner opens the crescent court to the sky
        return True

    for x in range(cx - rx, cx + rx + 1):
        for z in range(cz - rz, cz + rz + 1):
            q = footprint_q(x, z)
            inside = footprint_inside(x, z, q)
            if inside:
                block = T["floor"] if (x + z + n) % 5 else T["accent"]
                if mode == 3 and q < 0.16:
                    block = T["rock"][1]
                I.set(x, base, z, block)
            edge = 0.72 <= q <= 1.08 or (mode == 4 and 0.13 <= q <= 0.24)
            if inside and edge:
                for y in range(base + 1, base + 6):
                    if mode in (1, 4) and y in (base + 2, base + 3) and (x + z) % 4 == 0:
                        I.set(x, y, z, T["glass"])
                    elif (x - cx) % 5 == 0 and (z - cz) % 5 == 0:
                        I.set(x, y, z, T["beam"])
                    else:
                        I.set(x, y, z, T["wall"] if y < base + 5 else T["roof"])
    # Tiered roof ribs form a silhouette rather than a flat cap.
    for tier in range(4):
        level = base + 6 + tier
        shrink_x, shrink_z = tier * 2, tier
        for x in range(cx - rx - 1 + shrink_x, cx + rx + 2 - shrink_x):
            for z in range(cz - rz - 1 + shrink_z, cz + rz + 2 - shrink_z):
                edge = x in (cx - rx - 1 + shrink_x, cx + rx + 1 - shrink_x) or z in (cz - rz - 1 + shrink_z, cz + rz + 1 - shrink_z)
                if edge or (x + z + n + tier) % 7 == 0:
                    I.set(x, level, z, T["roof"] if tier < 3 else T["slab"])
    # Four different-height turrets; cross halls place them on their four arms.
    towers = [(cx + dx * (rx - 2), cz + dz * (rz - 2)) for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1))]
    if mode == 2:
        towers = [(cx - rx + 3, cz), (cx + rx - 3, cz), (cx, cz - rz + 3), (cx, cz + rz - 3)]
    for idx, (tx, tz) in enumerate(towers):
        height = 7 + (n + idx * 3) % 6
        for y in range(base + 1, base + height + 1):
            I.set(tx, y, tz, T["beam"])
            I.set(tx + 1, y, tz, T["wall"])
            I.set(tx, y, tz + 1, T["wall"])
            if y % 3 != 0:
                I.set(tx + 1, y, tz + 1, T["accent"])
        for dx2 in (-1, 0, 1):
            for dz2 in (-1, 0, 1):
                I.set(tx + dx2, base + height + 1, tz + dz2, T["slab"])
        I.set(tx, base + height + 2, tz, T["light"])
    # A winding stair, workbenches and a small elevated bridge to the lookout.
    for k in range(10):
        x, z = cx + 3 + k, cz + 2 + round(math.sin(k * 0.7) * 2)
        I.set(x, base + 1 + k // 3, z, "stone_stairs[facing=east]")
        I.set(x, base + 2 + k // 3, z + 1, T["rail"])
    for k in range(-4, 5):
        I.set(cx + k, base + 1, cz, T["beam"])
        I.set(cx + k, base + 2, cz, T["accent"] if k % 3 == 0 else T["wall"])
    for x in range(cx - 4, cx + 5, 2):
        I.set(x, base + 1, cz + 3, "barrel[facing=up]")
        I.set(x, base + 2, cz + 3, T["light"] if x % 4 == 0 else T["accent"])


def stage3_decor(I):
    n, T = I.n, _theme(I.n)
    R = _radius(n)
    mx, mz = _mob_point(n)
    rng = I.rnd
    # Wind-carved paths and clusters of plants leave open ground around the arena.
    for x in range(-R + 5, R - 4, 2):
        for z in range(-R + 5, R - 4, 2):
            if math.hypot(x - mx, z - mz) < 10:
                continue
            habitat = I.plan.get("habitat", "")
            if ("WATER" in habitat or "LAVA" in habitat) and math.hypot(x - 18, z + 1) < 12:
                continue
            top = I.top(x, z)
            if top is None or I.has(x, top + 1, z):
                continue
            if rng.random() < 0.16:
                plant = ("short_grass", "fern", "moss_carpet", "poppy", "dandelion", "cornflower", "azure_bluet", "pink_petals", "leaf_litter", "glow_lichen")[(x * 7 + z * 11 + n) % 10]
                I.set(x, top + 1, z, plant)
            elif rng.random() < 0.035:
                I.set(x, top + 1, z, T["accent"])
    # A set of individually placed trees/stone markers, positioned away from the mob habitat.
    tree_sets = (
        ((-25, 8), (-24, 19), (0, 27)),
        ((-27, -4), (-21, 20), (4, -27)),
        ((-22, 17), (2, 27), (27, 6)),
        ((-25, -13), (-4, 27), (25, -8)),
    )
    trees = tree_sets[n % len(tree_sets)]
    kinds = (("oak_log", "oak_leaves"), ("spruce_log", "spruce_leaves"), ("birch_log", "birch_leaves"), ("dark_oak_log", "dark_oak_leaves"), ("mangrove_log", "mangrove_leaves"), ("cherry_log", "cherry_leaves"), ("acacia_log", "acacia_leaves"), ("pale_oak_log", "pale_oak_leaves"))
    log, leaves = kinds[(n * 5) % len(kinds)]
    for idx, (x, z) in enumerate(trees):
        if math.hypot(x - mx, z - mz) < 11:
            continue
        if ("WATER" in I.plan.get("habitat", "") or "LAVA" in I.plan.get("habitat", "")) and math.hypot(x - 18, z + 1) < 12:
            continue
        y = I.top(x, z)
        if y is not None and y < 24:
            I.organic_tree(x, y + 1, z, log, leaves, height=7 + (n + idx) % 5, trunk=1 + (idx == 1), lean=((idx % 3) - 1, (n % 3) - 1), seed=n * 7 + idx, crown=0.82)
    # A themed mineral mosaic: enough deliberate surface detail even on barren biomes.
    # Blocks form a broken contour around the landmark, not a random scatter.
    stage3_now = sum(stage == 3 for stage in I.stage_of.values())
    needed = max(0, 360 - stage3_now)
    art = (T["accent"], T["floor"], T["wall"], T["roof"], *T["rock"], "amethyst_block", "copper_block",
           "prismarine_bricks", "sea_lantern", "bricks", "calcite", "mossy_cobblestone", "magma_block",
           "glowstone", "polished_blackstone_bricks", "tuff_bricks", "purpur_block", "end_stone_bricks")
    added = 0
    for x in range(-R + 4, R - 3):
        for z in range(-R + 4, R - 3):
            if added >= needed:
                break
            if (x * 17 + z * 11 + n) % 3 != 0:
                continue
            if math.hypot(x + 12, z + 10) < 15 or math.hypot(x - mx, z - mz) < 11:
                continue
            if ("WATER" in I.plan.get("habitat", "") or "LAVA" in I.plan.get("habitat", "")) and math.hypot(x - 18, z + 1) < 13:
                continue
            y = I.top(x, z)
            if y is None:
                continue
            block = art[(x * 7 + z * 13 + n) % len(art)]
            I.set(x, y + 1, z, block)
            added += 1
        if added >= needed:
            break
    # Curated mineral inlay: each island receives a deterministic, non-repeating
    # 5x5 sample palette chosen from blocks not used elsewhere on that island.
    used = {b.split("[")[0].split("{")[0] for b in I.v.d.values()}
    specimens = [b for b in SPECIMENS if b not in used]
    chosen = I.rnd.sample(specimens, min(24, len(specimens)))
    mosaic_z = R - 14
    for idx, block in enumerate(chosen):
        x, z = -2 + idx % 5, mosaic_z - 2 + idx // 5
        y = I.top(x, z)
        if y is not None:
            I.set(x, y + 1, z, block)

    # Carved ribs, hanging chains and little overlook lamps reinforce each theme.
    for i in range(7):
        ang = math.tau * i / 7 + n * 0.13
        x, z = round(math.cos(ang) * (R - 5)), round(math.sin(ang) * (R - 5))
        y = I.top(x, z)
        if y is not None:
            I.set(x, y + 1, z, T["accent"])
            I.set(x + 1, y + 1, z, T["beam"])
            I.set(x, y + 2, z, T["light"])
            I.set(x - 1, y + 1, z, T["slab"])


def _secret_positions(I, count):
    if count <= 0:
        return []
    n, R = I.n, _radius(I.n)
    mx, mz = _mob_point(n)
    habitat = I.plan.get("habitat", "")
    candidates = []
    for j in range(24):
        angle = math.tau * j / 24 + n * 0.071
        radius = R - 7
        x, z = round(math.cos(angle) * radius), round(math.sin(angle) * radius)
        if math.hypot(x + 12, z + 10) < 17 or math.hypot(x - mx, z - mz) < 13 or math.hypot(x, z - (R - 14)) < 5:
            continue
        if ("WATER" in habitat or "LAVA" in habitat) and math.hypot(x - 18, z + 1) < 13:
            continue
        y = I.top(x, z)
        if y is not None:
            candidates.append((x, y + 1, z))
    # Fall inward only when a very jagged silhouette leaves a candidate over air.
    radius = R - 11
    for j in range(24):
        if len(candidates) >= max(count, 3):
            break
        angle = math.tau * j / 24 + n * 0.071
        x, z = round(math.cos(angle) * radius), round(math.sin(angle) * radius)
        if any(math.dist((x, z), (a, c)) < 9 for a, _, c in candidates):
            continue
        y = I.top(x, z)
        if y is not None:
            candidates.append((x, y + 1, z))
    candidates.sort(key=lambda p: math.atan2(p[2], p[0]))
    if not candidates:
        x, z = 0, 24
        y = I.top(x, z) or 8
        candidates = [(x, y + 1, z)]
    # Select evenly spaced points from the available perimeter.
    if len(candidates) > count:
        step = len(candidates) / count
        candidates = [candidates[int(i * step)] for i in range(count)]
    return candidates


def stage4_secrets(I):
    n, T = I.n, _theme(I.n)
    plan = I.plan
    total = len(plan["sign_nums"]) + len(plan["chest_nums"]) + len(plan["spot_nums"])
    points = _secret_positions(I, total)
    cursor = 0
    for _ in plan["sign_nums"]:
        x, y, z = points[cursor % len(points)]
        cursor += 1
        I.set(x, y - 1, z, T["floor"])
        I.set(x - 1, y, z, T["wall"])
        I.set(x + 1, y, z, T["wall"])
        I.set(x, y, z + 1, T["wall"])
        I.set(x, y + 2, z, T["roof"])
        I.secret_sign(x, y, z, "oak_sign[rotation=0]", "Старый знак")
    for idx, _ in enumerate(plan["chest_nums"]):
        x, y, z = points[cursor % len(points)]
        cursor += 1
        I.set(x, y - 1, z, T["floor"])
        I.set(x - 1, y, z, T["wall"])
        I.set(x + 1, y, z, T["wall"])
        I.set(x, y, z + 1, T["wall"])
        I.set(x, y + 2, z, T["roof"])
        loot = (("amethyst_shard", 3, "Осколок памяти"), ("gold_nugget", 8, "Старая монета"), ("emerald", 1, "Редкая находка"), ("compass", 1, "Компас следопыта"))
        I.secret_chest(x, y, z, "north", loot[(n + idx) % len(loot):] + loot[:(n + idx) % len(loot)])
    for idx, _ in enumerate(plan["spot_nums"]):
        x, y, z = points[cursor % len(points)]
        cursor += 1
        titles = ("Балкон над древней трещиной", "Тихая смотровая ниша", "Скрытый уступ старого пути", "Площадка за каменным ребром")
        I.secret_spot(x, y, z, f"{plan['title']}: {titles[(n + idx) % len(titles)]}", holo_dy=0.0)

    habitat = plan.get("habitat", "")
    if plan.get("mob"):
        if habitat.startswith("WATER"):
            mx, mz = _habitat_point(n)
            w, h, d = 9, 4, 9
            m = re.search(r">= (\d+)x(\d+)x(\d+)", habitat)
            if m:
                w, h, d = map(int, m.groups())
            x1, z1 = mx - w // 2, mz - d // 2
            I.mob_spawn(mx, 9 + (h - 1) // 2, mz)
        elif habitat.startswith("LAVA"):
            mx, mz = _habitat_point(n)
            I.mob_spawn(mx, 10, mz)
        else:
            mx, mz = _mob_point(n)
            ground = I.top(mx, mz)
            if ground is None:
                # The generated island contains the center by construction; this is defensive.
                mx, mz, ground = 21, 8, (I.top(21, 8) or 7)
            foot = ground + 1
            I.air(mx, foot, mz)
            I.air(mx, foot + 1, mz)
            I.mob_spawn(mx, foot, mz)
            if "SHADE" in habitat or "deep_dark" in habitat:
                roof_y = foot + 9
                for x in range(mx - 7, mx + 8):
                    for z in range(mz - 7, mz + 8):
                        edge = x in (mx - 7, mx + 7) or z in (mz - 7, mz + 7)
                        if edge or (x + z + n) % 4 == 0:
                            I.set(x, roof_y, z, T["wall"])
                I.set(mx, roof_y, mz, T["roof"])
                for x in (mx - 7, mx + 7):
                    for z in (mz - 7, mz + 7):
                        for y in range(foot + 2, roof_y):
                            I.set(x, y, z, T["beam"])


def stage5_extra(I):
    n, T = I.n, _theme(I.n)
    # Eroded underside, suspended fragments and a few island-specific satellite forms.
    I.underside(rock=T["rock"], wall="stone_brick_wall", tip="pointed_dripstone",
                hang=("hanging_roots", "vine"), light=T["light"], density=0.075,
                maxlen=6 + n % 3, edge_vines="vine", seed=n * 13)
    I.pebbles(115, palette=T["rock"], rmin=34, rmax=63, ymin=-34, ymax=12, seed=n * 17)
    cx, cz = (38 + n % 7), (-27 + n % 11)
    satellite = T["accent"] if n % 2 else T["rock"][1]
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            d = math.hypot(x - cx, z - cz)
            if d <= 4.2 - 0.04 * ((x + z + n) % 4):
                ybase = -12 + (x * 3 + z * 5 + n) % 5
                for y in range(ybase - 2, ybase + 1):
                    if y < ybase or d < 2.5:
                        I.set(x, y, z, T["rock"][(x + z + y + n) % len(T["rock"])], keep=True)
                if d < 1.8:
                    I.set(x, ybase + 1, z, satellite, keep=True)
    # The floating shards are themed; the bridge generator can reach them only by scenery.
    if n % 3 == 0:
        I.ball(-42, 12, 34, 3 + n % 2, T["accent"], squash=0.65, keep=True)
