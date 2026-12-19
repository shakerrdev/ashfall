# Legacy server settings and tests

See [Legacy Mode](legacy.md) for player controls, in-game captures and the interactive browser demo.

**Experimental, off by default.** Silent Workbench packaging and a scripted local Arland playtest passed. Dedicated multiplayer and real save recovery remain unverified. Use a disposable profile for the first deployment.

## Enable, disable or tune

Stop the test server. Merge the following keys into `$profile:Ashfall/settings.json` in the server profile. Keep the existing settings, write one property per line and restart the process. This example opts in to all three systems. The shipped master default is **0**.

```json
{
  "legacyEnabled": 1,
  "legacyInteraction": 1,
  "legacyGear": 1,
  "legacyEnforceSlots": 1,
  "legacyOpenCargoPacks": 0,
  "legacyTimeout": 5,
  "legacyScale": 1,
  "legacyUpper": 12,
  "legacyLower": 8,
  "legacyBelt": 12,
  "legacyVehicleSlots": 60,
  "legacyVehicleWeapons": 4,
  "legacyVehiclePacks": 2
}
```

- **Return to native behavior** by setting `legacyEnabled` to 0 and restarting. No live toggle or save rewrite. Existing Ashfall PINs, storage ceilings and survival systems remain.
- **Test native controls with slot limits** by enabling the master and enforcement, with interaction and Gear both 0. Keep enforcement on for any Legacy economy test. Setting it to 0 deliberately uses native capacity and omits the Legacy cell budgets.
- **Presentation** can be tested independently. The wheel uses a 1–60 second timeout. Scale is 0.70–1.15, reduced further if needed to fit the viewport. In Controls → Ashfall, remap Gear, Default, Confirm, Cancel, Back and wheel directions. R remains the native reload binding. Check existing G and mouse assignments before release.
- **Capacities** are per character, shared across eligible clothing. Each personal limit is clamped to 0–128. Cargo fallbacks are nonnegative. Per-vehicle GUID overrides take precedence, including the armored SUV at 24 loose, two weapons and one bag. Houses, safes and camps retain the capacities on their own storage components. Opening packs inside authorized cargo defaults off. Gear or slot enforcement activates the shared access checks, including guards on native navigation, list reads and open containers. Wheel-only mode leaves native inventory rules unchanged. Recursive packing is rejected by managed pack rules.
- **Configuration layers** start at `Configs/Ashfall/Legacy.conf`. Server profile keys override those defaults on startup. The server sends a versioned policy through the controller. Clients use it for presentation and preflight. There is no client capacity setter. Item costs, bag profiles and vehicle overrides are packaged content, requiring a rebuild and matching addons. Do not edit the browser prototype to change the server.

## Implementation map

| Path under Scripts/Game/Ashfall | Responsibility |
| --- | --- |
| Legacy/ASH_LegacySettings.c | Loads the catalog and server options, indexes GUIDs and profiles, handles replicated policy and startup-cached overrides. |
| Legacy/ASH_LegacyStorage.c, Vehicles/ASH_VehicleLockActions.c, Houses/ASH_HouseStorageComponent.c | Shared personal ledger and direct cargo counts. Managed universal deposits replace the scripted volume and weight admission tests. Existing lock and building limits stay in the call chain. Native mass still exists. Filtered, hand, loadout and equipped weapon hooks handle additional entry points. |
| Legacy/ASH_LegacyInteraction.c | Extends the player controller handler. Native context collection, GetFilteredActions, aggregation, eligibility refresh, action start, progress, interruption and engine dispatch remain intact. Extra commands open Gear or switch real weapons. The stock action display is suppressed when the wheel is enabled. |
| Legacy/ASH_LegacyGearUI.c, Legacy/ASH_LegacyTiles.c | Intercepts manager opens and consumes the requested storage or loot target. Uses pooled frame children, native item previews, actual magazine counts, descriptions, arrows, medical positions, reserved cells and scrollable ranges. Refreshes on requests and every 400 ms while open. |
| Legacy/ASH_LegacyTransfer.c, Legacy/ASH_LegacyAuthority.c | Owner RPC binds actor, item, source storage, external root, nested and worn bags, expected swap and signed operation number. The server re-resolves membership, access, reach, DLC ownership and destinations, reserves conflicting Gear operations and uses engine insert, move, remove, swap or ground replace. Completion checks parent membership. No optimistic item edits, deletion, clone or blind retry. |
| Legacy/ASH_LegacyUse.c | Uses native consumable handling or the first eligible hit zone and animation after the requested gadget reaches the hand. Gear uses the character's own equip and reload APIs. Mounts are limited to compatible parts of the held weapon. |
| UI/layouts/Menus/Ashfall and Configs/System at repository root | Gear preset, reusable tile and wheel layouts, input contexts and binding entries. The original code lock, placement, admin and survival handlers retain their own state. |

## Storage and action contracts

The left side is ground or one focused source. With no source, Open bag puts the worn bag on the left. With a focused source, Open bag puts the worn bag on the right. A loose or permitted stored bag can itself be the source. Direct moves never use personal pockets as staging. Back leaves a nested pack. Closing or invalidating an open view never converts a deposit to a drop.

One entity occupies one row unless the row groups ordinary Ashfall food or drink with matching prefab and no damage, magazine or storage components. The numerical count is an entity count. Grouping and reserved visual cells do not merge or split items. Magazine rounds, attached parts, condition and children stay on their entities. Loaded non-pack clothing is rejected on managed deposit/equip to prevent concealed extra capacity. Empty it through an available authorized route before moving it.

Each independent operation is issued once. Unexpected parent, actor or exchange changes reject it. A native failure or 15-second callback timeout releases the Gear reservation and asks the player to reconcile against current state. The timeout cannot undo a late engine commit. The code does not perform a second speculative move. The native engine remains responsible for atomicity, replication and persistence. Concurrent native inputs do not share the Gear reservation. Storage hooks are intended to enforce the final ledger there. Dedicated-server proof is required.

### Extending it

1. Add the real prefab and include its literal resource in the appropriate roster. Edit `tools/legacy/catalog.py` for category, cost and profile. Run `python tools/legacy/catalog.py` from the repository root. Inspect the generated [coverage](legacy-coverage.md) and `Configs/Ashfall/LegacyCatalog.conf`. Each item row is GUID, category, packed cost, profile and fallback name. A GUID is the stable part of the prefab resource. Dynamic strings and third-party donors need explicit review. Unmapped items in managed stores block admissions rather than becoming cheap filler.
2. Keep the native display name and description in the item's UI info. Author actual effect, animation, attachment and gadget metadata on the prefab. New world actions must use the normal action manager and eligibility methods. For an inventory verb, extend Gear's Verb and Use with the same checks and a native operation. Never invoke PerformAction directly.
3. Add a pack family to the generator's profile table and assign its donor. A profile stores cells, weapon quota and pack bays. Leave the last zero for bags. Weapon costs apply inside packs as well as a weapon quota. Building profiles live on the existing limited storage prefab. A novel storage family needs explicit WorldAccess, Accessible, Limits and endpoint routing checks, including ancestry and destruction.
4. Rebuild, run `python tools/legacy/test_legacy.py`, then repeat the release matrix below. Compare [historical evidence](legacy-reference.md) before changing any assumed cost.

## Save safety and diagnostics

The original persistence serializers and tracking remain in charge. The admission checks use Ashfall's existing server-load exception. There is no automatic conversion or deletion pass. Unknown and overfull restored inventories may require withdrawal under the previous configuration. Preserve the entire original server profile including world and player state, make a disposable copy, record persistent item IDs, container relationships and state, then test on that copy. If anything is missing, stop, restore the untouched backup and restart with the master off. Never downgrade over the only copy. A tested persistent owner-bound overflow store and automatic reverse migration are outstanding.

`python tools/legacy/audit.py before.json --after after.json` reads normalized manifests, never live saves. It reports duplicate IDs, unknown GUIDs, overflow, nested packs and identity or state changes. Use `contents` for storage children, and keep attachment IDs, rounds, condition, ownership and quantities as fields on the item. Compare only transfers where those fields should stay constant. Intentional moves change parents, so verify the expected source and destination separately. This example describes the input schema.

```json
{"version":1,"stores":[{"id":"player-1","type":"personal","limits":{"upper":12,"lower":8,"tool":12},"items":[{"id":"mag-17","guid":"8B853CDD11BA916E","rounds":3}]}]}
```

Use `ground` for loose loot or `cargo` with `cells`, `weapons` and `packs` limits. Every item needs a distinct ID. This is a read-only preflight for controlled data. Export from an actual persistence backend is not implemented.

## Test record and remaining release gates

- [x] Inspect the full prototype and plan, existing grant sites, locks, storage, placement and survival effects. Compare manuals, player guides, changelog, local roster and installed Reforger scripts.
- [x] Compile Game scripts and pack the full addon with silent Workbench ResourceManager. Inspect the package for scripts, layouts and configuration. Separate diagnostics include ARY string-table GUIDs, a Steam stats request failure and UI resource leaks on shutdown.
- [x] Run 16 offline rule and wiring tests, including exact fit, overflow, partial magazine conservation, duplicates, medical allocation, bag and vehicle limits, repeated migration preflight, binding references and 75 mathematical viewport/scale combinations. These tests use a Python model and source checks, including regressions from the Arland run.
- [x] Run the packaged addon on Arland in Reforger 1.9.0.42 using disposable local profiles. A separately packaged test addon set input action values, invoked Gear click handlers and captured engine screenshots. The delivered package excludes that helper. The run used 1280 × 720, a 30 FPS cap, default scale, sound off and no backend. Physical bindings, sound and remote clients still need testing.
- [x] Check the enabled wheel with two equipped weapons, open Gear, pick up a soda, swap the worn pack for an ALICE pack, move the soda into the pack and back, and drink it. Check the actual item parents. Fill 12 upper cells with four cement bags. Refuse a fifth with unchanged counts. Drop one, take a field ration and use it. The final inventory had three cement bags, no soda or ration and the ALICE pack still equipped.
- [x] Restart with the master off. The wheel stayed inactive and the stock SCR_InventoryMenuUI opened.
- [ ] Repeat on a disposable two-client server with all systems off, then wheel only, Gear only, enforcement with native UI, all enabled, and nested access both ways. Restart and reconnect for each policy. Relock a container during native navigation with Gear off, then repeat with Gear on and slot enforcement off. Check the server's Legacy startup log and confirm a client cannot change capacity.
- [ ] With two clients, aim at a door, adjacent actions, a registered timed action and an empty area. Scroll both ways, hold and release each confirm button, cancel with RMB/Escape, change target mid-hold and let the timer expire. Verify one result, no shot, aim, zoom or grenade, native R, no stale HUD. Repeat with map, chat, F6, placement, PIN, optics, vehicle entry/exit, death and possession change.
- [ ] Use F6 on test characters. Fill upper with three cement bags, firewood and soda, then try another three-cell deposit after freeing just two cells. Fill lower independently. Try duplicate pliers, equipped weapons, loaded clothing, unknown items and six kit types. Repeat via world pickup, native drag, quick equipment, grant, crafting, salvage, construction, spawn kit and persistence. Attempt packed weapons that exceed native volume. Check no unrelated volume rejection and no extra primary.
- [ ] Test all six endpoint pairs, two identical packs, held and spare magazines at distinct round counts, detach/reattach an optic, direct full-bag exchange with unequal costs, dropped pack retrieval and child access during relock. Check state and identities before and after each success or refusal. Test actual eating, drinking, treatment, tool and placement durations and interrupt each.
- [ ] Verify authorized and locked house, safe, stash, tent, cargo, corpse and driver/passenger access. Move the vehicle, change ownership, relock or destroy the parent during use. Verify no cached or native display reveals locked contents. Both users take the same final item/pack, then race to deposit into one remaining cell. Repeat at high latency, disconnect, die, respawn, reconnect and restart. Exactly one winner and no lost IDs.
- [ ] Inspect rendered 720p, 1080p, 1440p, 4K and ultrawide at multiple UI scales, with long translated labels, overflowing lists and 56 cells. Compare actual footage for timing, input conflicts, cursor glyphs, sound, first selection and contrast. Native-only or unsupported cases must be listed before rollout.

### Observations from the December 2026 playtest

The test used the local asset checkout. The retired SUV prefab now points to the current vehicle. Obsolete sample car and buggy fields were replaced. Vehicle handling, collision, damage and all model variants still need a driving test. Gear fixes covered clipped labels, item previews and equipped weapon discovery.

Drinks temporarily show the native canteen during use. The field ration uses a generic treatment gesture and the engine logs an unidentified healing item type in analytics. Other consumables and interruption timing need individual checks. The player started at full food and water, so this run verifies use and removal. Measure the actual stat changes on a hungry and thirsty character.

One earlier uncapped 1440 × 810 run ended with DXGI_ERROR_DEVICE_HUNG while opening Gear. The capped 720p runs completed. The cause is unresolved. Logs also include ARY string-table errors, stock UI and mission diagnostics, an invalid random range during world initialization without a useful call stack, and shutdown resource leaks.

**Open risks** include virtual or unreplicated item IDs (Gear rejects unresolved references), specialized storage proxies, native equipment compatibility, modded or dynamic grants, locked-container replication, server-side visibility traces to large buildings, late callbacks, separate stack quantities, the exact medical donor, full build and repair interactions, tool/device coverage, HUD scale and native fallbacks. GPS and NVG lack verified donors. No exhaustive bypass, rollback, persistence or multiplayer certification is claimed.
