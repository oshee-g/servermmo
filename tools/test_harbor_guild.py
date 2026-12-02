"""Guild interior layout, archive service aisles and portico-junction regressions."""
import unittest
from generate_harbor import Harbor, base, full_cube, reachable_feet
from harbor_facades import panes
from harbor_guild import (MAP, SHELVES, FLOOR, FURNITURE, BEAMS, PENDANTS,
                          routes, build, audit)


class GuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        return h

    def test_guild_contracts(self):
        result=audit(self.h)
        self.assertEqual(result['issues'],[])
        self.assertEqual(result['checked_route_cells'],92)
        self.assertEqual(result['checked_archive_shelf_cells'],46)
        self.assertEqual(result['checked_map_table_cells'],6)
        self.assertEqual(result['checked_floor_inlay_cells'],42)
        self.assertEqual(result['checked_pendants'],4)
        self.assertGreaterEqual(result['minimum_estimated_route_light'],1)

    def test_map_table_is_separate_from_the_old_fourteen_block_array(self):
        self.assertEqual(len(MAP),6)
        for p,b in MAP.items(): self.assertEqual(self.h.world[p],b)
        self.assertEqual(self.h.world[0,157,-34],'air')
        h=self.broken(); h.world[0,157,-34]='cartography_table'
        self.assertIn('guild unexpected map-table footprint',audit(h)['issues'])
        h=self.broken(); h.world[2,157,-36]='air'
        self.assertTrue(any('changed map table' in s for s in audit(h)['issues']))

    def test_reception_has_staff_and_visitor_approaches(self):
        reachable=reachable_feet(self.h)
        for z in (-31,-29):
            for x in range(8,11): self.assertIn((x,157,z),reachable)
            h=self.broken(); h.world[9,157,z]='barrel'
            self.assertTrue(any('blocked interior route' in s for s in audit(h)['issues']))
        for p in ((7,157,-30),(-3,157,-30)):
            self.assertIn(p,routes())
            h=self.broken(); h.world[p]='spruce_fence'
            self.assertTrue(any('blocked interior route' in s for s in audit(h)['issues']))

    def test_archive_front_and_rear_aisles_are_clear(self):
        for z in (-39,-37):
            for x in range(-4,11): self.assertIn((x,157,z),routes())
            h=self.broken(); h.world[-2,157,z]='bookshelf'
            self.assertTrue(any('blocked interior route' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[-4,158,-40]='air'
        self.assertTrue(any('changed archive shelf' in s for s in audit(h)['issues']))

    def test_flush_floor_inlay_cannot_become_a_raised_platform(self):
        for p,b in FLOOR.items():
            self.assertEqual(p[1],156)
            self.assertTrue(full_cube(b))
        h=self.broken(); h.world[0,156,-33]='spruce_slab'
        self.assertTrue(any('missing interior floor' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[3,157,-33]='stone_bricks'
        self.assertTrue(any('blocked interior route' in s for s in audit(h)['issues']))

    def test_furniture_and_shelves_require_solid_support(self):
        for p in ((11,157,-31),(-4,158,-40),(-4,158,-32)):
            h=self.broken(); h.world[p[0],p[1]-1,p[2]]='air'
            self.assertIn(f'guild unsupported furniture {p}',audit(h)['issues'])
        h=self.broken(); h.world[-4,157,-30]='air'
        self.assertTrue(any('changed room fixture' in s for s in audit(h)['issues']))

    def test_pendants_beams_and_night_route_estimate(self):
        h=self.broken(); h.world[3,162,-35]='air'
        self.assertTrue(any('broken pendant chain' in s for s in audit(h)['issues']))
        h=self.broken(); h.world[3,164,-35]='air'
        self.assertTrue(any('changed ceiling beam' in s for s in audit(h)['issues']))
        h=self.broken()
        for p,b in list(h.world.items()):
            if b.startswith(('lantern','campfire')): h.world[p]='air'
        result=audit(h)
        self.assertEqual(result['minimum_estimated_route_light'],0)
        self.assertTrue(any('unlit interior route' in s for s in result['issues']))

    def test_wall_glazing_and_projecting_portico_roof_survive_room_clearance(self):
        for window in self.h.facade_windows:
            if window['site']=='hall':
                for p in panes(window): self.assertEqual(self.h.world[p],'glass_pane')
        for x in range(-2,9):
            self.assertEqual(self.h.world[x,162,-28],'dark_oak_planks')
            self.assertEqual(base(self.h.world[x,163,-28]),'dark_oak_slab')
        for x in (2,3): self.assertTrue(full_cube(self.h.world[x,156,-27]))

    def test_three_high_entry_and_both_map_working_sides(self):
        for p in ((2,159,-28),(3,159,-27)):
            h=self.broken(); h.world[p]='spruce_log'
            self.assertTrue(any('low entrance headroom' in s for s in audit(h)['issues']))
        for z in (-37,-34):
            for x in range(2,5): self.assertIn((x,157,z),routes())

    def test_guild_pass_is_idempotent(self):
        h=self.broken(); build(h)
        self.assertEqual(h.world,self.h.world)


if __name__=='__main__': unittest.main()
