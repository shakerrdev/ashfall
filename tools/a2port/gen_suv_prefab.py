import hashlib
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mlod

REPO = HERE.parents[1]
MODEL = REPO / "work/a2port/ca/wheeled_pmc/ArmoredSUV/ArmoredSUV_PMC_mlod.p3d"
ASSETS = "Assets/Vehicles/Wheeled/ASH_ArmoredSUV"
PREFABS = "Prefabs/Vehicles/Ashfall"
BASE = "{5C2E8B1D7A4F3961}Prefabs/Vehicles/Ashfall/ASH_ScrapBuggyOrigins_Base.et"
SUV_PREFAB_GUID = "E7ACD23D1A17367E"
OLD_XOB = "{50BEFCDCDBA1661B}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/ASH_ArmoredSUV.xob"
EMATS = {
    "ASH_ArmoredSUV_Body": "7C3A1E58D24B6F01",
    "ASH_ArmoredSUV_Glass": "7C3A1E58D24B6F02",
}
GUN_EMAT = ("ASH_ScrapBuggy_Gun", "{B47A2E61C05D9F38}Assets/Vehicles/Wheeled/ASH_ScrapBuggy/Data/ASH_ScrapBuggy_Gun.emat")
EMISSIVE_SLOTS = [
    "Light_Indicator_FL", "Light_Indicator_FR", "Light_Indicator_RL", "Light_Indicator_RR",
    "Light_Rear_L", "Light_Rear_R", "Light_LB_L", "Light_LB_R", "Light_HB_L", "Light_HB_R",
    "Light_Front_L", "Light_Front_R", "Light_Brake_L", "Light_Brake_R", "Light_Reverse_L", "Light_Reverse_R",
    "Light_Interior", "Dashboard_Daylights", "Dashboard_Indicator_L", "Dashboard_Indicator_R",
]
WHEEL_SLOTS = ["Wheel_L01", "Wheel_L02", "Wheel_R01", "Wheel_R02"]
GUN_MOUNT = "{8C68C54F9C50A9AF}Prefabs/Vehicles/Wheeled/M998/VehParts/M1025_gun_mount.et"
PINTLE = "{E517E6CCC1DF5737}Prefabs/Weapons/HeavyWeapons/HMG_M2HB_pintle_M1025.et"
BELT_BASE = "{423D78F865E8AF8A}Prefabs/Weapons/Magazines/Box_762x51_M60_500rnd_2Ball_1Tracer.et"
BELT_ROUNDS = 2000
ROUNDS_PER_MINUTE = 3000
TURRET_SOUNDS = [
    "{D10BFA0E62F81545}Sounds/Weapons/Machineguns/M60D/Weapons_Machineguns_M60D_Shot.acp",
    "{4928189A8BCB7932}Sounds/Vehicles/Wheeled/M998/Vehicles_M998_Turret.acp",
    "{9654992A68125DDF}Sounds/Weapons/Machineguns/M60/Weapons_Machineguns_M60_Handling.acp",
]
MASS = 2700
BASE_MASS = 750


def guid(*parts):
    return hashlib.sha1("/".join(("ashfall-a2port",) + parts).encode()).hexdigest()[:16].upper()


def write(rel, text):
    path = REPO / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(rel)


def meta(kind, name, platforms):
    lines = [f" Name \"{name}\"", " Configurations {", f"  {kind} PC {{", "  }"]
    for platform in platforms:
        lines += [f"  {kind} {platform} : PC {{", "  }"]
    return "MetaFileClass {\n" + "\n".join(lines) + "\n }\n}\n"


def prefab_meta(guid_, rel):
    return meta("EntityTemplateResourceClass", "{" + guid_ + "}" + rel, ["XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"])


def emat_meta(guid_, rel):
    return meta("EMATResourceClass", "{" + guid_ + "}" + rel, ["XBOX_ONE", "PS4", "HEADLESS"])


def xob_meta(guid_, rel, materials):
    assigns = ""
    for source, resource in materials:
        assigns += (
            f"    MaterialAssignClass \"{{{guid(rel, 'assign', source)}}}\" {{\n"
            f"     SourceMaterial \"{source}\"\n"
            f"     AssignedMaterial \"{resource}\"\n"
            "    }\n"
        )
    return (
        "MetaFileClass {\n"
        f" Name \"{{{guid_}}}{rel}\"\n"
        " Configurations {\n"
        "  FBXResourceClass PC {\n"
        "   ExportSkinning 1\n"
        "   MaterialAssigns {\n"
        f"{assigns}"
        "   }\n"
        "  }\n"
        " }\n"
        "}\n"
    )


def wheel_radius():
    lod = mlod.read(MODEL)[0]
    weights = lod.selections["wheel_1_1_hide"][0]
    pts = [lod.points[i] for i, w in enumerate(weights) if w]
    cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    cz = (min(p[2] for p in pts) + max(p[2] for p in pts)) / 2
    return round(max(math.hypot(p[1] - cy, p[2] - cz) for p in pts), 3)


def anim_info():
    classes, axes = {}, {}
    for line in open(str(MODEL).replace("_mlod.p3d", "_proxies.txt")):
        if line.startswith("ANIM "):
            name, _, _, phase, _, _, angles = line[5:].strip().split("|")
            classes[name] = ([float(x) for x in phase.split()], [float(x) for x in angles.split()])
        elif line.startswith("ANIMAXIS "):
            name, _, _, direction = line[9:].strip().split("|")
            axes.setdefault(name, [float(x) for x in direction.split()])
    return classes, axes


def enfusion_axis(d):
    return " ".join(f"{round(v, 4) + 0:g}" for v in (-d[0], d[1], -d[2]))


def stow_component():
    classes, axes = anim_info()
    steps = []
    for name in ("HideGun_02", "HideGun_03", "HideGun_04"):
        phase, angles = classes[name]
        steps += [round(phase[0], 3), round(phase[1], 3), round(math.degrees(angles[1] - angles[0]), 2)]
    return (
        f"  ASH_SuvTurretComponent \"{{{guid('turret', 'stow')}}}\" {{\n"
        f"   m_vHolderAxis {enfusion_axis(axes['HideGun_01'])}\n"
        f"   m_fHolderAngle {round(math.degrees(classes['HideGun_01'][1][1]), 2)}\n"
        f"   m_vGunAxis {enfusion_axis(axes['HideGun_02'])}\n"
        f"   m_aGunSteps {{\n    {' '.join(f'{v:g}' for v in steps)}\n   }}\n"
        f"   m_vHatch1Axis {enfusion_axis(axes['CloseCover1'])}\n"
        f"   m_vHatch2Axis {enfusion_axis(axes['CloseCover2'])}\n"
        f"   m_fHatchAngle {round(math.degrees(classes['CloseCover1'][1][1]), 2)}\n"
        f"   m_vBarrelAxis {enfusion_axis(axes['MachineGun'])}\n"
        "  }\n"
    )


def stow_actions():
    out = ""
    for index, (stow, name) in enumerate(((1, "Lower minigun and close hatch"), (0, "Open hatch and raise minigun"))):
        out += (
            f"    ASH_SuvStowGunAction \"{{{guid('turret', 'action', str(index))}}}\" {{\n"
            "     ParentContextList {\n      \"gunner\"\n     }\n"
            f"     UIInfo UIInfo \"{{{guid('turret', 'action-ui', str(index))}}}\" {{\n      Name \"{name}\"\n     }}\n"
            "     Duration 1\n"
            f"     m_bStow {stow}\n"
            "    }\n"
        )
    return out


def turret_ring():
    lods = mlod.read(MODEL)
    memory = next(l for l in lods if abs(l.resolution - 1e15) < 1e12)
    weights = memory.selections["osaveze"][0]
    pts = [memory.points[i] for i, w in enumerate(weights) if w]
    ground = -min(lods[0].points[i][1] for name in ("wheel_1_1_hide",) for i, w in enumerate(lods[0].selections[name][0]) if w)
    x = sum(p[0] for p in pts) / len(pts)
    y = sum(p[1] for p in pts) / len(pts) + ground
    z = sum(p[2] for p in pts) / len(pts)
    return round(-x, 3), round(-z, 3), round(y, 3)


def main():
    materials = [(name, "{" + g + "}" + f"{ASSETS}/Data/{name}.emat") for name, g in EMATS.items()] + [GUN_EMAT]
    for name, g in EMATS.items():
        rel = f"{ASSETS}/Data/{name}.emat"
        if not (REPO / rel).exists():
            write(rel, "MatPBRBasic {\n}\n")
        write(rel + ".meta", emat_meta(g, rel))

    body_rel = f"{ASSETS}/ASH_ArmoredSUV.xob"
    body_guid = guid("body", "xob")
    vehicle_materials = materials + [("ASH_ArmoredSUV_Finish", "{75A50BCE8196FCB7}" + f"{ASSETS}/Data/ASH_ArmoredSUV_Finish.emat")]
    write(body_rel + ".meta", xob_meta(body_guid, body_rel, vehicle_materials))
    wheel_rel = f"{ASSETS}/ASH_ArmoredSUV_Wheel.xob"
    wheel_guid = guid("wheel", "xob")
    write(wheel_rel + ".meta", xob_meta(wheel_guid, wheel_rel, vehicle_materials))

    wheel_prefab_rel = f"{PREFABS}/Parts/ASH_ArmoredSUV_Wheel.et"
    wheel_prefab_guid = guid("wheel", "prefab")
    template = (REPO / f"{PREFABS}/Parts/ASH_ScrapBuggyOrigins_Wheel.et").read_text()
    template = template.replace(template.split('ID "', 1)[1].split('"', 1)[0], wheel_prefab_guid[:-1] + "A", 1)
    old_object = template.split('\n   Object "', 1)[1].split('"', 1)[0]
    write(wheel_prefab_rel, template.replace(old_object, "{" + wheel_guid + "}" + wheel_rel))
    write(wheel_prefab_rel + ".meta", prefab_meta(wheel_prefab_guid, wheel_prefab_rel))
    wheel_ref = "{" + wheel_prefab_guid + "}" + wheel_prefab_rel

    procedural_rel = f"{PREFABS}/ASH_ArmoredSUV_Procedural.et"
    procedural_guid = guid("procedural", "prefab")
    write(procedural_rel, (
        f"Vehicle : \"{BASE}\" {{\n ID \"{procedural_guid[:-1]}A\"\n components {{\n"
        f"  MeshObject \"{{51DAA09FEFBFC0E7}}\" {{\n   Object \"{OLD_XOB}\"\n  }}\n }}\n}}\n"
    ))
    write(procedural_rel + ".meta", prefab_meta(procedural_guid, procedural_rel))

    belt_rel = "Prefabs/Items/Ammo/M134Belt/ASH_M134Belt.et"
    belt_guid = guid("belt", "prefab")
    write(belt_rel, (
        f"GenericEntity : \"{BELT_BASE}\" {{\n"
        f" ID \"{belt_guid[:-1]}A\"\n"
        " components {\n"
        "  InventoryMagazineComponent \"{51EED12B803954CC}\" {\n"
        "   Attributes SCR_ItemAttributeCollection \"{51EED12B86960275}\" {\n"
        "    ItemDisplayName UIInfo \"{51FEE38527BFEA5B}\" {\n"
        "     Name \"M134 ammo belt\"\n"
        f"     Description \"{BELT_ROUNDS} rounds of 7.62x51 for the Armored SUV minigun\"\n"
        "    }\n"
        "   }\n"
        "   WeightPerAmmo 0.012\n"
        "  }\n"
        "  SCR_MagazineComponent \"{CA6BE4D6B4DAFD69}\" {\n"
        "   UIInfo MagazineUIInfo \"{57126733AA401586}\" {\n"
        "    Name \"M134 ammo belt\"\n"
        "   }\n"
        f"   MaxAmmo {BELT_ROUNDS}\n"
        "  }\n"
        " }\n"
        "}\n"
    ))
    write(belt_rel + ".meta", prefab_meta(belt_guid, belt_rel))
    belt_ref = "{" + belt_guid + "}" + belt_rel

    gun_rel = f"{ASSETS}/ASH_M134_SUV.xob"
    gun_xob_guid = guid("m134", "xob")
    write(gun_rel + ".meta", xob_meta(gun_xob_guid, gun_rel, materials))
    weapon_rel = "Prefabs/Weapons/HeavyWeapons/ASH_M134_SUV.et"
    weapon_guid = guid("m134", "prefab")
    sounds = " ".join(f"\"{s}\"" for s in TURRET_SOUNDS)
    write(weapon_rel, (
        f"GenericEntity : \"{PINTLE}\" {{\n"
        f" ID \"{weapon_guid[:-1]}A\"\n"
        " components {\n"
        "  WeaponSoundComponent \"{5A8685198A9AEEDD}\" {\n"
        "   Filenames {\n"
        f"    {sounds}\n"
        "   }\n"
        "  }\n"
        "  MeshObject \"{CFBAA4B701F95D69}\" {\n"
        f"   Object \"{{{gun_xob_guid}}}{gun_rel}\"\n"
        "  }\n"
        "  RigidBody \"{506CDB90557DDA8B}\" {\n"
        "   Mass 40\n"
        "  }\n"
        "  TurretComponent \"{6D6D283BE816D8C3}\" {\n"
        "   TurretSpeed 140 140\n"
        "  }\n"
        "  WeaponComponent \"{CFBAA4B706BA66E8}\" {\n"
        "   components {\n"
        "    SightsComponent \"{BB23A637957CFFF8}\" {\n"
        "     SightsPosition PointInfo \"{BB23A63796688E69}\" {\n"
        "      Offset 0 0 0\n"
        "     }\n"
        "    }\n"
        "    MuzzleComponent \"{50F64C4591CD7AA6}\" {\n"
        "     components {\n"
        "      CaseEjectingEffectComponent \"{52D4A6D19FE1F420}\" {\n"
        "       ParticleEffect \"{EB2E119AC95CF4BD}Particles/Weapon/Smoke_M60.ptc\"\n"
        "      }\n"
        "     }\n"
        "     FireModes {\n"
        "      BaseFireMode \"{B80A64F4A8EF8333}\" {\n"
        f"       RoundsPerMinute {ROUNDS_PER_MINUTE}\n"
        "      }\n"
        "     }\n"
        f"     MagazineWell MagazineWellM60D \"{{{guid('m134', 'well')}}}\" {{\n"
        "     }\n"
        "     DispersionDiameter 1.2\n"
        "     DispersionRange 300\n"
        "     UIInfo MuzzleUIInfo \"{2FBBA72C906C627E}\" {\n"
        "      m_sCaliber \"#AR-AmmunitionID_762x51mm\"\n"
        "     }\n"
        "     ReloadDuration 10\n"
        f"     MagazineTemplate \"{belt_ref}\"\n"
        "    }\n"
        "   }\n"
        "   UIInfo WeaponUIInfo \"{CC3BA6A2C42F09F4}\" {\n"
        "    Name \"M134 Minigun\"\n"
        "    Description \"Six-barrel 7.62 mm minigun of the armored SUV\"\n"
        "   }\n"
        "  }\n"
        " }\n"
        "}\n"
    ))
    write(weapon_rel + ".meta", prefab_meta(weapon_guid, weapon_rel))

    turret_xob_rel = f"{ASSETS}/ASH_ArmoredSUV_Turret.xob"
    turret_xob_guid = guid("turret", "xob")
    write(turret_xob_rel + ".meta", xob_meta(turret_xob_guid, turret_xob_rel, materials))
    turret_rel = f"{PREFABS}/Parts/ASH_ArmoredSUV_Turret.et"
    turret_guid = guid("turret", "prefab")
    write(turret_rel, (
        f"Turret : \"{GUN_MOUNT}\" {{\n"
        f" ID \"{turret_guid[:-1]}A\"\n"
        " components {\n"
        f"{stow_component()}"
        "  ActionsManagerComponent \"{51ACD09C7181BA0B}\" {\n"
        "   additionalActions {\n"
        f"{stow_actions()}"
        "   }\n"
        "  }\n"
        "  MeshObject \"{51ACD09C4E0B7D16}\" {\n"
        f"   Object \"{{{turret_xob_guid}}}{turret_xob_rel}\"\n"
        "  }\n"
        "  TurretControllerComponent \"{51ACD09C61C183E4}\" {\n"
        "   LimitsHoriz -25 25\n"
        "   LimitsVert -15 40\n"
        "  }\n"
        "  WeaponSlotComponent \"{51ACD09C6BFEEE6A}\" {\n"
        "   AttachType InventoryStorageSlot \"{0AACE7470E421D82}\" {\n"
        "    PivotID \"v_gun_possition\"\n"
        "    Offset 0 0 0\n"
        "   }\n"
        f"   WeaponTemplate \"{{{weapon_guid}}}{weapon_rel}\"\n"
        "  }\n"
        " }\n"
        "}\n"
    ))
    write(turret_rel + ".meta", prefab_meta(turret_guid, turret_rel))
    ring = turret_ring()
    turret_slot = (
        "    RegisteringComponentSlotInfo Turret {\n"
        f"     Offset {ring[0]} {ring[2]} {ring[1]}\n"
        f"     Prefab \"{{{turret_guid}}}{turret_rel}\"\n"
        "     DisablePhysicsInteraction 0\n"
        "     RegisterActions 1\n"
        "     RegisterDamage 1\n"
        "     RegisterControllers 1\n"
        "     RegisterWeapons 1\n"
        "     RegisterCompartments 1\n"
        "    }\n"
    )

    radius = wheel_radius()
    ratio = MASS / BASE_MASS
    emissive = "".join(f"    SCR_EmissiveLightSurfaceSlot {slot} {{\n     Prefab \"\"\n    }}\n" for slot in EMISSIVE_SLOTS)
    wheels = "".join(f"    SCR_WheelSlotInfo {slot} {{\n     Prefab \"{wheel_ref}\"\n    }}\n" for slot in WHEEL_SLOTS)

    def axle(axle_id, suspension_id, wheel_id, spring, compression):
        return (
            f"     Axle \"{{{axle_id}}}\" {{\n"
            f"      Suspension Suspension \"{{{suspension_id}}}\" {{\n"
            f"       SpringRate {round(spring * ratio)}\n"
            f"       CompressionDamper {round(compression * ratio)}\n"
            f"       RelaxationDamper {round(3000 * ratio)}\n"
            "       MaxTravelUp 0.12\n"
            "       MaxTravelDown 0.12\n"
            "      }\n"
            f"      Wheel Wheel \"{{{wheel_id}}}\" {{\n"
            f"       Radius {radius}\n"
            "       Mass 30\n"
            "       BrakeTorque 30000\n"
            "      }\n"
            "     }\n"
        )

    suv_rel = f"{PREFABS}/ASH_ArmoredSUV.et"
    write(suv_rel, (
        f"Vehicle : \"{BASE}\" {{\n"
        f" ID \"{SUV_PREFAB_GUID[:-1]}A\"\n"
        " components {\n"
        '  ASH_BuggyPlowComponent "{4E1C7A2B9D3F5061}" {\n   m_bAllowBuggyUpgrades 0\n  }\n'
        '  SCR_VehicleSoundComponent "{55C2E66AD4EF2CA6}" {\n   Filenames {\n    "{2E85F3093AF07F42}Sounds/Vehicles/Wheeled/M998/Vehicles_M998_Engine.acp" "{306D7467339A1577}Sounds/Vehicles/Wheeled/SampleCar_01/Vehicles_SampleCar_01_Animations.acp" "{7A5D78E3381DF66D}Sounds/Vehicles/Wheeled/SampleCar_01/Vehicles_SampleCar_01_Horn.acp" "{BA8A5BD290F5FB34}Sounds/Vehicles/_SharedData/Destruction/Vehicles_Destruction.acp" "{0E29FA31A7D0A498}Sounds/Vehicles/Wheeled/S105/Vehicles_S105_Rain.acp" "{D2DF25DD8B4A4B62}Sounds/Destruction/Multiphase/Destruction_Multiphase_Vehicle.acp" "{465B31754AAAE693}Sounds/Vehicles/_SharedData/Crashes/Cars/Vehicles_Crashes_Cars.acp"\n   }\n  }\n'
        "  BaseLightManagerComponent \"{51E210F17D2534F7}\" {\n"
        "   EmissiveSurfaceSlots {\n"
        f"{emissive}"
        "   }\n"
        "  }\n"
        "  MeshObject \"{51DAA09FEFBFC0E7}\" {\n"
        f"   Object \"{{{body_guid}}}{body_rel}\"\n"
        "  }\n"
        "  RigidBody \"{51DAA09FECF52BBF}\" {\n"
        f"   Mass {MASS}\n"
        "  }\n"
        "  VehicleWheeledSimulation \"{731B26FCA2F19855}\" {\n"
        "   Simulation Wheeled \"{4D8B26DEA5F25978}\" {\n"
        "    Engine Engine Engine {\n"
        "     MaxPower 220\n"
        "     MaxTorque 440\n"
        "     RpmMaxPower 5200\n"
        "     RpmMaxTorque 4000\n"
        "    }\n"
        '    Clutch Clutch Clutch {\n     MaxClutchTorque 550\n    }\n'
        "    Axles {\n"
        f"{axle('4D8B26DF957A8E1C', '4D8B26DFF8859A7B', '4D8B26DFFE211745', 35, 6000)}"
        f"{axle('4D8B26DF8CF2F3D8', '4D8B26DF2B10AE05', '4D8B26DF30A4E4D7', 25, 4000)}"
        "    }\n"
        f"    InertiaOverride {round(2500 * ratio * 1.5)} {round(1300 * ratio * 1.5)} {round(1400 * ratio * 1.5)}\n"
        "   }\n"
        "  }\n"
        "  SlotManagerComponent \"{55BCE45E438E4CFF}\" {\n"
        "   Slots {\n"
        f"{wheels}"
        f"{turret_slot}"
        "   }\n"
        "  }\n"
        " }\n"
        "}\n"
    ))


if __name__ == "__main__":
    main()
