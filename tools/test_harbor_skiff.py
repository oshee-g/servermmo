"""Skiff boarding, circulation, hull, helm and original-terrain regressions."""
import unittest
from generate_harbor import Harbor, support_problem
from harbor_skiff import audit


class SkiffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world); h.snapshots=dict(self.h.snapshots)
        return h

    def test_skiff_contracts(self):
        result=audit(self.h)
        self.assertEqual(result['issues'],[])
        self.assertEqual(result['checked_route_cells'],52)
        self.assertEqual(result['checked_hull_rail_cells'],32)
        self.assertEqual(result['checked_clearance_cells'],2880)

    def test_old_lowered_landing_deck_is_detected(self):
        h=self.broken(); h.world[34,144,57]='air'; h.world[34,143,57]='spruce_planks'
        self.assertTrue(any('missing route floor (34, 145, 57)' in s for s in audit(h)['issues']))

    def test_old_mast_location_cannot_block_boarding(self):
        h=self.broken(); h.world[35,145,57]='spruce_log'
        self.assertTrue(any('blocked route (35, 145, 57)' in s for s in audit(h)['issues']))

    def test_hull_rails_and_keel_are_required(self):
        h=self.broken(); h.world.pop((38,145,58)); h.world.pop((35,139,58))
        issues=audit(h)['issues']
        self.assertTrue(any('missing hull rail' in s for s in issues))
        self.assertTrue(any('broken keel' in s for s in issues))

    def test_sail_and_rigging_cannot_replace_mast(self):
        h=self.broken(); h.world[35,154,54]='white_wool'; h.world.pop((32,150,54))
        issues=audit(h)['issues']
        self.assertTrue(any('broken mast' in s for s in issues))
        self.assertTrue(any('broken rigging' in s for s in issues))

    def test_helm_stair_orientation_and_control_are_required(self):
        h=self.broken(); h.world[35,145,62]='spruce_stairs[facing=north]'; h.world.pop((35,146,64))
        issues=audit(h)['issues']
        self.assertTrue(any('wrong helm stair' in s for s in issues))
        self.assertTrue(any('missing helm display' in s for s in issues))

    def test_deeper_keel_cannot_intersect_original_terrain(self):
        h=self.broken(); h.snapshots[1]=dict(h.snapshots[1]); h.snapshots[1][35,139,50]='stone'
        self.assertTrue(any('original terrain collision (35, 139, 50)' in s for s in audit(h)['issues']))

    def test_gangway_handrails_cannot_extend_into_deck_aisle(self):
        h=self.broken(); h.world[33,145,55]='dark_oak_fence'
        self.assertTrue(any('blocked route (33, 145, 55)' in s for s in audit(h)['issues']))

    def test_helm_and_lights_have_real_support_in_palette(self):
        for p in ((35,146,64),(35,146,50),(33,147,63)):
            self.assertIsNone(support_problem(self.h.world,p,self.h.world[p]))
            h=self.broken(); h.world[p[0],p[1]-1,p[2]]='air'
            self.assertIsNotNone(support_problem(h.world,p,h.world[p]))

    def test_night_estimate_detects_lost_lighting(self):
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        result=audit(h)
        self.assertEqual(result['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit route in estimate' in s for s in result['issues']))


if __name__=='__main__': unittest.main()
