"""Explicit dock safety contracts and approximate indoor route coverage.
Not a physics engine: cannot prove fall safety everywhere on the island.
"""
from generate_harbor import PASSABLE, base, full_top, full_cube, reachable_feet
from harbor_lighting import interior_cells


def audit(h):
    world=h.world; issues=[]; reachable=reachable_feet(h)
    cells=interior_cells(h)
    unreachable=[{'room':room,'feet':p} for p,room in sorted(cells.items()) if p not in reachable]
    for item in unreachable:
        issues.append(f"unreachable interior floor {item['room']} {item['feet']}")
    # Contract: both lanes continue from the pier through the gangway onto deck.
    lanes=[(x,145,z) for x in range(27,34) for z in (56,57)]
    for x,y,z in lanes:
        if not full_top(world.get((x,y-1,z),'air')):
            issues.append(f'gangway missing walking surface {(x,y,z)}')
        if any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'gangway blocked lane {(x,y,z)}')
        if (x,y,z) not in reachable:
            issues.append(f'gangway unreachable lane {(x,y,z)}')
    rails=set()
    for cx in (-25,25):
        for z in range(39,59):
            for x in (cx-3,cx+3):
                if not (cx==25 and x==28 and z in (56,57)):
                    rails.add((x,145,z))
        rails.update((x,145,58) for x in range(cx-2,cx+3))
    rails.update((x,145,z) for x in range(29,34) for z in (55,58))
    rails.update((x,145,z) for x in (-42,42) for z in range(35,39))
    rails.update((x,145,38) for x in range(-42,43) if not 22<=abs(x)<=28)
    for p in sorted(rails):
        b=world.get(p,'air')
        # Full-height pier piles can replace a fence, but a slab cannot.
        if not (base(b).endswith('_fence') or full_cube(b)):
            issues.append(f'dock missing rail {p}: {b}')
    # Test the original terrain as well as the finished boat: writing wood over
    # a cliff is not evidence that the vessel has free air around its hull.
    hull_clearance=[(x,y,z) for x in range(31,40) for z in range(50,66) for y in range(141,147)]
    if 1 not in h.snapshots: issues.append('missing original terrain snapshot for skiff clearance')
    terrain=h.snapshots.get(1,{})
    for p in hull_clearance:
        if terrain.get(p,'air')!='air':
            issues.append(f'skiff intersects original terrain {p}')
    return {'model':'voxel route coverage and explicit dock contracts; not game physics',
            'checked_interior_floor_cells':len(cells),'unreachable_interior_cells':unreachable,
            'checked_skiff_clearance_cells':len(hull_clearance),'checked_gangway_lane_cells':len(lanes),'checked_dock_rail_cells':len(rails),
            'issues':issues}
