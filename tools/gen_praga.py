import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VANILLA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/home/claude/vanilla/files")
DIMENSIONS = json.loads((ROOT / "tools" / "blender" / "praga_dimensions.json").read_text())
ASSETS = "Assets/Vehicles/Helicopters/ASH_PragaCopter"
PREFABS = ROOT / "Prefabs" / "Vehicles" / "Ashfall"

UH1H_PILOT = (0.5672, 1.27045, 2.42431)
UH1H_ROTOR_DIAMETER = 17.46
UH1H_TAIL_DIAMETER = 2.59

GUIDS = {
    "base": "7D1E3A55C02B9F41",
    "rotor_main": "7D1E3A55C02B9F42",
    "rotor_tail": "7D1E3A55C02B9F43",
}

REMOVED_SLOTS = [
    "ShadowAO",
    "Seat_Gunners",
    "Seat_Cargo",
    r"Glass_\w+",
    r"CargoDoor_\w+",
    "VehicleSalvageActionEntity",
    "USArmyDecal",
    "Interior_TieDownPoints",
]


def xob(name):
    meta = (ROOT / ASSETS / f"{name}.xob.meta").read_text()
    return re.search(r'Name "(\{[0-9A-F]{16}\}[^"]+)"', meta).group(1)


def enfusion(blender):
    x, y, z = blender
    return x, z, y


def deck_top():
    d = DIMENSIONS
    return 2 * d["barrel_radius"] + 0.04 + d["deck"][2] + 0.07


def pilot_offset():
    d = DIMENSIONS
    pilot = (d["seat_x"], deck_top() + d["seat_height"], d["seat_y"])
    return tuple(round(pilot[i] - UH1H_PILOT[i], 4) for i in range(3))


def remove_block(text, header_pattern, indent):
    pad = " " * indent
    pattern = re.compile(rf"^{pad}{header_pattern} \{{\n(?:{pad} .*\n|\n)*?{pad}\}}\n", re.M)
    return pattern.sub("", text)


def meta(guid, path):
    return (
        "MetaFileClass {\n"
        f' Name "{{{guid}}}{path}"\n'
        " Configurations {\n"
        "  EntityTemplateResourceClass PC {\n  }\n"
        "  EntityTemplateResourceClass XBOX_ONE : PC {\n  }\n"
        "  EntityTemplateResourceClass PS4 : PC {\n  }\n"
        "  EntityTemplateResourceClass HEADLESS : PC {\n  }\n"
        " }\n"
        "}"
    )


def write_prefab(name, guid, text):
    path = PREFABS / f"{name}.et"
    path.write_text(text)
    Path(str(path) + ".meta").write_text(meta(guid, f"Prefabs/Vehicles/Ashfall/{name}.et"))
    return f"{{{guid}}}Prefabs/Vehicles/Ashfall/{name}.et"


def rotor_prefab(kind):
    d = DIMENSIONS
    if kind == "main":
        hub = enfusion(d["rotor_hub"])
        model = xob("ASH_PragaCopter_RotorMain")
        radius = d["rotor_diameter"] / 2
        zone = f'''    SCR_RotorHitZone RotorMain_Shaft : "{{526514E226D16477}}Prefabs/Vehicles/Core/Configs/HitZones/Mast_Helicopter.conf" {{
     ColliderNames {{
      "UTM_FG_RotorHub_Bottom" "UTM_FG_RotorHub_Upper"
     }}
     m_iRotorId 0
    }}
    SCR_RotorHitZone RotorMain : "{{185413B5BB8B835D}}Prefabs/Vehicles/Core/Configs/HitZones/Rotor.conf" {{
     HZDefault 1
     MaxHealth 300
     AreaOverride 4
     m_sDestructionSoundEvent "SOUND_VEHICLE_ROTOR_MAIN_DESTROYED"
     m_sDestructionParticle "{{953A9D7C014CD906}}Particles/Vehicle/Helicopter/Helicopter_UH1H_rotor_destruction.ptc"
     m_iRotorId 0
     m_RotorPointInfo PointInfo "{{5E213396A773CEEC}}" {{
      PivotID "v_rotor"
      Offset 0 0 0.05
      Angles -90 0 0
     }}
     m_fRotorRadius {radius:.3f}
     m_fRotorThickness 0.6
     m_fBladeWidth 0.3
     m_iBladeCount 2
    }}'''
        mass = 60
        sound = "SOUND_VEHICLE_IMPACT_MAIN_ROTOR"
        axis = "\n Axis Y"
    else:
        hub = enfusion(d["tail_rotor"])
        model = xob("ASH_PragaCopter_RotorTail")
        radius = d["tail_rotor_diameter"] / 2
        zone = f'''    SCR_RotorHitZone RotorTail : "{{185413B5BB8B835D}}Prefabs/Vehicles/Core/Configs/HitZones/Rotor.conf" {{
     HZDefault 1
     MaxHealth 200
     AreaOverride 1
     "Kinetic multiplier" 2
     m_sDestructionSoundEvent "SOUND_VEHICLE_ROTOR_TAIL_DESTROYED"
     m_sDestructionParticle "{{4633E739F3513EBA}}Particles/Vehicle/Helicopter/Helicopter_UH1H_rotor_tail_destruction.ptc"
     m_vParticleOffset {hub[0]:.3f} {hub[1]:.3f} {hub[2]:.3f}
     m_eHitZoneGroup TAIL_ROTOR
     m_iRotorId 1
     m_RotorPointInfo PointInfo "{{5E21339164BABE44}}" {{
      PivotID "v_rotor"
      Angles 0 0 -90
     }}
     m_fRotorRadius {radius:.3f}
     m_fRotorThickness 0.3
     m_fBladeWidth 0.12
     m_iBladeCount 2
    }}'''
        mass = 15
        sound = "SOUND_VEHICLE_IMPACT_TAIL_ROTOR"
        axis = ""
    text = f'''VehiclePartRotor : "{{76B300C2C276C07B}}Prefabs/Vehicles/Helicopters/UH1H/VehParts/Rotor/VehPart_UH1H_rotor_base.et" {{
 ID "4B42E71698F5739C"
 components {{
  MeshObject "{{4B42E716914465B9}}" {{
   Object "{model}"
  }}
  RigidBody "{{4B42E71692C2FB79}}" {{
   Mass {mass}
   CenterOfMass {hub[0]:.3f} {hub[1]:.3f} {hub[2]:.3f}
  }}
  SCR_RotorDamageManagerComponent "{{3EBB276D48AFFF41}}" {{
   "Additional hit zones" {{
{zone}
   }}
   m_sImpactSoundEvent "{sound}"
  }}
 }}{axis}
}}
'''
    return write_prefab(f"ASH_PragaCopter_Rotor{kind.capitalize()}", GUIDS[f"rotor_{kind}"], text), model


def base_prefab(rotor_main, rotor_tail):
    d = DIMENSIONS
    text = (VANILLA / "Prefabs/Vehicles/Helicopters/UH1H/UH1H_base.et").read_text()
    text = text.replace(' ID "57DA6675519A417B"', ' ID "7D1E3A55C02B9F40"', 1)
    text = text.replace('"{7FF449DB9ED11DB4}Assets/Vehicles/Helicopters/UH1H/UH1H_base.xob"', f'"{xob("ASH_PragaCopter")}"')
    text = re.sub(r"(  RigidBody \"\{51DAA09FECF52BBF\}\" \{\n   Active Active\n   Mass )\d+", rf"\g<1>{d['mass']}", text)
    text = text.replace(f"RotorDiameter {UH1H_ROTOR_DIAMETER}", f"RotorDiameter {d['rotor_diameter']}")
    text = text.replace(f"RotorDiameter {UH1H_TAIL_DIAMETER}", f"RotorDiameter {d['tail_rotor_diameter']}")
    main_path, main_model = rotor_main
    tail_path, tail_model = rotor_tail
    for old in ("{FA5CCD02954EC96E}Assets/Vehicles/Helicopters/UH1H/VehParts/Rotor/UH1H_Rotor_Main.xob",
                "{A0A132D44D76CA73}Assets/Vehicles/Helicopters/UH1H/VehParts/Rotor/UH1H_rotorblur.xob",
                "{02CC19B8725F8534}Assets/Vehicles/Helicopters/UH1H/Dst/UH1H_rotor_main_Dst.xob"):
        text = text.replace(old, main_model)
    for old in ("{E77CB2BE13D3BF8A}Assets/Vehicles/Helicopters/UH1H/VehParts/Rotor/UH1H_Rotor_Tail.xob",
                "{9349C654F01EF0EA}Assets/Vehicles/Helicopters/UH1H/VehParts/Rotor/UH1H_tail_rotorblur.xob",
                "{C754E7C7365EC687}Assets/Vehicles/Helicopters/UH1H/Dst/UH1H_TailRotor_dst.xob"):
        text = text.replace(old, tail_model)
    text = text.replace('"{31CC44C2EDD743B7}Prefabs/Vehicles/Helicopters/UH1H/VehParts/Rotor/VehPart_UH1H_rotor_main.et"', f'"{main_path}"')
    text = text.replace('"{2AE22E2B182784C6}Prefabs/Vehicles/Helicopters/UH1H/VehParts/Rotor/VehPart_UH1H_rotor_tail.et"', f'"{tail_path}"')
    for slot in REMOVED_SLOTS:
        text = remove_block(text, rf"\w*SlotInfo {slot}", 4)
    offset = pilot_offset()
    for panel in ("CockpitPanel_Top", "CockpitPanel_Main", "CockpitPanel_Bottom"):
        text = text.replace(f"    RegisteringComponentSlotInfo {panel} {{\n", f"    RegisteringComponentSlotInfo {panel} {{\n     Offset {offset[0]} {offset[1]} {offset[2]}\n")
    text = re.sub(r'  GameEnvironmentProbeEntity : "[^"]+" \{\n(?:   .*\n)*?  \}\n', "", text)
    return write_prefab("ASH_PragaCopter_Base", GUIDS["base"], text)


def main():
    PREFABS.mkdir(parents=True, exist_ok=True)
    rotor_main = rotor_prefab("main")
    rotor_tail = rotor_prefab("tail")
    base = base_prefab(rotor_main, rotor_tail)
    (PREFABS / "ASH_PragaCopter.et").write_text(f'Vehicle : "{base}" {{\n ID "8A3E1F2B6C4D5E71"\n components {{\n  SCR_EditableVehicleComponent "{{50DEB7C26B5EB312}}" {{\n   m_UIInfo SCR_EditableVehicleUIInfo "{{5298E609432D192D}}" {{\n    Name "Praga Copter"\n   }}\n  }}\n }}\n}}\n')
    print(base)


main()
