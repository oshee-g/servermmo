"""Two site-specific working hearths, replacing generic rooftop bonfires.
Masonry/flue contracts only, not combustion, smoke or fire-spread simulation.
"""
from generate_harbor import PASSABLE, base, full_cube, reachable_feet
from harbor_lighting import estimated_light

# name: center x/z, floor, top of continuous jacket (not corner caps).
HEARTHS={'forge':(22,-10,150,164), 'kitchen':(-42,1,150,160)}
FIXTURES={(20,151,-10):'furnace[facing=west]',
          (20,151,-9):'blast_furnace[facing=west]',
          (-40,151,0):'smoker[facing=east]',
          (-40,151,1):'cauldron',
          (-40,151,2):'crafting_table'}
SERVICE=((19,151,-10),(19,151,-9),(22,151,-8),
         (-39,151,0),(-39,151,1),(-39,151,2),(-42,151,3))
RECLAIMED=((-3,157,-37),(-2,157,-37),(-32,145,27),(-31,145,27))
OLD_FIRES=((21,164,-9),(-3,172,-38),(-32,157,27),(-41,162,-3))


def fire_block():
    return 'campfire[lit=true,signal_fire=false,facing=south]'


def masonry(spec):
    x,z,floor,top=spec
    # Brick apron embedded flush in the existing floor, never a raised platform.
    result={(xx,floor,zz):'bricks' for xx in range(x-2,x+3) for zz in range(z-1,z+3)}
    for xx in range(x-1,x+2):
        for zz in range(z-1,z+2):
            if (xx,zz)==(x,z): continue
            for y in range(floor+1,top+1): result[xx,y,zz]='bricks'
    # Low grate with an open mouth above, below a solid masonry lintel.
    result[x,floor+1,z+1]='iron_bars'
    result[x,floor+2,z+1]='air'
    for xx in (x-1,x+1):
        for zz in (z-1,z+1): result[xx,top+1,zz]='brick_slab[type=bottom]'
    return result


def build_structure(h):
    for spec in HEARTHS.values():
        x,z,floor,top=spec
        for p,b in masonry(spec).items(): h.set(*p,b)
        # Cut the roof skin too, leaving a continuous channel into open air.
        h.box(x,floor+2,z,x,188,z,'air')


def build_fixtures(h):
    for spec in HEARTHS.values():
        x,z,floor,top=spec
        h.set(x,floor+1,z,fire_block())
    for p,b in FIXTURES.items(): h.set(*p,b)


def build(h):
    build_structure(h); build_fixtures(h)


def audit(h):
    world=h.world; issues=[]; masonry_cells=flue_cells=0
    for name,spec in HEARTHS.items():
        x,z,floor,top=spec
        for p,b in masonry(spec).items():
            masonry_cells+=1
            got=world.get(p,'air')
            if got!=b and base(got)!=base(b): issues.append(f'{name} broken hearth masonry {p}')
        if world.get((x,floor+1,z))!=fire_block(): issues.append(f'{name} missing lower hearth fire')
        if not full_cube(world.get((x,floor,z),'air')): issues.append(f'{name} unsupported fire')
        for y in range(floor+2,189):
            flue_cells+=1
            if world.get((x,y,z),'air')!='air': issues.append(f'{name} blocked flue {(x,y,z)}')
    for p,b in FIXTURES.items():
        if world.get(p)!=b: issues.append(f'hearth changed appliance {p}')
    allowed={(-32,151,-13)}|{(x,y+1,z) for x,z,y,top in HEARTHS.values()}
    for p,b in world.items():
        if base(b)=='campfire' and p not in allowed: issues.append(f'unexpected rooftop or stray fire {p}')
    reachable=reachable_feet(h); routes=SERVICE+RECLAIMED
    for x,y,z in routes:
        if ((x,y,z) not in reachable or not full_cube(world.get((x,y-1,z),'air'))
                or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1))):
            issues.append(f'hearth blocked service or reclaimed floor {(x,y,z)}')
    light=estimated_light(world)
    for p in routes:
        if not light.get(p,0): issues.append(f'hearth unlit service point {p}')
    # Hall and warehouse no longer contain a ground-to-roof brick stack.
    for name,x,z,bottom,top in (('hall',-3,-38,157,172),('warehouse',-32,27,145,157)):
        for xx in (x,x+1):
            for zz in (z,z+1):
                for y in range(bottom,top+1):
                    if base(world.get((xx,y,zz),'air')) in {'bricks','brick_slab','campfire'}:
                        issues.append(f'{name} returned obsolete chimney {(xx,y,zz)}')
    return {'model':'specified hearth masonry, open voxel flues and reachable appliances; not smoke or fire simulation',
            'checked_hearths':len(HEARTHS),'checked_masonry_cells':masonry_cells,
            'checked_flue_cells':flue_cells,'checked_service_and_reclaimed_cells':len(routes),
            'minimum_estimated_service_light':min(light.get(p,0) for p in routes),'issues':issues}
