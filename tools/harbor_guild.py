"""Guild reception, map room and accessible archive. No NPC/quest system."""
from generate_harbor import PASSABLE, base, full_cube, reachable_feet
from harbor_lighting import estimated_light

PENDANTS=((3,160,-35),(-2,160,-30),(8,160,-35),(3,160,-39))
MAP={(x,157,z):'cartography_table' for x in range(2,5) for z in (-36,-35)}
SHELVES={(x,y,-40):'bookshelf' for x in range(-4,11) for y in (157,158)}
SHELVES.update({(x,y,-38):'bookshelf' for x in (*range(-4,0),*range(7,11)) for y in (157,158)})
FURNITURE={
    (1,157,-36):'spruce_stairs[facing=east]',(5,157,-36):'spruce_stairs[facing=west]',
    **{(-4,157,z):'spruce_stairs[facing=east]' for z in (-31,-30,-29)},
    (-4,157,-32):'barrel[facing=east]',(-4,158,-32):'lantern',
    (8,157,-30):'barrel[facing=south]',(9,157,-30):'barrel[facing=south]',
    (10,157,-30):'lectern[facing=south]',(9,157,-32):'spruce_stairs[facing=south]',
    **{(11,y,z):'barrel[facing=west]' for y in (157,158) for z in (-32,-31)},
}
FLOOR={(x,156,z):'cyan_wool' if x in (0,6) or z in (-37,-32) else 'white_wool'
       for x in range(0,7) for z in range(-37,-31)}
CLOTH={(x,y,-40):'white_wool' if y==162 else 'cyan_wool' for x in (-1,7) for y in (161,162,163)}
BEAMS={(x,164,z):'spruce_log[axis=x]' for x in range(-6,13) for z in (-40,-35,-30)}
BEAMS.update({(3,164,z):'spruce_log[axis=z]' for z in range(-40,-27)})


def routes():
    entry={(x,157,z) for x in (2,3) for z in range(-33,-26)}
    side={(x,157,z) for x in (0,6) for z in range(-39,-27)}
    cross={(x,157,-33) for x in range(-3,11)}
    rear={(x,157,-39) for x in range(-4,11)}
    shelf_front={(x,157,-37) for x in range(-4,11)}
    map_work={(x,157,z) for x in range(2,5) for z in (-37,-34)}
    waiting={(-3,157,z) for z in range(-32,-28)}
    reception={(x,157,z) for x in range(8,11) for z in (-31,-29)}
    reception|={(7,157,z) for z in range(-33,-27)}
    return entry|side|cross|rear|shelf_front|map_work|waiting|reception


def build_structure(h):
    # Only the interior: preserve all wall-plane windows and the exterior portico.
    h.box(-5,157,-40,11,163,-29,'air')
    # The portico roof projects one row into the room at Y=162/163.
    h.box(-5,157,-28,11,161,-28,'air')
    h.box(-5,156,-40,11,156,-28,'spruce_planks')
    for p,b in BEAMS.items(): h.set(*p,b)


def build_fixtures(h):
    for inventory in (FLOOR,MAP,SHELVES,FURNITURE,CLOTH):
        for p,b in inventory.items(): h.set(*p,b)


def build_lights(h):
    for x,y,z in PENDANTS: h.pendant(x,y,z,164)


def build(h):
    build_structure(h); build_fixtures(h); build_lights(h)


def audit(h):
    world=h.world; issues=[]
    for label,inventory in (('floor inlay',FLOOR),('map table',MAP),('archive shelf',SHELVES),
                            ('room fixture',FURNITURE),('cloth panel',CLOTH),('ceiling beam',BEAMS)):
        for p,b in inventory.items():
            if world.get(p)!=b: issues.append(f'guild changed {label} {p}')
    for p in set(MAP)|set(SHELVES)|set(FURNITURE):
        below=world.get((p[0],p[1]-1,p[2]),'air')
        if not full_cube(below): issues.append(f'guild unsupported furniture {p}')
    for x,y,z in PENDANTS:
        if world.get((x,y,z))!='lantern[hanging=true]': issues.append(f'guild missing pendant {(x,y,z)}')
        for yy in range(y+1,164):
            if world.get((x,yy,z))!='iron_chain[axis=y]': issues.append(f'guild broken pendant chain {(x,yy,z)}')
    route=routes(); reachable=reachable_feet(h)
    for x,y,z in sorted(route):
        p=x,y,z
        if not full_cube(world.get((x,y-1,z),'air')): issues.append(f'guild missing interior floor {p}')
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'guild blocked interior route {p}')
    # Keep the three-high entry distinct from the generic two-high room audit.
    for x in (2,3):
        for z in (-27,-28,-29):
            if world.get((x,159,z),'air')!='air': issues.append(f'guild low entrance headroom {(x,159,z)}')
    tables={p for p,b in world.items() if -5<=p[0]<=11 and -40<=p[2]<=-28 and 157<=p[1]<=163 and base(b)=='cartography_table'}
    if tables!=set(MAP): issues.append('guild unexpected map-table footprint')
    light=estimated_light(world)
    for p in sorted(route):
        if not light.get(p,0): issues.append(f'guild unlit interior route {p}')
    return {'model':'specified guild furnishings, flush floor and voxel service routes; no NPC or quest logic',
            'checked_route_cells':len(route),'checked_archive_shelf_cells':len(SHELVES),
            'checked_map_table_cells':len(MAP),'checked_floor_inlay_cells':len(FLOOR),
            'checked_pendants':len(PENDANTS),
            'minimum_estimated_route_light':min((light.get(p,0) for p in route),default=0),'issues':issues}
