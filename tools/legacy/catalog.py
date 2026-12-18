"""Regenerate the audited resource list. Run from repository root with Python 3."""
import re
from collections import defaultdict
from pathlib import Path
import sys

resources = defaultdict(set)
for root in ('Scripts', 'Configs', 'Worlds', 'Missions', 'Prefabs'):
    for path in Path(root).rglob('*'):
        if path.suffix not in ('.c','.conf','.et','.meta','.layer','.ent') or 'Legacy' in path.name:
            continue
        for key, name in re.findall(r'\{([A-Fa-f0-9]{16})\}(Prefabs/[^"\s]+?\.et)\b', path.read_text('utf8', errors='ignore')):
            resources[key.upper(), name].add(path.as_posix())

packs = dict(VestPouch=(12,2), Patrol=(16,3), Assault=(16,3), BadBoy=(16,3),
             Girls=(16,3), School=(16,3), Bear=(20,4), Elephant=(20,4), ALICE=(24,6),
             Coyote=(24,6), Czech=(24,6), Traveler=(32,8), Mega=(40,10),
             Explorer=(48,12), Adventurer=(56,14))
tools = ('ASH_MiningPick','ASH_OldPliers','ASH_LockerDecoder','ASH_WoodSaw',
         'ASH_ScrewdriverSet','Flashlight_','ETool_','Bayonet_','RepairKit_','ASH_IllnessTester')
costs = {'ASH_Firewood':2,'ASH_CementBag':3,'ASH_CinderBlocks':3,'ASH_ReinforcingMaterial':3,
         'ASH_RockSack':3,'ASH_BigJerrycan':3,'ASH_CampingTent':3,'ASH_OldSafe':6,
         'Jerrycan_01_item':3,'ASH_StashBox':2,'ASH_StashCrate':4,'ASH_ScrapMetal':3}
medical = {'ASH_ActivatedCharcoal':'charcoal','ASH_Antibiotics':'antibiotics',
           'AspirinBottle':'aspirin','ASH_BloodBag':'blood','MorphineInjection_01':'morphine',
           'SalineBag_USSR_01':'saline','SalineBag_US_01':'saline'}

def classify(path):
    name = Path(path).stem
    group = path.split('/')[2]
    if name in medical:
        return 'upper',1,'med-'+medical[name]
    if name.startswith('Backpack_'):
        return 'pack',1, 'ALICE' if 'ALICE' in name else 'Patrol'
    if group in ('HeadGear','Uniforms','Footwear','Vests'):
        return 'clothing',2,'-'
    if name.startswith(('Handgun_', 'ARY_Handgun_')):
        return 'sidearm',5,'-'
    if group in ('Rifles','MachineGuns','Launchers') or name.startswith(('ARY_Rifle_', 'ARY_Shotgun_')):
        return 'primary',10,'-'
    if name.startswith(('FieldDressing_', 'ASH_ClothBandage','Gauze_', 'Magazine_9x18_PM','Magazine_9x19_M9','ARY_Magazine_45acp')):
        return 'lower',1,'-'
    for prefix,kind in [('Binoculars_', 'binoculars'),('PaperMap_', 'map'),('Compass_', 'compass'),('Watch_', 'watch'),('MedicalKit_', 'medical')]:
        if name.startswith(prefix):
            return kind,1,'-'
    if name.startswith(tools):
        return 'tool',1,'-'
    if group in ('Food','Drinks','Fuel','Medicine','Equipment','Misc','Building','Magazines','Ammo','Grenades','Attachments','Explosives'):
        return 'upper',costs.get(name,2 if name.startswith('DemoBlock_') else 1),'-'
    return 'unknown',0,'-'

def generate():
    lines = ['ASH_LegacyCatalog {',' Profiles {']
    for name,(cells,weapons) in packs.items():
        lines.append(f'  "{name}|{cells}|{weapons}|0"')
    lines += [' }',' Items {']
    report = ['# Legacy resource coverage','','Generated from literal prefab references and local prefab metadata. Each line is a candidate, including dependency variants. Costs and donor assignments are provisional. Dynamic spawns require separate review.','','GUID | Prefab | Class | Packed | Profile | Example origin','---|---|---|---:|---|---']
    seen = {}
    unknown = 0
    for (guid,path), refs in sorted(resources.items(), key=lambda pair: pair[0][1]):
        if not path.startswith(('Prefabs/Items/','Prefabs/Weapons/','Prefabs/Characters/')) or path.split('/')[2] in ('Core','Zombies','Factions') and 'Backpack_' not in path:
            continue
        kind,cost,profile = classify(path)
        key = guid,kind,cost,profile
        if guid in seen and seen[guid] != key:
            raise ValueError((guid,path,seen[guid],key))
        if kind == 'unknown':
            unknown += 1
        elif guid not in seen:
            lines.append(f'  "{guid}|{kind}|{cost}|{profile}|{Path(path).stem}"')
        seen[guid] = key
        source = min(refs,key=lambda s:(not s.startswith('Scripts/'),s))
        report.append(f'{guid} | {path} | {kind} | {cost} | {profile} | {source}')
    report.insert(4,f'{len(seen)} distinct IDs, {unknown} unmapped paths. Unknown admissions are rejected in managed storage.\n')
    print(report[4])
    lines += [' }','}']
    for path, data in [('Configs/Ashfall/LegacyCatalog.conf',lines),('docs/legacy-coverage.md',report)]:
        out = Path(sys.argv[1] if len(sys.argv)>1 else '.')/path
        out.write_text('\n'.join(data)+'\n',encoding='utf8')
if __name__ == '__main__':
    generate()
