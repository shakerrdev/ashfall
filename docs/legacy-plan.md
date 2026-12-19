# Ashfall  /  Legacy interaction & Gear
Native v1 engineering build and browser reference

**Status** — The packaged addon passed a scripted local Arland test. The master defaults to off. Read the [current checklist, configuration and limitations](legacy-status.md), [catalog coverage](legacy-coverage.md) and [evidence register](legacy-reference.md). The walkthrough below describes the browser prototype. Unchecked production tests remain release gates.

**Replace inventory gameplay with server-enforced Legacy slots.** A client preference can change the controls, but all clients on an Ashfall Legacy server follow the same economy. On foot, a small action symbol tells you what a wheel click will do. Scroll for other actions. G opens one Gear window. A player should be able to loot a wreck, put supplies straight into a bag, eat from their pockets and open a house without learning a second set of controls.

[Open the interactive prototype](https://shakerrdev.github.io/ashfall/static/legacy.html) in a desktop browser. The top strip simulates aiming. The footer explains the controls. Both sit outside the proposed game HUD.

## Walkthrough and test cases

1. Aim at Loot pile. Roll the wheel, then right-click. The list should disappear. Press the wheel once to open Gear directly.
2. On Water bottle, press ▶. The pile loses one, your pockets gain one. Press Open bag and ▶ again. The second bottle goes straight into your pack.
3. Choose Clear ground. Press G, then Open bag. The pack now appears on the left. Press ▶ to move the bottle to your pockets. Right-click its picture and choose Drink.
4. Choose House door. Click the wheel to open, then scroll to inspect the new default. Choose Locked SUV and press G. You should see your own gear with no vehicle contents. Close Gear, choose Unlock vehicle and enter demo PIN 1234. Press G for SUV cargo. Close Gear and scroll to Lock vehicle to relock with the same PIN.

5. Reset and press G at Loot pile. Select Patrol pack with ▶. Inspect the ALICE row to check its contents. Swap back. Use Drop backpack or drag it to the left list. Drag its row to the equipment pane to equip it again. The same operation stores a loaded pack in unlocked cargo.
6. Reset and take three scrap metal from the pile. Upper pockets now read 11/12. Try taking another scrap from the unlocked SUV. One free slot cannot accept a three-slot item. Open the bag to load it there instead.

7. Reset. Scroll at Loot pile and select Open Patrol pack. The left column shows the pack on the ground. Choose Open bag · ALICE. Move the bottle right, then left. Both packs stay in place. Escape returns to the pile.
8. Choose Clear ground, press G, drop the ALICE and close Gear. Press the wheel to open it without wearing a pack. Take a can, close Gear and scroll to Take ALICE. Check the remaining contents.
9. Unlock the SUV with 1234. Open Gear and store the ALICE. Turn on **Allow opening packs inside cargo** below the scene. Choose Open ALICE, then turn the option off. You should return to cargo immediately. To test pack-to-pack access, leave the ALICE in the SUV, equip the Patrol pack from the pile and return to the unlocked SUV with the option enabled.

10. Reset and scroll to Switch to sidearm. Press G and check the HELD label. Move the sidearm left into the pile. The rifle becomes active and the switch command disappears. Move the rifle left too. Both slots should show EMPTY. Recover either weapon with ▶.

11. Reset and press G. Take a full rifle magazine, press R and find the partial magazine in upper pockets. Take the optic and choose Attach optic. Transfer the carbine into Gear. The rifle goes to the pile with its optic and loaded magazine. Take it back and remove the optic.
12. Take night vision at the pile. Try the dedicated devices by right-clicking their icons. Close Gear to see the effects. Select Corpse and Search body to recover the GPS, painkillers and spare supplies. Use a dressing, a bandage and painkillers to clear the three starting conditions.
13. Reset, unlock the SUV and try Repair wheel without supplies. Enter as driver, switch to passenger and get out. Open SUV cargo and take the toolbox and spare wheel. Repair the wheel. The spare is consumed and the toolbox remains. Test depositing both weapons while loose cargo is full.

The offline study uses two independent loaded packs, a ground location, one pile, one body and a sample SUV. Scroll the left list to reach all rows. Select a row for a description and applicable action. Stripes reserve extra cells. Reset restores the sample. No firing, driving, world placement, animation, persistence or networking is simulated. The device readouts, map, health values, quotas and equipment compatibility are examples for testing.

## Fidelity contract

Use the [OA manual, Basic Controls and Action Menu](https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/65700/manuals/ARMA2OA_manual.pdf) for wheel, cursor default, left click, right click and G. Use the [2012 DayZ player guide, Loot and weapons](https://forums.dayz.com/topic/84086-basic-controls-guide-for-new-players/) for bag routing, pocket use and weapon selection. Treat OA and the mod as separate references.

The [Origins changelog](https://germandayz.gg/forum/thread/7930-dayz-origins-1-7-8-5/) documents backpack changes. The [Japanese Origins guide](https://w.atwiki.jp/arma2dayz/pages/233.html) describes separate medical storage with a dedicated bag. Ashfall's docs/origins-wiki/gear.md also identifies the toolbox and toolbelt. Use late Origins 1.8.3 as a provisional comparison target. The basic mod guide cannot settle those details.

Before calling a build faithful, record version, resolution and HUD scale alongside reference observations. Check a door, two adjacent actions, loot with and without a bag, a full pack, toolbelt, medical storage, corpse, driver seat and locked cargo. Record first wheel direction, wrapping, list timeout, selected row on reopen, click versus double-click, right-click options, slot counts, costs, and how the menu closes. Use matched input sequences to compare outcomes. Keep unknowns open until observed. Draw Ashfall artwork separately.

## Equipment coverage

The menu offers a switch only when a second weapon is equipped. Gear exposes each slot even when empty. Clicking a filled slot selects that weapon. The arrows transfer it. Removing the active weapon selects the remaining weapon or leaves hands empty. Returning a weapon to an empty loadout selects it. These fallback choices are prototype decisions.

The demo uses 10 packed slots for the rifle and 5 for the sidearm, based on a [2013 DayZ mod discussion](https://forums.dayz.com/topic/121733-how-do-backpacks-work-since-the-latest-patch/). Confirm against the target Origins version. The SUV counts each weapon against a separate weapon quota. The sample carbine occupies ten packed slots. When taking another primary, the old primary returns to the source with its optic and magazine. Both examples have equal packed cost. Production swaps must check both resulting capacities.

| Feature | Mockup status | Remaining validation or implementation |
|---|---|---|
| Rifle and sidearm | Select, switch, drop, recover, pack and store | Track actual equipped entities, held state, replacement conflicts and interrupted changes. |
| Ammunition | R chooses a fuller compatible pocket magazine. Selecting a magazine allows manual loading. The old magazine keeps its count. | Test arbitrary round counts and game reload events. |
| Attachments | One removable optic compatible with both primaries. | Expand attachment combinations and confirm version-specific compatibility. |
| Dedicated gear | Map, compass, watch, GPS, binoculars and night vision have slots and simulated effects | Check map, watch, GPS, optics, night vision, flashlight and medical storage against Origins. |
| Item actions | Food, water, bleeding, wounds and pain respond to item use. A pouch holds one dressing and one painkiller. | Apply actual character effects, durations, cancellation and tool interactions. |
| World interactions | Door, pile, packs, corpse, SUV lock, driver and passenger positions and wheel repair | Connect to native seat and repair actions. Cover salvage, construction, tents and house storage. |
| Multiplayer | Offline only | Verify server authority, simultaneous access, reconnect and save migration. |

## Which packs can be opened?

A [2012 DayZ inventory guide](https://forums.dayz.com/topic/691-guide-gearinventory/) describes opening a dropped pack and transferring its contents directly to a newly equipped one. Adopt this for Legacy. The exact menu labels and ordering remain provisional for Origins.

[Contemporary tent reports](https://forums.dayz.com/topic/5334-issue-with-backpack-contents-saving-in-tents/) describe storing loaded packs and losing contents on restart. [Origins vehicle tables](https://dayz.wiki.gg/wiki/DayZ_Origins/Vehicles) list pack capacity. Neither establishes that the player could open a pack in place inside cargo. Keep this option **off by default** pending late Origins evidence. The browser checkbox simulates a server setting. In Ashfall only the server grants this access.

- A loose pack is an independent target. Offer Open, Take and Gear. Open works even with an empty equipment slot. Take equips or exchanges the whole pack after validation. If two packs are nearby, bind each action to its entity, even when names match. The demo keeps Gear first on the mixed loot pile and Open first on otherwise clear ground.
- An authorized vehicle, tent, house or safe can expose a stored pack when the option is enabled. The demo covers the SUV. When disabled, allow retrieval or exchange without browsing the contents. A locked parent hides even the pack's existence.
- Open the external pack as the left source. Keep its parent available for Back. The right side starts on pockets. Open bag switches only the right side to the worn pack. Close bag reverses that switch. Never offer whole-pack moves into another pack.
- For every move verify the player can still access the original parent, the selected pack still belongs there, both endpoints are distinct and the worn pack is unchanged. Check slot cost against the receiving pack, independently of parent cargo space. Reject stale requests on pickup, swap, relock, settings change or loss of reach. Invalidate child views and refresh only still-authorized parents. Preserve exact contents across restart.

## Input and display rules

| State | Input | Expected result |
|---|---|---|
| World | Aim | Only a valid default gets a small symbol. No persistent stack of prompts. |
| World | Middle click | Invoke that default once. With no default, do nothing. |
| World | Wheel | Reveal a narrow left-hand list with one highlighted row. Start on the default pending reference timing. |
| List | Wheel up/down | Move one row per detent. Preserve selection by action and target while labels refresh. |
| List | Left or middle click | Confirm once. Consume both press and release so the weapon cannot fire. |
| List | Right click | Cancel without aiming down sights. Outside the list, leave ordinary aiming alone. |
| World or list | G | Open personal Gear with the permitted focused source if present. No automatic sweep of nearby crates. |
| Gear | Select row, ◀ or ▶ | Inspect the item, then move one eligible instance in that direction. Never transfer on hover. |
| Gear | Select backpack, Open bag / Close bag | Change the two endpoints in place. No additional panel. |
| Gear | Right-click carried icon | Show only valid verbs, such as Eat or Drink. Move an item out of the bag before using it. |
| Gear | Escape | Dismiss item popup first, then return from an external pack to its parent, then close Gear. G toggles Gear in this proposal. |

Keep a compact right-hand equipment view with primary, sidearm, pack, navigation equipment, upper and lower pockets and toolbelt. Show the pack contents there when the right endpoint is the pack. Show the selected item's description below. Keep arrows sufficient for all transfers. Avoid search, radial menus, drag requirements and modern sorting in the first pass.

### The two columns are the inventory model

| Focus when Gear opens | Bag | Left count | Right count | ▶ does this |
|---|---|---|---|---|
| No source | Closed | Drops at this spot | Carried gear | Pick back up |
| No source | Open | Backpack | Carried gear | Unpack |
| Loot / accessible cargo | Closed | Source | Carried gear | Take |
| Loot / accessible cargo | Open | Source | Backpack | Stow directly |
| External pack | Closed | Loose or authorized stored pack | Carried gear | Take into pockets |
| External pack | Open | Loose or authorized stored pack | Worn pack | Transfer directly between packs |

◀ reverses the operation. Empty counts disable that direction. Keep dropped items available until movement or invalidation. Freeze the source identity on open. If it disappears, closes, locks or goes out of range, cancel pending selection and close the view. Never reinterpret a cargo deposit as a ground drop. Locked cargo must reveal neither names nor counts.

## What Reforger can support

| Work | Evidence and implementation decision |
|---|---|
| Collect current actions | Strong starting point. [SCR_InteractionHandlerComponent](https://community.bistudio.com/wikidata/external-data/arma-reforger/ArmaReforgerScriptAPIPublic/interfaceSCR__InteractionHandlerComponent.html) inherits GetCurrentContext and GetFilteredActions. Read after collection, pair each action with its eligibility flag and compare against vanilla. Preserve context, action identity, dynamic names and hidden states. |
| Confirm selected action | Highest technical risk. Inspect the installed handler's selection, listener and hold lifecycle. Prove a chosen row can use the normal start, progress, cancel and completion path. Enumeration alone does not establish this. Avoid direct PerformAction calls. If arbitrary selection is unavailable, drive the native selection and mirror its order. Retain native UI for unsupported contexts. |
| Show Gear | Use a separate menu preset following Scripts/Game/Ashfall/UI/Menu/ASH_CodeLockMenuUI.c and ASH_DevMenuUI.c. Inspect [SCR_InventoryMenuUI](https://community.bistudio.com/wikidata/external-data/arma-reforger/ArmaReforgerScriptAPIPublic/interfaceSCR__InventoryMenuUI.html) for open, close and storage subscriptions. Route both G and authorized storage opens through one entry point. Test whether stock UI can be suppressed cleanly before replacing it. |
| Move a real item | [InventoryStorageManagerComponent](https://community.bistudio.com/wikidata/external-data/arma-reforger/ArmaReforgerScriptAPIPublic/interfaceInventoryStorageManagerComponent.html) exposes TryMoveItemToStorage with a callback. Resolve a concrete destination storage. Trace pickup, drop, equipment and stack handling separately in the installed game. Never delete and respawn an item to move it. |
| Required slot economy | Make Ashfall own capacity, eligibility, equipment and transfer outcomes. Reuse Reforger entity identity, replication, animation and persistence where they satisfy these rules. Prove server enforcement on every entry point before rollout. |

## Required slot economy

The [historical DayZ inventory breakdown](https://github.com/sfscriv/DayZ-Improvements/issues/4) describes the original 12 / 8 / 12 layout before proposing changes. The [2012 item guide](https://lazydayzdays.blogspot.com/2012/08/dayz-how-it-works-your-inventory-system.html) lists scrap at three slots. Use these as baseline mod values pending late Origins comparison.

| Storage | Prototype rule | Production work |
|---|---|---|
| Upper pockets | 12 general slots. Food and water cost one, scrap costs three. | Map primary magazines, construction parts and consumables. Never spill into lower pockets automatically. |
| Lower pockets | 8 slots. One per bandage or pistol magazine. | Check sidearm ammunition and verify exceptions with Origins medical bags. |
| Toolbelt | 12, one per distinct tool in this sample. | Verify duplicate rules, dedicated navigation slots and toolbox contents. |
| Equipped | One primary, one sidearm and one backpack. HELD follows the active weapon. | Validate weapon and magazine compatibility, replacement of occupied slots, optics, dedicated gear and attachment handling. |
| Backpack | ALICE 24, Patrol 16. Contents remain inside the same pack on drop, storage or swap. | Populate all capacities from docs/origins-wiki/gear.md, including the 56-slot Adventurer. Forbid recursive packing. Test larger packs without truncation. |
| SUV | Example only, 24 loose slots, two weapons and one separate loaded pack bay. | Verify each vehicle's item, weapon and pack quotas independently. Define house, safe, stash and corpse rules. |
| Ground | Unbounded demo endpoint. | Validate placement, access, lifetime and cleanup. Prevent drops through walls and preserve contents at death. |

### Implementation order for the replacement

1. **Catalog and accounting.** Generate a coverage report for loot, crafting, rewards, spawn kits and third-party prefabs. Version a server catalog keyed by stable prefab resource with allowed compartments, slot cost per compartment, stack policy, equipment conflicts and container quotas. Missing mappings block release. Preserve unknown existing items for recovery. Separate real physical weight for movement from admission by slots.
2. **Prove authority first.** Trace pickup, quick equip, native drag, scripted grants, arsenal, vehicle loading, crafting, construction deliveries, death and persistence restore. Investigate storage overrides alongside Vehicles/ASH_VehicleLockActions.c. Attempt an over-limit transfer from each route on a dedicated server. If standard storage still admits invalid items or rejects valid ones by volume, implement dedicated Ashfall storage components and matching prefabs. Do not rely on hiding the stock menu.
3. **One transfer contract.** Request an exact entity, source, destination, expected revision and operation ID. The server verifies ownership, reach, locks and source membership, resolves item cost itself, checks the resulting contents of both endpoints and serializes conflicting moves. Reserve capacity until completion. Commit once, release reservations on failure, reconcile from actual storage and ignore repeated operation IDs. Client counts come from confirmed state.
4. **Backpack identity.** Treat a pack as one entity with child storage. Validate the entire swap before moving either pack. The old pack must have a valid destination even when the new one came from a full bay. Prefer an engine-supported exchange. If unavailable, use a recoverable server transaction with rollback and disconnect recovery, or require drop then equip until proven safe. Never empty the old pack into the new one implicitly. Charge a stored pack against its own bay, with child items charged only inside it. Close open views on ownership changes.
5. **Compatibility and migration.** Dry-run a copy of existing saves. Record stable identities, children and quantities before conversion. Preserve overflow in a persistent owner-bound, withdrawal-only recovery store. Test interrupted migration, retry, downgrade on a backup, full inventory on respawn and two concurrent users. Gate deployment on zero unexplained losses or duplicates.

**Required tests** include exact fit, one slot short, full toolbelt with spare pockets, duplicate tools, stack splitting, multi-slot removal, equipped weapon swaps, two players grabbing one pack, cancelled swaps, relock during transfer, saves with nested contents, death and restart. On every rejected move verify both inventories and child identities remain unchanged.

### Ashfall integration checklist

- [x] Create Scripts/Game/Ashfall/Legacy/ with separate input, action list, Gear view model and transfer adapter classes. Put original layouts under UI. Register through Configs/System/chimeraMenus.conf, chimeraInputCommon.conf and keyBindingMenu.conf. These resources now ship in the experimental build.
- [ ] Give focus to the active modal first, then placement, then Gear, then the action list, then gameplay. Check ASH_HousePlacement.c, PIN UI, admin menu, map, chat, optics, vehicle controls and existing G / middle mouse bindings. Suspend custom listeners when a conflicting mode owns input. Restore them once on exit. Clear stale state on death, respawn, possession change and disconnect.
- [ ] Reuse ASH_OpenHouseStorageAction in Houses/ASH_HouseStorageComponent.c and the safe subclass in ASH_SafeActions.c. Preserve house lock reasons. Vehicles/ASH_VehicleLockActions.c filters opening and cargo visibility and checks storage operations. Preserve every check. The trunk animation in Scripts/Game/UserActions/SCR_CarTrunkUserAction.c is distinct from cargo access.
- [ ] Verify ordinary doors, water, wreck salvage, house actions and vehicle seats through the handler. Add personal Gear and weapon commands separately if absent. Keep existing timers and interruption rules. A PIN prompt hands control to the existing dialog.
- [ ] Build rows from real item identities. Split differing condition, contents, ammo, attachments or state. Track the exact source, destination and item through the request. Allow one outstanding move initially. Rebuild counts after authoritative updates, show rejection without optimistic changes and resync on timeout. Never retry a move blindly.
- [ ] Bind right-click verbs through existing use actions and effects such as Consumables/ASH_ConsumableEffect.c. Enforce existing restrictions and animation. Resolve accessible worn containers explicitly. Exclude pack descendants from pocket counts and keep unsupported items reachable through a native fallback.
- [ ] Verify bidirectional transfers with empty, full and nearly full packs. Verify no intermediate pocket use, even with full pockets. Test opening without a worn pack, identical pack names, parent lock changes during transfer, concurrent pickup and reloading stored packs after restart. Reject remote requests for disabled cargo browsing.
- [ ] Test Gear against a real pile, corpse, backpack, vehicle and house. Do not expose a source through G that its normal action would deny.

## Delivery order and release gates

1. **First playable slice with slot enforcement** — One unlocked door and one loot pile. Prove wheel selection, middle default, left confirm, right cancel, G, a real bottle moving both ways, a rejected three-slot item with two cells free, server rejection via native controls and immediate return to native controls. Test on a dedicated server with two clients. Stop here if one click also fires, zooms, performs twice or opens two menus.
2. **Backpack and item use** — Prove loaded pack drop, pickup, swap and storage with child identity preserved. Implement the four base and two external-pack endpoint pairs, drop and recovery, full storage rejection, mixed condition rows and one real consumable. Verify item identity and total quantity before and after each transfer. Two clients taking the final item must yield exactly one success.
3. **Ashfall coverage** — Test locks changing mid-transfer, PIN entry, moving away, destroyed containers, interrupted holds, restrained players, seats, placement and reconnect. Verify persistence after restart. A native player and Legacy player must see the same result.
4. **Fidelity pass** — Compare with the recorded Origins cases. Finish equipment slots, item art, sounds, scale and timing. Test 720p, 1080p and ultrawide. Identify any interaction still requiring native fallback in release notes.
5. **Required release gate** — Complete the catalog, equipment, vehicle quotas, recovery and migration tests. Resolve every known native bypass and compare pocket and pack outcomes against the reference matrix. No UI-only release counts as complete.

Default to Legacy controls for the replacement build once checks pass. Offer native control fallback only when the server enforces identical outcomes. Keep key mappings, text scale and timing client-configurable. Version server rules independently. Restoring the previous economy requires a verified save rollback or reverse migration.

**Validation boundary.** The original study was offline. The native implementation has since compiled in silent Workbench and passed offline checks and a local Arland playtest. The browser does not verify game dispatch, server execution or saves. The [release checklist](legacy-status.md#test-record-and-remaining-release-gates) remains open.
