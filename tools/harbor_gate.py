"""East gate precinct: circulation loop, guard lodge and sealed future exit."""
from generate_harbor import PASSABLE, base, full_top, reachable_feet
from harbor_lighting import estimated_light

NORTH_GRADES={x:153 if x<=18 else 152 if x<=24 else 151 if x<=30 else 150 for x in range(12,44)}
LIGHTS=((12,8),(22,8),(32,8),(40,8),(47,8),(47,0),(47,-8),(37,-16),(51,-17))


def build_structure(h):
    def deck(x0,x1,z0,z1):
        h.box(x0,149,z0,x1,150,z1,'stone_bricks')
    def clear_route(x0,x1,z0,z1): h.box(x0,151,z0,x1,154,z1,'air')
    # Masonry gallery around the workshop; open underneath where terrain falls away.
    deck(7,47,4,8); clear_route(7,46,5,7)
    deck(43,47,-10,8); clear_route(44,46,-10,7)
    for x in (12,20,28,36,44):
        for z in (4,8):
            h.column(x,z,min(h.heights[x,z],148)-1,148,'stone_bricks')
            h.box(x-1,148,z,x+1,148,z,'stone_bricks')
    for z in (-9,-3,3,7):
        for x in (43,47):
            h.column(x,z,min(h.heights[x,z],148)-1,148,'stone_bricks')
            h.box(x,148,z-1,x,148,z+1,'stone_bricks')
    for x in range(30,48): h.set(x,151,8,'stone_brick_wall')
    for z in range(-10,9): h.set(47,151,z,'stone_brick_wall')
    # Return to the upper cross-court on a graded northern branch, not on grass.
    h.box(12,154,-15,12,156,-13,'air')
    for x,y in NORTH_GRADES.items():
        for z in (-15,-14,-13):
            h.column(x,z,min(h.heights[x,z],y)-1,y,'stone_bricks')
            h.box(x,y+1,z,x,y+3,z,'air')
            if x in (18,24,30): h.set(x,y,z,'stone_brick_stairs[facing=west]')
        if 13<=x<=34:
            h.column(x,-16,min(h.heights[x,-16],y)-1,y,'stone_bricks')
            h.set(x,y+1,-16,'stone_brick_wall')
        if 13<=x<=17:
            h.column(x,-12,min(h.heights[x,-12],y)-1,y,'stone_bricks')
            h.set(x,y+1,-12,'stone_brick_wall')
    for x,y in ((16,153),(26,151)):
        h.column(x,-16,y+1,y+2,'chiseled_stone_bricks')
    # Keep the old northern workshop link: the new approach forms a loop.
    for x in range(33,44):
        for z in range(-15,-12):
            h.column(x,z,min(h.heights[x,z],150)-1,150,'stone_bricks')
    clear_route(33,43,-15,-13)
    for x in range(35,43):
        for z in (-16,-12):
            h.set(x,150,z,'stone_bricks'); h.set(x,151,z,'stone_brick_wall')
    deck(43,57,-17,-11); clear_route(43,56,-16,-12)
    for x in range(43,58):
        for z in (-17,-11): h.set(x,151,z,'stone_brick_wall')
    # Three-wide south mouth and two-wide guard-lodge doorway remain clear.
    clear_route(44,46,-11,-11)
    clear_route(45,46,-17,-17)
    for x in (54,57):
        for z in (-17,-11): h.column(x,z,min(h.heights.get((x,z),144),145),154,'stone_bricks')
        h.box(x,155,-17,x,155,-11,'stone_bricks')
        h.box(x,156,-17,x,156,-11,'stone_brick_slab')
    # A real four-high closure, not an apparently open road into the void.
    h.box(57,151,-16,57,154,-12,'iron_bars')
    # A compact, independently designed timber/stone lodge on the north side.
    for x in range(43,49):
        for z in range(-23,-17):
            h.column(x,z,min(h.heights.get((x,z),146),150)-2,150,'stone_bricks')
    h.box(44,150,-22,47,150,-19,'spruce_planks')
    h.box(43,151,-23,48,155,-18,'air')
    for y in range(151,155):
        for x in range(43,49):
            for z in (-23,-18): h.set(x,y,z,'stone_bricks' if y==151 else 'white_terracotta')
        for z in range(-23,-17):
            for x in (43,48): h.set(x,y,z,'stone_bricks' if y==151 else 'white_terracotta')
    for x in (43,48):
        for z in (-23,-18): h.column(x,z,151,155,'stripped_spruce_log')
    for z in (-23,-18): h.box(43,155,z,48,155,z,'spruce_log[axis=x]')
    for x in (43,48): h.box(x,155,-23,x,155,-18,'spruce_log[axis=z]')
    h.box(45,151,-18,46,153,-18,'air')
    h.box(45,152,-23,46,153,-23,'glass_pane')
    for x in (43,48): h.box(x,152,-21,x,153,-20,'glass_pane')
    for z in range(-24,-16):
        roof=158-(z+24)//3
        for x in range(42,50):
            if x in (43,48) and -23<=z<=-18: h.column(x,z,155,roof-1,'white_terracotta')
            h.set(x,roof-1,z,'spruce_planks'); h.set(x,roof,z,'spruce_slab')
    h.box(43,155,-21,48,155,-21,'spruce_log[axis=x]')


def build_fixtures(h):
    for x in (44,47): h.set(x,151,-22,'barrel')
    h.set(44,151,-20,'spruce_stairs[facing=east]')


def build_lights(h):
    h.pendant(54,153,-14,155)
    h.pendant(46,153,-21,155)
    for x,y in ((16,153),(26,151)):
        h.set(x,y+3,-16,'lantern')
    for x,z in LIGHTS:
        h.set(x,150,z,'stone_bricks')
        h.column(x,z,151,152,'chiseled_stone_bricks'); h.set(x,153,z,'lantern')


def build(h):
    build_structure(h); build_fixtures(h); build_lights(h)


def audit(h):
    world=h.world; issues=[]; reachable=reachable_feet(h)
    def expect(p,b,label):
        got=world.get(p,'air')
        ok = got==b if '[' in b else base(got)==base(b)
        if not ok: issues.append(f'{label} {p}: {got}')
    road={(x,151,z) for x in range(7,47) for z in (5,6,7)}
    gallery={(x,151,z) for x in (44,45,46) for z in range(-11,6)}
    north={(x,151,z) for x in range(33,44) for z in (-15,-14,-13)}
    landing={(x,151,z) for x in range(43,57) for z in (-15,-14,-13)}
    lodge={(x,151,z) for x in (45,46) for z in range(-22,-16)}
    north|={(x,y+1,z) for x,y in NORTH_GRADES.items() for z in (-15,-14,-13)}
    route=road|gallery|north|landing|lodge
    for x,y,z in sorted(route):
        p=x,y,z
        floor=world.get((x,y-1,z),'air')
        if not (full_top(floor) or floor=='stone_brick_stairs[facing=west]'): issues.append(f'gate missing route floor {p}')
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'gate blocked route {p}')
    for x in (18,24,30):
        for z in (-15,-14,-13):
            expect((x,NORTH_GRADES[x],z),'stone_brick_stairs[facing=west]','gate wrong northern stair')
    for x in range(13,35):
        expected='chiseled_stone_bricks' if x in (16,26) else 'stone_brick_wall'
        expect((x,NORTH_GRADES[x]+1,-16),expected,'gate missing northern rail')
    for x in range(13,18):
        expect((x,NORTH_GRADES[x]+1,-12),'stone_brick_wall','gate missing northern south rail')
    for x,y in ((16,153),(26,151)):
        for yy in (y+1,y+2): expect((x,yy,-16),'chiseled_stone_bricks','gate broken northern light pier')
        expect((x,y+3,-16),'lantern','gate missing northern light')
    for z in range(-16,-11):
        for y in range(151,155): expect((57,y,z),'iron_bars','gate open terminal barrier')
    for x in (54,57):
        for z in (-17,-11):
            for y in range(151,155): expect((x,y,z),'stone_bricks','gate broken arch pier')
        for z in range(-17,-10): expect((x,155,z),'stone_bricks','gate broken arch lintel')
    for x,z in LIGHTS:
        for y in (151,152): expect((x,y,z),'chiseled_stone_bricks','gate broken light pier')
        expect((x,153,z),'lantern','gate missing route light')
    for x in range(30,48):
        expected='chiseled_stone_bricks' if (x,8) in LIGHTS else 'stone_brick_wall'
        expect((x,151,8),expected,'gate missing gallery south rail')
    for z in range(-10,9):
        expected='chiseled_stone_bricks' if (47,z) in LIGHTS else 'stone_brick_wall'
        expect((47,151,z),expected,'gate missing gallery east rail')
    for x in range(42,50):
        for z in range(-24,-16):
            roof=158-(z+24)//3
            expect((x,roof,z),'spruce_slab','gate lodge broken roof')
            expect((x,roof-1,z),'spruce_planks','gate lodge missing roof backing')
    expect((46,153,-21),'lantern[hanging=true]','gate lodge missing pendant')
    expect((54,153,-14),'lantern[hanging=true]','gate arch missing pendant')
    for x in (44,47):
        if base(world.get((x,151,-22),'air'))!='barrel': issues.append(f'gate lodge missing storage {(x,151,-22)}')
    for x in (12,20,28,36,44):
        for z in (4,8): expect((x,148,z),'stone_bricks','gate gallery broken support head')
    for z in (-9,-3,3,7):
        for x in (43,47): expect((x,148,z),'stone_bricks','gate gallery broken support head')
    light=estimated_light(world)
    for p in sorted(route):
        if not light.get(p,0): issues.append(f'gate unlit route in estimate {p}')
    return {'model':'clear voxel circulation, gallery, lodge and closed exit; not Minecraft physics',
            'checked_route_cells':len(route),'checked_terminal_barrier_cells':20,
            'minimum_estimated_route_light':min((light.get(p,0) for p in route),default=0),'issues':issues}
