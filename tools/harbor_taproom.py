"""Tavern ground-floor seating, low bar and explicit service circulation.
Seats are stair-block furniture, not a sitting/NPC/food-service system.
"""
from generate_harbor import PASSABLE, base, full_top, full_bottom, reachable_feet
from harbor_lighting import estimated_light

TABLES={(x,151,z):'spruce_fence' for x in range(-30,-27) for z in (-11,-6)}
TOPS={(x,152,z):'spruce_pressure_plate' for x,y,z in TABLES}
# A stair's full-height side is the bench back: put it away from the table.
SEATS={(x,151,z+dz):f'spruce_stairs[facing={facing}]' for x,y,z in TABLES
       for dz,facing in ((-1,'north'),(1,'south'))}
BAR={(-22,151,z):'barrel[facing=west]' for z in range(-13,-4)}
CAPS={(-22,152,z):'spruce_slab[type=bottom]' for z in range(-13,-4)}
PENDANTS=((-22,153,-11),(-22,153,-6))
LEGACY={}
for x,z in ((-29,-5),(-25,-5),(-29,-9),(-25,-9)):
    LEGACY.update({(x,151,z):'spruce_fence',(x,152,z):'spruce_pressure_plate',
                   (x-1,151,z):'spruce_stairs[facing=east]',(x+1,151,z):'spruce_stairs[facing=west]'})
STAIRS={(x,151+i,-8-i):'spruce_stairs[facing=north]' for x in (-20,-19) for i in range(6)}


def seat_approaches():
    return {(x,151,z-1 if 'north' in b else z+1) for (x,y,z),b in SEATS.items()}


def routes():
    entry={(x,151,z) for x in (-27,-26) for z in range(-3,1)}
    front={(x,151,z) for x in range(-32,-18) for z in (-4,-3)}
    central={(x,151,z) for x in (-26,-25) for z in range(-13,-2)}
    # The existing masonry occupies the northwest corner: reach the rear
    # bench from the east, and start the west-side aisle south of the hearth.
    table_sides={(-27,151,z) for z in range(-13,-3)}|{(-31,151,z) for z in range(-11,-3)}
    bar={(x,151,z) for x in (-23,-21) for z in range(-13,-3)}
    bar.add((-22,151,-4))
    approach={(x,151,z) for x in (-20,-19) for z in range(-7,-2)}
    return entry|front|central|table_sides|bar|approach|seat_approaches()


def build_structure(h):
    # Remove only the old furniture, never clear the hearth, wall planes or stairs.
    for p in LEGACY: h.set(*p,'air')


def build_fixtures(h):
    for inventory in (TABLES,TOPS,SEATS,BAR,CAPS):
        for p,b in inventory.items(): h.set(*p,b)


def build_lights(h):
    # Lights now hang from the loft joists instead of pretending to stand on the
    # upper face of a lower slab.
    for x,y,z in PENDANTS: h.pendant(x,y,z,156)


def build(h):
    build_structure(h); build_fixtures(h); build_lights(h)


def audit(h):
    world=h.world; issues=[]
    for label,inventory in (('table leg',TABLES),('tabletop',TOPS),('seat',SEATS),
                            ('bar barrel',BAR),('low counter slab',CAPS),('loft stair',STAIRS)):
        for p,b in inventory.items():
            if world.get(p)!=b: issues.append(f'taproom changed {label} {p}')
    for p in set(TABLES)|set(SEATS)|set(BAR):
        if not full_top(world.get((p[0],p[1]-1,p[2]),'air')): issues.append(f'taproom unsupported furniture {p}')
    for x,y,z in PENDANTS:
        if world.get((x,y,z))!='lantern[hanging=true]': issues.append(f'taproom missing hanging bar light {(x,y,z)}')
        for yy in (154,155):
            if world.get((x,yy,z))!='iron_chain[axis=y]': issues.append(f'taproom broken pendant chain {(x,yy,z)}')
        if not full_bottom(world.get((x,156,z),'air')): issues.append(f'taproom missing loft ceiling {(x,156,z)}')
    route=routes(); reachable=reachable_feet(h)
    for x,y,z in sorted(route):
        p=x,y,z
        if not full_top(world.get((x,y-1,z),'air')): issues.append(f'taproom missing route floor {p}')
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'taproom blocked service route {p}')
    # The rising approach and both stair lanes need a third head cell at takeoff.
    for x in (-20,-19):
        if world.get((x,153,-7),'air')!='air': issues.append(f'taproom low stair approach headroom {x}')
    for x,y,z in STAIRS:
        p=x,y+1,z
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (1,2)):
            issues.append(f'taproom blocked loft stair {p}')
    for x in (-27,-26):
        if world.get((x,153,0),'air')!='air': issues.append(f'taproom low entrance headroom {x}')
    # A whole old chair/table returning outside the new layout is a regression,
    # even when it happens to leave another route around it.
    replacement=set(TABLES)|set(TOPS)|set(SEATS)|set(BAR)|set(CAPS)
    for p in set(LEGACY)-replacement:
        if world.get(p,'air')!='air': issues.append(f'taproom returned legacy furniture {p}')
    light=estimated_light(world)
    for p in sorted(route):
        if not light.get(p,0): issues.append(f'taproom unlit route in estimate {p}')
    return {'model':'specified low counter, table approaches and clear voxel service routes; not sitting or player physics',
            'checked_route_cells':len(route),'checked_seat_approaches':len(seat_approaches()),
            'checked_tabletop_cells':len(TOPS),'checked_bar_slabs':len(CAPS),
            'checked_loft_stair_cells':len(STAIRS),'checked_hanging_bar_lights':len(PENDANTS),
            'minimum_estimated_route_light':min((light.get(p,0) for p in route),default=0),'issues':issues}
