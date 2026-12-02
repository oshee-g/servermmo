"""Watchtower circulation, guarded ladder landing and two furnished rooms.
Explicit voxel contracts, not Minecraft collision or fall-safety simulation.
"""
from generate_harbor import PASSABLE, base, full_cube, reachable_feet
from harbor_lighting import estimated_light

GRADES={-25:153,-26:153,-27:154,-28:154,-29:155,-30:155,-31:156,-32:156,-33:156}
STEPS={-27,-29,-31}
LOWER={(-17,158,-38):'barrel[facing=east]',
       (-13,158,-38):'cartography_table',
       (-13,158,-37):'spruce_stairs[facing=north]',
       (-17,158,-36):'spruce_stairs[facing=east]',
       (-17,158,-35):'spruce_stairs[facing=east]'}
UPPER={(-17,167,-38):'barrel[facing=east]',
       (-13,167,-38):'cartography_table',
       (-13,167,-37):'spruce_stairs[facing=north]'}
GUARDS=((-16,167,-34),(-14,167,-34))
APPROACH_LIGHTS=((-15,157,-28),(-12,157,-28))
LIGHTS=((-15,162,-37,165),(-15,169,-36,171))


def windows():
    lower={(x,y,z) for x in (-18,-12) for z in (-37,-36) for y in (160,161)}
    upper={(x,y,-39) for x in (-16,-15,-14) for y in (167,168,169)}
    upper.update((x,y,-33) for x in (-17,-16,-14,-13) for y in (167,168,169))
    upper.update((x,y,z) for x in (-18,-12) for z in (-37,-36,-35) for y in (167,168,169))
    return lower|upper


def routes():
    approach={(x,y+1,z) for z,y in GRADES.items() for x in (-14,-13)}
    lower={(x,158,z) for x in range(-17,-12) for z in range(-38,-33)}-set(LOWER)
    upper={(x,167,z) for x in range(-17,-12) for z in range(-38,-33)}-set(UPPER)-set(GUARDS)
    ladder={(-15,y,-34) for y in range(158,169)}
    return approach|lower|upper|ladder


def build_structure(h):
    for z,y in GRADES.items():
        for x in (-14,-13):
            h.column(x,z,min(h.heights[x,z],y)-1,y,'stone_bricks')
            h.set(x,y,z,'stone_brick_stairs[facing=north]' if z in STEPS else 'stone_bricks')
            h.box(x,y+1,z,x,y+3,z,'air')
        if z>=-31:
            for x in (-15,-12):
                h.column(x,z,min(h.heights[x,z],y)-1,y,'stone_bricks')
                h.set(x,y+1,z,'stone_brick_wall')
    # Final rise into the existing raised chamber, not a full-block jump.
    for x in (-14,-13):
        h.set(x,157,-34,'stone_brick_stairs[facing=north]')
        h.box(x,158,-34,x,160,-34,'air')


def build_fixtures(h):
    for p,b in {**LOWER,**UPPER}.items(): h.set(*p,b)
    for p in GUARDS: h.set(*p,'dark_oak_fence')


def build_windows(h):
    for p in windows(): h.set(*p,'glass_pane')


def build_lights(h):
    for x,y,z in APPROACH_LIGHTS:
        h.column(x,z,y-2,y-1,"chiseled_stone_bricks")
        h.set(x,y,z,"lantern")
    for z in (-38,-35): h.box(-17,165,z,-13,165,z,'spruce_log[axis=x]')
    h.box(-15,165,-37,-15,165,-36,'spruce_log[axis=z]')
    h.pendant(-15,162,-37,165)


def build(h):
    build_structure(h); build_fixtures(h); build_windows(h); build_lights(h)


def audit(h):
    world=h.world; issues=[]
    def expect(p,b,label):
        if world.get(p,'air')!=b: issues.append(f'tower {label} {p}')
    for z,y in GRADES.items():
        for x in (-14,-13):
            expect((x,y,z),'stone_brick_stairs[facing=north]' if z in STEPS else 'stone_bricks','wrong stair or tread')
            if world.get((x,y+3,z),'air')!='air': issues.append(f'tower low approach headroom {(x,y+3,z)}')
        if z>=-31:
            for x in (-15,-12):
                expect((x,y,z),'stone_bricks','missing rail foundation')
                expect((x,y+1,z),'chiseled_stone_bricks' if z==-28 else 'stone_brick_wall','missing approach rail')
    for x,y,z in APPROACH_LIGHTS:
        expect((x,y,z),"lantern","missing stair light")
        for yy in (y-2,y-1): expect((x,yy,z),"chiseled_stone_bricks","broken stair light pier")
    for x in (-14,-13): expect((x,157,-34),'stone_brick_stairs[facing=north]','missing inner threshold step')
    for p in GUARDS:
        expect(p,'dark_oak_fence','missing ladder landing guard')
        if not full_cube(world.get((p[0],166,p[2]),'air')): issues.append(f'tower unsupported landing guard {p}')
    for y in range(158,169):
        expect((-15,y,-34),'ladder[facing=north]','broken ladder')
        if not full_cube(world.get((-15,y,-33),'air')): issues.append(f'tower missing ladder backing {y}')
    for p in windows(): expect(p,'glass_pane','broken observation window')
    for p,b in {**LOWER,**UPPER}.items():
        expect(p,b,'changed room fixture')
        if not full_cube(world.get((p[0],p[1]-1,p[2]),'air')): issues.append(f'tower unsupported room fixture {p}')
    for z in (-38,-35):
        for x in range(-17,-12): expect((x,165,z),'spruce_log[axis=x]','broken ceiling beam')
    for z in (-37,-36): expect((-15,165,z),'spruce_log[axis=z]','broken ceiling tie')
    for x,y,z,ceiling in LIGHTS:
        expect((x,y,z),'lantern[hanging=true]','missing room light')
        for yy in range(y+1,ceiling): expect((x,yy,z),'iron_chain[axis=y]','broken pendant chain')
        if not full_cube(world.get((x,ceiling,z),'air')): issues.append(f'tower missing pendant beam {(x,ceiling,z)}')
    route=routes(); reachable=reachable_feet(h)
    for x,y,z in sorted(route):
        p=x,y,z
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'tower blocked route {p}')
        if base(world.get(p,'air'))!='ladder':
            floor=world.get((x,y-1,z),'air')
            if not (full_cube(floor) or floor=='stone_brick_stairs[facing=north]'):
                issues.append(f'tower missing route floor {p}')
    light=estimated_light(world)
    for p in sorted(route):
        if not light.get(p,0): issues.append(f'tower unlit route in estimate {p}')
    return {'model':'specified tower steps, voxel routes, windows and ladder guards; not player collision or fall simulation',
            'checked_route_cells':len(route),'checked_approach_rail_cells':14,
            'checked_ladder_cells':11,'checked_landing_guard_cells':len(GUARDS),
            'checked_window_cells':len(windows()),
            'minimum_estimated_route_light':min((light.get(p,0) for p in route),default=0),'issues':issues}
