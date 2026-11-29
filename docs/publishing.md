# Publishing to the Workshop

Publishing has to happen from Workbench on your PC, logged in with your Bohemia account.

1. Open `addon.gproj` in Arma Reforger Tools.
2. Run a final pack (`Build Once.cmd`) and play through `docs/testing.md`.
3. In Workbench, open **Workshop > Publish project**.
4. Fill in:
   - **Name:** Ashfall
   - **Summary:** Hardcore survival on Arland. Hunger, thirst, blood, cold, infection, loot, zombies, humanity and crash sites.
   - **Description:** paste the "How it plays" section of the README.
   - **Tags:** Survival, Zombies, Gamemode, Scenario
   - **Visibility:** start with *Private* or *Unlisted* until a test server has run it.
   - **Preview image:** a 16:9 screenshot of the coast or a crash site.
5. Publish. The Workshop gives the addon its own ID; servers list it in `mods` with that ID (see `docs/server.md`).
6. After every update: bump the version in the publish dialog and write a short change note.

Keep the mod free. Donations without in-game perks are fine; see the Bohemia monetization rules before taking any money from servers.
