# Legacy Mode

**Legacy is experimental and off by default.** It adds a scroll-wheel action list, a Gear window and inventory slot limits to Ashfall. The server can switch each feature on independently. [Configure a test server](legacy-status.md#enable-disable-or-tune) or [try the browser demo](../tools/wiki/static/legacy.html).

## Using Gear in Reforger

Scroll to highlight an action. Left-click to confirm or right-click to cancel. Middle-click selects the default action. Press **G** to open Gear. These are the default bindings under **Controls → Ashfall**. The Arland run triggered actions by script, so physical input and conflicts with existing bindings still need checking.

- **Pick up an item.** Select the arrow beside it in the ground list. Check the counter above the matching group of slots.
- **Pack an item.** Choose **Open bag** with no other container selected. The worn pack appears on the left. Move an item into it, then use the opposite arrow to take it back.
- **Use supplies.** Right-click a carried item and choose an available action such as **Drink** or **Eat**. Gear closes while the character uses the item.

## Arland playtest

On 19 December 2026, two local runs used the same packaged addon on Reforger 1.9.0.42. One enabled the wheel, Gear and slot limits. The other disabled Legacy and opened Reforger’s standard inventory. The screenshots and GIFs below come from the engine. The GIFs use selected frames with adjusted timing.

| Action | Observed result |
|---|---|
| Scroll the wheel | Gear, the AK-74 and the PM appeared in the list. |
| Swap backpacks | The ALICE pack replaced the worn bag. The soda moved into the pack and back. |
| Fill the upper slots | Four cement bags used all 12 slots. The fifth stayed on the ground. Dropping one freed three slots. |
| Use a soda and a field ration | Both items left the inventory. Food and water started full, so the amount restored remains unmeasured. |

## Server switch

Stop the test server, back up its profile and edit `Ashfall/settings.json` in that profile. Keep one property per line. Set `legacyEnabled` to `1` to opt in or `0` to return to stock inventory, then restart. The other switches only apply when the master is on.

| Setting | Default | What it controls |
|---|---|---|
| `legacyInteraction` | 1 | Scroll-wheel action list |
| `legacyGear` | 1 | Gear window |
| `legacyEnforceSlots` | 1 | Slot limits, including when using the stock inventory |
| `legacyOpenCargoPacks` | 0 | Opening a backpack inside accessible cargo |

The default personal limits are **12 upper slots, 8 lower slots and 12 toolbelt slots**. See the [server settings and examples](legacy-status.md#enable-disable-or-tune) for capacities, wheel timeout, interface scale and vehicle overrides.

## What still needs testing

Use a disposable profile. Dedicated multiplayer, simultaneous transfers, locked storage and recovery after a restart still need verification. The local runs used 1280 × 720 at 30 FPS with sound off. An earlier uncapped 1440 × 810 run hit a GPU device hang. Drinks temporarily show a canteen, and the ration uses a generic treatment gesture. See the [test record](legacy-status.md#test-record-and-remaining-release-gates) for remaining checks.

## Browser walkthrough

The following demo uses sample inventories and simulated effects. Its controls and examples are a reference for testing.

**[Open the interactive prototype](../tools/wiki/static/legacy.html)** · [Read the implementation plan](legacy-plan.md)

### Try it in a minute

1. Start at **Loot pile**. Roll the wheel over the scene and left-click **Open Patrol pack**. You can look inside without wearing it.
2. Select **Open bag · ALICE**. The Patrol pack stays on the left and your equipped pack appears on the right. Press **▶** beside the water bottle to move it straight into the ALICE.
3. Press **Esc** to return to the pile. Take a full rifle magazine, then press **R**. The old magazine returns to your upper pockets with its remaining rounds.
4. Take the carbine. It replaces the rifle, which goes back to the pile. **Reset** restores all starting items.

The buttons above the scene simulate looking at different objects. Choose **Clear ground** to manage your own equipment. Scroll inside the item list to reach the lower rows.

### Controls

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

### How slots work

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

### Other things to try

- **Corpse** — Search the body for a GPS, medical supplies and ammunition. Bandages stop bleeding, dressings treat wounds and painkillers relieve pain.
- **Locked SUV** — Choose Unlock vehicle and enter the demo PIN **1234**. Take the toolbox and spare wheel from cargo, close Gear and choose Repair wheel. Scroll to enter as driver, change seats or get out.
- **Stored packs** — Store your ALICE in the unlocked SUV. Enable **Allow opening packs inside cargo** below the scene to open it in place. This experiment starts off. A [2012 DayZ guide](https://forums.dayz.com/topic/691-guide-gearinventory/) describes opening a dropped pack, but access inside another container remains unconfirmed for Origins.

## Development status

Refreshing resets the browser scenario. The native implementation uses real entities and existing gameplay effects. The [evidence register](legacy-reference.md) records where the prototype differs from documented behavior. See the [implementation and test plan](legacy-plan.md) for release criteria.
