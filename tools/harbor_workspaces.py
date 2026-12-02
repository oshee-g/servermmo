"""Explicit market/workshop contracts; voxel routes, not structural engineering."""
from generate_harbor import PASSABLE, base, reachable_feet


def audit(h):
    world=h.world; issues=[]; reachable=reachable_feet(h)
    def expect(p,block,label):
        got=world.get(p,'air')
        ok = got==block if '[' in block else base(got)==base(block)
        if not ok: issues.append(f'{label} {p}: {got}')
    service=[]
    for cx,color in ((-12,'cyan'),(13,'orange')):
        for x in range(cx-3,cx+4):
            for z in range(21,26): expect((x,144,z),'spruce_planks','market missing deck')
        for x in (cx-3,cx+3):
            for z in (21,25):
                for y in range(145,148): expect((x,y,z),'stripped_spruce_log','market broken post')
        for z in (21,25):
            for x in range(cx-3,cx+4):
                expected='spruce_log[axis=z]' if x==cx else 'spruce_log[axis=x]'
                expect((x,148,z),expected,'market broken beam')
        for z in range(21,26): expect((cx,148,z),'spruce_log[axis=z]','market broken ridge beam')
        expect((cx,147,22),'lantern[hanging=true]','market missing pendant')
        for dx in range(-3,4):
            cloth=f'{color}_wool' if dx%2 else 'white_wool'
            for z in range(21,26):
                expect((cx+dx,149,z),cloth,'market broken cloth course')
                if abs(dx)<=1: expect((cx+dx,150,z),cloth,'market missing raised cloth ridge')
        for x in range(cx-2,cx+3):
            counter='cartography_table' if color=='cyan' and x==cx else 'barrel[facing=north]'
            expect((x,145,24),counter,'market missing counter')
            service.extend(((x,145,23),(x,145,25)))
    bench=[(x,151,z) for x in range(37,41) for z in (-9,-8)]
    for p in bench: expect(p,'smooth_stone','smith bench overwritten')
    for x in range(37,41): expect((x,152,-9),'blast_furnace[facing=south]','smith furnace overwritten')
    roof_cells=0
    for x in range(35,44):
        y=157-(x-35)//4
        for z in range(-11,5):
            expect((x,y,z),'spruce_slab[type=bottom]','smith missing roof skin')
            backing='spruce_log[axis=z]' if x in (35,42) else 'spruce_log[axis=x]' if z in (-10,3) else 'spruce_planks'
            expect((x,y-1,z),backing,'smith missing roof backing or beam')
            roof_cells+=1
    for x in (35,42):
        for z in (-10,3):
            for y in range(151,156-(x-35)//4):
                expect((x,y,z),'stripped_spruce_log','smith broken canopy post')
    service.extend((x,151,-7) for x in range(37,41))
    service.extend(((38,151,-4),(34,151,-4),(34,151,-3)))
    for x,y,z in service:
        p=x,y,z
        if p not in reachable or any(base(world.get((x,y+dy,z),'air')) not in PASSABLE for dy in (0,1)):
            issues.append(f'workspace blocked service point {p}')
    return {'model':'fixed deck, framing, roof and service point contracts; not game physics',
            'checked_market_deck_cells':70,'checked_smith_bench_cells':len(bench),
            'checked_smith_roof_cells':roof_cells,'checked_service_points':len(service),'issues':issues}
