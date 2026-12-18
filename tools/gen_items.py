#!/usr/bin/env python3
import argparse
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from item_table import ITEMS

ROOT = Path(__file__).resolve().parent.parent
ITEM_BASE = "{C95E11C60810F432}Prefabs/Items/Core/Item_Base.et"
PLATFORMS = ["PC", "XBOX_ONE", "XBOX_SERIES", "PS4", "PS5", "HEADLESS"]


def guid(*parts):
    return hashlib.sha1("/".join(("ashfall",) + parts).encode()).hexdigest()[:16].upper()


def num(value):
    text = f"{value:.4f}".rstrip("0").rstrip(".")
    return text or "0"


def effect_block(item, item_id):
    effect = "ASH_DrinkEffect" if item.get("folder") == "Drinks" else "ASH_ConsumableEffect"
    lines = [f'   m_ConsumableEffect {effect} "{{{guid(item_id, "effect")}}}" {{']
    lines.append(f'    m_fApplyToSelfDuration {num(item.get("use_seconds", 4))}')
    for key, attr in (("food", "m_fFood"), ("water", "m_fWater"), ("blood", "m_fBlood"), ("warmth", "m_fWarmth")):
        if item.get(key):
            lines.append(f"    {attr} {num(item[key])}")
    if item.get("cures_infection"):
        lines.append("    m_bCuresInfection 1")
    if item.get("tests_illness"):
        lines.append("    m_bTestsIllness 1")
    if item.get("cures_poison"):
        lines.append("    m_bCuresPoison 1")
    if "poison_chance" in item:
        if item["poison_chance"]:
            lines.append(f"    m_fPoisonChance {num(item['poison_chance'])}")
        lines.append(f'    m_sSettingsName "{item_id}"')
    if item.get("only_when_needed"):
        lines.append("    m_bOnlyWhenNeeded 1")
    if item.get("lights_fire"):
        lines.append("    m_bLightsFire 1")
    if item.get("places_stash"):
        lines.append("    m_bPlacesStash 1")
    if item.get("safe_water_minutes"):
        lines.append(f"    m_fSafeWaterMinutes {num(item['safe_water_minutes'])}")
    if item.get("house_prefab"):
        lines.append(f'    m_sHousePrefab "{item["house_prefab"]}"')
        if item.get("preview_prefab"):
            lines.append(f'    m_sPreviewPrefab "{item["preview_prefab"]}"')
        lines.append(f"    m_fClearRadius {num(item['clear_radius'])}")
    if item.get("dries"):
        lines.append("    m_bDries 1")
    if item.get("cuts_wood"):
        lines.append("    m_bCutsWood 1")
    if item.get("mines_rock"):
        lines.append("    m_bMinesRock 1")
    if item.get("reusable"):
        lines.append("    m_bDeleteOnUse 0")
    lines.append("   }")
    return "\n".join(lines)


def actions_block(item, item_id):
    if not item.get("house_prefab"):
        return ""
    return f"""  ActionsManagerComponent "{{508AB5952B584B2E}}" {{
   additionalActions {{
    SCR_PickUpItemAction "{{51EC842E3A187379}}" {{
     ParentContextList {{
      "default"
     }}
     UIInfo SCR_ActionUIInfo "{{51EC842E413D3E1D}}" {{
      Name "#AR-Inventory_PickUp"
      m_sIconName "pick-up"
     }}
    }}
    ASH_BuildHouseAction "{{{guid(item_id, "build")}}}" {{
     ParentContextList {{
      "default"
     }}
     UIInfo UIInfo "{{{guid(item_id, "buildui")}}}" {{
      Name "Place house"
     }}
     Duration 5
    }}
   }}
  }}
"""


def prefab(item):
    item_id = item["id"]
    dims = " ".join(str(d) for d in item.get("dimensions", [5, 5, 5]))
    mesh = item.get("mesh")
    mesh_block = ""
    if mesh:
        mesh_block = f"""  MeshObject "{{{guid(item_id, "mesh")}}}" {{
   Object "{mesh}"
  }}
"""
    # The controller needs an animation attachment to deliver item-use completion.
    # A drink uses the canteen during the gesture to keep the static siphon out of the camera.
    drink = item.get("folder") == "Drinks"
    use_model = ""
    model_attribute = ""
    if drink:
        command = "CMD_Item_Action"
        graph = "{A3C6C4D92BA4D309}Assets/Items/Equipment/workspaces/Canteen_US.agr"
        player = "{4A7690194B14941A}Assets/Items/Equipment/workspaces/Canteen_US_player.asi"
        pose = f'     AnimationInstance "{player}"'
        use_model = "   m_bAlternativeModelOnAction 1\n"
        model_attribute = """     SCR_AlternativeModel "{72DD339080DFE722}" {
      m_sAlternativeModel "{96CDF4C0166F696E}Assets/Items/Equipment/Canteens/Canteen_US/Canteen_US_01.xob"
     }
"""
    else:
        command = "CMD_HealSelf"
        graph = "{883777E45A6C4DA1}Assets/Items/Medicine/Workspaces/Gauze_01.agr"
        player = "{79BD98038DD60F88}Assets/Items/Medicine/Workspaces/Gauze_01_player.asi"
        pose = """     AnimationInstance "{4FCBEA45CAEBC9C0}anims/workspaces/player/player_main_1h.asi"
     AnimationIKPose "{3E5C93E85F05C6B5}Assets/Weapons/Grenades/RGD5/anims/anm/p_rgd5_ik.anm"
""".rstrip()
    return f"""GenericEntity : "{ITEM_BASE}" {{
 ID "508AB2013EEE1E00"
 components {{
  InventoryItemComponent "{{5222EB4D0C73006B}}" {{
   Attributes SCR_ItemAttributeCollection "{{5222EB4D0A2B466B}}" {{
    ItemDisplayName SCR_InventoryUIInfo "{{5222EB4D07D865FA}}" {{
     Name "{item["name"]}"
     Description "{item["description"]}"
    }}
    ItemPhysAttributes ItemPhysicalAttributes PhysicalAttributes {{
     SizeSetupStrategy Manual
     ItemDimensions {dims}
     ItemVolume {item.get("volume", 100)}
    }}
    ItemAnimationAttributes ItemAnimationAttributes "{{{guid(item_id, "anim")}}}" {{
{pose}
     AnimationAttachments {{
      AnimationAttachmentInfo "{{685AB1F8F9A7EBC8}}" {{
       AnimGraph "{graph}"
       AnimInstance "{player}"
       BindingName "Gadget"
      }}
     }}
    }}
    CustomAttributes {{
{model_attribute}     ItemActionAnimAttributes "{{{guid(item_id, "action")}}}" {{
      AnimationGraphTemplate "{{DFFC0A34A77ADCB4}}anims/workspaces/player/player_main.agr"
      ActionAnimationCommandName "{command}"
      ActionAnimDuration {num(item.get("use_seconds", 4))}
      AllowMovementDuringAction 1
     }}
    }}
   }}
  }}
{mesh_block}  RigidBody "{{{guid(item_id, "rigidbody")}}}" {{
   Mass {num(item.get("mass", 0.3))}
   LinearDamping 0.5
   AngularDamping 0.5
   ModelGeometry 1
  }}
{actions_block(item, item_id)}  SCR_ConsumableItemComponent "{{{guid(item_id, "consumable")}}}" {{
{use_model}   m_eAnimVariable ADRIANOV
   m_eUseMask 7
{effect_block(item, item_id)}
  }}
 }}
}}
"""


def meta(resource):
    configs = "\n".join(
        f"  EntityTemplateResourceClass {p} {{\n  }}" if p == "PC" else f"  EntityTemplateResourceClass {p} : PC {{\n  }}"
        for p in PLATFORMS
    )
    return f"""MetaFileClass {{
 Name "{resource}"
 Configurations {{
{configs}
 }}
}}
"""


def main():
    parser = argparse.ArgumentParser(description="Generate Ashfall consumable item prefabs from tools/item_table.py")
    parser.add_argument("--allow-missing-mesh", action="store_true", help="also write items that have no mesh yet")
    args = parser.parse_args()

    written, skipped = [], []
    for item in ITEMS:
        if not item.get("mesh") and not args.allow_missing_mesh:
            skipped.append(item["id"])
            continue
        rel = f"Prefabs/Items/{item['folder']}/{item['id']}/ASH_{item['id']}.et"
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(prefab(item))
        meta_path = path.with_name(path.name + ".meta")
        if not meta_path.exists():
            meta_path.write_text(meta(f"{{{guid(item['id'], 'prefab')}}}{rel}"))
        written.append(f"{{{guid(item['id'], 'prefab')}}}{rel}")

    for resource in written:
        print(resource)
    if skipped:
        print(f"skipped (no mesh yet): {', '.join(skipped)}", file=sys.stderr)


if __name__ == "__main__":
    main()
