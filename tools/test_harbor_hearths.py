"""Regression mutations for replacement hearths and removed generic stacks."""
import unittest
from generate_harbor import Harbor, SITES, base, reachable_feet, support_problem
from harbor_hearths import (HEARTHS, FIXTURES, SERVICE, RECLAIMED, OLD_FIRES,
                            masonry, audit, build)


class HearthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_complete_contracts(self):
        report=audit(self.h)
        self.assertEqual(report['issues'],[])
        self.assertEqual(report['checked_hearths'],2)
        self.assertEqual(report['checked_masonry_cells'],240)
        self.assertEqual(report['checked_flue_cells'],74)
        self.assertEqual(report['checked_service_and_reclaimed_cells'],11)
        self.assertGreaterEqual(report['minimum_estimated_service_light'],1)

    def test_generic_house_no_longer_builds_solid_chimneys(self):
        for name,height in (('smith',6),('hall',8),('store',5),('kitchen',4)):
            h=Harbor(); h.house_foundation(name); h.house_structure(name,'stone_bricks','spruce',height)
            self.assertFalse(any(base(b) in {'bricks','brick_slab','campfire'} for b in h.world.values()),name)

    def test_fires_are_at_floor_level_and_old_rooftop_fires_are_gone(self):
        expected={(-32,151,-13)}
        for x,z,y,top in HEARTHS.values():
            expected.add((x,y+1,z))
            self.assertIsNone(support_problem(self.h.world,(x,y+1,z),self.h.world[x,y+1,z]))
        self.assertEqual({p for p,b in self.h.world.items() if base(b)=='campfire'},expected)
        self.assertTrue(all(base(self.h.world.get(p,'air'))!='campfire' for p in OLD_FIRES))

    def test_roof_furniture_or_cap_blocking_the_flue_is_detected(self):
        for name,(x,z,y,top) in HEARTHS.items():
            for yy,b in ((y+2,'furnace'),(y+8,'spruce_planks'),(top+1,'brick_slab'),(188,'stone')):
                with self.subTest(name=name,y=yy):
                    h=self.broken(); h.world[x,yy,z]=b
                    self.assertIn(f'{name} blocked flue {(x,yy,z)}',audit(h)['issues'])

    def test_wall_grate_and_floor_mutations_are_detected(self):
        for name,(x,z,y,top) in HEARTHS.items():
            for p in ((x-1,y+1,z),(x,y+1,z+1),(x,y,z),(x-1,top+1,z-1)):
                with self.subTest(name=name,p=p):
                    h=self.broken(); h.world[p]='air'
                    self.assertTrue(any('broken hearth masonry' in s for s in audit(h)['issues']))

    def test_fire_and_appliance_changes_are_detected(self):
        h=self.broken(); h.world[22,151,-10]='campfire[lit=false]'
        self.assertIn('forge missing lower hearth fire',audit(h)['issues'])
        h=self.broken(); h.world[-40,151,0]='bricks'
        self.assertTrue(any('changed appliance' in s for s in audit(h)['issues']))
        for p,b in FIXTURES.items(): self.assertEqual(self.h.world[p],b)

    def test_rooftop_bonfire_or_returned_obsolete_stack_is_detected(self):
        h=self.broken(); h.world[OLD_FIRES[0]]='campfire[lit=true]'
        self.assertTrue(any('unexpected rooftop' in s for s in audit(h)['issues']))
        for p in ((-3,160,-38),(-32,147,27)):
            h=self.broken(); h.world[p]='bricks'
            self.assertTrue(any('returned obsolete chimney' in s for s in audit(h)['issues']))

    def test_appliances_and_reclaimed_floors_remain_accessible(self):
        reachable=reachable_feet(self.h)
        for p in SERVICE+RECLAIMED: self.assertIn(p,reachable)
        h=self.broken(); h.world[SERVICE[0]]='barrel'
        self.assertTrue(any('blocked service or reclaimed floor' in s for s in audit(h)['issues']))
        h=self.broken(); x,y,z=RECLAIMED[0]; h.world[x,y-1,z]='air'
        self.assertTrue(any('blocked service or reclaimed floor' in s for s in audit(h)['issues']))

    def test_aprons_are_flush_and_corner_caps_have_masonry_below(self):
        for spec in HEARTHS.values():
            x,z,y,top=spec
            for p,b in masonry(spec).items():
                if p[1]==y: self.assertEqual(self.h.world[p],'bricks')
                if b=='brick_slab': self.assertEqual(self.h.world[p[0],p[1]-1,p[2]],'bricks')
            # The two-block-high aperture remains below a brick lintel.
            self.assertEqual(self.h.world[x,y+2,z+1],'air')
            self.assertEqual(self.h.world[x,y+3,z+1],'bricks')

    def test_local_hearth_pass_is_idempotent(self):
        h=self.broken(); build(h)
        self.assertEqual(h.world,self.h.world)


if __name__=='__main__': unittest.main()
