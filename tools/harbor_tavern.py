"""Tavern frontage, stepped kitchen court and furnished balcony."""
from generate_harbor import PASSABLE, base, full_top, reachable_feet
from harbor_lighting import estimated_light

YARD_GRADES={5:150,6:150,7:150,8:150,9:149,10:148,11:148}
LIGHTS=((-34,8,150),(-18,8,150),(-45,10,148),(-35,11,148))


def build_structure(h):
    def pave(x,z,y):
        h.column(x,z,min(h.heights[x,z],y)-1,y,'stone_bricks')
        h.box(x,y+1,z,x,y+4,z,'air')
        h.set(x,y,z,'andesite' if (x+z)%4 else 'stone_bricks')
    for x in range(-34,-17):
        for z in range(1,9):
            if x==-34 and z<=4: continue  # Keep the kitchen's east wall.
            pave(x,z,150)
    # Rebuild the two actual balcony supports after grading, not the old awning.
    for x in (-33,-19): h.column(x,4,151,155,'stripped_spruce_log')
    for x in range(-45,-34):
        for z,y in YARD_GRADES.items():
            pave(x,z,y)
            if x in (-41,-40,-39) and z in (8,9): h.set(x,y,z,'stone_brick_stairs[facing=north]')
            if x==-45 or x==-35 or z==11: h.set(x,y+1,z,'stone_brick_wall')
    # Open the east upper edge toward the tavern frontage, three clear lanes.
    h.box(-35,151,5,-35,154,7,'air')
    for x in range(-38,-31):
        for z in (5,6,7): pave(x,z,150)
    for x in (-42,-37): h.column(x,4,151,153,'stripped_spruce_log')
    for z in (4,6): h.box(-42,154,z,-37,154,z,'spruce_log[axis=x]')
    for x in (-42,-37): h.box(x,154,4,x,154,6,'spruce_log[axis=z]')
    h.box(-42,155,4,-37,155,6,'spruce_slab')
    for x in (-32,-20):
        h.set(x,151,8,'chiseled_stone_bricks')


def build_fixtures(h):
    # Outdoor waste/supplies, no longer a decorative planter in the kitchen aisle.
    h.set(-44,149,10,'composter[level=8]')
    h.set(-44,150,10,'flowering_azalea_leaves[persistent=true]')
    for x in (-43,-37): h.set(x,149,10,'barrel')
    h.set(-36,149,10,'cauldron')
    for x in (-32,-20): h.set(x,152,8,'potted_fern')
    # Balcony dining remains outside the front walking strip and the two-wide door.
    h.set(-29,157,2,'spruce_fence'); h.set(-29,158,2,'spruce_pressure_plate')
    h.set(-30,157,2,'spruce_stairs[facing=east]'); h.set(-28,157,2,'spruce_stairs[facing=west]')
    for x in (-22,-21,-20): h.set(x,157,2,'spruce_stairs[facing=north]')


def build_lights(h):
    h.pendant(-42,153,6,154)
    h.pendant(-26,154,3,156)
    for x,z,y in LIGHTS:
        h.column(x,z,y+1,y+2,'chiseled_stone_bricks'); h.set(x,y+3,z,'lantern')


def build(h):
    build_structure(h); build_fixtures(h); build_lights(h)


def audit(h):
    world=h.world; issues=[]; reachable=reachable_feet(h)
    def expect(p,b,label):
        got=world.get(p,'air')
        ok = got==b if '[' in b else base(got)==base(b)
        if not ok: issues.append(f'{label} {p}: {got}')
    entry={(x,151,z) for x in range(-28,-24) for z in range(1,8)}|{(x,151,0) for x in (-27,-26)}
    front={(x,151,z) for x in range(-34,-17) for z in (5,6,7)}
    kitchen={(x,151,z) for x in range(-40,-31) for z in (5,6,7)}|{(x,151,4) for x in (-40,-39)}
    stairs={(x,YARD_GRADES[z]+1,z) for x in (-41,-40,-39) for z in (8,9,10)}
    lower={(x,149,10) for x in range(-42,-37)}
    balcony={(x,157,3) for x in range(-32,-19)}|{(x,157,z) for x in (-27,-26) for z in (0,1,2)}
    inside={(x,151,z) for x in range(-36,-32) for z in (-3,-2)}
    prep={(x,151,-4) for x in range(-42,-36)}
    route=entry|front|kitchen|stairs|lower|balcony|inside|prep|{(-38,151,0)}
    for x,y,z in sorted(route):
        p=x,y,z; floor=world.get((x,y-1,z),'air')
        if not (full_top(floor) or floor=='stone_brick_stairs[facing=north]'):
            issues.append(f'tavern missing route floor {p}')
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'tavern blocked route {p}')
    for x in (-41,-40,-39):
        for z in (8,9): expect((x,YARD_GRADES[z],z),'stone_brick_stairs[facing=north]','tavern wrong yard stair')
    for x in range(-42,-36):
        if base(world.get((x,151,-5),'air'))!='barrel': issues.append(f'tavern missing kitchen counter {(x,151,-5)}')
    expect((-41,152,-5),'lantern','tavern missing prep light')
    for x in (-33,-19):
        for y in range(151,156): expect((x,y,4),'stripped_spruce_log','tavern broken balcony support')
    for x in range(-33,-18): expect((x,157,4),'spruce_fence','tavern missing balcony front rail')
    for x in (-33,-19):
        for z in range(0,5): expect((x,157,z),'spruce_fence','tavern missing balcony side rail')
    expect((-29,157,2),'spruce_fence','tavern missing balcony table leg')
    expect((-29,158,2),'spruce_pressure_plate','tavern missing balcony tabletop')
    for x,z,y in LIGHTS:
        for yy in (y+1,y+2): expect((x,yy,z),'chiseled_stone_bricks','tavern broken court light pier')
        expect((x,y+3,z),'lantern','tavern missing court light')
    for p in ((-42,153,6),(-26,154,3)): expect(p,'lantern[hanging=true]','tavern missing porch pendant')
    for x in (-42,-37):
        for z in range(4,7): expect((x,154,z),'spruce_log[axis=z]','tavern broken kitchen canopy outrigger')
    for z in (4,6):
        for x in range(-41,-37): expect((x,154,z),'spruce_log[axis=x]','tavern broken kitchen canopy beam')
    for x in range(-42,-36):
        for z in range(4,7): expect((x,155,z),'spruce_slab','tavern broken kitchen canopy skin')
    for x in range(-45,-34):
        expected='chiseled_stone_bricks' if x==-35 else 'stone_brick_wall'
        expect((x,149,11),expected,'tavern missing lower court guard')
    for z,y in YARD_GRADES.items():
        expect((-45,y+1,z),'chiseled_stone_bricks' if z==10 else 'stone_brick_wall','tavern missing west court guard')
    light=estimated_light(world)
    for p in sorted(route):
        if not light.get(p,0): issues.append(f'tavern unlit route in estimate {p}')
    return {'model':'specified clear voxel routes and fixtures; not player physics',
            'checked_route_cells':len(route),'checked_yard_stair_cells':6,
            'minimum_estimated_route_light':min((light.get(p,0) for p in route),default=0),'issues':issues}
