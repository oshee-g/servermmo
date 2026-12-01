#!/usr/bin/env python3
"""Optional preview from generated voxel data, not a Minecraft screenshot.
Install Pillow in a virtualenv to run. Geometry such as stairs/fences is simplified.
"""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont
from generate_harbor import Harbor, SITES

ROOT=Path(__file__).resolve().parents[1]
COLORS={
    'stone': '#777f88', 'andesite':'#929899', 'tuff':'#65736c', 'dirt':'#716050',
    'grass_block':'#6e9153','mossy_cobblestone':'#718365','mossy_stone_bricks':'#7c8977',
    'stone_brick_stairs':'#9d9f9b','stone_brick_slab':'#9d9f9b','stone_brick_wall':'#9d9f9b',
    'stripped_oak_log':'#b59b6d','stone_bricks':'#9d9f9b','polished_andesite':'#b7bab2','chiseled_stone_bricks':'#b0b4ac',
    'white_terracotta':'#e5d3b6','mud_bricks':'#9b8066','calcite':'#e9e2cb',
    'dark_oak_planks':'#493f37','dark_oak_stairs':'#493f37','dark_oak_slab':'#493f37',
    'spruce_planks':'#937553','spruce_slab':'#937553','spruce_stairs':'#937553',
    'spruce_log':'#5f4f3c','stripped_spruce_log':'#b2946b','stripped_dark_oak_log':'#665239',
    'stripped_oak_wood':'#b59b6d','glass_pane':'#91b5ae','bricks':'#b77961',
    'hay_block':'#c2a94e','iron_bars':'#7e9299','brick_slab':'#b77961','lantern':'#ffcc77','campfire':'#efac5f','copper_block':'#ba7e59',
    'black_wool':'#25272a','yellow_wool':'#d6b23f','grindstone':'#8b9390',
    'cyan_wool':'#468e9b','orange_wool':'#ce9452','white_wool':'#ece9d9','red_wool':'#b3564d',
    'oak_leaves':'#58805a','flowering_azalea':'#779d69','flowering_azalea_leaves':'#779d69','barrel':'#987549','bookshelf':'#9e9362',
    'smooth_stone':'#b6b7b0','blast_furnace':'#596368','furnace':'#757f84',
    'lectern':'#a08756','smoker':'#7f7061','smithing_table':'#746457','cartography_table':'#c6ad7a',
    'polished_deepslate':'#4d5962','iron_chain':'#7e9299','anvil':'#4d5962',
    'short_grass':'#6e9153','poppy':'#c47b62','dandelion':'#e4c86e','moss_carpet':'#719455',
}


def font(n):
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf'):
        if Path(path).exists(): return ImageFont.truetype(path,n)
    return ImageFont.load_default()


def color(block,factor=1):
    base=block.split('[')[0]
    value=COLORS.get(base, '#847660')
    return tuple(min(255,int(int(value[i:i+2],16)*factor)) for i in (1,3,5))


def render(voxels,path,title,subtitle,scale=8):
    solid={p:b for p,b in voxels.items() if b!='air'}
    def project(x,y,z): return ((x-z)*scale,(x+z)*scale*.5-(y-100)*scale)
    points=[project(*p) for p in solid]
    minx=min(p[0] for p in points)-scale*2; maxx=max(p[0] for p in points)+scale*2
    miny=min(p[1] for p in points)-scale*2; maxy=max(p[1] for p in points)+scale*2
    w=max(1500,round(maxx-minx+160)); height=round(maxy-miny+280)
    image=Image.new('RGB',(w,height),'#111f2d'); draw=ImageDraw.Draw(image)
    xoff=(w-(maxx-minx))/2-minx; yoff=155-miny
    def proj(p):
        x,y=project(*p); return (round(x+xoff),round(y+yoff))
    faces=[]
    for (x,y,z),b in solid.items():
        # East/south/top camera: face centroids determine painter order.
        if (x+1,y,z) not in solid:
            ps=[(x+1,y,z),(x+1,y,z+1),(x+1,y+1,z+1),(x+1,y+1,z)]
            faces.append((x+1+z+.5+(y+.5),ps,color(b,.71)))
        if (x,y,z+1) not in solid:
            ps=[(x,y,z+1),(x+1,y,z+1),(x+1,y+1,z+1),(x,y+1,z+1)]
            faces.append((x+.5+z+1+(y+.5),ps,color(b,.86)))
        if (x,y+1,z) not in solid:
            ps=[(x,y+1,z),(x+1,y+1,z),(x+1,y+1,z+1),(x,y+1,z+1)]
            faces.append((x+.5+z+.5+(y+1),ps,color(b,1.10)))
    for _,ps,col in sorted(faces,key=lambda f:f[0]): draw.polygon([proj(p) for p in ps],fill=col)
    draw.rectangle((0,0,w,112),fill='#111f2d')
    draw.text((52,24),title,font=font(31),fill='#f1e8d2')
    draw.text((53,72),subtitle,font=font(16),fill='#9eb5c2')
    draw.text((52,height-73),'VOXEL PREVIEW / not an in-game screenshot. Stairs, fences, panes and ladders shown as full blocks.',font=font(16),fill='#9eb5c2')
    draw.text((52,height-46),'Source: tools/generate_harbor.py  |  One prototype, no auto-build on reload',font=font(15),fill='#718b9c')
    image.save(path)


def plan(h):
    w,height,scale=1350,1410,8
    im=Image.new('RGB',(w,height),'#111f2d'); d=ImageDraw.Draw(im)
    def p(x,z): return 675+x*scale,640+z*scale
    for (x,z),y in h.heights.items():
        shade=round(75+(y-140)*4)
        xx,zz=p(x,z); d.rectangle((xx,zz,xx+scale,zz+scale),fill=(shade,shade+20,shade-10))
    from generate_harbor import STREETS
    for x,z in STREETS:
        xx,zz=p(x,z); d.rectangle((xx,zz,xx+scale,zz+scale),fill='#c4b59b')
    d.rectangle((*p(-6,3),*p(6,27)),fill='#b4b1a5',outline='#dac6a1',width=2)
    for z in (13,15,17,19,21,23):
        d.line((*p(-4,z),*p(4,z)),fill='#6c7379',width=3)
    for x0,x1 in ((-18,-7),(7,18)):
        d.rectangle((*p(x0,12),*p(x1,19)),fill='#929491',outline='#d1b882',width=2)
    d.rectangle((*p(-1,-26),*p(7,-3)),fill='#b4b1a5',outline='#dac6a1',width=2)
    d.rectangle((*p(-16,-16),*p(12,-13)),fill='#b4b1a5')
    d.rectangle((*p(-6,-26),*p(12,-22)),fill='#c2bdae',outline='#dac6a1',width=2)
    d.rectangle((*p(-16,-24),*p(-11,-17)),fill='#b4b1a5',outline='#dac6a1',width=2)
    for z in (-7,-9,-11,-17,-19,-21):
        d.line((*p(1,z),*p(5,z)),fill='#6c7379',width=3)
    labels={'tavern':'TAVERN / rooms + hearth','kitchen':'KITCHEN / connected wing','smith':'SMITH / forge + yard','hall':'GUILD / archives','store':'WAREHOUSE'}
    for key,(x,z,ww,dd,y) in SITES.items():
        d.rectangle((*p(x-ww/2,z-dd/2),*p(x+ww/2,z+dd/2)),fill='#765e4a',outline='#e3ceac',width=2)
        xx,zz=p(x,z); d.text((xx-ww*3.2,zz-5),key.upper(),font=font(14),fill='#ffffff')
    d.rectangle((*p(-18,29),*p(23,34)),fill='#929491',outline='#dac6a1',width=2)
    d.rectangle((*p(-32,34),*p(-23,36)),fill='#937553')
    for x0,z0,x1,z1 in ((-42,35,42,38),(-28,38,-22,58),(22,38,28,58),(43,-17,57,-11)):
        d.rectangle((*p(x0,z0),*p(x1,z1)),fill='#937553')
    d.rectangle((*p(12,-15),*p(43,-13)),fill='#b4b1a5',outline='#dac6a1',width=2)
    d.rectangle((*p(7,4),*p(47,8)),fill='#b4b1a5',outline='#dac6a1',width=2)
    d.rectangle((*p(43,-11),*p(47,8)),fill='#b4b1a5',outline='#dac6a1',width=2)
    d.rectangle((*p(43,-17),*p(57,-11)),fill='#b4b1a5',outline='#dac6a1',width=2)
    d.rectangle((*p(43,-23),*p(48,-18)),fill='#937553',outline='#dac6a1',width=2)
    d.line((*p(57,-17),*p(57,-11)),fill='#4d5962',width=4)
    d.rectangle((*p(-34,1),*p(-18,8)),fill='#b4b1a5',outline='#dac6a1',width=2)
    d.rectangle((*p(-45,5),*p(-35,11)),fill='#a4a49a',outline='#dac6a1',width=2)
    for z in (8,9): d.line((*p(-41,z),*p(-39,z)),fill='#6c7379',width=3)
    from harbor_skiff import half_width
    for z in range(50,66):
        half=half_width(z)
        d.rectangle((*p(35-half,z),*p(36+half,z+1)),fill='#937553',outline='#dac6a1',width=1)
    d.rectangle((*p(29,56),*p(33,58)),fill='#c6b28f')
    for x,z,label in ((-14,-49,'WATCHTOWER'),(-10,-1,'PLAZA'),(-13,21,'MARKET'),(8,32,'CRANE'),(28,62,'SKY DOCKS')):
        xx,zz=p(x,z); d.text((xx,zz),label,font=font(16),fill='#f8e4b4')
    d.text((55,30),'HARBOR / spatial plan',font=font(34),fill='#f1e8d2')
    d.text((55,86),'~130 x 115 blocks including piers. North is up. Coordinates are local to (1000, 1000).',font=font(17),fill='#9eb5c2')
    yy=1190
    for key,text in labels.items():
        d.text((55,yy),text,font=font(18),fill='#c2d0d5'); yy+=30
    im.save(ROOT/'harbor_plan.png')


def main():
    h=Harbor().build()
    render(h.world,ROOT/'harbor_overview.png','NORTHWIND HARBOR / prototype 0.18',
           'Three terraces / timber-framed tavern / guild hall / watchtower / workshop / working sky docks')
    # Front half and upper storey/roof removed to expose the actual tavern interior.
    cut={p:b for p,b in h.world.items() if -36<=p[0]<=-17 and -17<=p[2]<=1 and 149<=p[1]<=155
         and ((p[2]<0 and p[0]<-17) or p[1]<=150)}
    render(cut,ROOT/'harbor_tavern_cutaway.png','TAVERN / ground-floor cutaway',
           'Roof and upper storey removed for inspection. Bar, hearth, seating and staircase use the same voxel data.',scale=23)
    # A narrow, tall crop isolates the revised furniture from the surrounding room.
    from harbor_taproom import TABLES, SEATS, BAR, CAPS, STAIRS
    taproom_furniture=set(TABLES)|set(SEATS)|set(BAR)|set(CAPS)|set(STAIRS)
    taproom={p:b for p,b in h.world.items()
             if -31<=p[0]<=-17 and -13<=p[2]<=1 and 149<=p[1]<=156
             and (p in taproom_furniture
                  or (p[1] in (149,156) and (p[2] in (-12,-11,-6,-5,-2,-1,0) or p[0] in (-21,-19,-17))))}
    render(taproom,ROOT/'harbor_taproom_detail.png','TAVERN / low bar, seating and loft stair',
           'Bottom slabs join the barrels; benches back away from the tables; hanging lanterns and both stair lanes are modelled. Voxels, not a screenshot.',scale=31)
    section={p:b for p,b in h.world.items()
             if -34<=p[0]<=-29 and -15<=p[2]<=-10 and 149<=p[1]<=169
             and (p[0]<=-32 or p[1]<=152)}
    render(section,ROOT/'harbor_hearth_section.png','TAVERN / hollow chimney section',
           'East jacket cut away: lower signal fire, open vertical flue, brick shell and roof outlet. Not a game screenshot.',scale=24)
    from harbor_warehouse import PENDANTS as STORE_LIGHTS
    warehouse={p:b for p,b in h.world.items()
               if -35<=p[0]<=-19 and 24<=p[2]<=34 and 144<=p[1]<=148
               and (p[1]==144 or (p[0]<-19 and p[2]<34)) and p not in STORE_LIGHTS}
    render(warehouse,ROOT/'harbor_warehouse_detail.png','WAREHOUSE / framed stock bays and loading spine',
           'Roof, ceiling fittings, canopy and front/right walls cropped: six bays, two stock levels and clear receiving lanes. Simplified voxels, not a game screenshot.',scale=29)
    guild={p:b for p,b in h.world.items()
           if -6<=p[0]<=12 and -41<=p[2]<=-27 and 156<=p[1]<=159
           and (p[1]==156 or (p[0]<12 and p[2]<-27))}
    render(guild,ROOT/'harbor_guild_detail.png','GUILD / reception, map room and archive',
           'Roof, ceiling fittings and front/right walls cropped: flush floor inlay, map workstations, archive aisles and separate reception. Not a game screenshot.',scale=29)
    tower={p:b for p,b in h.world.items() if -20<=p[0]<=-10 and -41<=p[2]<=-24 and p[1]>=151}
    render(tower,ROOT/'harbor_watchtower_detail.png','WATCHTOWER / guarded approach and lookout',
           'Three exterior rises, protected ladder landing and observation windows. Terrain cropped. Simplified voxel preview, not a game screenshot.',scale=25)
    lower_tower={p:b for p,b in h.world.items()
                 if -19<=p[0]<=-11 and -40<=p[2]<=-25 and 153<=p[1]<=165
                 and (p[1]<=156 or (p[0]<-12 and p[2]<-33) or p[2]>=-32)}
    render(lower_tower,ROOT/'harbor_watchtower_lower.png','WATCHTOWER / guardroom cutaway',
           'Upper floor and front/right walls removed: threshold step, desk, bench and ladder base. Shapes simplified, not a game screenshot.',scale=30)
    gallery={p:b for p,b in h.world.items()
             if -18<=p[0]<=-12 and -39<=p[2]<=-33 and 166<=p[1]<=170
             and (p[1]==166 or (p[0]<-12 and p[2]<-33)) and not b.startswith('ladder')}
    render(gallery,ROOT/'harbor_watchtower_gallery.png','WATCHTOWER / ladder landing inspection',
           'Ladder omitted to expose floor opening; roof and front/right walls cut away. Side guards leave the north exit open. Not a game screenshot.',scale=36)
    forge_section={p:b for p,b in h.world.items()
                   if 19<=p[0]<=24 and -12<=p[2]<=-7 and 150<=p[1]<=166
                   and (p[0]<=22 or p[1]<=150)}
    render(forge_section,ROOT/'harbor_forge_section.png','FORGE / floor hearth and hollow stack',
           'East cheek cut away: open channel through roof, brick apron and separate furnaces. Simplified voxel section, not a game screenshot.',scale=34)
    kitchen={p:b for p,b in h.world.items()
             if -44<=p[0]<=-35 and -6<=p[2]<=4 and 150<=p[1]<=161
             and (p[1]==150 or (p[2]<4 and (p[1]<=153 or (p[0]<=-42 and p[2]>=0))
                                   and not (p[0]==-41 and 0<=p[2]<=2)))}
    render(kitchen,ROOT/'harbor_kitchen_cutaway.png','KITCHEN / hearth and reachable appliances',
           'Roof and east chimney cheek removed: cooking hearth, smoker, cauldron, prep counter and clear service aisles. Not a game screenshot.',scale=31)
    tavern_front={p:b for p,b in h.world.items() if -46<=p[0]<=-16 and -17<=p[2]<=11 and p[1]>=145}
    render(tavern_front,ROOT/'harbor_tavern_front.png','TAVERN / frontage and service court',
           'Clear main porch, balcony seating and stepped outdoor kitchen yard. Context cropped. Voxel preview, not a game screenshot.',scale=22)
    facades={p:b for p,b in h.world.items() if -46<=p[0]<=-16 and -3<=p[2]<=5 and 149<=p[1]<=160}
    render(facades,ROOT/'harbor_facade_detail.png','FACADES / solid window sills and external shutters',
           'Front wall slice; roofs and most interior blocks cropped. Shapes simplified, not an in-game screenshot.',scale=30)
    gate={p:b for p,b in h.world.items() if 32<=p[0]<=58 and -25<=p[2]<=8 and p[1]>=139}
    render(gate,ROOT/'harbor_gate_detail.png','EAST HARBOR / closed bridge gate',
           'Guard lodge, gallery around the workshop and sealed future exit. Approaches cropped. Voxel preview, not a game screenshot.',scale=23)
    cargo={p:b for p,b in h.world.items() if -37<=p[0]<=24 and 28<=p[2]<=39 and p[1]>=140}
    render(cargo,ROOT/'harbor_cargo_detail.png','LOWER HARBOR / cargo court',
           'Warehouse rear cropped away: cantilevered canopy, sorting bays, off-route crane and clear quay. Voxel preview.',scale=21)
    upper={p:b for p,b in h.world.items() if -21<=p[0]<=14 and -43<=p[2]<=-18 and p[1]>=148}
    render(upper,ROOT/'harbor_upper_detail.png','UPPER HARBOR / guild court',
           'Level portico court and arched tower link. Lower approaches outside crop. Voxel preview, not a game screenshot.',scale=21)
    civic={p:b for p,b in h.world.items() if -18<=p[0]<=18 and 10<=p[2]<=28 and 140<=p[1]<=154}
    render(civic,ROOT/'harbor_civic_detail.png','HARBOR / civic terraces',
           'Six-course stair, retained side courts, west pergola and east port board. Voxel preview, not a game screenshot.',scale=21)
    market={p:b for p,b in h.world.items() if -17<=p[0]<=18 and 19<=p[2]<=27 and p[1]>=142}
    render(market,ROOT/'harbor_market_detail.png','MARKET / framed stalls',
           'Level decks, raised canvas ridges, counters and clear service aisles. Voxel preview, not a game screenshot.',scale=23)
    smith={p:b for p,b in h.world.items() if 34<=p[0]<=44 and -12<=p[2]<=5 and 149<=p[1]<=153}
    render(smith,ROOT/'harbor_smith_cutaway.png','SMITH / working yard cutaway',
           'Roof and upper posts removed for inspection: intact stone bench, furnaces, anvil and workshop doorway.',scale=26)
    plan(h)
    skiff={p:b for p,b in h.world.items() if 22<=p[0]<=39 and 48<=p[2]<=66 and p[1]>=132}
    render(skiff,ROOT/'harbor_skiff_detail.png','SKIFF / level boarding and raised helm',
           'Shaped keel, hull rails, clear mast aisles and static helm display. Context cropped. Not an in-game screenshot.',scale=27)
    dock={p:b for p,b in h.world.items() if 20<=p[0]<=40 and 140<=p[1] and 38<=p[2]<=66}
    render(dock,ROOT/'harbor_dock_detail.png','EAST PIER / gangway inspection',
           'Two clear lanes, aligned pier opening and edge rails. Voxel geometry, not an in-game screenshot.',scale=22)


if __name__=='__main__': main()
