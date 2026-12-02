"""Static moored skiff: flush boarding, shaped hull, rigging and accessible helm."""
from generate_harbor import PASSABLE, base, full_top, reachable_feet
from harbor_lighting import estimated_light

LAMPS=((35,146,50),(38,146,55),(32,146,60),(33,147,63))


def half_width(z): return min(3,1+(z-50)//2,1+(65-z)//2)


def rails():
    result={}
    for z in range(50,66):
        half=half_width(z); y=146 if z>=62 else 145
        for x in (35-half,35+half):
            if not (x==32 and z in (56,57)): result[x,y,z]='dark_oak_fence'
        if z in (50,65):
            for x in range(35-half,36+half): result[x,y,z]='dark_oak_fence'
    return result


def build_structure(h):
    for z in range(50,66):
        half=half_width(z)
        h.set(35,139,z,'dark_oak_log[axis=z]')
        h.box(36-half,140,z,34+half,140,z,'dark_oak_planks')
        h.box(35-half,141,z,35+half,141,z,'dark_oak_planks')
        for x in range(35-half,36+half):
            h.set(x,144,z,'spruce_planks')
            if abs(x-35)==half:
                h.column(x,z,142,143,'dark_oak_planks')
                if z in (52,56,60,63): h.column(x,z,142,144,'stripped_dark_oak_log')
                elif 56<=z<=60: h.set(x,144,z,'cyan_wool')
                if z>=62: h.set(x,145,z,'spruce_planks')
            if z in (50,65): h.column(x,z,142,144,'dark_oak_planks')
        if z>=62:
            for x in range(36-half,35+half):
                h.set(x,145,z,'spruce_stairs[facing=south]' if z==62 else 'spruce_planks')
        if z==65: h.box(35-half,145,z,35+half,145,z,'spruce_planks')
    for p,b in rails().items(): h.set(*p,b)
    # Two level walking lanes; handrails end at the hull, not inside its aisle.
    h.box(29,144,56,32,144,57,'spruce_slab[type=top]')
    for z in (55,58):
        h.box(29,144,z,32,144,z,'spruce_slab[type=top]')
        h.box(29,145,z,32,145,z,'dark_oak_fence')
    h.column(35,54,145,156,'spruce_log')
    h.box(31,153,54,39,153,54,'spruce_log[axis=x]')
    for x in range(32,39):
        if x!=35: h.set(x,154,54,'white_wool')
    h.box(36,156,54,37,157,54,'cyan_wool')
    for x in (32,38): h.column(x,54,146,152,'iron_chain[axis=y]')


def build_fixtures(h):
    for z in (59,60): h.set(37,145,z,'barrel')
    h.set(33,145,60,'cartography_table')
    h.set(35,146,64,'grindstone[face=floor,facing=north]')


def build_lights(h):
    for x,y,z in LAMPS: h.set(x,y,z,'lantern')


def build(h):
    build_structure(h); build_fixtures(h); build_lights(h)


def audit(h):
    world=h.world; issues=[]; reachable=reachable_feet(h)
    def expect(p,b,label):
        if world.get(p)!=b: issues.append(f'{label} {p}: {world.get(p,"air")}')
    landing={(x,145,z) for x in range(27,37) for z in (56,57)}
    aisles={(x,145,z) for x in (34,36) for z in range(52,62)}
    bow={(35,145,z) for z in (51,52,53)}
    helm={(x,146,z) for x in (34,35,36) for z in (62,63)}
    side={(33,145,z) for z in range(55,60)}|{(37,145,z) for z in range(55,59)}
    route=landing|aisles|bow|helm|side
    for x,y,z in sorted(route):
        p=x,y,z; floor=world.get((x,y-1,z),'air')
        if not (full_top(floor) or floor=='spruce_stairs[facing=south]'):
            issues.append(f'skiff missing route floor {p}')
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'skiff blocked route {p}')
    for p,b in rails().items(): expect(p,b,'skiff missing hull rail')
    for x in (34,35,36): expect((x,145,62),'spruce_stairs[facing=south]','skiff wrong helm stair')
    for z in range(50,66): expect((35,139,z),'dark_oak_log[axis=z]','skiff broken keel')
    for y in range(145,157):
        expect((35,y,54),'spruce_log[axis=x]' if y==153 else 'spruce_log','skiff broken mast')
    for x in (32,38):
        for y in range(146,153): expect((x,y,54),'iron_chain[axis=y]','skiff broken rigging')
    expect((35,146,64),'grindstone[face=floor,facing=north]','skiff missing helm display')
    expect((33,145,60),'cartography_table','skiff missing chart table')
    for z in (59,60):
        if base(world.get((37,145,z),'air'))!='barrel': issues.append(f'skiff missing cargo {(37,145,z)}')
    for p in LAMPS: expect(p,'lantern','skiff missing light')
    # Audit original terrain throughout the deeper hull and taller rigging envelope.
    if 1 not in h.snapshots: issues.append('skiff missing original terrain snapshot')
    terrain=h.snapshots.get(1,{})
    envelope=[(x,y,z) for x in range(31,40) for y in range(139,159) for z in range(50,66)]
    for p in envelope:
        if terrain.get(p,'air')!='air': issues.append(f'skiff original terrain collision {p}')
    light=estimated_light(world)
    for p in sorted(route):
        if not light.get(p,0): issues.append(f'skiff unlit route in estimate {p}')
    return {'model':'specified voxel routes, hull, rigging and terrain envelope; not vessel or player physics',
            'checked_route_cells':len(route),'checked_hull_rail_cells':len(rails()),
            'checked_clearance_cells':len(envelope),'minimum_estimated_route_light':min((light.get(p,0) for p in route),default=0),
            'issues':issues}
