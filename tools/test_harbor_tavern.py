"""Tavern entrance, kitchen workspace, outdoor court and balcony regressions."""
import unittest
from generate_harbor import Harbor
from harbor_tavern import audit


class TavernCourtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_tavern_court_contracts(self):
        report=audit(self.h)
        self.assertEqual(report['issues'],[])
        self.assertEqual(report['checked_route_cells'],134)
        self.assertEqual(report['checked_yard_stair_cells'],6)
        self.assertGreaterEqual(report['minimum_estimated_route_light'],1)

    def test_old_awning_posts_cannot_narrow_the_porch(self):
        h=self.broken(); h.world[-28,151,2]='spruce_fence'; h.world[-25,151,2]='spruce_fence'
        issues=audit(h)['issues']
        for x in (-28,-25): self.assertTrue(any(f'blocked route ({x}, 151, 2)' in s for s in issues))

    def test_counter_and_compost_must_stay_out_of_kitchen_aisles(self):
        h=self.broken(); h.world[-41,151,-4]='barrel'; h.world[-38,151,0]='composter[level=8]'
        issues=audit(h)['issues']
        self.assertTrue(any('blocked route (-41, 151, -4)' in s for s in issues))
        self.assertTrue(any('blocked route (-38, 151, 0)' in s for s in issues))

    def test_kitchen_canopy_needs_roof_and_bracing(self):
        h=self.broken(); h.world.pop((-40,155,6)); h.world.pop((-42,154,5))
        issues=audit(h)['issues']
        self.assertTrue(any('broken kitchen canopy skin' in s for s in issues))
        self.assertTrue(any('broken kitchen canopy outrigger' in s for s in issues))

    def test_balcony_furniture_cannot_block_front_strip(self):
        h=self.broken(); h.world[-30,157,3]='barrel'; h.world.pop((-30,157,4))
        issues=audit(h)['issues']
        self.assertTrue(any('blocked route (-30, 157, 3)' in s for s in issues))
        self.assertTrue(any('missing balcony front rail' in s for s in issues))

    def test_yard_stair_orientation_and_guards(self):
        h=self.broken(); h.world[-40,150,8]='stone_brick_stairs[facing=south]'; h.world.pop((-40,149,11))
        issues=audit(h)['issues']
        self.assertTrue(any('wrong yard stair' in s for s in issues))
        self.assertTrue(any('missing lower court guard' in s for s in issues))

    def test_balcony_supports_and_table_are_required(self):
        h=self.broken(); h.world.pop((-33,153,4)); h.world.pop((-29,158,2))
        issues=audit(h)['issues']
        self.assertTrue(any('broken balcony support' in s for s in issues))
        self.assertTrue(any('missing balcony tabletop' in s for s in issues))

    def test_night_estimate_detects_lost_lighting(self):
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        result=audit(h)
        self.assertEqual(result['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit route in estimate' in s for s in result['issues']))


if __name__=='__main__': unittest.main()
