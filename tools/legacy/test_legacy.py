"""Static wiring checks and a separate model over the shipped rules. No game required."""
from copy import deepcopy
from itertools import count
from pathlib import Path
import re
import unittest
from audit import audit, compare, PACKS, RULES, ROOT, DEFAULTS

serial = count()
by_label = {value[-1]:key for key,value in RULES.items()}
SCRIPTS = ROOT/'Scripts/Game/Ashfall/Legacy'
def code(module):
    return (SCRIPTS/f'ASH_Legacy{module}.c').read_text(encoding='utf8')

def item(name, **state):
    return dict(id=str(next(serial)), guid=by_label.get(name,name), **state)

def manifest(items, kind='personal', **limits):
    return dict(version=1, stores=[dict(type=kind,id='player',items=items,limits=limits)])

def problems(items, **limits):
    return audit(manifest(items,**limits))[1]


class Economy(unittest.TestCase):
    def test_exact_fit_and_overflow(self):
        stack = [item('ASH_CementBag') for _ in range(3)] + [item('ASH_Firewood')]
        self.assertFalse(problems(stack+[item('ASH_Soda')]))
        self.assertEqual(problems(stack+[item('ASH_Firewood')])[0][2], '13/12')

    def test_lower_is_independent(self):
        stack = [item('ASH_ClothBandage') for _ in range(7)]
        self.assertFalse(problems(stack+[item('Magazine_9x18_PM_8rnd_Ball',rounds=2)]))
        self.assertTrue(problems(stack+[item('ASH_ClothBandage') for _ in range(2)]))
        self.assertTrue(problems([item('ASH_Soda')], upper=0))

    def test_toolbelt(self):
        self.assertTrue(problems([item('ASH_OldPliers'),item('ASH_OldPliers')]))
        self.assertFalse(problems([item('ASH_OldPliers')], upper=0))
        self.assertTrue(problems([item('ASH_OldPliers')], tool=0))

    def test_medical_kit(self):
        meds = [item('AspirinBottle'),item('ASH_Antibiotics')]
        self.assertTrue(problems(meds,upper=0))
        meds.append(item('MedicalKit_01_US'))
        self.assertFalse(problems(meds,upper=0))
        self.assertTrue(problems(meds+[item('AspirinBottle')],upper=0))

    def test_equipment(self):
        self.assertTrue(problems([item('Rifle_AK74'),item('Rifle_AK74')]))
        self.assertFalse(problems([item('Rifle_AK74'),item('Handgun_PM')], upper=0))

    def test_vehicle_quotas(self):
        load = [item('Handgun_PM'),item('ASH_CementBag'),item('Backpack_ALICE_Medium',contents=[item('ASH_Soda')])]
        for key in ('weapons','packs','cells'):
            limits = dict(weapons=1,packs=1,cells=3)
            self.assertFalse(problems(load,kind='cargo',**limits))
            limits[key] -= 1
            self.assertTrue(problems(load,kind='cargo',**limits))

    def test_nested_and_packed(self):
        bag = item('Backpack_ALICE_Medium',contents=[item('Rifle_AK74'),item('Rifle_AK74')])
        self.assertFalse(problems([bag]))
        bag['contents'].append(item('Handgun_PM'))
        self.assertEqual(problems([bag])[0][2],'25/24')
        bag['contents'] = [item('Backpack_ALICE_Medium')]
        self.assertTrue(problems([bag]))

    def test_migration_repeatable_read_only(self):
        load = manifest([item('unmapped'),item('ASH_Soda')],upper=0)
        backup = deepcopy(load)
        result = audit(load)
        self.assertEqual(len(result[1]),2)
        self.assertEqual(audit(load),result)
        self.assertEqual(load,backup)
        load['version'] = 2
        with self.assertRaises(ValueError):
            audit(load)

    def test_pack_exchange_conservation(self):
        rifle = item('Rifle_AK74', rounds=11, attachments=['sight:123'], condition=0.76)
        bag = item('Backpack_ALICE_Medium', contents=[rifle])
        before = manifest([bag])
        before['stores'].append(dict(type='ground',id='ground',items=[item('Backpack_Kolobok')]))
        after = deepcopy(before)
        a,b = after['stores']
        a['items'],b['items'] = b['items'],a['items']
        self.assertFalse(compare(before,after))
        b['items'][0]['contents'][0]['rounds'] += 1
        self.assertEqual(compare(before,after),[rifle['id']])
        b['items'].append(b['items'][0])
        with self.assertRaises(ValueError):
            audit(after)


class Wiring(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(PACKS['ALICE'],(24,6,0))
        self.assertEqual(PACKS['Adventurer'][0],56)
        self.assertEqual(len(PACKS),15)
        self.assertGreaterEqual(len(RULES),596)
        for kind,cost,profile,label in RULES.values():
            if kind=='pack':
                self.assertIn(profile,PACKS)
            self.assertGreaterEqual(cost,1)
        for file in (ROOT/'Scripts/Game/Ashfall').rglob('*.c'):
            for guid in re.findall(r'\{([A-F0-9]{16})\}Prefabs/(?:Items|Weapons)/(?!HeavyWeapons)[^"]+?\.et',file.read_text('utf8')):
                self.assertIn(guid,RULES,str(file))

    def test_opt_in_and_policy(self):
        self.assertIn('Enabled 0',DEFAULTS)
        self.assertIn('OpenCargoPacks 0',DEFAULTS)
        for key in ('Enabled','Interaction','Gear','EnforceSlots','OpenCargoPacks','Belt','Lower','Upper','Scale','Timeout'):
            self.assertIn('"legacy'+key+'"',code('Settings'))
        self.assertIn('RplProp',code('Authority'))

    def test_native_access_independent_of_capacity(self):
        self.assertIn('Settings().Enabled && (s_Settings.Gear || s_Settings.EnforceSlots)',code('Settings'))
        stock=code('Storage').split('modded class SCR_InventoryStorageBaseUI')[1]
        for method in ('Traverse(', 'GetAllItems(', 'OpenStorageAsContainer(', 'ASH_LostAccess()', 'Action_CloseInventory()'):
            self.assertIn(method,stock)
        self.assertNotIn('ASH_Legacy.Slots()',stock)
        vehicle=(ROOT/'Scripts/Game/Ashfall/Vehicles/ASH_VehicleLockActions.c').read_text()
        self.assertEqual(vehicle.count('ASH_Legacy.RegisterAccess()'),4)
        self.assertIn('!ASH_LegacyStorage.Accessible(this)',vehicle)

    def test_input_and_menu(self):
        cfg=ROOT/'Configs/System'
        actions=(cfg/'chimeraInputCommon.conf').read_text()
        entries=(cfg/'keyBindingMenu.conf').read_text()
        for key in ('Gear','Default','Accept','Cancel','Back','Up','Down'):
            name='ASH_Legacy'+key
            self.assertEqual(actions.count('Action '+name+' {'),1)
            self.assertEqual(entries.count('"'+name+'"'),1)
            self.assertIn('"'+name+'"',code('Interaction'))
        bindings=code('Interaction')+code('Tiles')+(cfg/'chimeraMenus.conf').read_text()
        for file in (ROOT/'UI/layouts/Menus/Ashfall').glob('ASH_Legacy*.layout'):
            resource = re.search('Name "([^"]+)"', Path(str(file)+'.meta').read_text())[1]
            self.assertIn(resource,bindings)
        self.assertNotIn('.PerformAction(',code('Interaction'))

    def test_transaction_contract(self):
        server=code('Authority')
        for guard in ('GetControlledEntity()', 'WorldAccess(', 'ASH_Allowed()', 'GetClothFromArea(', 'moveNumber <= m_ASHLast','s_ASHBusy','Replication.FindItemId(current)'):
            self.assertIn(guard,server)
        transfer=code('Transfer')
        self.assertIn('!Replication.IsServer()',transfer)
        for op in ('TrySwapItemStorages','TryMoveItemToStorage','TryRemoveItemFromStorage','TryInsertItemInStorage'):
            self.assertIn(op,transfer)
        self.assertNotRegex(transfer+server,r'TryDeleteItem|TrySpawn|SpawnEntity|DeleteEntity')

    def test_ingame_regressions(self):
        layout=(ROOT/'UI/layouts/Menus/Ashfall/ASH_LegacyTile.layout').read_text()
        self.assertNotIn('Visible 0',layout)
        self.assertEqual(layout.count('OffsetBottom 0'),3)
        self.assertIn('equipped.GetAll(all, false)',code('Interaction'))
        self.assertIn('BaseContainerProps', (SCRIPTS.parent/'Survival/SCR_ConsumableFlaskEffect.c').read_text())
        self.assertFalse((SCRIPTS/'ASH_QA.c').exists())
        generated=0
        for path in (ROOT/'Prefabs/Items').rglob('ASH_*.et'):
            body=path.read_text('utf8')
            if 'ItemActionAnimAttributes' not in body or 'm_ConsumableEffect ASH_' not in body:
                continue
            generated+=1
            for key in ('m_eAnimVariable ADRIANOV','BindingName "Gadget"','m_fApplyToSelfDuration'):
                self.assertIn(key,body,str(path))
            if 'ASH_DrinkEffect' in body:
                self.assertIn('CMD_Item_Action',body)
                self.assertIn('Canteen_US_player.asi',body)
        self.assertGreaterEqual(generated,27)

    def test_layout_bounds(self):
        for width,height in [(1280,720),(1920,1080),(2560,1440),(3840,2160),(3440,1440)]:
            for dpi in (.8,1,1.25,1.5,2):
                for desired in (.7,1,1.15):
                    scale=min(desired,width/dpi/1180,height/dpi/756)
                    self.assertLessEqual(1124*scale*dpi,width)
                    self.assertLessEqual(694*scale*dpi,height)
        self.assertLess(-298+29+7*66+63,258)
        self.assertLess(-271+16*29+28,225)


if __name__ == '__main__':
    unittest.main(verbosity=2)
