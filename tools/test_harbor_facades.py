"""Window wall integrity, safe exterior trim and architectural-junction regressions."""
import unittest
from generate_harbor import Harbor, SITES, full_cube
from harbor_facades import audit, finish, panes


class FacadeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.h=Harbor().build()

    def broken(self):
        h=Harbor(); h.world=dict(self.h.world)
        for attr in ('facade_windows','facade_trim','facade_exclusions','facade_omissions'):
            setattr(h,attr,list(getattr(self.h,attr)))
        h.facade_clearance=set(self.h.facade_clearance)
        return h

    def test_facade_inventory_and_intact_glazing(self):
        result=audit(self.h)
        self.assertEqual(result['issues'],[])
        self.assertEqual(result['registered_windows'],63)
        self.assertEqual(result['intact_glazed_windows'],63)
        self.assertGreater(result['installed_trim_blocks'],200)

    def test_base_windows_have_solid_wall_sills(self):
        h=Harbor(); h.house_foundation('smith'); h.house_structure('smith','mud_bricks','spruce',6); h.house_windows('smith','mud_bricks','spruce',6)
        for w in h.facade_windows:
            x,y,z=w['origin']; ax,az=(1,0) if w['axis']=='x' else (0,1)
            for p in panes(w): self.assertEqual(h.world[p],'glass_pane')
            for i in (0,1): self.assertTrue(full_cube(h.world[x+i*ax,y-1,z+i*az]))
        self.assertFalse(any(b.startswith('spruce_trapdoor') for b in h.world.values()))

    def test_old_in_wall_shutter_is_detected(self):
        h=self.broken(); h.world[-34,153,-16]='spruce_trapdoor[facing=south,open=true]'
        self.assertTrue(any('in-wall shutter tavern (-34, 153, -16)' in s for s in audit(h)['issues']))

    def test_half_glazing_is_not_silently_skipped(self):
        h=self.broken(); h.world[panes(h.facade_windows[0])[0]]='air'
        self.assertTrue(any('broken registered glazing' in s for s in audit(h)['issues']))
        h=self.broken(); x,y,z=h.facade_windows[0]['origin']; h.world[x,y-1,z]='spruce_slab[type=top]'
        self.assertTrue(any('partial in-wall sill' in s for s in audit(h)['issues']))

    def test_external_trim_requires_its_backing(self):
        h=self.broken(); item=h.facade_trim[0]; h.world[item['support']]='air'
        self.assertTrue(any('unsupported trim' in s for s in audit(h)['issues']))

    def test_walkways_and_three_high_doors_are_protected(self):
        self.assertIn((-27,159,1),self.h.facade_clearance)
        for item in self.h.facade_trim: self.assertNotIn(item['position'],self.h.facade_clearance)
        h=self.broken(); h.facade_clearance.add(h.facade_trim[0]['position'])
        self.assertTrue(any('blocks protected clearance' in s for s in audit(h)['issues']))

    def test_service_fronts_shared_walls_and_entry_margins_are_not_windows(self):
        for w in self.h.facade_windows:
            cx,cz,width,depth,y=SITES[w['site']]
            if w['normal']==(0,1):
                self.assertNotIn(w['site'],('store','kitchen'))
                self.assertFalse(set(range(w['origin'][0]-1,w['origin'][0]+3))&{cx-1,cx})
            if w['site']=='kitchen': self.assertNotEqual(w['normal'],(1,0))
        reasons={item['reason'] for item in self.h.facade_exclusions}
        self.assertEqual(reasons,{'shared wall','entry overlap','service facade'})

    def test_finish_never_overwrites_existing_exterior(self):
        h=Harbor(); h.house_foundation('smith'); h.house_structure('smith','mud_bricks','spruce',6); h.house_windows('smith','mud_bricks','spruce',6)
        w=h.facade_windows[0]; x,y,z=w['origin']; p=(x-1,y,z-1)
        h.world[p]='stone_bricks'; h.stage=3; finish(h)
        self.assertEqual(h.world[p],'stone_bricks')
        self.assertTrue(any(item['reason']=='occupied exterior' for item in h.facade_omissions))

    def test_roof_vertical_coverage_except_intentional_open_flue(self):
        # Narrow column check only: not weather sealing or Minecraft shape physics.
        from harbor_hearths import HEARTHS
        flues={(-32,-13)}|{(x,z) for x,z,y,top in HEARTHS.values()}
        for name,height in (('tavern',10),('smith',6),('hall',8),('store',5),('kitchen',4)):
            cx,cz,w,d,y=SITES[name]
            for x in range(cx-w//2,cx+w//2+1):
                for z in range(cz-d//2,cz+d//2+1):
                    blocks=[self.h.world.get((x,yy,z),'air') for yy in range(y+height+1,189)]
                    if (x,z) in flues:
                        self.assertTrue(all(b=='air' for b in blocks))
                    else:
                        self.assertTrue(any(b!='air' for b in blocks),(name,x,z))

    def test_upper_front_bay_is_clear_of_balcony_corner(self):
        self.assertTrue(any(w['origin']==(-32,158,0) for w in self.h.facade_windows))
        self.assertEqual(self.h.world[-33,157,0],'spruce_fence')
        for x in (-32,-31): self.assertTrue(full_cube(self.h.world[x,157,0]))


if __name__=='__main__': unittest.main()
