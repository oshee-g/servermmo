#!/usr/bin/env python3
"""One hand-designed harbor prototype. Stdlib only; no Minecraft runtime required.
Coordinates are intentionally fixed. No automatic building from load/reload.
"""
from collections import deque
from pathlib import Path
import hashlib
import json
import math
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'harbor_prototype'
ORIGIN = (1000, 1000)
BOUNDS = (-68, 68, 92, 188, -58, 66)
BATCH_COMMANDS = 256
BATCH_BLOCKS = 6000
BUILD_VERSION = 18
DISPATCH_PAGE = 32
# Local x, z, width, depth, floor height. Pads also provide walkable shoulders.
SITES = {
    'tavern': (-26, -8, 19, 17, 150),
    'kitchen': (-39, -1, 11, 11, 150),
    'smith': (26, -5, 17, 15, 150),
    'hall': (3, -34, 19, 15, 156),
    'store': (-27, 29, 17, 11, 144),
}
# Streets: explicit routes, with six one-block rises between terraces.
ROUTES = [((0, 36, 144), (0, 26, 144)), ((0, 26, 144), (0, 0, 150)),
          ((0, 0, 150), (3, -34, 156)),
          ((0, 6, 150), (-26, 6, 150)), ((0, 6, 150), (26, 6, 150)),
          ((0, 29, 144), (-27, 29, 144)), ((0, 29, 144), (27, 29, 144))]


def noise(x, y, z=0):
    return int.from_bytes(hashlib.blake2b(f'{x},{y},{z}'.encode(), digest_size=4).digest(), 'big')


def blend(a, b, t):
    t = max(0, min(1, t)); t = t*t*(3-2*t)
    return a*(1-t)+b*t


def radius(x, z):
    theta = math.atan2(z / 49, x / 61)
    return math.hypot(x / 61, z / 49) / (1 + .065*math.sin(3*theta+.4) + .035*math.cos(7*theta))


def route_cells():
    result = {}; distances = {}
    for (x0,z0,y0),(x1,z1,y1) in ROUTES:
        n = max(abs(x1-x0),abs(z1-z0))
        for i in range(n+1):
            t = i/n
            x,z,y = round(x0+(x1-x0)*t), round(z0+(z1-z0)*t), round(y0+(y1-y0)*t)
            for dx in range(-3,4):
                for dz in range(-3,4):
                    dist=dx*dx+dz*dz
                    if dist < distances.get((x+dx,z+dz), 999):
                        distances[x+dx,z+dz] = dist
                        result[x+dx,z+dz] = y
    return result


STREETS = route_cells()


def surface(x,z):
    y = 147 + 4*math.tanh((-z-8)/16) + 1.4*math.sin(x*.09)*math.cos(z*.1)
    # Plaza: broad flattened civic space; no building perched on a rectangular pedestal.
    d = math.hypot(x,z)
    if d < 21: y = blend(150,y,(d-13)/8)
    for cx,cz,w,d,h in SITES.values():
        dist = max(abs(x-cx)-w/2-2, abs(z-cz)-d/2-2)
        if dist < 7: y = blend(h,y,dist/7)
    # Entire lower harbor terrace is a functional level working waterfront.
    if z >= 21 and abs(x)<43: y = blend(y,144,(z-21)/5)
    if (x,z) in STREETS: y = STREETS[x,z]
    return round(y)


class Tree:
    """Layered build tree (метод дерева): ствол + ветки, committed в порядке
    зависимостей. Каждая новая ветка проверяется против всех предыдущих слоёв;
    пересечение ветка-ветка — конфликт, разрешённый переделкой предыдущей ветки
    (ее клетка перерабатывается, чтобы освободить место), после чего новая
    ветка вставляется. Пересечение с стволом (terrain) — нормальное строительство."""
    TRUNK = 'A_terrain'

    def __init__(self, world):
        self.world = world
        self.owner = {}      # cell -> branch name
        self.branches = []   # (name, cells, revisions, is_trunk)

    def commit(self, name, writes, is_trunk=False):
        """Commit one layer's writes. Every written cell is checked against the
        owner recorded by all prior layers (the tree). A branch-over-branch
        overlap is a conflict: the new layer wins the cell, and the conflicting
        cell is reworked out of the prior branch's record (it no longer claims
        that cell). Trunk-over-anything and branch-over-trunk are ordinary
        construction and never conflict."""
        revisions = []
        for pos, block in writes.items():
            prev = self.owner.get(pos)
            if prev is not None and prev != name:
                if not is_trunk and prev != self.TRUNK:
                    revisions.append((prev, pos))
                    # Rework the prior branch: drop the cell it no longer owns.
                    for i in range(len(self.branches) - 1, -1, -1):
                        bname, cells, _r, _t = self.branches[i]
                        if bname == prev:
                            cells.pop(pos, None)
                            break
            self.world[pos] = block
            self.owner[pos] = name
        self.branches.append((name, dict(writes), revisions, is_trunk))
        return revisions


class Harbor:
    def __init__(self):
        self.world = {}
        self.phase = {}
        self.heights = {}
        self.snapshots = {}
        self.stage = 1
        self.build_tree = Tree(self.world)
        self.facade_exclusions = []
        self.facade_windows = []
        self.facade_trim = []
        self.facade_omissions = []

    def set(self,x,y,z,block):
        pos=(int(x),int(y),int(z))
        self.world[pos]=block
        self.phase[pos]=self.stage

    def box(self,x0,y0,z0,x1,y1,z1,b):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1): self.set(x,y,z,b)

    def column(self,x,z,y0,y1,b):
        for y in range(y0,y1+1): self.set(x,y,z,b)

    def commit_layer(self, name, build_fn, is_trunk=False):
        """Build a branch into the world, then commit it through the tree with
        conflict checking. The branch's written cells (delta) are checked against
        all prior layers; branch-over-branch overlaps revise the prior branch."""
        before = dict(self.world)
        build_fn()
        writes = {}
        for pos, block in self.world.items():
            if before.get(pos) != block:
                writes[pos] = block
        for pos in before:
            if pos not in self.world:
                writes[pos] = 'air'
        return self.build_tree.commit(name, writes, is_trunk)

    def terrain(self):
        for x in range(-66,67):
            for z in range(-55,56):
                r=radius(x,z)
                if r>1: continue
                top=surface(x,z)
                # Deep continuous inverted rock mass, scalloped edge, layered stone.
                bottom=round(100 + 40*r**1.65 + 2*math.sin(x*.18+z*.11))
                bottom=min(top-3,bottom)
                self.heights[x,z]=top
                for y in range(bottom,top+1):
                    n=noise(x,y,z)%100
                    patch=math.sin(x*.19+y*.12)+math.cos(z*.17-y*.08)
                    b='stone' if patch<.7 else 'andesite' if patch<1.4 else 'tuff'
                    if y>=top-2: b='dirt'
                    if y==top: b='grass_block'
                    # Exposed coastal seam: not a square outline.
                    if r>.93 and y>=top-3: b='stone' if n<65 else 'mossy_cobblestone'
                    self.set(x,y,z,b)
        self.snapshots[1]=dict(self.world)

    def path(self):
        for (x,z),y in sorted(STREETS.items()):
            if (x,z) not in self.heights: continue
            b=['stone_bricks','andesite','stone','mossy_stone_bricks'][noise(x,0,z)%4]
            self.set(x,y,z,b)
        for x in range(-13,14):
            for z in range(-12,13):
                if x*x+z*z>165: continue
                y=surface(x,z)
                if y!=150: continue
                ring=round(math.hypot(x,z))
                self.set(x,y,z, 'polished_andesite' if ring in (6,12) else 'stone_bricks')
        # Highlight the graded north/south street center: each change is at most one block.
        for a,b in ROUTES[:3]:
            n=max(abs(a[0]-b[0]),abs(a[1]-b[1]))
            prev=None
            for i in range(n+1):
                x=round(a[0]+(b[0]-a[0])*i/n); z=round(a[1]+(b[1]-a[1])*i/n)
                y=round(a[2]+(b[2]-a[2])*i/n)
                if prev and y!=prev[2]:
                    face='north' if b[1]<a[1] else 'south'
                    for dx in (-1,0,1): self.set(x+dx,y,z,f'stone_brick_stairs[facing={face}]')
                prev=x,z,y

    def house_foundation(self,key):
        cx,cz,w,d,y=SITES[key]; hx=w//2; hz=d//2
        x0,x1,z0,z1=cx-hx,cx+hx,cz-hz,cz+hz
        # Rubble foundation is embedded into terrain rather than raised above it.
        self.box(x0,y-2,z0,x1,y,z1,'stone_bricks')
        self.box(x0+1,y,z0+1,x1-1,y,z1-1,'spruce_planks')

    def house_structure(self,key,wall,roof,height,loft=False):
        cx,cz,w,d,y=SITES[key]; hx=w//2; hz=d//2
        x0,x1,z0,z1=cx-hx,cx+hx,cz-hz,cz+hz
        for yy in range(y+1,y+height+1):
            for x in range(x0,x1+1):
                for z in (z0,z1): self.set(x,yy,z,wall)
            for z in range(z0,z1+1):
                for x in (x0,x1): self.set(x,yy,z,wall)
        self.box(x0+1,y+1,z0+1,x1-1,y+height,z1-1,'air')
        # Expressed vertical posts and horizontal belt courses on every facade.
        for x in range(x0,x1+1,4):
            for z in (z0,z1): self.column(x,z,y+1,y+height,'stripped_spruce_log')
        for z in range(z0,z1+1,4):
            for x in (x0,x1): self.column(x,z,y+1,y+height,'stripped_spruce_log')
        for yy in (y+1,y+height,y+5):
            if yy>y+height: continue
            for x in range(x0,x1+1):
                for z in (z0,z1): self.set(x,yy,z,'spruce_log[axis=x]')
            for z in range(z0,z1+1):
                for x in (x0,x1): self.set(x,yy,z,'spruce_log[axis=z]')
        # Two-wide, three-high front entry remains open and usable.
        self.box(cx-1,y+1,z1,cx,y+3,z1,'air')
        if key not in {'store','tavern','kitchen'}:
            self.box(cx-2,y+4,z1+1,cx+1,y+4,z1+2,'spruce_slab[type=top]')
            for x in (cx-2,cx+1): self.column(x,z1+2,y+1,y+3,'spruce_fence')
        # Loft floor and a real interior staircase with 2 blocks of headroom.
        if loft:
            self.box(x0+1,y+6,z0+1,x1-1,y+6,z1-1,'spruce_planks')
            self.box(x1-3,y+6,z0+1,x1-1,y+6,z0+8,'air')
            for i in range(6):
                zz=z0+8-i
                self.box(x1-3,y+1,zz,x1-2,y+i,zz,'spruce_planks') if i else None
                self.box(x1-3,y+i+1,zz,x1-2,y+i+1,zz,'spruce_stairs[facing=north]')
            # Bridge from stair top to loft proper.
            self.box(x1-3,y+6,z0+1,x1-2,y+6,z0+2,'spruce_planks')
        # Tall gables filled behind stepped roofs, generous eaves, capped ridge.
        for dx in range(-hx-1,hx+2):
            rise=(hx+1-abs(dx))//2
            yy=y+height+1+rise
            for zz in (z0,z1):
                if abs(dx)<=hx:
                    self.column(cx+dx,zz,y+height+1,yy-1,wall)
            for zz in range(z0-1,z1+2):
                if dx==0: block=f'{roof}_slab[type=top]'
                elif (hx+1-abs(dx))%2==0: block=f'{roof}_stairs[facing={"east" if dx<0 else "west"}]'
                else: block=f'{roof}_planks' if roof in ('dark_oak','spruce') else roof
                self.set(cx+dx,yy,zz,block)

    def house_windows(self,key,wall,roof,height,loft=False):
        cx,cz,w,d,y=SITES[key]; hx=w//2; hz=d//2
        x0,x1,z0,z1=cx-hx,cx+hx,cz-hz,cz+hz
        # Glazing and full sills stay in the wall; safe exterior trim is added last.
        for yy in ([y+3,y+8] if loft else [y+3]):
            for bay_x in range(x0+2,x1-1,4):
                for z,face in ((z0,'south'),(z1,'north')):
                    x=bay_x
                    # Shift the upper-left front bay clear of the balcony corner rail.
                    if key=='tavern' and loft and yy==y+8 and z==z1 and x==x0+2: x+=1
                    reason=('service facade' if z==z1 and key in {'store','kitchen'} else
                            'entry overlap' if z==z1 and any(xx in (cx-1,cx) for xx in range(x-1,x+3)) else None)
                    if reason:
                        self.facade_exclusions.append({'site':key,'origin':(x,yy,z),'reason':reason})
                        continue
                    self.box(x,yy,z,x+1,yy+1,z,'glass_pane')
                    self.box(x,yy-1,z,x+1,yy-1,z,'spruce_log[axis=x]')
                    for xx in (x-1,x+2):
                        self.box(xx,yy,z,xx,yy+1,z,'stripped_spruce_log')
                    self.facade_windows.append({'site':key,'origin':(x,yy,z),'axis':'x',
                                                'normal':(0,-1 if z==z0 else 1)})
        for yy in ([y+3,y+8] if loft else [y+3]):
            for zz in range(z0+2,z1-1,4):
                for xx in (x0,x1):
                    shared=(key=='kitchen' and xx==x1) or (key=='tavern' and xx==x0 and yy==y+3 and zz+1>=-6)
                    if shared:
                        self.facade_exclusions.append({'site':key,'origin':(xx,yy,zz),'reason':'shared wall'})
                        continue
                    self.box(xx,yy,zz,xx,yy+1,zz+1,'glass_pane')
                    self.box(xx,yy-1,zz,xx,yy-1,zz+1,'spruce_log[axis=z]')
                    self.facade_windows.append({'site':key,'origin':(xx,yy,zz),'axis':'z',
                                                'normal':(-1 if xx==x0 else 1,0)})

    def architecture(self):
        # Tavern kitchen wing joins the main room through an actual internal opening.
        self.box(-36,151,-3,-33,153,-2,'air')
        self.box(-33,156,0,-19,156,4,'spruce_planks')
        for xx in (-33,-19):
            self.column(xx,4,150,155,'stripped_spruce_log')
            for zz in range(0,5): self.set(xx,157,zz,'spruce_fence')
        for xx in range(-33,-18): self.set(xx,157,4,'spruce_fence')
        self.box(-27,157,0,-26,159,0,'air')
        for xx in (-30,-22):
            self.box(xx-2,161,0,xx+2,164,3,'dark_oak_planks')
            self.box(xx-1,162,3,xx+1,163,3,'glass_pane')
            self.box(xx-3,165,-1,xx+3,165,4,'dark_oak_slab')
            self.box(xx-1,166,-1,xx+1,166,4,'dark_oak_slab')
        # Guard the open side of the two-wide loft stair, not the walking treads.
        self.box(-18,156,-15,-18,156,-8,'spruce_planks')
        self.box(-18,157,-15,-18,157,-8,'spruce_fence')
        # Smithy: open-sided covered working yard, rooted in the slope.
        for xx in range(35,44):
            for zz in range(-11,5):
                self.column(xx,zz,min(self.heights.get((xx,zz),146),149),150,'stone_bricks')
                self.set(xx,151,zz,'air')
                roof_y=157-(xx-35)//4
                self.set(xx,roof_y-1,zz,'spruce_planks')
                self.set(xx,roof_y,zz,'spruce_slab')
        # Longitudinal ties and cross-beams are explicit, not a floating sheet.
        for xx in range(35,44):
            beam_y=156-(xx-35)//4
            for zz in (-10,3): self.set(xx,beam_y,zz,'spruce_log[axis=x]')
        for xx in (35,42):
            beam_y=156-(xx-35)//4
            self.box(xx,beam_y,-11,xx,beam_y,4,'spruce_log[axis=z]')
            for zz in (-10,3): self.column(xx,zz,151,beam_y-1,'stripped_spruce_log')
        self.box(34,151,-4,34,153,-3,'air')
        self.set(39,151,-4,'anvil[facing=east]')
        self.box(37,151,-9,40,151,-8,'smooth_stone')
        for xx in range(37,41): self.set(xx,152,-9,'blast_furnace[facing=south]')
        # Guild: deep entrance portico and a roof lantern cupola.
        for xx in (-3,9):
            for zz in (-25,-22):
                self.column(xx,zz,154,156,'stone_bricks')
                self.column(xx,zz,157,161,'stripped_oak_log')
        self.box(-4,162,-28,10,162,-21,'dark_oak_slab[type=top]')
        self.box(-2,163,-28,8,163,-22,'dark_oak_slab')
        self.box(2,169,-36,4,172,-32,'dark_oak_planks')
        for xx in (2,4): self.box(xx,170,-35,xx,171,-33,'glass_pane')
        self.box(1,173,-37,5,173,-31,'dark_oak_slab')
        self.box(2,174,-36,4,174,-32,'dark_oak_slab')
        # Warehouse loading bay; broad opening distinct from house entries.
        self.box(-30,145,34,-25,147,34,'air')
        self.box(-31,148,34,-24,148,35,'spruce_log[axis=x]')

    def furnishings_fixtures(self):
        # Tavern: hearth, long bar, shelving, five separate tables and upstairs rooms.
        x,z,_,_,y=SITES['tavern']
        for zz in range(z-5,z+4):
            self.set(x+4,y+1,zz,'barrel[facing=west]')
            self.set(x+4,y+2,zz,'spruce_slab[type=top]')
        self.box(x+5,y+1,z-6,x+7,y+3,z-6,'bookshelf')
        for tx,tz in ((x-3,z+3),(x+1,z+3),(x-3,z-1),(x+1,z-1)):
            self.set(tx,y+1,tz,'spruce_fence'); self.set(tx,y+2,tz,'spruce_pressure_plate')
            for dx,face in ((-1,'east'),(1,'west')): self.set(tx+dx,y+1,tz,f'spruce_stairs[facing={face}]')
        for xx in range(x-6,x+3,4):
            self.box(xx,y+7,z-5,xx,y+9,z,'spruce_planks')
            self.set(xx+1,y+7,z if xx==x-6 else z-4,'barrel')
            self.box(xx+1,y+7,z-3,xx+2,y+7,z-2,'red_wool')
            self.set(xx+1,y+7,z-1,'bookshelf')
        # Kitchen wing: range, prep counter and larder, separate from the main hall.
        kx,kz,_,_,ky=SITES['kitchen']
        for xx in range(kx-3,kx+3): self.set(xx,ky+1,kz-4,'barrel')
        self.set(kx-3,ky+1,kz+2,'smoker[facing=east]')
        self.set(kx-3,ky+1,kz+3,'cauldron')
        self.set(kx-1,ky+1,kz+3,'crafting_table')
        # Workshop: forge, workbenches, ore storage. No gravity blocks or spawned entities.
        x,z,_,_,y=SITES['smith']
        self.box(x-6,y+1,z-5,x-3,y+2,z-4,'polished_deepslate')
        self.set(x-5,y+3,z-5,'blast_furnace[facing=south]')
        self.set(x-4,y+3,z-5,'furnace[facing=south]')
        self.set(x-4,y+1,z,'anvil[facing=east]')
        for zz in range(z-4,z+4): self.set(x+5,y+1,zz,'smithing_table' if zz%2 else 'barrel')
        self.set(x-5,y+1,z+3,'grindstone[face=floor,facing=east]')
        # Northern guild hall: reception, map table, archive shelves.
        x,z,_,_,y=SITES['hall']
        for xx in range(x-7,x+8): self.set(xx,y+1,z-5,'bookshelf')
        self.box(x-3,y+1,z-1,x+3,y+1,z,'cartography_table')
        for xx in (-5,5):
            for zz in (-1,3): self.set(x+xx,y+1,z+zz,'spruce_stairs[facing=north]')
        # Warehouse inventory leaves a 3-wide center aisle.
        x,z,_,_,y=SITES['store']
        for xx in range(x-6,x+7):
            for zz in (z-3,z+3):
                if abs(xx-x)>2:
                    self.set(xx,y+1,zz,'barrel')
                    if noise(xx,1,zz)%2: self.set(xx,y+2,zz,'barrel')

    def furnishings_lights(self):
        # Lighting the loft without hanging NBT entities or unsupported fixtures.
        x,z,_,_,y=SITES['tavern']
        for zz in (z-3,z+2): self.set(x+4,y+3,zz,'lantern')
        kx,kz,_,_,ky=SITES['kitchen']
        self.set(kx-2,ky+2,kz-4,'lantern')
        x,z,_,_,y=SITES['hall']
        for xx in (x-3,x+3): self.set(xx,y+2,z,'lantern')
        tx,tz,_,_,ty=SITES['tavern']
        for xx in (tx-5,tx-1,tx+3):
            self.set(xx,ty+8,tz if xx==tx-5 else tz-4,'lantern')

    def harbor(self):
        # Quay connects to the island, then two piers extend into the void.
        self.box(-42,142,35,42,143,38,'stone_bricks')
        self.box(-42,144,35,42,144,38,'spruce_planks')
        for x in range(-42,43,7):
            self.column(x,37,132,144,'stripped_dark_oak_log')
            for y in range(134,143):
                # Corbel brackets tie the quay edge back into the rock.
                self.box(x,y,34,x,y,35+(y-134)//3,'stone_bricks')
        for cx in (-25,25):
            self.box(cx-3,143,38,cx+3,144,58,'spruce_planks')
            for zz in (40,47,55,58):
                for xx in (cx-3,cx+3):
                    self.column(xx,zz,133,146,'stripped_dark_oak_log')
                    self.set(xx,147,zz,'dark_oak_slab')
            for zz in range(39,59):
                for xx in (cx-3,cx+3):
                    # Only the east pier's actual two-wide gangway is open.
                    if not (cx==25 and xx==28 and zz in (56,57)):
                        self.set(xx,145,zz,'dark_oak_fence')
            for xx in range(cx-2,cx+3): self.set(xx,145,58,'dark_oak_fence')
        # Quay safety rail, leaving both loading mouths open.
        for xx in range(-42,43):
            if not (22<=abs(xx)<=28): self.set(xx,145,38,'dark_oak_fence')
        # Close the exposed short ends of the quay as well as its seaward edge.
        for xx in (-42,42):
            for zz in range(35,39): self.set(xx,145,zz,'dark_oak_fence')

    def tower(self):
        # Asymmetric watchtower beside guild hall, tapered stone base + timber lookout.
        cx,cz,y=-15,-36,156
        for yy in range(y-5,y+15):
            r=4 if yy<y+2 else 3
            for dx in range(-r,r+1):
                for dz in range(-r,r+1):
                    if abs(dx)==r or abs(dz)==r or yy in (y+1,y+10):
                        self.set(cx+dx,yy,cz+dz,'stone_bricks' if yy<y+10 else 'spruce_planks')
        # Internal supported stair spiral is intentionally replaced by a usable ladder shaft.
        self.column(cx,cz+2,y+2,y+12,'ladder[facing=north]')
        self.box(cx+1,y+1,cz+3,cx+2,y+3,cz+4,'air')
        self.box(cx+1,y,cz+3,cx+2,y,cz+4,'stone_bricks')
        self.set(cx,y+10,cz+2,'ladder[facing=north]')
        # A two-wide stair approach reaches the raised door; formerly a 4-block ledge.
        for i in range(7):
            zz=-25-i; top=153+i//2
            for xx in (-14,-13):
                self.column(xx,zz,self.heights[xx,zz],top-1,'stone_bricks')
                self.set(xx,top,zz,'stone_brick_stairs[facing=north]')
                self.box(xx,top+1,zz,xx,top+3,zz,'air')
        # An interior half-step provides headroom between the door and ladder shaft.
        for yy in range(y+11,y+14):
            for xx in (cx-3,cx+3):
                for zz in range(cz-1,cz+2): self.set(xx,yy,zz,'glass_pane')
        for i in range(5):
            r=4-i
            self.box(cx-r,y+15+i,cz-r,cx+r,y+15+i,cz+r,'dark_oak_planks')
        self.column(cx,cz,y+20,y+23,'spruce_fence')
        self.box(cx+1,y+22,cz,cx+3,y+23,cz,'cyan_wool')

    def public_spaces(self):
        # Recompose the whole plaza-to-market connection, not just its centre line.
        # Six paired stair/tread courses, with broad level upper/lower approaches.
        for z in range(3,28):
            floor=150 if z<=13 else 150-(z-12)//2 if z<=24 else 144
            step=z in (13,15,17,19,21,23)
            for x in range(-6,7):
                ground=self.heights[x,z]
                self.column(x,z,min(ground,floor)-2,floor,'stone_bricks')
                self.box(x,floor+1,z,x,155,z,'air')
                if abs(x)<=3:
                    block='stone_brick_stairs[facing=north]' if step else 'polished_andesite' if z in (12,24,25,26,27) else 'stone_bricks'
                    self.set(x,floor,z,block)
                elif abs(x)==4: self.set(x,floor,z,'andesite')
            if 10<=z<=24 and z not in (17,18):
                for x in (-5,5): self.set(x,floor+1,z,'stone_brick_wall')
        for z,floor in ((5,150),(12,150),(24,144)):
            for x in (-5,5):
                self.column(x,z,floor+1,floor+2,'chiseled_stone_bricks')
                self.set(x,floor+3,z,'lantern')
        # Two cut-in side courts at the intermediate landing, with retained uphill soil.
        for side in (-1,1):
            for u in range(7,19):
                x=side*u
                for z in range(12,20):
                    self.column(x,z,min(self.heights[x,z],147)-2,147,'stone_bricks')
                    self.box(x,148,z,x,155,z,'air')
                    if u not in (7,18) and z not in (12,19): self.set(x,147,z,'andesite')
                    if z==12:
                        self.column(x,z,148,150,'stone_bricks')
                        self.set(x,151,z,'stone_brick_wall')
                    elif z==19 or u==18 or (u==7 and z not in (17,18)):
                        self.set(x,148,z,'stone_brick_wall')
            for z in (17,18):
                self.set(side*6,147,z,'stone_bricks')
                self.box(side*6,148,z,side*6,151,z,'air')
        # West court: an open slatted pergola, not another enclosed house.
        for x in (-17,-9):
            for z in (13,16): self.column(x,z,148,151,'stripped_spruce_log')
        for z in (13,16): self.box(-17,152,z,-9,152,z,'spruce_log[axis=x]')
        for x in (-17,-15,-13,-11,-9): self.box(x,153,12,x,153,17,'spruce_slab')
        for x in (-16,-15,-14): self.set(x,148,14,'spruce_stairs[facing=south]')
        self.set(-11,148,14,'spruce_fence'); self.set(-11,149,14,'spruce_pressure_plate')
        self.pendant(-13,151,13,152)
        for x in (-16,-9):
            self.set(x,148,18,'chiseled_stone_bricks'); self.set(x,149,18,'potted_fern')
        # East court: board/map desk and a compact, separate cargo bay.
        for x in (10,15): self.column(x,13,148,151,'stripped_dark_oak_log')
        self.box(10,152,13,15,152,13,'dark_oak_slab')
        self.box(11,149,13,14,150,13,'dark_oak_planks')
        self.set(11,150,13,'white_wool'); self.set(13,150,13,'cyan_wool')
        self.set(12,148,14,'cartography_table')
        self.set(14,148,14,'lectern[facing=south]')
        for x in (9,10,11): self.set(x,148,18,'spruce_stairs[facing=north]')
        for x,z in ((16,16),(17,16),(17,17)):
            self.set(x,148,z,'barrel')
        self.set(17,149,16,'barrel')
        for x in (16,17):
            self.set(x,148,14,'chiseled_stone_bricks')
            self.set(x,149,14,'potted_fern')
        self.set(12,151,13,'lantern')

    def tavern_hearth(self):
        # A masonry-lined, genuinely hollow flue replaces the old solid stack.
        # Finish after room partitions so no furniture can cut through its shell.
        self.box(-33,150,-14,-29,150,-11,'bricks')
        self.box(-33,151,-14,-31,167,-12,'bricks')
        self.box(-32,152,-13,-32,168,-13,'air')
        # Signal-fire substrate gives the lower campfire a taller smoke column.
        # Actual particles and their distance still need an in-game check.
        self.set(-32,150,-13,'hay_block[axis=y]')
        self.set(-32,151,-13,'campfire[lit=true,signal_fire=true,facing=east]')
        # East-facing mouth with a low grate, a brick lintel and hearth apron.
        self.box(-31,151,-13,-31,152,-13,'air')
        self.set(-31,151,-13,'iron_bars')
        self.column(-32,-11,151,152,'bricks')
        for x in (-33,-31):
            for z in (-14,-12): self.set(x,168,z,'brick_slab')

    def pendant(self,x,y,z,ceiling):
        self.column(x,z,y+1,ceiling-1,'iron_chain[axis=y]')
        self.set(x,y,z,'lantern[hanging=true]')

    def interior_lighting(self):
        # Real beams span between the smithy's existing side walls.
        for z in (-8,-1):
            self.box(18,156,z,34,156,z,'spruce_log[axis=x]')
            self.pendant(26,153,z,156)
        # Overhead rather than a lamp obstructing the warehouse loading aisle.
        self.box(-35,149,29,-19,149,29,'spruce_log[axis=x]')
        self.pendant(-27,147,29,149)
        self.pendant(-15,169,-36,171)
        self.pendant(-25,160,2,165)
        self.box(-35,161,-3,-17,161,-3,'spruce_log[axis=x]')
        self.pendant(-20,159,-3,161)
        # West hearth mantel balances the bar's lighting.
        self.set(-32,153,-11,'lantern')

    def lamp(self,x,y,z):
        self.column(x,z,y+1,y+4,'spruce_fence')
        self.set(x,y+5,z,'lantern')

    def tree(self,x,z,h):
        if (x,z) not in self.heights: return
        y=self.heights[x,z]
        self.column(x,z,y+1,y+h,'spruce_log')
        for dx in range(-3,4):
            for dz in range(-3,4):
                for dy in range(-2,3):
                    if dx*dx+dz*dz+(dy*1.3)**2>12: continue
                    p=(x+dx,y+h+dy,z+dz)
                    if p not in self.world or self.world[p]=='air': self.set(*p,'oak_leaves[persistent=true]')
        # Visible buttress roots embedded at the base, not loose floating debris.
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            yy=self.heights.get((x+dx,z+dz),y)
            self.column(x+dx,z+dz,yy,y,'spruce_log')

    def decor_structure(self):
        # Dry stone monument at plaza center leaves streets on either side.
        self.box(-2,151,-2,2,151,2,'polished_andesite')
        self.box(-1,152,-1,1,153,1,'chiseled_stone_bricks')
        self.column(0,0,154,158,'copper_block')
        self.set(0,159,0,'lightning_rod')
        # Two fitted market stalls on the same working terrace as the street.
        # Floor replaces grass; decoration below cannot re-grow through planks.
        for cx,color in ((-12,'cyan'),(13,'orange')):
            cz=23; y=144
            for xx in range(cx-3,cx+4):
                for zz in range(cz-2,cz+3):
                    ground=self.heights[xx,zz]
                    self.column(xx,zz,min(ground,y-1),y-1,'stone_bricks')
                    self.set(xx,y,zz,'spruce_planks')
                    self.box(xx,y+1,zz,xx,y+4,zz,'air')
            for xx in (cx-3,cx+3):
                for zz in (cz-2,cz+2): self.column(xx,zz,y+1,y+3,'stripped_spruce_log')
            for zz in (cz-2,cz+2):
                self.box(cx-3,y+4,zz,cx+3,y+4,zz,'spruce_log[axis=x]')
            self.box(cx,y+4,cz-2,cx,y+4,cz+2,'spruce_log[axis=z]')
            # Overlapping cloth courses close the step between ridge and eaves.
            for dx in range(-3,4):
                cloth=f'{color}_wool' if dx%2 else 'white_wool'
                self.box(cx+dx,y+5,cz-2,cx+dx,y+5,cz+2,cloth)
                if abs(dx)<=1: self.box(cx+dx,y+6,cz-2,cx+dx,y+6,cz+2,cloth)
                if abs(dx)==3: self.box(cx+dx,y+4,cz-1,cx+dx,y+4,cz+1,cloth)
        # Benches along the promenade; all deliberately placed and supported.
        for x in (-10,10):
            for z in (-7,-6,-5): self.set(x,151,z,'spruce_stairs[facing=east]' if x<0 else 'spruce_stairs[facing=west]')

    def decor_fixtures(self):
        # Market stall cargo and dockside planters; deliberately placed.
        for cx,color in ((-12,'cyan'),(13,'orange')):
            cz=23; y=144
            for xx in range(cx-2,cx+3): self.set(xx,y+1,cz+1,'barrel[facing=north]')
            if color=='cyan': self.set(cx,y+1,cz+1,'cartography_table')
        for x,z in ((49,4),(-9,-29),(16,-30)):
            y=self.heights[x,z]
            self.set(x,y+1,z,'composter[level=8]')

    def decor_lights(self):
        # Market stall greenery, lamps, trees and groundcover.
        for cx,color in ((-12,'cyan'),(13,'orange')):
            cz=23; y=144
            self.set(cx,y+2,cz+1,'potted_fern')
            self.pendant(cx,y+3,cz-1,y+4)
        for x,z in ((-20,13),(20,13),(-39,26),(39,29),(-38,-19)):
            self.lamp(x,self.heights[x,z],z)
        for x,z,h in ((-45,-9,9),(-36,-28,10),(29,-30,8),(40,12,8),(-44,15,8),(18,-43,8)):
            self.tree(x,z,h)
        for x,z in ((49,4),(-9,-29),(16,-30)):
            y=self.heights[x,z]
            self.set(x,y+2,z,'flowering_azalea_leaves[persistent=true]')
        # Groundcover restricted to open terrain, with no building or road overwrites.
        for (x,z),y in sorted(self.heights.items()):
            if (x,z) in STREETS or radius(x,z)>.94: continue
            if any(max(abs(x-cx)-w/2,abs(z-cz)-d/2)<4 for cx,cz,w,d,_ in SITES.values()): continue
            if abs(x)<15 and abs(z)<16: continue
            if (x,y+1,z) in self.world and self.world[x,y+1,z]!='air': continue
            if self.world.get((x,y,z))!='grass_block': continue
            n=noise(x,999,z)%101
            if n<13: self.set(x,y+1,z,'short_grass')
            elif n==15: self.set(x,y+1,z,'dandelion')
            elif n==16: self.set(x,y+1,z,'poppy')
            elif n==18: self.set(x,y+1,z,'moss_carpet')

    def build(self):
        """Build the whole island as a tree of ordered layers (метод дерева).
        Stem layer A (terrain + house foundations) is committed first; every
        later branch layer is checked against all prior layers. A branch-over-
        branch overlap is a conflict: the new layer wins the cell and the prior
        branch's claim on it is reworked away (see Tree.commit)."""
        self.tree_revisions = []
        def layer(name, fn, is_trunk=False):
            revs = self.commit_layer(name, fn, is_trunk=is_trunk)
            self.tree_revisions.extend((name, *r) for r in revs)

        # --- Stem layer A: terrain (base) ---
        layer('A_terrain', self.terrain, is_trunk=True)
        self.stage = 2
        # --- Ground routes sit on the trunk ---
        layer('B_path', self.path)
        # --- Stem layer A per house: foundation/floor ---
        for key in ('tavern', 'smith', 'hall', 'store', 'kitchen'):
            layer(f'A_foundation/{key}', lambda k=key: self.house_foundation(k), is_trunk=True)
        # --- Ordered branch layers per house: structure, then glazing ---
        house_specs = {'tavern': ('white_terracotta', 'dark_oak', 10, True),
                       'smith': ('mud_bricks', 'spruce', 6, False),
                       'hall': ('calcite', 'dark_oak', 8, False),
                       'store': ('stripped_oak_wood', 'spruce', 5, False),
                       'kitchen': ('stone_bricks', 'spruce', 4, False)}
        for key, (wall, roof, height, loft) in house_specs.items():
            layer(f'B_structure/{key}',
                  lambda k=key, w=wall, r=roof, h=height, l=loft:
                  self.house_structure(k, w, r, h, l))
            layer(f'D_windows/{key}',
                  lambda k=key, w=wall, r=roof, h=height, l=loft:
                  self.house_windows(k, w, r, h, l))
        layer('C_architecture', self.architecture)
        layer('E_furnishings_fixtures', self.furnishings_fixtures)
        layer('E_furnishings_lights', self.furnishings_lights)
        layer('C_harbor', self.harbor)
        layer('C_tower', self.tower)
        from harbor_upper import build_structure as upper_struct, build_fixtures as upper_fix, build_lights as upper_lights
        layer('C_upper_structure', lambda: upper_struct(self))
        layer('E_upper_fixtures', lambda: upper_fix(self))
        layer('E_upper_lights', lambda: upper_lights(self))
        layer('C_public_spaces', self.public_spaces)
        layer('C_tavern_hearth', self.tavern_hearth)
        layer('E_interior_lighting', self.interior_lighting)
        from harbor_cargo import build_terrain as cargo_t, build_structure as cargo_s, build_fixtures as cargo_f, build_lights as cargo_l
        layer('C_cargo_terrain', lambda: cargo_t(self))
        layer('C_cargo_structure', lambda: cargo_s(self))
        layer('E_cargo_fixtures', lambda: cargo_f(self))
        layer('E_cargo_lights', lambda: cargo_l(self))
        from harbor_skiff import build_structure as skiff_s, build_fixtures as skiff_f, build_lights as skiff_l
        layer('C_skiff_structure', lambda: skiff_s(self))
        layer('E_skiff_fixtures', lambda: skiff_f(self))
        layer('E_skiff_lights', lambda: skiff_l(self))
        from harbor_gate import build_structure as gate_s, build_fixtures as gate_f, build_lights as gate_l
        layer('C_gate_structure', lambda: gate_s(self))
        layer('E_gate_fixtures', lambda: gate_f(self))
        layer('E_gate_lights', lambda: gate_l(self))
        from harbor_tavern import build_structure as tavern_s, build_fixtures as tavern_f, build_lights as tavern_l
        layer('C_tavernext_structure', lambda: tavern_s(self))
        layer('E_tavernext_fixtures', lambda: tavern_f(self))
        layer('E_tavernext_lights', lambda: tavern_l(self))
        from harbor_hearths import build_structure as hearth_s, build_fixtures as hearth_f
        layer('C_hearths_structure', lambda: hearth_s(self))
        layer('E_hearths_fixtures', lambda: hearth_f(self))
        from harbor_watchtower import build_structure as wt_s, build_fixtures as wt_f, build_windows as wt_w, build_lights as wt_l
        layer('C_watchtower_structure', lambda: wt_s(self))
        layer('E_watchtower_fixtures', lambda: wt_f(self))
        layer('D_watchtower_windows', lambda: wt_w(self))
        layer('E_watchtower_lights', lambda: wt_l(self))
        from harbor_guild import build_structure as guild_s, build_fixtures as guild_f, build_lights as guild_l
        layer('C_guild_structure', lambda: guild_s(self))
        layer('E_guild_fixtures', lambda: guild_f(self))
        layer('E_guild_lights', lambda: guild_l(self))
        from harbor_warehouse import build_structure as wh_s, build_fixtures as wh_f, build_lights as wh_l
        layer('C_warehouse_structure', lambda: wh_s(self))
        layer('E_warehouse_fixtures', lambda: wh_f(self))
        layer('E_warehouse_lights', lambda: wh_l(self))
        from harbor_taproom import build_structure as tr_s, build_fixtures as tr_f, build_lights as tr_l
        layer('C_taproom_structure', lambda: tr_s(self))
        layer('E_taproom_fixtures', lambda: tr_f(self))
        layer('E_taproom_lights', lambda: tr_l(self))
        self.snapshots[2] = dict(self.world)
        self.stage = 3
        layer('C_decor_structure', self.decor_structure)
        layer('E_decor_fixtures', self.decor_fixtures)
        layer('E_decor_lights', self.decor_lights)
        from harbor_facades import finish
        layer('D_facades', lambda: finish(self))
        layer('Z_fix_barrel_facing', self.fix_barrel_facing)
        layer('Z_fix_half_states', self.fix_half_block_states)
        self.snapshots[3] = dict(self.world)
        return self

    def tree_report(self):
        """Describe the layer tree: each committed branch, its cell count, and
        the branch-over-branch conflicts that forced a prior-layer rework."""
        t=self.build_tree
        branches=[]
        for name,cells,revisions,is_trunk in t.branches:
            branches.append({'branch':name,'trunk':is_trunk,'cells':len(cells),
                             'reworked_cells':len(revisions),
                             'conflicts_with':sorted({r[0] for r in revisions})})
        return {'method':'tree: stem layer A (terrain/foundations) then ordered '
                         'branch layers; each new layer checked against all prior '
                         'layers; branch-over-branch overlap reworks the prior '
                         'layer before insertion',
                'branch_count':len(branches),'trunk_layers':sum(1 for b in branches if b['trunk']),
                'total_reworked_cells':sum(b['reworked_cells'] for b in branches),
                'branches':branches}

    def fix_barrel_facing(self):
        """Barrels without facing default to north in-game; point each toward an
        open neighbour so none face straight into a wall/table."""
        openish = {'air','short_grass','dandelion','poppy','moss_carpet','ladder'}
        dirs = (('north',0,1),('south',0,-1),('east',1,0),('west',-1,0))
        for (x,y,z),b in list(self.world.items()):
            if base(b) != 'barrel' or 'facing=' in b:
                continue
            scores = {}
            for name,dx,dz in dirs:
                nb = base(self.world.get((x+dx,y,z+dz),'air'))
                if nb in openish: scores[name] = 2
                elif nb.endswith(('_stairs','_slab','_trapdoor','_leaves','_fence','_bars','pressure_plate')): scores[name] = 1
                else: scores[name] = 0
            if not scores:
                continue
            # Prefer an open direction; break ties by fixed dir order (N,S,E,W).
            best_score = max(scores.values())
            best = next(n for n,_,_ in dirs if scores[n] == best_score)
            self.world[(x,y,z)] = 'barrel[facing=%s]' % best

    def fix_half_block_states(self):
        """Set explicit half-block position (slab type=top/bottom, trapdoor
        half=top/bottom) so no block relies on a registry default.

        Slabs: a floor/walkable surface is type=bottom (solid below, air above);
        a ceiling/roof underside is type=top (air below, solid/beam above). For
        awning/roof skins with air on both sides, the lower layer (slab above)
        is the underside -> top, the upper layer (slab below) is the surface ->
        bottom.
        Trapdoors: in a two-high opening the lower cell (trapdoor above) is
        half=bottom, the upper (trapdoor below) is half=top."""
        w = self.world
        for (x,y,z),b in list(w.items()):
            name = base(b)
            if name.endswith('_slab') and 'type=' not in b:
                above = w.get((x,y+1,z),'air')
                below = w.get((x,y-1,z),'air')
                if full_cube(below) and not full_cube(above):
                    t = 'bottom'
                elif full_cube(above) and not full_cube(below):
                    t = 'top'
                elif full_cube(above) and full_cube(below):
                    t = 'bottom'
                else:
                    # air on both sides: awning/roof skin layer
                    if base(above).endswith('_slab'):
                        t = 'top'        # underside, slab layer above
                    elif base(below).endswith('_slab'):
                        t = 'bottom'     # surface, slab layer below
                    else:
                        u2 = w.get((x,y+2,z),'air'); d2 = w.get((x,y-2,z),'air')
                        t = 'top' if full_cube(u2) else 'bottom'
                w[(x,y,z)] = f'{b}[type={t}]'
            elif name.endswith('_trapdoor') and 'half=' not in b:
                above = w.get((x,y+1,z),'air')
                below = w.get((x,y-1,z),'air')
                if base(above).endswith('_trapdoor'):
                    h = 'bottom'   # lower cell of a two-high opening
                elif base(below).endswith('_trapdoor'):
                    h = 'top'      # upper cell
                else:
                    h = 'bottom'
                head, rest = b.split('[',1)
                props = rest.rstrip(']').split(',')
                props.append(f'half={h}')
                w[(x,y,z)] = f'{head}[{",".join(props)}]'


def commands_for(changes):
    """Lossless compression: horizontal contiguous x runs with identical block states."""
    rows={}
    for (x,y,z),b in changes.items(): rows.setdefault((y,z,b),[]).append(x)
    result=[]
    for (y,z,b),xs in sorted(rows.items(),key=lambda item: (2 if item[0][2]=='lantern[hanging=true]' else 1 if item[0][2].startswith('ladder[') else 0,item[0])):
        xs.sort(); first=last=xs[0]
        def emit(a,c):
            ox,oz=ORIGIN
            if a==c: return (f'setblock {a+ox} {y} {z+oz} minecraft:{b}',1)
            return (f'fill {a+ox} {y} {z+oz} {c+ox} {y} {z+oz} minecraft:{b}',c-a+1)
        for x in xs[1:]:
            if x==last+1: last=x
            else: result.append(emit(first,last)); first=last=x
        result.append(emit(first,last))
    return result


def batches(commands):
    batch=[]; cost=0
    for cmd,n in commands:
        if n>BATCH_BLOCKS: raise ValueError('command exceeds batch block budget')
        if batch and (len(batch)>=BATCH_COMMANDS or cost+n>BATCH_BLOCKS):
            yield batch; batch=[]; cost=0
        batch.append(cmd); cost+=n
    if batch: yield batch


def base(block):
    return block.split('[',1)[0]


def full_cube(block):
    """Full cubes from this prototype's palette (not a global Minecraft registry)."""
    name=base(block)
    return (name.endswith(('_planks','_log','_wood','_wool','_terracotta')) or name in {
        'stone','stone_bricks','mossy_stone_bricks','mossy_cobblestone','andesite',
        'polished_andesite','tuff','dirt','grass_block','bricks','mud_bricks','calcite',
        'chiseled_stone_bricks','copper_block','polished_deepslate','smooth_stone',
        'barrel','blast_furnace','furnace','smoker','bookshelf','crafting_table',
        'smithing_table','cartography_table','hay_block'})


def full_top(block):
    name=base(block)
    if name.endswith('_slab'): return 'type=top' in block or 'type=double' in block
    if name.endswith('_stairs'): return 'half=top' in block
    return full_cube(block)


def full_bottom(block):
    name=base(block)
    if name.endswith('_slab'): return 'type=top' not in block or 'type=double' in block
    if name.endswith('_stairs'): return 'half=top' not in block
    return full_cube(block)


def support_problem(world,pos,block):
    x,y,z=pos; name=base(block); below=world.get((x,y-1,z),'air')
    if name=='lantern' and 'hanging=true' in block:
        above=world.get((x,y+1,z),'air')
        if not (full_bottom(above) or base(above) in {'iron_chain','spruce_fence','dark_oak_fence'}):
            return f'hanging support {pos}: {above}'
        return None
    if name=='ladder':
        dx,dz=next(((dx,dz) for face,dx,dz in (('north',0,1),('south',0,-1),('east',-1,0),('west',1,0))
                    if f'facing={face}' in block),(0,1))
        if not full_cube(world.get((x+dx,y,z+dz),'air')): return f'ladder backing {pos}'
    if name in {'short_grass','dandelion','poppy','flowering_azalea'}:
        if base(below) not in {'grass_block','dirt','coarse_dirt','podzol','rooted_dirt','moss_block','clay'}:
            return f'plant substrate {pos}: {block} on {below}'
    need_floor={'lantern','campfire','potted_fern','short_grass','dandelion','poppy',
                'moss_carpet','spruce_pressure_plate','lightning_rod','grindstone',
                'sand','gravel','anvil'}
    if name in need_floor or name.endswith('concrete_powder'):
        # Fence centers support the standing lanterns and pressure-plate tables used here.
        center=name in {'lantern','spruce_pressure_plate'} and base(below).endswith(('_fence','_wall'))
        if not (full_top(below) or center): return f'floor support {pos}: {block} on {below}'
    return None


PASSABLE={'air','short_grass','poppy','dandelion','moss_carpet','ladder','spruce_pressure_plate','lightning_rod'}
LANDMARKS={
    'tavern':(-26,151,-1), 'kitchen':(-39,151,0), 'smith':(26,151,0),
    'guild':(3,157,-28), 'warehouse':(-27,145,32), 'loft':(-20,157,-14),
    'west_pier':(-25,145,57), 'east_pier':(25,145,57), 'gate':(54,151,-14),
    'skiff':(34,145,58), 'plaza':(6,151,0), 'balcony':(-26,157,3),
    'watchtower':(-15,167,-36),
    'promenade':(0,145,26), 'pergola':(-12,148,17), 'port_board':(12,148,16),
    'guild_court':(3,157,-24), 'tower_link':(-14,154,-22),
    'cargo_aisle':(-12,145,33), 'crane_station':(10,145,30),
    'guard_lodge':(46,151,-20), 'east_gallery':(45,151,0),
    'kitchen_court':(-40,149,10), 'balcony_seating':(-30,157,3),
    'skiff_bow':(35,145,52), 'skiff_helm':(35,146,63),
}


def reachable_feet(h):
    """Approximate two-block clearance with stairs and climbable ladders."""
    world=h.world
    def free(x,y,z): return base(world.get((x,y,z),'air')) in PASSABLE
    def ladder(x,y,z): return base(world.get((x,y,z),'air'))=='ladder'
    def clear(p):
        x,y,z=p
        return free(x,y,z) and free(x,y+1,z)
    def floor(x,y,z):
        b=base(world.get((x,y-1,z),'air'))
        return b not in PASSABLE and not b.endswith(('_fence','_wall')) and b not in {'lantern','potted_fern','campfire'}
    start=(0,145,36)
    if not (clear(start) and floor(*start)): return set()
    seen={start}; queue=deque([start])
    while queue:
        x,y,z=queue.popleft()
        climbing=ladder(x,y,z) or ladder(x,y+1,z)
        candidates=[]
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            for dy in (-1,0,1):
                p=x+dx,y+dy,z+dz
                if dy==1 and not free(x,y+2,z): continue
                if floor(*p) or ladder(*p) or ladder(p[0],p[1]+1,p[2]): candidates.append(p)
        if climbing:
            for dy in (-1,1):
                p=x,y+dy,z
                if floor(*p) or ladder(*p) or ladder(p[0],p[1]+1,p[2]): candidates.append(p)
        for p in candidates:
            if p not in seen and clear(p): seen.add(p); queue.append(p)
    return seen


def validate(h):
    problems=[]
    xmin,xmax,ymin,ymax,zmin,zmax=BOUNDS
    solid={p:b for p,b in h.world.items() if b!='air'}
    for (x,y,z),b in solid.items():
        if not (xmin<=x<=xmax and ymin<=y<=ymax and zmin<=z<=zmax): problems.append(f'out of bounds {(x,y,z)}')
        problem=support_problem(h.world,(x,y,z),b)
        if problem: problems.append(problem)
    # Whole solid geometry must be connected to the continuous rock mass, not detached islands.
    seen=set(); start=next(iter(solid)); queue=deque([start]); seen.add(start)
    while queue:
        x,y,z=queue.popleft()
        for p in ((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)):
            if p in solid and p not in seen: seen.add(p); queue.append(p)
    detached=set(solid)-seen
    if detached: problems.append(f'{len(detached)} disconnected voxels; examples: {sorted(detached)[:10]}')
    reachable=reachable_feet(h)
    for name,pos in LANDMARKS.items():
        if pos not in reachable: problems.append(f'unreachable landmark {name} {pos}')
    return problems


def write_pack(h):
    fn=PACK/'data/harbor/function'; fn.mkdir(parents=True,exist_ok=True)
    # Remove only our generated batch files so a smaller build leaves no stale functions.
    for stale in (fn/'build').glob('b*.mcfunction'): stale.unlink()
    def write(name,lines):
        p=fn/f'{name}.mcfunction'; p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text('\n'.join(lines)+'\n')
    meta={'pack':{'description':'Harbor 0.18 — Northwind / ручной запуск',
                  'min_format':[121,0],'max_format':[121,0]}}
    (PACK/'pack.mcmeta').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    tags=PACK/'data/minecraft/tags/function'; tags.mkdir(parents=True,exist_ok=True)
    for tag in ('load','tick'): (tags/f'{tag}.json').write_text(json.dumps({'values':[f'harbor:{tag}']})+'\n')
    def tell(text): return 'tellraw @a '+json.dumps({'text':'[Порт] '+text,'color':'gold'},ensure_ascii=False)
    write('load',['scoreboard objectives add harbor_job dummy',
                  'scoreboard players add #active harbor_job 0',
                  'scoreboard players add #running harbor_job 0',
                  'scoreboard players add #done harbor_job 0',
                  'scoreboard players add #idx harbor_job 0','scoreboard players add #phase harbor_job 0',
                  'scoreboard players add #total harbor_job 0',
                  f'execute if score #active harbor_job matches 1 unless score #build_version harbor_job matches {BUILD_VERSION} run function harbor:incompatible',
                  tell('Порт 0.18 загружен. Сам не строится. /function harbor:start')])
    write('incompatible',['scoreboard players set #running harbor_job 0',
                          tell('Задание другой версии остановлено. /function harbor:cancel, затем /function harbor:start. Продолжать старые порции нельзя.')])
    write('start',['execute unless score #active harbor_job matches 1 unless score #done harbor_job matches 1 run function harbor:begin',
                   'execute if score #active harbor_job matches 1 if score #running harbor_job matches 0 run function harbor:resume',
                   'execute if score #done harbor_job matches 1 unless score #active harbor_job matches 1 run '+tell('Остров уже построен. Повторный start ничего не стирает. Для ПОЛНОЙ перестройки: /function harbor:rebuild')])
    write('rebuild',['execute if score #active harbor_job matches 1 run '+tell('Сначала /function harbor:cancel. Перестройка сотрёт рабочую область.'),
                     'execute unless score #active harbor_job matches 1 run function harbor:begin'])
    xmin,xmax,ymin,ymax,zmin,zmax=BOUNDS; ox,oz=ORIGIN
    chunks=[(x*16,z*16) for x in range((xmin+ox)//16,(xmax+ox)//16+1) for z in range((zmin+oz)//16,(zmax+oz)//16+1)]
    acquire=[]; release=[]; ready=['scoreboard players set #ready harbor_job 1']
    for i,(x,z) in enumerate(chunks):
        acquire.extend([f'scoreboard players set #owned{i} harbor_job 0',
                        f'execute store success score #chunk{i} harbor_job run forceload query {x} {z}',
                        f'execute if score #chunk{i} harbor_job matches 0 store success score #owned{i} harbor_job run forceload add {x} {z}',
                        f'execute if score #chunk{i} harbor_job matches 0 unless score #owned{i} harbor_job matches 1 run scoreboard players set #tickets harbor_job 0'])
        release.extend([f'execute if score #build_version harbor_job matches 2.. if score #owned{i} harbor_job matches 1 run forceload remove {x} {z}',
                        # Version 0.1 did not record owned markers; preserve its old query result.
                        f'execute unless score #build_version harbor_job matches 2.. if score #chunk{i} harbor_job matches 0 run forceload remove {x} {z}'])
        ready.append(f'execute unless loaded {x} 144 {z} run scoreboard players set #ready harbor_job 0')
    # Acquiring a ticket is not proof that a chunk is ready for block commands.
    write('acquire',['execute in minecraft:overworld run '+line for line in acquire])
    write('release',['execute in minecraft:overworld run '+line for line in release])
    write('check_ready',['execute in minecraft:overworld run '+line for line in ready])
    begin=['scoreboard players set #active harbor_job 1','scoreboard players set #running harbor_job 0',
           f'scoreboard players set #build_version harbor_job {BUILD_VERSION}',
           'scoreboard players set #idx harbor_job 0','scoreboard players set #phase harbor_job 0',
           'scoreboard players set #done harbor_job 0','scoreboard players set #wait harbor_job 0',
           'scoreboard players set #clock harbor_job -40','scoreboard players set #tickets harbor_job 1']
    write('armed',['scoreboard players set #running harbor_job 1',
                   tell('Жду готовности чанков. Область X=932..1068, Z=942..1066, Y=92..188 будет ЗАМЕНЕНА.')])
    write('failed',['function harbor:release','scoreboard players set #active harbor_job 0',
                    'scoreboard players set #running harbor_job 0',
                    tell('Не удалось принудительно загрузить все чанки. Стройка НЕ началась. Проверь лимит forceload; повтори /function harbor:start.')])
    write('pause',['execute if score #active harbor_job matches 1 run scoreboard players set #running harbor_job 0',
                   tell('Пауза. Добавленные чанки остаются загружены до завершения или /function harbor:cancel.')])
    write('resume',[f'execute if score #active harbor_job matches 1 if score #build_version harbor_job matches {BUILD_VERSION} run function harbor:continue',
                    f'execute if score #active harbor_job matches 1 unless score #build_version harbor_job matches {BUILD_VERSION} run function harbor:incompatible'])
    write('continue',['scoreboard players set #wait harbor_job 0','scoreboard players set #clock harbor_job 0',
                      'scoreboard players set #running harbor_job 1',tell('Продолжаю с проверкой чанков.')])
    write('cancel',['execute if score #active harbor_job matches 1 run function harbor:abort'])
    write('abort',['scoreboard players set #running harbor_job 0','function harbor:release',
                    'scoreboard players set #active harbor_job 0','scoreboard players set #done harbor_job 0',
                    tell('Отменено. Изменённые блоки не восстановлены.')])
    write('finish',['scoreboard players set #running harbor_job 0','function harbor:release',
                    'scoreboard players set #active harbor_job 0','scoreboard players set #done harbor_job 1',
                    tell('Порт 0.18 готов. /function harbor:visit')])
    write('visit',['execute if score #done harbor_job matches 1 unless score #active harbor_job matches 1 in minecraft:overworld run tp @s 1006 152 1000',
                   'execute unless score #done harbor_job matches 1 run tellraw @s {"text":"[Порт] Сначала дождись завершения стройки. /function harbor:status","color":"yellow"}'])
    status={'text':'[Порт] ','color':'gold','extra':[]}
    for label,score in (('активно: ','#active'),(' | работает: ','#running'),(' | этап: ','#phase'),(' | порция: ','#idx'),(' / ','#total'),(' | готово: ','#done')):
        status['extra'].extend([{'text':label},{'score':{'name':score,'objective':'harbor_job'}}])
    write('status',['tellraw @s '+json.dumps(status,ensure_ascii=False)])
    clear=[]
    for x in range(xmin,xmax+1):
        for y in range(ymin,ymax+1,40):
            end=min(ymax,y+39)
            clear.append((f'fill {x+ox} {y} {zmin+oz} {x+ox} {end} {zmax+oz} minecraft:air',(end-y+1)*(zmax-zmin+1)))
    phases=[('1/3: очистка области и каменный рельеф',clear+commands_for(h.snapshots[1]))]
    for stage,label in ((2,'2/3: улицы, здания, интерьеры и причалы'),(3,'3/3: рынок, освещение и озеленение')):
        prev=h.snapshots[stage-1]
        changes={p:b for p,b in h.snapshots[stage].items() if prev.get(p)!=b}
        phases.append((label,commands_for(changes)))
    leaves=[]; index=0; counts=[]
    for stage,(label,commands) in enumerate(phases,1):
        phase_batches=list(batches(commands)); counts.append(len(phase_batches))
        for j,lines in enumerate(phase_batches):
            if j==0: lines=[f'scoreboard players set #phase harbor_job {stage}',tell(label)]+lines
            write(f'build/b{index:04}',lines)
            leaves.append(f'execute if score #idx harbor_job matches {index} in minecraft:overworld run function harbor:build/b{index:04}')
            index+=1
    # Paged dispatch: ~50 score predicates instead of checking all 528 every time.
    dispatch=[]
    for stale in (fn/'dispatch').glob('p*.mcfunction'): stale.unlink()
    for i in range(0,index,DISPATCH_PAGE):
        name=f'dispatch/p{i//DISPATCH_PAGE:03}'
        write(name,leaves[i:i+DISPATCH_PAGE])
        dispatch.append(f'execute if score #idx harbor_job matches {i}..{min(index-1,i+DISPATCH_PAGE-1)} run function harbor:{name}')
    # Increment happens only after dispatch returns: no index cascade through the pages.
    dispatch+=['scoreboard players add #idx harbor_job 1',f'execute if score #idx harbor_job matches {index}.. run function harbor:finish']
    write('step',dispatch)
    write('begin',begin+[f'scoreboard players set #total harbor_job {index}','function harbor:acquire',
                        'execute if score #tickets harbor_job matches 1 run function harbor:armed',
                        'execute if score #tickets harbor_job matches 0 run function harbor:failed'])
    write('tick',[f'execute if score #active harbor_job matches 1 if score #build_version harbor_job matches {BUILD_VERSION} if score #running harbor_job matches 1 run scoreboard players add #clock harbor_job 1',
                  f'execute if score #active harbor_job matches 1 if score #build_version harbor_job matches {BUILD_VERSION} if score #running harbor_job matches 1 if score #clock harbor_job matches 4.. run function harbor:advance'])
    write('advance',['scoreboard players set #clock harbor_job 0','function harbor:check_ready',
                     'execute if score #ready harbor_job matches 0 run function harbor:wait',
                     'execute if score #ready harbor_job matches 1 run scoreboard players set #wait harbor_job 0',
                     'execute if score #ready harbor_job matches 1 in minecraft:overworld run function harbor:step'])
    write('wait',['scoreboard players add #wait harbor_job 4',
                  'execute if score #wait harbor_job matches 200.. run function harbor:timeout'])
    write('timeout',['scoreboard players set #running harbor_job 0',
                     tell('Чанки не готовы за 10 секунд ожидания. Пауза, прогресс сохранён. /function harbor:resume или /function harbor:cancel.')])
    archive=ROOT/'harbor_prototype.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(PACK.rglob('*')):
            if p.is_file():
                info=zipfile.ZipInfo(str(p.relative_to(PACK)), date_time=(2026,12,1,0,0,0))
                info.compress_type=zipfile.ZIP_DEFLATED
                info.external_attr=0o644 << 16
                z.writestr(info,p.read_bytes())
    return {'build_version':BUILD_VERSION, 'walkable_landmarks':len(LANDMARKS), 'solid_blocks':sum(b!='air' for b in h.world.values()),'batches':counts,
            'min_seconds_at_20tps':math.ceil(index*4/20)+2,'functions':len(list(fn.rglob('*.mcfunction'))),
            'zip_bytes':archive.stat().st_size}


def main():
    h=Harbor().build()
    problems=validate(h)
    if problems: raise SystemExit('\n'.join(problems))
    from harbor_lighting import audit
    lighting=audit(h)
    if lighting['unlit_cells']: raise SystemExit(f'Unlit interior cells in estimate: {lighting["unlit_cells"][:8]}')
    from harbor_access import audit as audit_access
    access=audit_access(h)
    if access['issues']: raise SystemExit('\n'.join(access['issues']))
    from harbor_interiors import audit as audit_interiors
    interiors=audit_interiors(h)
    if interiors['issues']: raise SystemExit('\n'.join(interiors['issues']))
    from harbor_workspaces import audit as audit_workspaces
    workspaces=audit_workspaces(h)
    if workspaces['issues']: raise SystemExit('\n'.join(workspaces['issues']))
    from harbor_public_spaces import audit as audit_public_spaces
    public_spaces=audit_public_spaces(h)
    if public_spaces['issues']: raise SystemExit('\n'.join(public_spaces['issues']))
    from harbor_upper import audit as audit_upper
    upper=audit_upper(h)
    if upper['issues']: raise SystemExit('\n'.join(upper['issues']))
    from harbor_cargo import audit as audit_cargo
    cargo=audit_cargo(h)
    if cargo['issues']: raise SystemExit('\n'.join(cargo['issues']))
    from harbor_gate import audit as audit_gate
    gate=audit_gate(h)
    if gate['issues']: raise SystemExit('\n'.join(gate['issues']))
    from harbor_tavern import audit as audit_tavern
    tavern=audit_tavern(h)
    if tavern['issues']: raise SystemExit('\n'.join(tavern['issues']))
    from harbor_skiff import audit as audit_skiff
    skiff=audit_skiff(h)
    if skiff['issues']: raise SystemExit('\n'.join(skiff['issues']))
    from harbor_facades import audit as audit_facades
    facades=audit_facades(h)
    if facades['issues']: raise SystemExit('\n'.join(facades['issues']))
    from harbor_hearths import audit as audit_hearths
    hearths=audit_hearths(h)
    if hearths["issues"]: raise SystemExit("\n".join(hearths["issues"]))
    from harbor_watchtower import audit as audit_watchtower
    watchtower=audit_watchtower(h)
    if watchtower["issues"]: raise SystemExit("\n".join(watchtower["issues"]))
    from harbor_guild import audit as audit_guild
    guild=audit_guild(h)
    if guild["issues"]: raise SystemExit("\n".join(guild["issues"]))
    from harbor_warehouse import audit as audit_warehouse
    warehouse=audit_warehouse(h)
    if warehouse["issues"]: raise SystemExit("\n".join(warehouse["issues"]))
    from harbor_taproom import audit as audit_taproom
    taproom=audit_taproom(h)
    if taproom["issues"]: raise SystemExit("\n".join(taproom["issues"]))
    stats=write_pack(h)
    report={'checks':'static only; no Minecraft runtime test','issues':problems,'tree':h.tree_report(),'lighting':lighting,'access':access,'interiors':interiors,'workspaces':workspaces,'public_spaces':public_spaces,'upper_precinct':upper,'cargo_yard':cargo,'east_gate':gate,'tavern_courts':tavern,'skiff':skiff,'facades':facades,'hearths':hearths,'watchtower':watchtower,'guild':guild,'warehouse':warehouse,'taproom':taproom,**stats}
    (ROOT/'harbor_validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__': main()
