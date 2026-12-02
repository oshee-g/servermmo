"""Designed cargo yard and continuous dock circulation; no animated machinery."""
from generate_harbor import PASSABLE, base, full_top, reachable_feet
from harbor_lighting import estimated_light

QUAY_LIGHTS=(-40,-31,-17,-7,0,7,17,31,40)
CARGO=((-17,30),(-16,30),(-15,30),(-17,31),(-8,30),(-7,30),(-8,31))


def build_terrain(h):
    # A level sorting court behind the quay, not cargo scattered across its lanes.
    for x in range(-18,24):
        for z in range(29,35):
            h.column(x,z,min(h.heights[x,z],144)-2,144,'stone_bricks')
            h.box(x,145,z,x,147,z,'air')
            h.set(x,144,z,'polished_andesite' if z in (33,34) or -2<=x<=2 else 'andesite')


def build_structure(h):
    # Crane is wholly behind the three-wide public quay route at Z=35..37.
    h.box(9,144,29,15,144,34,'stone_bricks')
    h.column(12,32,145,155,'stripped_spruce_log')
    h.box(12,155,32,21,155,32,'spruce_log[axis=x]')
    for i in range(1,6): h.box(12,150+i,32,12+i,150+i,32,'spruce_planks')
    h.column(21,32,149,154,'iron_chain[axis=y]')
    h.box(13,145,30,14,146,30,'stone_bricks')
    # Flush hazard strip indicates a static suspended-load display, not an interlock.
    for x in range(19,24):
        for z in range(29,33):
            if z==29 or x in (19,23):
                h.set(x,144,z,'yellow_wool' if (x+z)%2 else 'black_wool')
    # Ten-wide braced canopy: all posts stay on the warehouse wall, not the quay.
    for x in (-32,-23): h.column(x,34,145,147,'stripped_spruce_log')
    for z in (34,36): h.box(-32,148,z,-23,148,z,'spruce_log[axis=x]')
    for x in (-32,-23): h.box(x,148,34,x,148,36,'spruce_log[axis=z]')
    h.box(-32,149,34,-23,149,36,'spruce_slab')


def build_fixtures(h):
    h.set(21,148,32,'barrel')
    h.set(11,145,30,'grindstone[face=floor,facing=east]')
    for x,z in CARGO:
        # The z=31 barrels sit directly north of the z=30 row; facing south
        # would point them into the barrel behind. They face north into the
        # open sorting court instead.
        facing = 'north' if z == 31 else 'south'
        h.set(x,145,z,'barrel[facing=%s]' % facing)
    for x,z in ((-17,30),(-8,30)): h.set(x,146,z,'barrel[facing=south]')


def build_lights(h):
    for x in (-32,-23): h.pendant(x,147,36,148)
    # Rail-mounted light piers do not consume any of the three walking lanes.
    for x in QUAY_LIGHTS:
        h.column(x,38,145,146,'stripped_dark_oak_log')
        h.set(x,147,38,'lantern')
    for cx in (-25,25):
        for x,z in ((cx-3,40),(cx+3,55)):
            h.set(x,147,z,'dark_oak_planks')
            h.set(x,148,z,'lantern')


def build(h):
    build_terrain(h); build_structure(h); build_fixtures(h); build_lights(h)


def audit(h):
    world=h.world; issues=[]; reachable=reachable_feet(h)
    def expect(p,b,label):
        got=world.get(p,'air')
        ok = got==b if '[' in b else base(got)==base(b)
        if not ok: issues.append(f'{label} {p}: {got}')
    quay={(x,145,z) for x in range(-41,42) for z in (35,36,37)}
    piers={(cx+dx,145,z) for cx in (-25,25) for dx in (-1,0,1) for z in range(39,58)}
    loading={(x,145,z) for x in range(-30,-24) for z in range(34,37)}
    sorting={(x,145,z) for x in range(-18,24) for z in (33,34)}
    city={(x,145,z) for x in range(-2,3) for z in range(28,35)}
    service={(-14,145,31),(-6,145,31),(10,145,30)}
    route=quay|piers|loading|sorting|city|service
    for x,y,z in sorted(route):
        p=x,y,z
        if not full_top(world.get((x,y-1,z),'air')): issues.append(f'cargo missing walking floor {p}')
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'cargo blocked route {p}')
    for x in QUAY_LIGHTS:
        for y in (145,146): expect((x,y,38),'stripped_dark_oak_log','cargo broken light pier')
        expect((x,147,38),'lantern','cargo missing quay light')
    for cx in (-25,25):
        for x,z in ((cx-3,40),(cx+3,55)):
            expect((x,147,z),'dark_oak_planks','cargo broken pier lamp cap')
            expect((x,148,z),'lantern','cargo missing pier light')
    for x in (-32,-23):
        for y in range(145,148): expect((x,y,34),'stripped_spruce_log','cargo broken canopy post')
        for z in range(34,37): expect((x,148,z),'spruce_log[axis=z]','cargo broken canopy outrigger')
        expect((x,147,36),'lantern[hanging=true]','cargo missing canopy light')
    for z in (34,36):
        for x in range(-31,-23): expect((x,148,z),'spruce_log[axis=x]','cargo broken canopy ledger')
    for x in range(-32,-22):
        for z in range(34,37): expect((x,149,z),'spruce_slab','cargo broken canopy roof')
    for x,z in CARGO:
        facing = 'north' if z == 31 else 'south'
        expect((x,145,z),'barrel[facing=%s]' % facing,'cargo missing stored freight')
    for y in range(145,156):
        expected='spruce_planks' if y>=151 else 'stripped_spruce_log'
        expect((12,y,32),expected,'cargo broken crane mast')
    for x in range(18,22): expect((x,155,32),'spruce_log[axis=x]','cargo broken crane arm')
    for y in range(149,155): expect((21,y,32),'iron_chain[axis=y]','cargo broken hoist chain')
    # Suspended barrel faces an open direction (post-processor sets explicit facing).
    if base(world.get((21,148,32),'air'))!='barrel': issues.append(f'cargo missing suspended load {(21,148,32)}')
    expect((11,145,30),'grindstone[face=floor,facing=east]','cargo missing crank display')
    for x in range(19,24):
        for z in range(29,33):
            if z==29 or x in (19,23):
                expect((x,144,z),'yellow_wool' if (x+z)%2 else 'black_wool','cargo broken hazard stripe')
    light=estimated_light(world)
    for p in sorted(route):
        if not light.get(p,0): issues.append(f'cargo unlit route in estimate {p}')
    return {'model':'specified clear voxel routes, canopy and crane; not a functional crane or Minecraft physics',
            'checked_quay_lane_cells':len(quay),'checked_pier_lane_cells':len(piers),
            'checked_route_cells':len(route),'minimum_estimated_route_light':min((light.get(p,0) for p in route),default=0),
            'issues':issues}
