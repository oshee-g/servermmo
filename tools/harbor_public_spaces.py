"""Contracts for the redesigned public spine, not a full player physics model."""
from generate_harbor import PASSABLE, base, reachable_feet
from harbor_lighting import estimated_light


# Deliberately explicit elevation specification, separate from construction formula.
STAIR_COURSES={13:150,15:149,17:148,19:147,21:146,23:145}
FLOORS={**{z:150 for z in range(3,14)},14:149,15:149,16:148,17:148,
        18:147,19:147,20:146,21:146,22:145,23:145,**{z:144 for z in range(24,28)}}


def audit(h):
    world=h.world; issues=[]; reachable=reachable_feet(h); route=[]
    def expect(p,b,label):
        got=world.get(p,'air')
        ok = got==b if '[' in b else base(got)==base(b)
        if not ok: issues.append(f'{label} {p}: {got}')
    for z,floor in FLOORS.items():
        for x in range(-3,4):
            if z in STAIR_COURSES: expected='stone_brick_stairs[facing=north]'
            else: expected='polished_andesite' if z in (12,24,25,26,27) else 'stone_bricks'
            expect((x,floor,z),expected,'promenade broken paving')
            route.append((x,floor+1,z))
        if 10<=z<=24 and z not in (17,18):
            for x in (-5,5):
                if z in (12,24):
                    for y in (floor+1,floor+2): expect((x,y,z),'chiseled_stone_bricks','promenade broken lamp pier')
                    expect((x,floor+3,z),'lantern','promenade missing lamp')
                else: expect((x,floor+1,z),'stone_brick_wall','promenade missing rail')
    for x in (-5,5):
        for y in (151,152): expect((x,y,5),'chiseled_stone_bricks','promenade broken upper lamp pier')
        expect((x,153,5),'lantern','promenade missing upper lamp')
    for side in (-1,1):
        for z in (17,18):
            for u in (5,6,7,8):
                # At row 17 the curb is one block above the intermediate court.
                floor=148 if z==17 and u==5 else 147
                route.append((side*u,floor+1,z))
        for u in range(7,19):
            expect((side*u,151,12),'stone_brick_wall','court missing upper guard')
            for y in range(148,151): expect((side*u,y,12),'stone_bricks','court broken retaining wall')
        for u in range(7,19): expect((side*u,148,19),'stone_brick_wall','court missing outer rail')
        for z in range(13,19): expect((side*18,148,z),'stone_brick_wall','court missing outer rail')
    for x in (-17,-9):
        for z in (13,16):
            for y in range(148,152): expect((x,y,z),'stripped_spruce_log','pergola broken post')
    for z in (13,16):
        for x in range(-17,-8): expect((x,152,z),'spruce_log[axis=x]','pergola broken beam')
    for x in (-17,-15,-13,-11,-9):
        for z in range(12,18): expect((x,153,z),'spruce_slab','pergola broken slat')
    expect((-13,151,13),'lantern[hanging=true]','pergola missing light')
    expect((12,148,14),'cartography_table','port board missing map desk')
    expect((14,148,14),'lectern[facing=south]','port board missing lectern')
    expect((12,151,13),'lantern','port board missing light')
    route.extend(((-12,148,17),(-12,148,14),(12,148,16),(12,148,15),(14,148,15)))
    for x,y,z in route:
        p=x,y,z
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'public space blocked route {p}')
    light=estimated_light(world)
    minimum=min((light.get(p,0) for p in route),default=0)
    for p in route:
        if not light.get(p,0): issues.append(f'public space unlit route in estimate {p}')
    return {'model':'specified grades, clear headroom and voxel routes; not player physics',
            'checked_stair_courses':len(STAIR_COURSES),'checked_route_cells':len(route),
            'height_difference':6,'minimum_estimated_route_light':minimum,'issues':issues}
