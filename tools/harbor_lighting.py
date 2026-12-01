"""Conservative voxel block-light estimate, deliberately not Minecraft's light engine.
Night only, no skylight. Full-cube occlusion; panes/fences transmit light, leaves
attenuate by two. Partial opaque shapes are treated as full opaque cells.
"""
from collections import deque
from generate_harbor import SITES, PASSABLE, base, full_top


def estimated_light(world):
    light={}; queue=deque()
    for p,b in world.items():
        if base(b)=='lantern' or (base(b)=='campfire' and 'lit=true' in b):
            light[p]=15; queue.append(p)
    while queue:
        x,y,z=queue.popleft(); level=light[x,y,z]
        if level<=1: continue
        for p in ((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)):
            b=world.get(p,'air'); name=base(b)
            transparent=(name in PASSABLE or name in {'glass_pane','iron_chain','lantern','campfire','potted_fern'}
                         or name.endswith(('_fence','_wall','_leaves')) or ('trapdoor' in name and 'open=true' in b))
            if not transparent: continue
            value=level-(2 if name.endswith('_leaves') else 1)
            if value>light.get(p,0): light[p]=value; queue.append(p)
    return light


def interior_cells(h):
    cells={}
    for name,(cx,cz,w,d,y) in SITES.items():
        for floor in ([y,y+6] if name=='tavern' else [y]):
            for x in range(cx-w//2+1,cx+w//2):
                for z in range(cz-d//2+1,cz+d//2):
                    p=x,floor+1,z
                    if (full_top(h.world.get((x,floor,z),'air'))
                            and all(base(h.world.get((x,floor+dy,z),'air')) in PASSABLE for dy in (1,2))):
                        cells[p]=name+('_loft' if floor!=y else '')
    # Include both tower rooms, not only the upstairs gallery.
    for floor,room in ((157,'watchtower_lower'),(166,'watchtower')):
        for x in range(-17,-12):
            for z in range(-38,-33):
                if full_top(h.world.get((x,floor,z),'air')):
                    if all(base(h.world.get((x,y,z),'air')) in PASSABLE for y in (floor+1,floor+2)):
                        cells[x,floor+1,z]=room
    return cells


def audit(h):
    light=estimated_light(h.world); cells=interior_cells(h)
    dark=[{'room':room,'feet':p} for p,room in sorted(cells.items()) if light.get(p,0)==0]
    return {'model':'voxel estimate, night, no skylight; not in-game lighting',
            'checked_floor_cells':len(cells),'minimum_estimated_light':min((light.get(p,0) for p in cells),default=0),
            'unlit_cells':dark}
