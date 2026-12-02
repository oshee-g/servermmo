"""Facade trim outside solid walls, with existing circulation protected.
This is a palette-specific voxel check, not a Minecraft shape/attachment engine.
"""
from collections import Counter
from generate_harbor import SITES, base, full_cube, reachable_feet


def panes(window):
    x,y,z=window['origin']; ax,az=(1,0) if window['axis']=='x' else (0,1)
    return [(x+i*ax,y+dy,z+i*az) for i in (0,1) for dy in (0,1)]


def protected_clearance(h):
    feet=reachable_feet(h)
    result={ (x,y+dy,z) for x,y,z in feet for dy in (0,1) }
    # A rising step needs extra head clearance at its lower approach.
    for x,y,z in feet:
        if base(h.world.get((x,y,z),'air'))=='ladder' or any((x+dx,y+1,z+dz) in feet for dx,dz in ((1,0),(-1,0),(0,1),(0,-1))):
            result.add((x,y+2,z))
    for cx,cz,w,d,y in SITES.values():
        result.update((x,y+dy,cz+d//2+dz) for x in (cx-1,cx) for dy in (1,2,3) for dz in (1,2))
    result.update((x,y,z) for x in (-30,-29,-28,-27,-26,-25) for y in (145,146,147) for z in (35,36))
    result.update((x,y,z) for x in (-27,-26) for y in (157,158,159) for z in (1,2))
    return result


def finish(h):
    h.facade_clearance=protected_clearance(h)
    h.facade_trim=[]; h.facade_omissions=[]
    def install(window,positions,supports,block,kind):
        reason=None
        if any(p in h.facade_clearance for p in positions): reason='existing circulation'
        elif any(h.world.get(p,'air')!='air' for p in positions): reason='occupied exterior'
        elif any(not full_cube(h.world.get(p,'air')) for p in supports): reason='no full backing'
        if reason:
            h.facade_omissions.append({'site':window['site'],'origin':window['origin'],'kind':kind,'reason':reason})
            return
        for p,support in zip(positions,supports):
            h.set(*p,block)
            h.facade_trim.append({'position':p,'support':support,'block':block,'kind':kind})
    for window in h.facade_windows:
        if any(h.world.get(p)!='glass_pane' for p in panes(window)):
            h.facade_omissions.append({'site':window['site'],'origin':window['origin'],'kind':'window','reason':'later architectural opening or infill'})
            continue
        x,y,z=window['origin']; dx,dz=window['normal']; ax,az=(1,0) if window['axis']=='x' else (0,1)
        facing='east' if dx<0 else 'west' if dx>0 else 'south' if dz<0 else 'north'
        for offset in (-1,2):
            supports=[(x+offset*ax,y+dy,z+offset*az) for dy in (0,1)]
            positions=[(xx+dx,yy,zz+dz) for xx,yy,zz in supports]
            install(window,positions,supports,f'spruce_trapdoor[facing={facing},open=true]','external shutter')
        supports=[(x+i*ax,y-1,z+i*az) for i in (0,1)]
        positions=[(xx+dx,yy,zz+dz) for xx,yy,zz in supports]
        install(window,positions,supports,'spruce_slab[type=top]','external sill')


def audit(h):
    issues=[]; active=0
    for name,(cx,cz,w,d,y) in SITES.items():
        ceiling=max((window['origin'][1]+1 for window in h.facade_windows if window['site']==name),default=y)
        for (x,yy,z),block in h.world.items():
            wall_plane=((x in (cx-w//2,cx+w//2) and cz-d//2<=z<=cz+d//2) or
                        (z in (cz-d//2,cz+d//2) and cx-w//2<=x<=cx+w//2))
            if wall_plane and y<yy<=ceiling and base(block)=='spruce_trapdoor' and 'open=true' in block:
                issues.append(f'facade in-wall shutter {name} {(x,yy,z)}')
    for window in h.facade_windows:
        if any(h.world.get(p)!='glass_pane' for p in panes(window)):
            issues.append(f'facade broken registered glazing {window["site"]} {window["origin"]}')
            continue
        active+=1; x,y,z=window['origin']; ax,az=(1,0) if window['axis']=='x' else (0,1)
        for i in (0,1):
            p=x+i*ax,y-1,z+i*az
            if not full_cube(h.world.get(p,'air')):
                issues.append(f'facade partial in-wall sill {p}')
    if not hasattr(h,'facade_clearance'): issues.append('facade missing protected-clearance inventory')
    for item in h.facade_trim:
        p=item['position']
        got=h.world.get(p,'air')
        if got!=item['block'] and base(got)!=base(item['block']): issues.append(f'facade changed trim {p}')
        if not full_cube(h.world.get(item['support'],'air')): issues.append(f'facade unsupported trim {p}')
        if p in getattr(h,'facade_clearance',set()): issues.append(f'facade trim blocks protected clearance {p}')
    return {'model':'solid wall backing and recorded exterior trim with protected voxel routes; not game attachment physics',
            'registered_windows':len(h.facade_windows),'intact_glazed_windows':active,
            'excluded_window_groups_by_reason':dict(Counter(item['reason'] for item in h.facade_exclusions)),
            'installed_trim_blocks':len(h.facade_trim),'omitted_groups_by_reason':dict(Counter(item['reason'] for item in h.facade_omissions)),
            'issues':issues}
