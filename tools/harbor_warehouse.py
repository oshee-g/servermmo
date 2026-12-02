"""Six framed storage bays and an unobstructed warehouse receiving spine.
Barrels are empty vanilla blocks; voxel access checks are not game interaction tests.
"""
from generate_harbor import PASSABLE, base, full_top, reachable_feet
from harbor_lighting import estimated_light

BAYS=tuple((left,z) for left in (-34,-23) for z in (26,29,32))
BARRELS={(x,y,z):'barrel[facing=south]' for left,z in BAYS
         for x in (left+1,left+2) for y in (145,147)}
FRAMES={}
for left,z in BAYS:
    FRAMES.update({(x,y,z):'stripped_spruce_log' for x in (left,left+3) for y in (145,146,147)})
    FRAMES.update({(x,148,z):'spruce_log[axis=x]' for x in range(left,left+4)})
    FRAMES.update({(x,146,z):'spruce_slab[type=top]' for x in (left+1,left+2)})
SPINE={(x,145,z) for x in range(-30,-24) for z in range(25,37)}
AISLES={(x,145,z) for x in range(-34,-19) for z in (27,30,33)}
FLOOR={(x,144,z):'polished_andesite' for x in range(-30,-24) for z in range(25,35)}
FLOOR.update({(x,144,z):'cyan_wool' for left in (-34,-23) for x in range(left,left+4) for z in (27,30,33)})
FIXTURES={(-24,145,25):'cartography_table',(-24,145,28):'crafting_table',
          (-24,145,29):'barrel[facing=west]'}
BEAMS={(x,149,z):'spruce_log[axis=x]' for x in range(-35,-18) for z in (27,29,33)}
PENDANTS=((-27,148,29),(-33,148,27),(-21,148,27),(-33,148,33),(-21,148,33))


def build_structure(h):
    # Wall planes, the loading lintel and the external canopy are not cleared.
    h.box(-34,145,25,-20,148,33,'air')
    h.box(-34,144,25,-20,144,33,'spruce_planks')
    for inventory in (FLOOR,FRAMES,BEAMS):
        for p,b in inventory.items(): h.set(*p,b)


def build_fixtures(h):
    for inventory in (BARRELS,FIXTURES):
        for p,b in inventory.items(): h.set(*p,b)


def build_lights(h):
    for p in PENDANTS: h.set(*p,'lantern[hanging=true]')


def build(h):
    build_structure(h); build_fixtures(h); build_lights(h)


def audit(h):
    world=h.world; issues=[]
    for label,inventory in (('bay frame',FRAMES),('stored barrel',BARRELS),('flush floor',FLOOR),
                            ('receiving fixture',FIXTURES),('ceiling beam',BEAMS)):
        for p,b in inventory.items():
            if world.get(p)!=b: issues.append(f'warehouse changed {label} {p}')
    for left,z in BAYS:
        for x in (left,left+3):
            if not full_top(world.get((x,144,z),'air')): issues.append(f'warehouse unsupported bay post {(x,145,z)}')
    for p in set(BARRELS)|set(FIXTURES):
        if not full_top(world.get((p[0],p[1]-1,p[2]),'air')): issues.append(f'warehouse unsupported stored item {p}')
    for p in PENDANTS:
        if world.get(p)!='lantern[hanging=true]': issues.append(f'warehouse missing raised pendant {p}')
        if world.get((p[0],149,p[2]))!='spruce_log[axis=x]': issues.append(f'warehouse unsupported pendant {p}')
    route=SPINE|AISLES; reachable=reachable_feet(h)
    for x,y,z in sorted(route):
        p=x,y,z
        if not full_top(world.get((x,y-1,z),'air')): issues.append(f'warehouse missing route floor {p}')
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'warehouse blocked route {p}')
    # Three whole air blocks, including the loading mouth and canopy approach.
    # This is a spatial clearance contract, not a movable cargo/vehicle simulation.
    for x,y,z in sorted(SPINE):
        for dy in range(3):
            if world.get((x,y+dy,z),'air')!='air': issues.append(f'warehouse obstructed loading volume {(x,y+dy,z)}')
    # Each barrel's SOUTH face has an empty adjacent cell and an explicit floor
    # standing point. Upper barrels are two blocks above the lower row, not
    # unreachable decorative stock. No claim about GUI opening/raycast runtime.
    for x,y,z in sorted(BARRELS):
        if (x,145,z+1) not in reachable: issues.append(f'warehouse unreachable barrel service {(x,y,z)}')
        if world.get((x,y,z+1),'air')!='air': issues.append(f'warehouse blocked barrel face {(x,y,z)}')
    expected=set(BARRELS)|{p for p,b in FIXTURES.items() if base(b)=='barrel'}
    actual={p for p,b in world.items() if -34<=p[0]<=-20 and 25<=p[2]<=33 and 145<=p[1]<=148 and base(b)=='barrel'}
    if actual!=expected: issues.append('warehouse unexpected barrel footprint')
    light=estimated_light(world)
    for p in sorted(route):
        if not light.get(p,0): issues.append(f'warehouse unlit route in estimate {p}')
    return {'model':'specified racks, south-facing barrel access and three-high loading volume; not player interaction or cargo physics',
            'checked_storage_bays':len(BAYS),'checked_stored_barrels':len(BARRELS),
            'checked_route_cells':len(route),'checked_loading_volume_cells':len(SPINE)*3,
            'checked_pendants':len(PENDANTS),
            'minimum_estimated_route_light':min((light.get(p,0) for p in route),default=0),'issues':issues}
