"""Low bar geometry, real ceiling support and taproom circulation regressions."""
import unittest
from generate_harbor import Harbor, support_problem, reachable_feet
from harbor_facades import panes
from harbor_interiors import audit as audit_hearth_and_loft
from harbor_taproom import (TABLES, TOPS, SEATS, BAR, CAPS, PENDANTS, STAIRS,
                            routes, seat_approaches, build, audit)


class TaproomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_taproom_contracts(self):
        report=audit(self.h)
        self.assertEqual(report['issues'],[])
        self.assertEqual(report['checked_route_cells'],101)
        self.assertEqual(report['checked_seat_approaches'],12)
        self.assertEqual(report['checked_tabletop_cells'],6)
        self.assertEqual(report['checked_bar_slabs'],9)
        self.assertEqual(report['checked_loft_stair_cells'],12)
        self.assertEqual(report['checked_hanging_bar_lights'],2)
        self.assertGreaterEqual(report['minimum_estimated_route_light'],1)

    def test_counter_slabs_join_barrels_without_the_old_half_block_gap(self):
        for p,b in CAPS.items():
            self.assertEqual(b,'spruce_slab[type=bottom]')
            self.assertEqual(self.h.world[p],b)
            self.assertEqual(self.h.world[p[0],151,p[2]],'barrel[facing=west]')
        h=self.broken(); h.world[-22,152,-10]='spruce_slab[type=top]'
        self.assertTrue(any('changed low counter slab' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-22,151,-10]='air'
        self.assertTrue(any('changed bar barrel' in s for s in audit(h)['issues']))

    def test_bar_lights_hang_from_loft_not_from_low_slab_surfaces(self):
        for p in PENDANTS:
            self.assertIsNone(support_problem(self.h.world,p,'lantern[hanging=true]'))
            self.assertIsNotNone(support_problem(self.h.world,p,'lantern'))
        h=self.broken(); h.world[-22,153,-11]='lantern'
        self.assertTrue(any('missing hanging bar light' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-22,154,-11]='air'
        self.assertTrue(any('broken pendant chain' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-22,156,-6]='spruce_slab[type=top]'
        self.assertTrue(any('missing loft ceiling' in s for s in audit(h)['issues']))

    def test_bench_backs_face_away_from_tables_and_have_clear_rear_approaches(self):
        reachable=reachable_feet(self.h)
        for x,y,z in TABLES:
            self.assertEqual(SEATS[x,151,z-1],'spruce_stairs[facing=north]')
            self.assertEqual(SEATS[x,151,z+1],'spruce_stairs[facing=south]')
        for p in seat_approaches(): self.assertIn(p,reachable)
        h=self.broken(); h.world[-29,151,-13]='barrel'
        self.assertTrue(any('blocked service route' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-29,151,-12]='spruce_stairs[facing=south]'
        self.assertTrue(any('changed seat' in s for s in audit(h)['issues']))

    def test_bartender_public_aisles_and_three_high_entry_are_required(self):
        for p in ((-23,151,-9),(-21,151,-9),(-22,151,-4)):
            self.assertIn(p,routes())
            h=self.broken(); h.world[p]='barrel'
            self.assertTrue(any('blocked service route' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-26,153,0]='spruce_log'
        self.assertTrue(any('low entrance headroom' in s for s in audit(h)['issues']))

    def test_both_loft_stair_lanes_and_their_approaches_survive(self):
        for x in (-20,-19):
            h=self.broken(); h.world[x,153,-7]='spruce_log'
            self.assertTrue(any('low stair approach headroom' in s for s in audit(h)['issues']))
            h=self.broken(); h.world[x,154,-10]='barrel'
            self.assertTrue(any('blocked loft stair' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-20,154,-11]='spruce_planks'
        self.assertTrue(any('changed loft stair' in s for s in audit(h)['issues']))

    def test_old_chair_cannot_return_even_if_other_routes_remain_open(self):
        p=(-24,151,-9)
        self.assertNotIn(p,routes())
        h=self.broken(); h.world[p]='spruce_stairs[facing=west]'
        self.assertIn(f'taproom returned legacy furniture {p}',audit(h)['issues'])

    def test_hearth_kitchen_link_glazing_and_loft_storage_are_preserved(self):
        self.assertEqual(audit_hearth_and_loft(self.h)['issues'],[])
        for window in self.h.facade_windows:
            if window['site']=='tavern':
                for p in panes(window): self.assertEqual(self.h.world[p],'glass_pane')
        for x in (-36,-35,-34,-33):
            for z in (-3,-2): self.assertIn((x,151,z),reachable_feet(self.h))
        self.assertNotIn((-31,151,-13),routes())  # Preserved chimney corner, not a fictitious aisle.
        self.assertEqual(self.h.world[-31,151,-13],'iron_bars')

    def test_support_missing_tabletops_and_night_lighting(self):
        h=self.broken(); h.world[-29,150,-12]='air'
        self.assertTrue(any('unsupported furniture' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-29,152,-11]='air'
        self.assertTrue(any('changed tabletop' in s for s in audit(h)['issues']))
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        report=audit(h)
        self.assertEqual(report['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit route in estimate' in s for s in report['issues']))

    def test_taproom_pass_is_idempotent(self):
        h=self.broken(); build(h)
        self.assertEqual(h.world,self.h.world)


if __name__=='__main__': unittest.main()
