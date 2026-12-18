# Legacy evidence register

The comparison target is late Origins, provisionally 1.8.3. An observation in one generation does not establish a rule in another. No original UI assets are distributed.

| Evidence level | Version and source | Observation and decision |
| --- | --- | --- |
| Confirmed | [Arma 2 US manual, controls diagram](https://cdn.cloudflare.steamstatic.com/steam/apps/33900/manuals/ArmA%202_Manual_US.pdf#page=5) | Wheel movement controls the action menu. This predates the mod's slot rules. |
| Confirmed | [Operation Arrowhead manual, Basic Controls and Action Menu](https://cdn.cloudflare.steamstatic.com/steam/apps/33930/manuals/ARMA2OA_manual.pdf?t=1644841431#page=4) | Aim and availability determine the choices. Roll to browse, left click to perform, right click to dismiss, wheel press for the cursor action. The equipment example depends on having another weapon. |
| Strong support | [DayZ Mod inventory guide, August 2012](https://lazydayzdays.blogspot.com/2012/08/dayz-how-it-works-your-inventory-system.html) and [2013 breakdown, current inventory diagram](https://github.com/sfscriv/DayZ-Improvements/issues/4) | Use 12 general, eight secondary and 12 tool positions. Opening the only bag puts its contents on the left. The guide shows *free* space and a 20-slot ALICE. Its food and rifle magazine cost one, firewood two, scrap and fuel can three, wheel six. Do not copy the second source's proposed redesign. |
| Strong support | [DayZ Mod backpack discussion, August 2012](https://forums.dayz.com/topic/55634-backpack-sizes/) | Ten packed cells for long guns and five for pistols. Reported loss when full is a bug we must avoid. |
| Confirmed for that patch | [Origins 1.7.8.5 changelog](https://germandayz.gg/forum/thread/7930-dayz-origins-1-7-8-5/) | ALICE and Czech rose to 24 and six weapon places, Bear and Elephant to 20 and four, several 16-slot packs to three weapon places. A medical box added six cells. |
| Strong support | [Japanese Origins notes, gear section](https://w.atwiki.jp/arma2dayz/pages/233.html) and [local Origins roster](origins-wiki/gear.md#backpacks) | A dedicated medical container can take individual types. Tools can be separate items. The local roster lists 15 pack families through Adventurer at 56. This does not establish the six exact medical categories, or the largest packs' weapon quotas. |
| Required by brief | [Ground pack guide cited in original plan](https://forums.dayz.com/topic/691-guide-gearinventory/) | Permit opening a dropped pack independently. This particular forum page could not be fetched again. The brief confirms this behavior. |
| Unconfirmed | [Origins 1.8.3 footage candidate](https://www.youtube.com/watch?v=dwJBel1D-jM) | Search confirmed the listing, not usable frame-by-frame evidence. No matched HUD scale, timing, pixel measurements or sound comparison. No evidence that cargo packs were accessible in place. |

## Provisional choices

- First detent selects the native default. Up moves toward earlier rows, down toward later rows, with wrap. Five seconds of inactivity dismisses the list. Native elapsed progress controls holds. The cursor glyphs, selection shade and 4% left margin are original approximations.
- G and Escape manage Gear. Right-click a personal item for its applicable verb. Single clicks select. Arrows transfer one entity. No double-click shortcut or drag requirement. Bag and cargo counters show used / maximum. Reserved cells are visual, fitting depends on total free capacity.
- A worn ALICE donor uses ALICE rules and other mapped donor bags default to Patrol. Pack weapons use both packed cells and a weapon quota. Vehicle and house weapons use separate bays. Combining these rules across versions remains an adaptation. The SUV uses the prototype's provisional 24/2/1.
- The six medical categories are charcoal, antibiotics, aspirin, blood, morphine and saline. Bandages stay in lower pockets. GPS and NVG have no verified current item donor. The medical kit donor and the availability of these assets in loot need a live check.
- No historical claim for clothing, first eligible hit zone, multi-slot adjacency, order of engine actions, timeout, switching fallback, UI scale, popup position, sound or nested access. For the next comparison capture a door, two adjacent actions, a body, a loaded pack, cargo, tool and medical kit with version, resolution, scale, initial and subsequent detents and elapsed frames.

## Engine references

The installed game scripts were checked against the public [interaction handler](https://community.bistudio.com/wikidata/external-data/arma-reforger/ArmaReforgerScriptAPIPublic/interfaceSCR__InteractionHandlerComponent.html), [storage hooks](https://community.bistudio.com/wikidata/external-data/arma-reforger/ArmaReforgerScriptAPIPublic/interfaceBaseInventoryStorageComponent.html) and [inventory manager](https://community.bistudio.com/wikidata/external-data/arma-reforger/ArmaReforgerScriptAPIPublic/interfaceInventoryStorageManagerComponent.html). The implementation depends on the installed scripts' protected members and override order. Recheck after engine or dependency changes.
