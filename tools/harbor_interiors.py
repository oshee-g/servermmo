"""Local tavern hearth/loft contracts, not a fire or particle simulation."""
from generate_harbor import PASSABLE, base, reachable_feet


# Standing positions next to the three upstairs storage barrels.
LOFT_SERVICE_POINTS=((-30,157,-8),(-26,157,-12),(-22,157,-12))
LOFT_BARRELS=((-31,157,-8),(-27,157,-12),(-23,157,-12))


def audit(h):
    world=h.world; issues=[]
    # The east fireplace mouth is below this continuous 3x3 brick jacket.
    shell=[(x,y,z) for x in range(-33,-30) for z in range(-14,-11)
           if (x,z)!=(-32,-13) for y in range(153,168)]
    for p in shell:
        if world.get(p)!='bricks':
            issues.append(f'tavern chimney broken masonry {p}: {world.get(p,"air")}')
    flue=[(-32,y,-13) for y in range(152,189)]
    for p in flue:
        if world.get(p,'air')!='air':
            issues.append(f'tavern chimney blocked flue {p}: {world[p]}')
    if world.get((-32,150,-13))!='hay_block[axis=y]':
        issues.append('tavern signal fire missing hay substrate')
    fire=world.get((-32,151,-13),'air')
    if base(fire)!='campfire' or 'lit=true' not in fire or 'signal_fire=true' not in fire:
        issues.append('tavern hearth missing lit signal campfire')
    if world.get((-31,151,-13))!='iron_bars': issues.append('tavern hearth missing grate')
    if world.get((-31,152,-13),'air')!='air': issues.append('tavern hearth blocked mouth')
    for p in ((x,150,z) for x in range(-33,-28) for z in range(-14,-10) if (x,z)!=(-32,-13)):
        if world.get(p)!='bricks': issues.append(f'tavern hearth missing brick apron {p}')
    reachable=reachable_feet(h)
    for p in LOFT_BARRELS:
        if base(world.get(p,'air'))!='barrel': issues.append(f'loft missing storage barrel {p}')
    for p in LOFT_SERVICE_POINTS:
        x,y,z=p
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'loft blocked service point {p}')
    return {'model':'explicit masonry, clear flue and loft access contracts; not Minecraft smoke simulation',
            'checked_masonry_cells':len(shell),'checked_flue_cells':len(flue),
            'checked_loft_service_points':len(LOFT_SERVICE_POINTS),'issues':issues}
