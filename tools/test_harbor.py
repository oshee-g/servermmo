"""Static prototype tests, NOT a replacement for Minecraft runtime loading."""
from collections import deque
import json
from pathlib import Path
import re
import unittest
import zipfile

from generate_harbor import (Harbor, PACK, ROOT, ORIGIN, BOUNDS, BATCH_BLOCKS,
                             BATCH_COMMANDS, validate, write_pack)


class HarborTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = Harbor().build()
        cls.stats = write_pack(cls.h)
        cls.fn = PACK / 'data/harbor/function'

    def test_bounds_connectivity_and_support(self):
        self.assertEqual(validate(self.h), [])

    def test_reproducible_geometry(self):
        self.assertEqual(self.h.world, Harbor().build().world)

    def test_modern_metadata_and_tags(self):
        pack = json.loads((PACK / 'pack.mcmeta').read_text())['pack']
        self.assertEqual(pack['min_format'], [121, 0])
        self.assertEqual(pack['max_format'], [121, 0])
        for tag in ('load', 'tick'):
            self.assertEqual(json.loads((PACK / f'data/minecraft/tags/function/{tag}.json').read_text())['values'], [f'harbor:{tag}'])
        for path in self.fn.rglob('*.mcfunction'):
            for name in re.findall(r'\bfunction harbor:([a-z0-9_/]+)', path.read_text()):
                self.assertTrue((self.fn / f'{name}.mcfunction').is_file(), (path, name))
        self.assertNotIn('function harbor:start', (self.fn / 'load.mcfunction').read_text().replace('/function harbor:start',''))
        self.assertNotIn('players set', (self.fn / 'load.mcfunction').read_text())

    def test_batch_limits_and_replay(self):
        world = {}
        ox, oz = ORIGIN
        xmin,xmax,ymin,ymax,zmin,zmax = BOUNDS
        files = sorted((self.fn / 'build').glob('b*.mcfunction'))
        self.assertEqual(len(files), sum(self.stats['batches']))
        for path in files:
            count=cost=0
            for line in path.read_text().splitlines():
                if line.startswith('tellraw '): continue
                args=line.split()
                self.assertIn(args[0], ('setblock', 'fill'))
                count+=1
                x0,y0,z0=map(int,args[1:4])
                if args[0]=='fill': x1,y1,z1=map(int,args[4:7]); block=args[7]
                else: x1,y1,z1=x0,y0,z0; block=args[4]
                block=block.removeprefix('minecraft:')
                self.assertTrue(re.fullmatch(r'[a-z_]+(?:\[[a-z0-9_=,]+\])?',block),block)
                self.assertTrue(xmin<=x0-ox<=x1-ox<=xmax)
                self.assertTrue(zmin<=z0-oz<=z1-oz<=zmax)
                self.assertTrue(ymin<=y0<=y1<=ymax)
                cost+=(x1-x0+1)*(y1-y0+1)*(z1-z0+1)
                for x in range(x0-ox,x1-ox+1):
                    for y in range(y0,y1+1):
                        for z in range(z0-oz,z1-oz+1):
                            # A ladder placed before its wall would disappear in Minecraft.
                            if block.startswith('ladder['): self.assertNotEqual(world.get((x,y,z+1),'air'),'air')
                            if block=='air': world.pop((x,y,z),None)
                            else: world[x,y,z]=block
            self.assertLessEqual(count, BATCH_COMMANDS)
            self.assertLessEqual(cost, BATCH_BLOCKS)
        self.assertEqual(world, {p:b for p,b in self.h.world.items() if b!='air'})
        step=(self.fn / 'step.mcfunction').read_text().splitlines()
        self.assertEqual(sum('players add #idx' in line for line in step),1)
        self.assertTrue('players add #idx' in step[-2])
        for path in files: self.assertNotIn('players add #idx',path.read_text())

    def test_walkable_connections(self):
        # Conservative full-voxel player clearance; partial shapes are not simulated.
        nonblocking={'air','short_grass','poppy','dandelion','moss_carpet','ladder','spruce_pressure_plate','lightning_rod'}
        def free(x,y,z): return self.h.world.get((x,y,z),'air').split('[')[0] in nonblocking
        walk={p for p,b in self.h.world.items() if b.split('[')[0] not in nonblocking
              and free(p[0],p[1]+1,p[2]) and free(p[0],p[1]+2,p[2])}
        start=(0,144,36); seen={start}; queue=deque([start])
        self.assertIn(start,walk)
        while queue:
            x,y,z=queue.popleft()
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                for dy in (-1,0,1):
                    n=x+dx,y+dy,z+dz
                    if n in walk and n not in seen and (dy!=1 or free(x,y+3,z)):
                        seen.add(n); queue.append(n)
        for target in ((-26,150,-1),(-39,150,0),(26,150,0),(3,156,-28),
                       (-27,144,32),(-20,156,-14),(-25,144,57),(25,144,57),
                       (54,150,-14),(34,143,51),(6,150,0)):
            self.assertIn(target,seen,f'unreachable landmark: {target}')

    def test_zip_and_preserved_chunk_tickets(self):
        expected={str(p.relative_to(PACK)):p.read_bytes() for p in PACK.rglob('*') if p.is_file()}
        archive=ROOT / 'harbor_prototype.zip'
        with zipfile.ZipFile(archive) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),set(expected))
            for name,data in expected.items(): self.assertEqual(z.read(name),data)
            self.assertIn('pack.mcmeta',z.namelist())
            self.assertFalse(any('/functions/' in n for n in z.namelist()))
        # All chunks are queried before adding; release only removes newly added tickets.
        acquire=(self.fn/'acquire.mcfunction').read_text().splitlines()
        release=(self.fn/'release.mcfunction').read_text().splitlines()
        self.assertLessEqual(len(release),256)
        self.assertEqual(len(acquire),len(release)*2)
        for i,line in enumerate(release):
            self.assertIn(f'#chunk{i} harbor_job matches 0',line)
            self.assertIn(f'store success score #chunk{i}',acquire[i*2])
            self.assertIn('forceload query',acquire[i*2])


if __name__=='__main__': unittest.main()
