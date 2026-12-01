"""Static prototype tests, NOT a replacement for Minecraft runtime loading."""
from collections import deque
import json
import hashlib
from pathlib import Path
import re
import unittest
import zipfile

from generate_harbor import (Harbor, PACK, ROOT, ORIGIN, BOUNDS, BATCH_BLOCKS,
                             BATCH_COMMANDS, BUILD_VERSION, DISPATCH_PAGE, LANDMARKS,
                             reachable_feet, support_problem, validate, write_pack)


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
                if line.startswith(('tellraw ', 'scoreboard ')): continue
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
                            self.assertIsNone(support_problem(world,(x,y,z),block))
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
        reachable=reachable_feet(self.h)
        for name,pos in LANDMARKS.items(): self.assertIn(pos,reachable,name)

    def test_attachment_regressions(self):
        for p in ((-22,153,-11),(-22,153,-6)):
            below=p[0],p[1]-1,p[2]
            self.assertEqual(self.h.world[below],'spruce_slab[type=bottom]')
            # The low counter cannot support a standing lamp at Y=153.
            # Its replacement hangs from the loft instead; preserve both checks.
            self.assertIsNotNone(support_problem(self.h.world,p,'lantern'))
            self.assertEqual(self.h.world[p],'lantern[hanging=true]')
            self.assertIsNone(support_problem(self.h.world,p,self.h.world[p]))
            broken=dict(self.h.world); broken[p[0],p[1]+1,p[2]]='air'
            self.assertIsNotNone(support_problem(broken,p,self.h.world[p]))
        for y in range(158,169): self.assertEqual(self.h.world[-15,y,-34],'ladder[facing=north]')
        broken=Harbor(); broken.world=dict(self.h.world)
        for x in (-14,-13):
            for z in (-33,-32): broken.world[x,156,z]='air'
        self.assertNotIn(LANDMARKS['watchtower'],reachable_feet(broken))

    def test_plants_and_leaf_decay_regression(self):
        for pos,block in self.h.world.items():
            if block.startswith(('oak_leaves[','flowering_azalea_leaves[')):
                self.assertIn('persistent=true',block)
        pos=(-38,152,0)
        broken=dict(self.h.world); broken[-38,151,0]='composter[level=8]'
        self.assertIsNotNone(support_problem(broken,pos,'flowering_azalea'))

    def test_archive_reproducible_bytes(self):
        archive=ROOT/'harbor_prototype.zip'
        before=hashlib.sha256(archive.read_bytes()).hexdigest()
        write_pack(self.h)
        self.assertEqual(before,hashlib.sha256(archive.read_bytes()).hexdigest())

    def test_dispatch_is_partitioned(self):
        pages=sorted((self.fn/'dispatch').glob('p*.mcfunction'))
        entries=[]
        for page in pages:
            lines=page.read_text().splitlines()
            self.assertLessEqual(len(lines),DISPATCH_PAGE)
            entries.extend(int(re.search(r'matches (\d+) ',line)[1]) for line in lines)
        self.assertEqual(entries,list(range(sum(self.stats['batches']))))

    def test_zip_and_preserved_chunk_tickets(self):
        expected={str(p.relative_to(PACK)):p.read_bytes() for p in PACK.rglob('*') if p.is_file()}
        archive=ROOT / 'harbor_prototype.zip'
        with zipfile.ZipFile(archive) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),set(expected))
            for name,data in expected.items(): self.assertEqual(z.read(name),data)
            self.assertIn('pack.mcmeta',z.namelist())
            self.assertFalse(any('/functions/' in n for n in z.namelist()))
        acquire=(self.fn/'acquire.mcfunction').read_text().splitlines()
        release=(self.fn/'release.mcfunction').read_text().splitlines()
        count=len(acquire)//4
        self.assertLessEqual(count,256)
        self.assertEqual(len(release),count*2)
        for i in range(count):
            self.assertIn(f'#owned{i} harbor_job matches 1',release[i*2])
            self.assertIn('unless score #build_version harbor_job matches 2..',release[i*2+1])
            self.assertIn(f'store success score #chunk{i}',acquire[i*4+1])
            self.assertIn('forceload query',acquire[i*4+1])
            self.assertIn(f'store success score #owned{i}',acquire[i*4+2])
            self.assertIn('forceload add',acquire[i*4+2])


if __name__=='__main__': unittest.main()
