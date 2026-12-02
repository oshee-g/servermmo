"""Warehouse storage faces, rack supports and all six loading lanes."""
import unittest
from generate_harbor import Harbor, base, reachable_feet, support_problem
from harbor_facades import panes
from harbor_warehouse import (BAYS, BARRELS, FRAMES, SPINE, AISLES, PENDANTS,
                              FIXTURES, audit, build)


class WarehouseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_storage_contracts(self):
        result=audit(self.h)
        self.assertEqual(result['issues'],[])
        self.assertEqual(result['checked_storage_bays'],6)
        self.assertEqual(result['checked_stored_barrels'],24)
        self.assertEqual(result['checked_route_cells'],99)
        self.assertEqual(result['checked_loading_volume_cells'],216)
        self.assertEqual(result['checked_pendants'],5)
        self.assertGreaterEqual(result['minimum_estimated_route_light'],1)

    def test_lower_and_upper_stock_have_explicit_front_access(self):
        reachable=reachable_feet(self.h)
        self.assertEqual({p[1] for p in BARRELS},{145,147})
        for x,y,z in BARRELS:
            self.assertEqual(self.h.world[x,y,z],'barrel[facing=south]')
            self.assertEqual(self.h.world.get((x,y,z+1),'air'),'air')
            self.assertIn((x,145,z+1),reachable)
        h=self.broken(); h.world[-33,147,27]='spruce_slab'
        self.assertTrue(any('blocked barrel face' in s for s in audit(h)['issues']))

    def test_all_six_loading_lanes_have_three_full_air_blocks(self):
        for x in range(-30,-24):
            for y in (145,146,147):
                h=self.broken(); h.world[x,y,29]='spruce_fence'
                self.assertTrue(any('obstructed loading volume' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-27,147,35]='lantern'
        self.assertTrue(any('obstructed loading volume' in s for s in audit(h)['issues']))

    def test_rack_posts_caps_and_top_slab_shelves_are_required(self):
        h=self.broken(); h.world[-33,146,26]='spruce_slab'
        result=audit(h)
        self.assertTrue(any('changed bay frame' in s for s in result['issues']))
        self.assertTrue(any('unsupported stored item' in s for s in result['issues']))
        for p in ((-34,145,26),(-31,148,29),(-20,147,32)):
            h=self.broken(); h.world[p]='air'
            self.assertTrue(any('changed bay frame' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-34,144,26]='air'
        self.assertTrue(any('unsupported bay post' in s for s in audit(h)['issues']))

    def test_barrel_inventory_orientation_and_missing_stock(self):
        h=self.broken(); h.world[-33,145,26]='barrel[facing=north]'
        self.assertTrue(any('changed stored barrel' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-33,147,26]='air'
        self.assertIn('warehouse unexpected barrel footprint',audit(h)['issues'])
        h=self.broken(); h.world[-27,145,28]='barrel'
        self.assertIn('warehouse unexpected barrel footprint',audit(h)['issues'])

    def test_cross_aisles_and_reclaimed_chimney_floor_remain_clear(self):
        for p in ((-32,145,27),(-31,145,27),(-21,145,30)):
            self.assertIn(p,AISLES)
            h=self.broken(); h.world[p]='barrel'
            self.assertTrue(any('blocked route' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-33,144,27]='air'
        self.assertTrue(any('missing route floor' in s for s in audit(h)['issues']))

    def test_lights_are_raised_above_loading_headroom_and_supported(self):
        self.assertEqual(self.h.world[-27,147,29],'air')
        for p in PENDANTS:
            self.assertEqual(p[1],148)
            self.assertIsNone(support_problem(self.h.world,p,self.h.world[p]))
        h=self.broken(); h.world[-27,149,29]='spruce_slab[type=top]'
        self.assertTrue(any('unsupported pendant' in s for s in audit(h)['issues']))
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        result=audit(h)
        self.assertEqual(result['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit route in estimate' in s for s in result['issues']))

    def test_external_canopy_loading_lintel_and_glazing_are_preserved(self):
        for window in self.h.facade_windows:
            if window['site']=='store':
                for p in panes(window): self.assertEqual(self.h.world[p],'glass_pane')
        for x in (-32,-23):
            for y in (145,146,147): self.assertEqual(self.h.world[x,y,34],'stripped_spruce_log')
            self.assertEqual(base(self.h.world[x,149,36]),'spruce_slab')
        for x in range(-31,-23): self.assertEqual(self.h.world[x,148,34],'spruce_log[axis=x]')

    def test_receiving_workpoints_stay_beside_not_inside_the_loading_spine(self):
        for p,b in FIXTURES.items():
            self.assertNotIn(p,SPINE)
            self.assertEqual(self.h.world[p],b)
            self.assertIn((-25,145,p[2]),SPINE)
        h=self.broken(); h.world[-24,145,25]='air'
        self.assertTrue(any('changed receiving fixture' in s for s in audit(h)['issues']))

    def test_warehouse_pass_is_idempotent(self):
        h=self.broken(); build(h)
        self.assertEqual(h.world,self.h.world)


if __name__=='__main__': unittest.main()
