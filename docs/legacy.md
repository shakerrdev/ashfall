# Legacy Mode

**Experimental Reforger implementation, off by default.** A local Arland test verified the wheel, Gear transfers, slot refusal, item use and the return to native inventory. Dedicated-server enforcement, simultaneous transfers and save recovery still require verification. Use a disposable profile.

## Server switch

Set `legacyEnabled` to 1 in the server's `Ashfall/settings.json` and restart to opt in. Set it to 0 and restart to turn Legacy off. With the master enabled, `legacyInteraction`, `legacyGear` and `legacyEnforceSlots` control the wheel, Gear and storage rules separately. `legacyOpenCargoPacks` defaults to 0. See the [operator guide and verification record](legacy-status.md) for all settings and known gaps.

## Browser walkthrough

The following demo uses sample inventories and simulated effects. Its controls and examples are a reference for testing.

**[Open the interactive prototype](../tools/wiki/static/legacy.html)** · [Read the implementation plan](legacy-plan.md)

## Try it in a minute

1. Start at **Loot pile**. Roll the wheel over the scene and left-click **Open Patrol pack**. You can look inside without wearing it.
2. Select **Open bag · ALICE**. The Patrol pack stays on the left and your equipped pack appears on the right. Press **▶** beside the water bottle to move it straight into the ALICE.
3. Press **Esc** to return to the pile. Take a full rifle magazine, then press **R**. The old magazine returns to your upper pockets with its remaining rounds.
4. Take the carbine. It replaces the rifle, which goes back to the pile. **Reset** restores all starting items.

The buttons above the scene simulate looking at different objects. Choose **Clear ground** to manage your own equipment. Scroll inside the item list to reach the lower rows.

## Controls

| Input | Result |
|---|---|
| Mouse wheel over the scene | Open the action list and move the highlight |
| Middle click | Perform the default action or confirm the highlighted row |
| Left / right click in the action list | Confirm / cancel |
| G | Open or close Gear |
| ◀ / ▶ | Move one item toward that column |
| Right-click a carried icon | Use the item when an action is available |
| R | Reload the held weapon from a fuller compatible magazine |
| Esc | Close a popup, return from a pack or leave Gear |

## How slots work

Striped cells belong to a larger item. Try taking three pieces of scrap metal from the starting pile. Your upper pockets will have one free slot, too little for another three-slot piece. Open your backpack to change the destination.

| Storage | Prototype capacity |
|---|---|
| Upper pockets | 12 slots for supplies, rifle magazines and parts |
| Lower pockets | 8 slots for bandages and pistol magazines |
| Toolbelt | 12 slots |
| Medical pouch | One dressing and one pack of painkillers |
| Patrol pack / ALICE | 16 / 24 slots |
| Packed primary / sidearm | Costs 10 / 5 slots |
| SUV | 24 loose slots, two weapons and one loaded backpack |

Navigation equipment, binoculars and night vision have dedicated slots. Close Gear to see the effect of using a device. These capacities and readouts are examples. Exact values for late DayZ Origins still need verification.

## Other things to try

- **Corpse** — Search the body for a GPS, medical supplies and ammunition. Bandages stop bleeding, dressings treat wounds and painkillers relieve pain.
- **Locked SUV** — Choose Unlock vehicle and enter the demo PIN **1234**. Take the toolbox and spare wheel from cargo, close Gear and choose Repair wheel. Scroll to enter as driver, change seats or get out.
- **Stored packs** — Store your ALICE in the unlocked SUV. Enable **Allow opening packs inside cargo** below the scene to open it in place. This experiment starts off. A [2012 DayZ guide](https://forums.dayz.com/topic/691-guide-gearinventory/) describes opening a dropped pack, but access inside another container remains unconfirmed for Origins.

## Development status

Refreshing resets the browser scenario. The native implementation uses real entities and existing gameplay effects. The [evidence register](legacy-reference.md) records where the prototype differs from documented behavior. See the [implementation and test plan](legacy-plan.md) for release criteria.
