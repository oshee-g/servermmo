"""Upper guild precinct geometry and local contracts. No Minecraft physics engine."""
from generate_harbor import PASSABLE, base, full_cube, reachable_feet
from harbor_lighting import estimated_light


GRADES={**{z:150 for z in range(-6,-2)},-7:151,-8:151,-9:152,-10:152,
        -11:153,-12:153,**{z:153 for z in range(-16,-12)},
        -17:154,-18:154,-19:155,-20:155,-21:156,
        **{z:156 for z in range(-26,-21)}}
STEPS={-7,-9,-11,-17,-19,-21}


def build_structure(h):
    def platform(x0,x1,z0,z1,y):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                h.column(x,z,min(h.heights[x,z],y)-2,y,'stone_bricks')
                h.box(x,y+1,z,x,y+4,z,'air')
    # A five-wide two-flight approach with an intermediate cross-court.
    for z,y in GRADES.items():
        if z<=-22: continue
        platform(-1,7,z,z,y)
        for x in range(1,6):
            h.set(x,y,z,'stone_brick_stairs[facing=north]' if z in STEPS else 'polished_andesite')
        if z in range(-21,-16) or z in range(-11,-6):
            for x in (-1,7): h.set(x,y+1,z,'stone_brick_wall')
    platform(-16,12,-16,-13,153)
    for x in range(-16,13):
        for z in (-16,-13):
            if 0<=x<=6 or (z==-16 and -15<=x<=-12): continue
            h.set(x,154,z,'stone_brick_wall')
    for x in (-16,12):
        for z in range(-16,-12): h.set(x,154,z,'stone_brick_wall')
    # Same-level link to the existing tower stair; do not bypass its threshold.
    platform(-15,-12,-24,-17,153)
    for x in (-16,-11):
        for z in range(-24,-16):
            h.column(x,z,min(h.heights[x,z],153)-2,153,'stone_bricks')
            h.set(x,154,z,'stone_brick_wall')
    for x in (-16,-11): h.column(x,-24,154,157,'stone_bricks')
    h.box(-16,158,-24,-11,158,-24,'stone_bricks')
    h.box(-16,159,-24,-11,159,-24,'stone_brick_slab')
    h.box(-16,156,-23,-16,157,-23,'cyan_wool')
    # Level portico floor replaces the old dirt slope and miniature entry awning.
    platform(-6,12,-26,-22,156)
    for x in (-6,12):
        for z in range(-26,-21): h.set(x,157,z,'stone_brick_wall')
    for x in range(-6,13):
        if not 0<=x<=6: h.set(x,157,-22,'stone_brick_wall')
    for x in (-3,9):
        for z in (-25,-22): h.column(x,z,157,161,'stripped_oak_log')
    # Lower slabs sit directly on the post tops, without the old half-block gap.
    h.box(-4,162,-28,10,162,-21,'dark_oak_slab')
    h.box(-2,162,-28,8,162,-22,'dark_oak_planks')
    h.box(-2,163,-28,8,163,-22,'dark_oak_slab')
    # Inlaid guild seal, kept flat so the entrance remains usable.
    for x in range(2,5):
        for z in range(-25,-22):
            h.set(x,156,z,'chiseled_stone_bricks' if (x,z)!=(3,-24) else 'polished_andesite')


def build_fixtures(h):
    # An archive-side waiting niche and an east bench, off the cross-route.
    h.box(-8,154,-16,-6,155,-16,'bookshelf')
    h.set(-9,154,-16,'chiseled_stone_bricks'); h.set(-9,155,-16,'potted_fern')
    for x in (9,10): h.set(x,154,-14,'spruce_stairs[facing=west]')


def build_lights(h):
    for x,z,y in ((-1,-8,151),(7,-8,151),(-1,-20,155),(7,-20,155),
                  (-10,-16,153),(11,-16,153),(-5,-24,156),(11,-24,156)):
        h.column(x,z,y+1,y+2,'chiseled_stone_bricks')
        h.set(x,y+3,z,'lantern')


def build(h):
    build_structure(h); build_fixtures(h); build_lights(h)


def audit(h):
    world=h.world; issues=[]; route=set(); reachable=reachable_feet(h)
    def expect(p,b,label):
        got=world.get(p,'air')
        ok = got==b if '[' in b else base(got)==base(b)
        if not ok: issues.append(f'{label} {p}: {got}')
    for z,y in GRADES.items():
        for x in range(1,6):
            expected='stone_brick_stairs[facing=north]' if z in STEPS else 'polished_andesite'
            if -16<=z<=-13: expected='stone_bricks'
            elif z<=-22:
                expected='chiseled_stone_bricks' if 2<=x<=4 and -25<=z<=-23 and (x,z)!=(3,-24) else 'polished_andesite' if (x,z)==(3,-24) else 'stone_bricks'
            expect((x,y,z),expected,'guild broken approach paving')
            route.add((x,y+1,z))
    for z in (*range(-21,-16),*range(-11,-6)):
        for x in (-1,7):
            expected='chiseled_stone_bricks' if z in (-20,-8) else 'stone_brick_wall'
            expect((x,GRADES[z]+1,z),expected,'guild missing stair rail')
    for x in range(-16,13):
        for z in (-16,-13):
            if 0<=x<=6 or (z==-16 and -15<=x<=-12) or (x==12 and z==-13): continue
            expected='stone_brick_wall'
            if z==-16:
                if x in (-10,-9,11): expected='chiseled_stone_bricks'
                elif -8<=x<=-6: expected='bookshelf'
            expect((x,154,z),expected,'guild missing cross-court guard')
    for x in (-16,12):
        for z in (-15,-14):
            if x==-16: expect((x,154,z),'stone_brick_wall','guild missing cross-court side rail')
    for x in range(-14,6): route.add((x,154,-14))
    for x in (-14,-13):
        for z in range(-24,-16):
            expect((x,153,z),'stone_bricks','tower link missing floor')
            route.add((x,154,z))
    for x in (-16,-11):
        for z in range(-24,-16):
            expected='stone_bricks' if z==-24 else 'stone_brick_wall'
            expect((x,154,z),expected,'tower link missing rail or pier')
        for y in range(155,158): expect((x,y,-24),'stone_bricks','tower arch broken pier')
    for x in range(-16,-10):
        expect((x,158,-24),'stone_bricks','tower arch broken lintel')
        expect((x,159,-24),'stone_brick_slab[type=bottom]','tower arch broken cap')
    for x in (-3,9):
        for z in (-25,-22):
            for y in range(157,162): expect((x,y,z),'stripped_oak_log','guild portico broken post')
            expect((x,162,z),'dark_oak_slab[type=bottom]','guild portico floating roof slab')
    for x in range(-2,9):
        for z in range(-28,-21):
            expect((x,162,z),'dark_oak_planks','guild portico missing roof core')
            expect((x,163,z),'dark_oak_slab','guild portico broken upper roof')
    # Same-level threshold and two clear blocks at the actual guild doorway.
    for x in (2,3):
        if not full_cube(world.get((x,156,-27),'air')): issues.append(f'guild missing threshold {(x,156,-27)}')
        route.add((x,157,-27))
    for x in range(-6,13):
        if 0<=x<=6: continue
        expected='stripped_oak_log' if x in (-3,9) else 'stone_brick_wall'
        expect((x,157,-22),expected,'guild missing court front rail')
    for x in (-6,12):
        for z in range(-26,-21): expect((x,157,z),'stone_brick_wall','guild missing court side rail')
    for x,z,y in ((-1,-8,151),(7,-8,151),(-1,-20,155),(7,-20,155),
                  (-10,-16,153),(11,-16,153),(-5,-24,156),(11,-24,156)):
        for yy in (y+1,y+2): expect((x,yy,z),'chiseled_stone_bricks','guild broken light pier')
        expect((x,y+3,z),'lantern','guild missing approach light')
    route.add((8,154,-14))
    for x,y,z in sorted(route):
        if (x,y,z) not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'guild blocked route {(x,y,z)}')
    light=estimated_light(world)
    for p in sorted(route):
        if not light.get(p,0): issues.append(f'guild unlit route in estimate {p}')
    return {'model':'specified grades, threshold, portico and voxel routes; not player physics',
            'checked_route_cells':len(route),'checked_stair_courses':len(STEPS),
            'minimum_estimated_route_light':min((light.get(p,0) for p in route),default=0),'issues':issues}
