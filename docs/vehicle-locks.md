# Vehicle lockers

Park a wheeled vehicle or helicopter and have everyone get out. Stand on foot within four metres of its centre, select **Install vehicle locker** and enter a four- to six-digit PIN. Leading zeros count. Installation locks the vehicle immediately. Anyone with the PIN can lock or unlock it.

Carry old pliers and a screwdriver set for installation. Both tools stay in your inventory.

| Vehicle | Parts spent | Minimum condition |
| --- | --- | --- |
| Wheeled | One lock battery, one code lock and one electrical circuit | 35% for hull, every engine and every fuel tank |
| Helicopter | Three lock batteries, one code lock, one electrical circuit, three hydraulic pipes and two computer chips | 48% for each engine, rotor drive and avionics. The stock UH-1H and Mi-8 use gearbox condition in place of avionics. |

Look for tools, batteries, code locks and pipes in industrial areas. Check military loot for chips and locker decoders. Crash sites can contain chips and pipes. A carried radio helps locate [electrical circuits](circuit-caches.md).

**Crack locker** takes ten seconds and uses one lock battery. The decoder stays in your inventory. The vehicle opens and the original PIN remains unchanged. Locking blocks normal entry, door use and cargo access. Fuel siphoning is still available.

## Server and multiplayer checks

The server stores PINs as text in the native vehicle save. Use a game-only PIN. The replicated state indicates whether a locker exists and whether it is locked.

- Try a four-digit PIN beginning with zero, a six-digit PIN, a wrong PIN and repeated requests. Confirm the lock remains open if someone is seated or entering.
- Check the condition thresholds and each missing tool or part on a car, UH-1H and Mi-8. Confirm no items disappear after rejected installation.
- Test as a second player with an inventory window already open. Check passenger seats, turrets, attached containers, nested cargo and direct transfers. Confirm exits and fuel siphoning remain available.
- Interrupt decoding and try two decoders simultaneously. Check battery counts and confirm that the original PIN still works.
- Save two identical vehicles in different lock states. Restart, reconnect and check each lock, cargo, PIN and placement separately. Verify a pre-lock save loads with no locker.

In-game validation is pending. Tools, decoder, chips and pipes use placeholder meshes.
