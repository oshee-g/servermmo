"""Circulation and edge regressions; coarse static model, not Minecraft physics."""
import unittest
from generate_harbor import Harbor
from harbor_access import audit


class AccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h=Harbor().build()
        cls.report=audit(cls.h)

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world); h.snapshots=dict(self.h.snapshots)
        return h

    def test_interior_and_dock_contracts(self):
        self.assertEqual(self.report['issues'],[])
        self.assertGreaterEqual(self.report['checked_interior_floor_cells'],900)
        self.assertEqual(self.report['checked_gangway_lane_cells'],14)
        self.assertGreater(self.report['checked_dock_rail_cells'],150)

    def test_old_misaligned_opening_is_detected(self):
        h=self.broken()
        h.world[28,145,56]='dark_oak_fence'
        h.world.pop((28,145,55))
        issues=audit(h)['issues']
        self.assertTrue(any('blocked lane (28, 145, 56)' in s for s in issues))
        self.assertTrue(any('missing rail (28, 145, 55)' in s for s in issues))

    def test_gangway_floor_and_rails_are_required(self):
        h=self.broken(); h.world.pop((30,144,56)); h.world.pop((30,145,55))
        issues=audit(h)['issues']
        self.assertTrue(any('missing walking surface (30, 145, 56)' in s for s in issues))
        self.assertTrue(any('missing rail (30, 145, 55)' in s for s in issues))

    def test_skiff_cannot_be_embedded_in_terrain(self):
        h=self.broken(); h.snapshots[1]=dict(h.snapshots[1])
        h.snapshots[1][35,144,50]='stone'
        self.assertTrue(any('skiff intersects original terrain' in s for s in audit(h)['issues']))

    def test_half_slab_is_not_a_safety_rail(self):
        h=self.broken(); h.world[30,145,55]='spruce_slab[type=top]'
        self.assertTrue(any('missing rail (30, 145, 55)' in s for s in audit(h)['issues']))

    def test_enclosed_interior_cell_is_detected(self):
        h=self.broken()
        p=(-27,145,30)
        for x,y,z in ((p[0]+1,p[1],p[2]),(p[0]-1,p[1],p[2]),
                      (p[0],p[1],p[2]+1),(p[0],p[1],p[2]-1)):
            for dy in range(3): h.world[x,y+dy,z]='spruce_planks'
        result=audit(h)
        self.assertTrue(any(tuple(item['feet'])==p for item in result['unreachable_interior_cells']))


if __name__=='__main__': unittest.main()
