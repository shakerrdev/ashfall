# Workbench setup

How to load Ashfall in Arma Reforger Tools, compile it and test it on Arland.

## 1. Install the tools

1. In Steam, install **Arma Reforger**.
2. In the Steam library, turn on the **Tools** filter and install **Arma Reforger Tools**. It includes the Workbench.

## 2. Get the mod

Clone the repo anywhere, for example into the Workbench addons folder:

```
cd "%USERPROFILE%\Documents\My Games\ArmaReforgerWorkbench\addons"
git clone https://github.com/shakerrdev/ashfall.git
```

The `My Games\ArmaReforgerWorkbench` folder appears after the Workbench is started for the first time. If it isn't there yet, clone somewhere else; the path doesn't matter.

## 3. Open it in the Workbench

1. Start **Arma Reforger Tools**. The Enfusion Workbench launcher opens.
2. Click **Add Project** > **Add Existing Project** and select `ashfall\addon.gproj`.
3. Select **Ashfall** in the list and click **Open**.
4. Allow the scripts if Workbench asks for script authorization.

## 4. Compile

1. Open the **Script Editor** (Editors menu, or the scroll icon).
2. Press **F7** (Build > Compile and Reload Scripts).
3. If the output shows errors, copy the whole **Output** panel text and send it over.

## Build loop with Claude

Once the mod and the game are installed, double-click `tools\Start Dev Loop.cmd` and leave the window open. It waits for a build request, pulls the latest commits, compiles and packs the mod with the Workbench command line, and writes the result to `work\last-build.txt` and the full log to `work\last-build.log`. Connect the `ashfall` folder to the Claude chat, and Claude can request builds and read the errors on its own.

For a single build, double-click `tools\Build Once.cmd`.

To playtest, double-click `tools\Play Ashfall.cmd`. It starts Arma Reforger in a window with the latest build loaded straight into the Ashfall Arland scenario, and writes the game logs to `work\game-logs` so Claude can read them. While the dev loop runs, a `work\play-request` file next to a build request makes the loop start the game after a successful build.

## 5. Quick test on Arland

The survival component and HUD are attached to every character and player controller through prefab overrides, so they work in any scenario that loads the mod.

1. Open the **World Editor**.
2. In the Resource Browser, search for `GM_Arland` and open the Game Master Arland world. If it isn't there, open `worlds/Arland/Arland.ent` and follow section 6 instead.
3. Press **Play** (F5) and spawn as a character.
4. The survival HUD should show on the right side of the screen: blood, food, water and temperature.
5. Open chat (Enter) and try:
   - `#ash help`
   - `#ash rate 50` to see food and water drain quickly
   - `#ash set temp 32` to see the cold colour and, after a while, getting sick
   - `#ash infect`, then `#ash spawn {C8A2FB078F9C46A9}Prefabs/Items/Medicine/Antibiotics/ASH_Antibiotics.et` and use the antibiotics
   - `#ash debug` for the raw numbers overlay
   - `#ash heal` to reset

When you play from the Workbench, `#ash` commands work for everyone. On a real server they need admin rights (log in with `#login <admin password>`).

## 6. Ashfall scenario on Arland

1. In the World Editor, load `worlds/Arland/Arland.ent`.
2. **File** > **New World** > **Sub-Scene**. Save it as `ashfall/Worlds/Ashfall_Arland.ent`.
3. Select the `default` layer and run **Plugins** > **Game Mode Setup**. Choose a free-for-all setup, place a few spawn points along the coast, and let it **Create header**. Save the header as `ashfall/Missions/Ashfall_Arland.conf`.
4. Select the game mode entity and **Add Component** > `ASH_FreshSpawnComponent`. Players then spawn with only their clothes, a bandage, painkillers and a flashlight. Change the items in the component's **Starting Items** list.
5. Save the world, press Play and test as in section 5.
6. Commit the new `Worlds` and `Missions` files (including their `.meta` files).

## Troubleshooting

- **No HUD:** check the Output panel for `ASH_SurvivalHUD` errors. The HUD is added to `Prefabs/Characters/Core/DefaultPlayerController.et` through an override.
- **Stats don't change:** stat drain only runs for player-controlled characters, on the server. Check `#ash pause` isn't on and `#ash rate` isn't 0.
- **Commands do nothing:** make sure the chat message starts with `#ash`. Use `#ash help` to check the mod is loaded.
