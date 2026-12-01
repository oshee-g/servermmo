"""Cargo circulation and fixtures: regressions against the old dock obstacles."""
import unittest
from generate_harbor import Harbor, support_problem
from harbor_cargo import audit


class CargoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_full_cargo_contracts(self):
        report=audit(self.h)
        self.assertEqual(report['issues'],[])
        self.assertEqual(report['checked_quay_lane_cells'],249)
        self.assertEqual(report['checked_pier_lane_cells'],114)
        self.assertEqual(report['checked_route_cells'],481)
        self.assertGreaterEqual(report['minimum_estimated_route_light'],1)

    def test_old_warehouse_awning_posts_are_detected(self):
        h=self.broken()
        for x in (-29,-26): h.world[x,145,36]='spruce_fence'
        issues=audit(h)['issues']
        for x in (-29,-26): self.assertTrue(any(f'blocked route ({x}, 145, 36)' in s for s in issues))

    def test_old_crane_and_cargo_cannot_reenter_quay(self):
        h=self.broken(); h.world[12,145,35]='stripped_spruce_log'; h.world[6,145,35]='barrel'
        issues=audit(h)['issues']
        self.assertTrue(any('blocked route (12, 145, 35)' in s for s in issues))
        self.assertTrue(any('blocked route (6, 145, 35)' in s for s in issues))

    def test_pier_lamps_stay_off_centre_and_have_full_support(self):
        h=self.broken(); h.world[-25,145,43]='spruce_fence'
        self.assertTrue(any('blocked route (-25, 145, 43)' in s for s in audit(h)['issues']))
        p=(-28,148,40)
        self.assertIsNone(support_problem(self.h.world,p,self.h.world[p]))
        h.world[-28,147,40]='dark_oak_slab'
        self.assertIsNotNone(support_problem(h.world,p,h.world[p]))

    def test_canopy_cannot_lose_its_ledger_and_post(self):
        h=self.broken(); h.world.pop((-30,148,36)); h.world.pop((-23,146,34))
        issues=audit(h)['issues']
        self.assertTrue(any('broken canopy ledger' in s for s in issues))
        self.assertTrue(any('broken canopy post' in s for s in issues))

    def test_crane_chain_and_load_are_required(self):
        h=self.broken(); h.world.pop((21,152,32)); h.world.pop((21,148,32))
        issues=audit(h)['issues']
        self.assertTrue(any('broken hoist chain' in s for s in issues))
        self.assertTrue(any('missing suspended load' in s for s in issues))

    def test_hazard_stripe_is_flush_and_not_in_walkway(self):
        for x in range(19,24):
            self.assertIn(self.h.world[x,144,29],('yellow_wool','black_wool'))
        h=self.broken(); h.world[19,144,29]='andesite'
        self.assertTrue(any('broken hazard stripe' in s for s in audit(h)['issues']))

    def test_missing_floor_is_detected_even_if_detour_exists(self):
        h=self.broken(); h.world[0,144,36]='air'
        self.assertTrue(any('missing walking floor (0, 145, 36)' in s for s in audit(h)['issues']))

    def test_night_estimate_detects_lost_lighting(self):
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        result=audit(h)
        self.assertEqual(result['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit route in estimate' in s for s in result['issues']))


if __name__=='__main__': unittest.main()
