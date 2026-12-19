# Testing checklist

Everything below compiles, but most of it was written without a playtest. Tick items off as you try them in game (`Play Ashfall.cmd`). F6 opens the dev menu, `#ash help` lists chat commands.

## Legacy Mode

- [x] Run a local scripted Arland check with Legacy enabled and disabled. Confirm Gear, backpack exchange, transfers, slot refusal, drink and ration use, and native inventory fallback.
- [ ] Complete the [Legacy test matrix](legacy-status.md#test-record-and-remaining-release-gates) on a disposable two-client server. Keep it disabled in production until access, item conservation and migration are proven.

## Survival

- [ ] Eat each food and drink, use the heat pack, antibiotics and a vanilla canteen
- [ ] Sprinting while hungry or thirsty drains stamina faster
- [ ] Rain and swimming make you wet and cold, shelter and vehicles warm you
- [ ] Wearing more clothes slows cooling (`#ash rate 20` speeds things up)
- [ ] Stand next to a lit fireplace: status shows WARM and wetness drops
- [ ] Use firewood: a campfire appears in front of you and goes out after 20 minutes
- [ ] Use the camp shovel next to a tree: you get firewood, the shovel stays
- [ ] Use a well or water pump: water goes up and canteens refill
- [ ] Crouch still in a pond or river: status shows DRINKING
- [ ] Stand next to an infected player for a few minutes: you may get infected too
- [ ] Use a stash crate: a wooden box appears and you can store items in it
- [ ] Empty the box and use "Pack up crate": you get the stash crate item back

## Loot

- [ ] Houses, shops, pubs, drugstores, sheds, farms, fuel stations and military buildings get loot (`#ash loot`, `#ash loot debug`)
- [ ] Weapons come with magazines
- [ ] Loot does not appear inside walls
- [ ] `#ash crash` spawns a wreck with smoke and military loot

## Zombies

- [ ] `#ash zombies 3`: zombies appear near you, wander, notice you, chase and hit
- [ ] Hits cost blood, sometimes cause bleeding or infection
- [ ] Crouching and prone let you get closer, sprinting and gunshots draw them in
- [ ] Zombies cannot hurt you inside a vehicle
- [ ] Killed zombies sometimes drop an item, kills show on the F7 monitor
- [ ] Soldier zombies appear near military buildings
- [ ] Zombies far away from everyone disappear
- [ ] Set `"zombiesSprintExperimental": 1` in the settings file: zombies sprint at you instead of walking

## Humanity

- [ ] F7 shows humanity, kills and time alive
- [ ] Death shows a summary, respawn shows a welcome tip
- [ ] `#ash humanity -5000` makes you a bandit level 1 (HUD tag BANDIT L1), `-7000` level 2, respawn gives two spare pistol magazines
- [ ] `#ash humanity 3000` makes you a hero level 1 (HERO L1), `7000` level 2, respawn gives extra supplies
- [ ] Killing 15 zombies as a survivor gives +300 humanity; dying as a hero L1 costs 200
- [ ] Killing another player shows "<victim> killed by <killer> using <weapon> from <n> m" to everyone

## Vehicles

- [ ] About 10 civilian cars stand in towns with little fuel and damaged parts
- [ ] Jerrycans and repair kits turn up as loot and work on them

## Dev menu

- [ ] Every button on every tab, sliders, item search and spawn
- [ ] Teleport map shows players, click and "Teleport here" works
- [ ] Places list teleports to towns
- [ ] Free camera starts, F6 leaves it
- [ ] Game Master opens for admins
- [ ] Pause menu shows the Ashfall Dev Menu button above Exit

## Server

- [ ] `profile/Ashfall/settings.json` is written on first start and changes apply after a restart
- [ ] With persistence on (dedicated server with the mission header), stats and humanity come back after a reconnect

## Sixth batch

- [ ] `#ash who` lists players with humanity, kills and time alive
- [ ] Other players see "X joined" and "X left"; leaving within 30 s of shooting says "left during combat"
- [ ] A towel dries you off when wet and stays in the inventory
- [ ] Drinking from a pond sometimes infects you; purification tablets prevent it for 30 minutes
- [ ] A blood bag restores blood; using it or antibiotics on someone else gives 250 humanity
- [ ] `#ash horde` and the dev menu button send a horde that runs at the target
- [ ] Death hint shows the longest life; F7 shows BEST
- [ ] Soldier zombies appear at a crash site when you get within about 180 m
- [ ] Infected players are noticed from further away
- [ ] Houses follow the Origins rules: the hero kit needs hero L1 (`#ash humanity 3000`), the bandit kit bandit L1; a second level 1 house of the other faction is refused; L2 needs an L1 house first (dev menu placement ignores the rules)

## Diseases, water, knockouts, abandoned houses (2026-12-14)

- [ ] `settings.json` gets the new `disease*`, `water*`, `foodPoisonChance*`, `zombieKnockout*` and `houseAbandonDays` keys on first start
- [ ] Cold below 34 C for a few minutes: FLU on the status line, blood drops slowly, no healing; antibiotics cure it
- [ ] `#ash poison`: POISONED on the status line, food and water drain twice as fast; activated charcoal cures it and is refused when not poisoned
- [ ] Fill a canteen at a pond or well, drink: sometimes POISONED. Stand at a campfire for 20 s: "Water boiled" hint, drinking is safe
- [ ] Purification tablets boil all canteens at once and can be used while carrying unboiled water
- [ ] With `waterBoilingRequired` 0 nothing above poisons; with `diseasePoisoningEnabled` 0 nothing poisons at all
- [ ] Eating many cans sometimes poisons (raise `foodPoisonChanceBakedBeans` to 1 to check)
- [ ] Below 9000 blood a zombie hit can knock you out; `zombieKnockoutEnabled` 0 stops it
- [ ] Charcoal and purification tablets appear in houses and hospitals
- [ ] Set `houseAbandonDays` to 0.0001, restart: houses not opened since are removed and logged; opening or locking a house resets its timer

## Buried safes

- [ ] In a disposable profile, test unreadable JSON, mismatched position arrays and a missing prefab. Check that the original file survives the five-minute autosave. Restore the backup and check that normal saving resumes after restarting.

- [ ] Drop an Old Safe on open ground. Check cancellation, invalid PIN, missing shovel, missing battery, moving out of reach, pickup during PIN entry and a second safe for one owner. Failed placement should leave the kit and supplies intact.
- [ ] Set 001234. Confirm the kit and one battery are consumed, the shovel remains and only the mound is visible. Join late and repeat the visibility check. Verify wrong PIN, missing tools and the regular house code request cannot unlock it.
- [ ] Dig it up, store items up to 150/7/2, test public access and change the PIN as owner. Check non-owner changes fail. Bury with the new PIN while another player has the inventory open. Check direct transfers and nested containers. Send the same action twice and confirm the second request cannot reverse the first.
- [ ] Save and reload a buried and an exposed safe with their matching houses.json. Check contents, ownership, visibility and access. Verify house cleanup skips both. Check that `#ash safe remove` refuses non-admins, multiple nearby safes and occupied inventories, then removes only a single empty safe.

## Night rest and campfires

- [ ] At night, start a 10-second rest near a lit fire while a zombie is chasing you. Check that the zombie loses its target, ignores pack alerts for you and can pursue another nearby awake survivor. Verify normal targeting after waking.
- [ ] Repeat in daylight, beyond 4 m, with a cold fireplace and with sleepCampfireProtection off. Extinguish the fire or switch to daylight mid-rest and verify targeting resumes within a survival tick plus a zombie update.
- [ ] Move more than 1 m, fire, throw a grenade, unlock a required locked house, remove guest access, pack the tent or disconnect. Expect no healing or cooldown after interruption. Check a full uninterrupted rest and sleepDurationSeconds set to 0.

## Camping and storage boxes

- [ ] Find a camping tent in industrial loot. Drop it and try pitching on a slope, beside an obstacle, without tools and without firewood. Keep the kit and materials on failure. Face a clear patch with the camp shovel, wrench and firewood. Expect one tent, both tools retained and one firewood spent.
- [ ] Check 50/10/5 tent and 75/20/7 crate limits. Try packing while full, empty and with no space for the returned kit. Check that packing a tent preserves the crate marker. Check world save and load with both occupied and a pre-update crate.
- [ ] Sleep in a tent just below full blood. Check the recovery message against the actual gain and try sleeping in a house immediately. Check full blood, cooldown, falloff and tentSleepEnabled independently.

## Finished house inventory

- [ ] Run `python tools/check_construction.py`. Check one hero and one bandit house at each level, both legacy L1 kit variants and an unfinished foundation. Only finished houses should offer storage at the house entrance.
- [ ] Fill each category independently, check one over the limit, swap within a full category and try swapping across categories. Remove one item and refill. Verify that a loaded pack counts as one pack.
- [ ] Open storage as a second player while unlocked. Relock from the first client. Try moving, replacing and removing items in the open window, including items inside a pack. Check the vicinity list and a late join. Unlock and reopen.
- [ ] Save the world with a partially loaded magazine, a weapon with attachments and a filled backpack. Restore that save with its matching houses.json. Check one root per address, contents, PIN, access and locks. Repeat after withdrawing items. Test an old houses.json without native storage. Check the server log for inventory tracking warnings.
- [ ] Confirm a completed house still blocks overlapping placement and that closing the gate leaves stored gear alone. Check an abandoned house and a deliberately removed house after save and reload.

## L2 workshop

- [ ] Load finished hero and bandit L2 homes from an older save. Expect 2/1 and 1/2 limestone/wood. Reconnect and rebuild during the session without adding stock. Restart again for 4/2 and 2/4.
- [ ] Check the 20 cap on each resource. With 10 of each, test locked access, an outsider and a full inventory. Each should retain all stock. An authorized player at an unlocked house should receive one five-block pack and spend ten of each. Restart to check the balance.
- [ ] Confirm the action is absent on mixers, unfinished sites, L1 and L3. Deliver the pack to an L3 mixer.

## House door closure

- [ ] Open the front door and gate on two neighbouring houses. Lock one. Only its panels should close on both clients. Unlock it and verify that the panels stay closed.
- [ ] Repeat with a door opening in the opposite direction and a partially open gate. Check an obstructed doorway, guest access, PIN changes and late joins.
- [ ] Verify that locking a mixer or foundation does not move nearby doors.

## Construction and mining (2026-12-18)

- [ ] Run `python tools/check_construction.py`. To regenerate after changing recipes, run `python tools/gen_construction.py`, then `python tools/gen_loot.py`.
- [ ] Load a pre-delivery houses.json and complete a legacy kit. Check that the existing house code still works.
- [ ] Verify all six plans in loot. Cancel placement and try the wrong faction, an occupied level and an unfinished prerequisite. Keep the plan on each rejection. Successful placement consumes one plan and shows a mixer.
- [ ] With an outsider and a guest, try supplying a locked and unlocked mixer. Only an authorized player at the unlocked mixer can pay. Supply partial loads, excess items and unrelated loot. Reload and verify the exact remainder for two separate sites.
- [ ] Mine granite and try again away from stone. Check overflow with a full pack and breakage with toolBreakChance set to 1. Check that the camp shovel still cuts wood.
- [ ] Try building without tools or payment. Complete the foundation with both tools. Test the dedicated wait, then complete each level. Verify intermediate counts reset, access persists and the finished house locks.
- [ ] On a test server, interrupt a stage spawn and verify that the previous site and delivered materials remain available.

## House progression and time (2026-12-18)

- [ ] On dedicated with houseWaitForRestart enabled, place a kit. Confirm the PIN and wait hint. Owner and authorized guest cannot build stage 2, including after reconnect or a same-session house rebuild.
- [ ] Restart with the same profile. Confirm stage 2 works, retaining the PIN and guest access. Repeat with the wait disabled, local play and forced admin placement to check immediate building.
- [ ] Change a four-digit PIN to 00123 then 001234. Guests must re-enter it each time. Verify after restart. Reject three or seven digits, spaces and letters. Guests cannot change the PIN.
- [ ] Check that ten real minutes advance the clock one hour in daylight and again at night. With restartEveryHours set to 4 and a relauncher, verify the 30, 15, 5 and 1 minute warnings and one shutdown after four hours. With 0, verify no scheduled shutdown.

## Remaining quick wins (2026-12-14)

- [ ] Status line always shows SURVIVOR, HERO with one * per level, or BANDIT with one x per level
- [ ] Placing a house inside a town is refused with "Too close to a town"; outside towns it works
- [ ] "Sleep" shows at a finished house; refused while unlocked; restores blood, less the second time; cooldown message
- [ ] With an empty jerrycan, the vehicle action reads "Check fuel and siphon into jerrycan" and moves fuel into the can
- [ ] Chopping gives 3 firewood
- [ ] `#surrender` hides the weapon and shows SURRENDERED; another player with Old Rope can "Tie up"; tied player can't move; "Untie" and `#struggle` free them
- [ ] Drop a jerry can, carry 3 more and an Old Rope: "Craft big jerry can" makes an 80 L can with the fuel of all four
