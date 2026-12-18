class ASH_AdminResult
{
	bool m_bOk;
	string m_sMessage;

	void ASH_AdminResult(bool ok, string message)
	{
		m_bOk = ok;
		m_sMessage = message;
	}
}

class ASH_AdminActions
{
	static const int MAX_SPAWN_COUNT = 20;
	static const ref array<ResourceName> KIT = {
		"{06B68C58B72EAAC6}Prefabs/Items/Equipment/Backpacks/Backpack_ALICE_Medium.et",
		"{FA5C25BF66A53DCF}Prefabs/Weapons/Rifles/AK74/Rifle_AK74.et",
		"{BBB50A815A2F916B}Prefabs/Weapons/Magazines/Magazine_545x39_AK_30rnd_Ball.et",
		"{BBB50A815A2F916B}Prefabs/Weapons/Magazines/Magazine_545x39_AK_30rnd_Ball.et",
		"{BBB50A815A2F916B}Prefabs/Weapons/Magazines/Magazine_545x39_AK_30rnd_Ball.et",
		"{630FB4AD4A735264}Prefabs/Items/Equipment/Canteens/Canteen_US_01.et",
		"{A81F501D3EF6F38E}Prefabs/Items/Medicine/FieldDressing_01/FieldDressing_US_01.et",
		"{A81F501D3EF6F38E}Prefabs/Items/Medicine/FieldDressing_01/FieldDressing_US_01.et",
		"{11C398696DE64673}Prefabs/Items/Food/FieldRation/ASH_FieldRation.et",
		"{C8A2FB078F9C46A9}Prefabs/Items/Medicine/Antibiotics/ASH_Antibiotics.et"
	};

	static const ref array<string> WEATHER_STATES = {"Clear", "Cloudy", "Overcast", "Rainy"};

	static bool IsAdmin(int playerId)
	{
#ifdef WORKBENCH
		return true;
#endif
		if (!Replication.IsRunning())
			return true;

		return SCR_Global.IsAdmin(playerId);
	}

	static ASH_AdminResult Execute(int issuerId, ASH_EAdminAction action, int targetId, float a, float b, string text)
	{
		switch (action)
		{
			case ASH_EAdminAction.HEAL:
				return Heal(targetId);
			case ASH_EAdminAction.RESET_STATS:
				return ResetStats(targetId);
			case ASH_EAdminAction.SET_FOOD:
				return SetStat(targetId, "food", a);
			case ASH_EAdminAction.SET_WATER:
				return SetStat(targetId, "water", a);
			case ASH_EAdminAction.SET_BLOOD:
				return SetStat(targetId, "blood", a);
			case ASH_EAdminAction.SET_TEMPERATURE:
				return SetStat(targetId, "temp", a);
			case ASH_EAdminAction.SET_WETNESS:
				return SetStat(targetId, "wet", a);
			case ASH_EAdminAction.INFECT:
				return SetInfected(targetId, true);
			case ASH_EAdminAction.CURE:
				return SetInfected(targetId, false);
			case ASH_EAdminAction.FLU:
				return SetDisease(targetId, "the flu");
			case ASH_EAdminAction.POISON:
				return SetDisease(targetId, "food poisoning");
			case ASH_EAdminAction.BLEED:
				return Bleed(targetId);
			case ASH_EAdminAction.GOD:
				return ToggleGod(targetId);
			case ASH_EAdminAction.KILL:
				return Kill(targetId);
			case ASH_EAdminAction.TELEPORT:
				return Teleport(targetId, a, b);
			case ASH_EAdminAction.GOTO:
				return GoTo(issuerId, targetId);
			case ASH_EAdminAction.BRING:
				return Bring(issuerId, targetId);
			case ASH_EAdminAction.TIME:
				return SetTime(a);
			case ASH_EAdminAction.WEATHER:
				return SetWeather(text);
			case ASH_EAdminAction.RATE:
				return SetRate(a);
			case ASH_EAdminAction.PAUSE:
				return TogglePause();
			case ASH_EAdminAction.SPAWN:
				return Spawn(targetId, text, a, true);
			case ASH_EAdminAction.SPAWN_GROUND:
				return Spawn(targetId, text, a, false);
			case ASH_EAdminAction.LOOT_SPAWN:
				return SpawnLoot();
			case ASH_EAdminAction.LOOT_CLEAR:
				return ClearLoot();
			case ASH_EAdminAction.ADD_HUMANITY:
				return AddHumanity(targetId, a);
			case ASH_EAdminAction.ZOMBIES_SPAWN:
				return SpawnZombies(targetId, a);
			case ASH_EAdminAction.ZOMBIES_CLEAR:
				return ClearZombies();
			case ASH_EAdminAction.ZOMBIES_TOGGLE:
				return ToggleZombies();
			case ASH_EAdminAction.VEHICLES_REFILL:
				return RefillVehicles();
			case ASH_EAdminAction.STRIP:
				return Strip(targetId);
			case ASH_EAdminAction.KIT:
				return GiveKit(targetId);
			case ASH_EAdminAction.CRASH_SITE:
				return SpawnCrashSite(targetId);
			case ASH_EAdminAction.HORDE:
				return SendHorde(targetId);
			case ASH_EAdminAction.HOUSE_REMOVE:
				return RemoveHouse(targetId);
			case ASH_EAdminAction.HOUSE_PLACE:
				return PlaceHouse(issuerId, text, a);
			case ASH_EAdminAction.BROADCAST:
				return Broadcast(text);
			case ASH_EAdminAction.HEAL_ALL:
				return HealAll();
			case ASH_EAdminAction.BEACH:
				return TeleportToBeach(targetId);
		}

		return Fail("Unknown action");
	}

	static ASH_AdminResult Stats(int targetId)
	{
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		string text = string.Format("%1: blood %2, food %3%, water %4%, temp %5 C, wet %6%",
			GetPlayerName(targetId),
			WholeNumber(survival.GetBlood()),
			WholeNumber(survival.GetFood() * 100),
			WholeNumber(survival.GetWater() * 100),
			survival.GetTemperature().ToString(-1, 1),
			WholeNumber(survival.GetWetness() * 100));

		if (survival.IsInfected())
			text += ", infected";

		if (survival.HasFlu())
			text += ", flu";

		if (survival.IsPoisoned())
			text += ", food poisoning";

		if (survival.HasFlag(ASH_ESurvivalFlags.BLEEDING))
			text += ", bleeding";

		if (survival.IsGodMode())
			text += ", god mode";

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(targetId);
		if (stats)
			text += string.Format(", humanity %1 (%2), murders %3, bandit kills %4, zombie kills %5, alive %6 min", stats.GetHumanity(), stats.GetStanding(), stats.GetMurders(), stats.GetBanditKills(), stats.GetZombieKills(), WholeNumber(stats.GetMinutesAlive()));

		return Ok(text);
	}

	static ASH_AdminResult Heal(int targetId)
	{
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		survival.FullHeal();
		return Ok("Healed " + GetPlayerName(targetId));
	}

	static ASH_AdminResult ResetStats(int targetId)
	{
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		survival.ResetStats();
		return Ok("Reset stats of " + GetPlayerName(targetId));
	}

	static ASH_AdminResult SetStat(int targetId, string stat, float value)
	{
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		switch (stat)
		{
			case "food":
				survival.SetFood(value / 100);
				break;
			case "water":
				survival.SetWater(value / 100);
				break;
			case "blood":
				survival.SetBlood(value);
				break;
			case "temp":
				survival.SetTemperature(value);
				break;
			case "wet":
				survival.SetWetness(value / 100);
				break;
			default:
				return Fail("Unknown stat '" + stat + "'. Use food, water, blood, temp or wet");
		}

		return Ok(string.Format("Set %1 to %2 for %3", stat, WholeNumber(value), GetPlayerName(targetId)));
	}

	static ASH_AdminResult SetDisease(int targetId, string disease)
	{
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		if (disease == "the flu")
			survival.SetFlu(true);
		else
			survival.SetPoisoned(true);

		return Ok(GetPlayerName(targetId) + " now has " + disease);
	}

	static ASH_AdminResult SetInfected(int targetId, bool infected)
	{
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		survival.SetInfected(infected);
		if (!infected)
		{
			survival.SetFlu(false);
			survival.SetPoisoned(false);
		}

		if (infected)
			return Ok(GetPlayerName(targetId) + " is now infected");

		return Ok(GetPlayerName(targetId) + " is cured");
	}

	static ASH_AdminResult Bleed(int targetId)
	{
		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager(targetId);
		if (!damageManager)
			return NoTarget();

		damageManager.AddRandomBleeding();
		return Ok(GetPlayerName(targetId) + " is bleeding");
	}

	static ASH_AdminResult ToggleGod(int targetId)
	{
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		bool enabled = !survival.IsGodMode();
		survival.SetGodMode(enabled);

		if (enabled)
			return Ok("God mode on for " + GetPlayerName(targetId));

		return Ok("God mode off for " + GetPlayerName(targetId));
	}

	static ASH_AdminResult Kill(int targetId)
	{
		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager(targetId);
		if (!damageManager)
			return NoTarget();

		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (survival && survival.IsGodMode())
			survival.SetGodMode(false);

		damageManager.Kill(damageManager.GetInstigator());
		return Ok("Killed " + GetPlayerName(targetId));
	}

	static ASH_AdminResult Teleport(int targetId, float x, float z)
	{
		if (!GetCharacter(targetId))
			return NoTarget();

		BaseWorld world = GetGame().GetWorld();
		vector position = Vector(x, world.GetSurfaceY(x, z), z);
		SCR_Global.TeleportPlayer(targetId, position);
		return Ok(string.Format("Teleported %1 to %2 %3", GetPlayerName(targetId), WholeNumber(x), WholeNumber(z)));
	}

	static ASH_AdminResult GoTo(int issuerId, int targetId)
	{
		IEntity target = GetCharacter(targetId);
		if (!target || !GetCharacter(issuerId))
			return NoTarget();

		if (issuerId == targetId)
			return Fail("Pick another player");

		SCR_Global.TeleportPlayer(issuerId, target.GetOrigin() + Vector(1, 0, 1));
		return Ok("Teleported to " + GetPlayerName(targetId));
	}

	static ASH_AdminResult Bring(int issuerId, int targetId)
	{
		IEntity issuer = GetCharacter(issuerId);
		if (!issuer || !GetCharacter(targetId))
			return NoTarget();

		if (issuerId == targetId)
			return Fail("Pick another player");

		SCR_Global.TeleportPlayer(targetId, issuer.GetOrigin() + Vector(1, 0, 1));
		return Ok("Brought " + GetPlayerName(targetId));
	}

	static ASH_AdminResult SetTime(float hour)
	{
		TimeAndWeatherManagerEntity weather = GetWeatherManager();
		if (!weather)
			return Fail("No time and weather manager in this world");

		hour = Math.Clamp(hour, 0, 23.99);
		int hours = Math.Floor(hour);
		int minutes = Math.Floor((hour - hours) * 60);
		weather.SetTime(TimeContainer.FromHoursMinutesSeconds(hours, minutes, 0));
		return Ok(string.Format("Time set to %1:%2", hours.ToString(2), minutes.ToString(2)));
	}

	static ASH_AdminResult SetWeather(string state)
	{
		TimeAndWeatherManagerEntity weather = GetWeatherManager();
		if (!weather)
			return Fail("No time and weather manager in this world");

		if (state.IsEmpty())
		{
			weather.ForceWeatherTo(false);
			return Ok("Weather is dynamic again");
		}

		foreach (string known : WEATHER_STATES)
		{
			string lowerKnown = known;
			lowerKnown.ToLower();
			string lowerState = state;
			lowerState.ToLower();
			if (lowerKnown != lowerState)
				continue;

			weather.ForceWeatherTo(true, known, 0);
			return Ok("Weather set to " + known);
		}

		return Fail("Unknown weather '" + state + "'. Use clear, cloudy, overcast, rainy or dynamic");
	}

	static ASH_AdminResult SetRate(float rate)
	{
		if (rate < 0 || rate > 1000)
			return Fail("Rate must be between 0 and 1000");

		ASH_SurvivalGlobals.s_fRateMultiplier = rate;
		return Ok("Stat drain rate set to x" + rate.ToString());
	}

	static ASH_AdminResult TogglePause()
	{
		ASH_SurvivalGlobals.s_bPaused = !ASH_SurvivalGlobals.s_bPaused;
		if (ASH_SurvivalGlobals.s_bPaused)
			return Ok("Stat drain paused");

		return Ok("Stat drain resumed");
	}

	static ASH_AdminResult Spawn(int targetId, ResourceName prefab, float amount, bool toInventory)
	{
		IEntity character = GetCharacter(targetId);
		if (!character)
			return NoTarget();

		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return Fail("Prefab not found: " + prefab);

		int count = Math.ClampInt(amount, 1, MAX_SPAWN_COUNT);
		int stored;

		SCR_InventoryStorageManagerComponent storageManager;
		if (toInventory)
			storageManager = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));

		for (int i = 0; i < count; i++)
		{
			if (storageManager && !IsVehicle(prefab) && storageManager.TrySpawnPrefabToStorage(prefab))
			{
				stored++;
				continue;
			}

			SpawnOnGround(resource, character, IsVehicle(prefab));
		}

		string name = FileName(prefab);
		if (stored == count)
			return Ok(string.Format("Added %1x %2 to the inventory of %3", count, name, GetPlayerName(targetId)));

		if (stored > 0)
			return Ok(string.Format("Added %1x %2 to the inventory, dropped %3 on the ground", stored, name, count - stored));

		return Ok(string.Format("Dropped %1x %2 next to %3", count, name, GetPlayerName(targetId)));
	}

	static ASH_AdminResult AddHumanity(int targetId, float amount)
	{
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(targetId);
		if (!stats)
			return NoTarget();

		stats.AddHumanity(amount);
		return Ok(string.Format("%1 now has %2 humanity (%3)", GetPlayerName(targetId), stats.GetHumanity(), stats.GetStanding()));
	}

	static ASH_AdminResult SpawnZombies(int targetId, float amount)
	{
		ASH_ZombieManagerComponent zombies = ASH_ZombieManagerComponent.GetInstance();
		IEntity character = GetCharacter(targetId);
		if (!zombies)
			return Fail("No zombie manager in this scenario");

		if (!character)
			return NoTarget();

		int spawned = zombies.SpawnAround(character.GetOrigin(), Math.ClampInt(amount, 1, 20));
		return Ok(string.Format("Spawned %1 zombies near %2", spawned, GetPlayerName(targetId)));
	}

	static ASH_AdminResult ClearZombies()
	{
		ASH_ZombieManagerComponent zombies = ASH_ZombieManagerComponent.GetInstance();
		if (!zombies)
			return Fail("No zombie manager in this scenario");

		return Ok(string.Format("Removed %1 zombies", zombies.RemoveAll()));
	}

	static ASH_AdminResult ToggleZombies()
	{
		ASH_ZombieManagerComponent zombies = ASH_ZombieManagerComponent.GetInstance();
		if (!zombies)
			return Fail("No zombie manager in this scenario");

		zombies.SetEnabled(!zombies.IsEnabled());
		if (zombies.IsEnabled())
			return Ok("Zombie spawning on");

		return Ok("Zombie spawning off");
	}

	static ASH_AdminResult Strip(int targetId)
	{
		IEntity character = GetCharacter(targetId);
		if (!character)
			return NoTarget();

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return Fail("No inventory");

		array<IEntity> items = {};
		storage.GetItems(items);
		int removed;
		foreach (IEntity item : items)
		{
			if (!item || item.FindComponent(BaseLoadoutClothComponent))
				continue;

			if (storage.TryDeleteItem(item))
				removed++;
		}

		return Ok(string.Format("Removed %1 items from %2", removed, GetPlayerName(targetId)));
	}

	static ASH_AdminResult GiveKit(int targetId)
	{
		IEntity character = GetCharacter(targetId);
		if (!character)
			return NoTarget();

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return Fail("No inventory");

		int given;
		foreach (ResourceName prefab : KIT)
		{
			if (storage.TrySpawnPrefabToStorage(prefab))
			{
				given++;
				continue;
			}

			Resource resource = Resource.Load(prefab);
			if (resource && resource.IsValid())
				SpawnOnGround(resource, character, false);
		}

		return Ok(string.Format("Gave %1 a test kit (%2 of %3 items in the inventory)", GetPlayerName(targetId), given, KIT.Count()));
	}

	static ASH_AdminResult TeleportToBeach(int targetId)
	{
		ASH_FreshSpawnComponent spawns = ASH_FreshSpawnComponent.GetInstance();
		if (!spawns)
			return Fail("No fresh spawn component in this scenario");

		if (!GetCharacter(targetId))
			return NoTarget();

		vector position;
		if (!spawns.FindRandomBeach(position))
			return Fail("No beach found");

		SCR_Global.TeleportPlayer(targetId, position);
		return Ok(string.Format("Sent %1 to a random beach at X %2 Z %3", GetPlayerName(targetId), WholeNumber(position[0]), WholeNumber(position[2])));
	}

	static ASH_AdminResult HealAll()
	{
		array<int> playerIds = {};
		GetGame().GetPlayerManager().GetPlayers(playerIds);
		int healed;
		foreach (int playerId : playerIds)
		{
			ASH_SurvivalComponent survival = GetSurvival(playerId);
			if (!survival)
				continue;

			survival.FullHeal();
			healed++;
		}

		return Ok(string.Format("Healed %1 players", healed));
	}

	static ASH_AdminResult Broadcast(string text)
	{
		if (text.IsEmpty())
			return Fail("Nothing to say");

		array<int> playerIds = {};
		GetGame().GetPlayerManager().GetPlayers(playerIds);
		int sent;
		foreach (int playerId : playerIds)
		{
			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
			if (!stats)
				continue;

			stats.ShowMessage("Server message", text);
			sent++;
		}

		return Ok(string.Format("Message sent to %1 players", sent));
	}

	static ASH_AdminResult RemoveEmptySafe(int issuerId)
	{
		if (!Replication.IsServer() || issuerId <= 0 || !IsAdmin(issuerId))
			return Fail("In-game admin required.");

		IEntity admin = GetCharacter(issuerId);
		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (!admin || !manager || !manager.IsHouseDataLoaded())
			return NoTarget();

		ASH_HouseLockComponent selected;
		foreach (ASH_HouseLockComponent house : manager.GetHouses())
		{
			if (!house || !house.IsSafe() || vector.DistanceSq(admin.GetOrigin(), house.GetOwner().GetOrigin()) > 4)
				continue;

			if (selected)
				return Fail("Move closer to just one safe.");

			selected = house;
		}

		if (!selected)
			return Fail("No safe within 2 m.");

		ASH_HouseStorageComponent storage = ASH_HouseStorageComponent.Cast(selected.GetOwner().FindComponent(ASH_HouseStorageComponent));
		array<IEntity> items = {};
		if (!storage || storage.GetAll(items) > 0)
			return Fail("Only an empty safe can be removed.");

		manager.RemoveHouse(selected);
		return Ok("Removed empty safe.");
	}

	static ASH_AdminResult RemoveHouse(int targetId)
	{
		ASH_HouseManagerComponent houses = ASH_HouseManagerComponent.GetInstance();
		if (!houses)
			return Fail("No house manager in this scenario");

		IEntity character = GetCharacter(targetId);
		if (!character)
			return NoTarget();

		ASH_HouseLockComponent house = houses.FindNearest(character.GetOrigin(), 30);
		if (!house)
			return Fail("No player house within 30 m");

		houses.RemoveHouse(house);
		return Ok("Removed the nearest player house");
	}

	static ASH_AdminResult PlaceHouse(int issuerId, string text, float yaw)
	{
		ASH_HouseManagerComponent houses = ASH_HouseManagerComponent.GetInstance();
		if (!houses)
			return Fail("No house manager in this scenario");

		IEntity character = GetCharacter(issuerId);
		if (!character)
			return NoTarget();

		array<string> parts = {};
		text.Split("|", parts, false);
		if (parts.Count() != 4)
			return Fail("Bad house placement");

		vector position = Vector(parts[1].ToFloat(), parts[2].ToFloat(), parts[3].ToFloat());
		if (!houses.PlaceHouse(character, parts[0], position, yaw, 0, true))
			return Fail("Could not place the house");

		return Ok("House placed");
	}

	static ResourceName HousePrefabByName(string name)
	{
		switch (name)
		{
			case "hero":
				return "{6C78C4ABA01F9E8A}Prefabs/Structures/Ashfall/ASH_House_HeroL1_S1.et";
			case "herof":
				return "{2C5E92046A9E5B9D}Prefabs/Structures/Ashfall/ASH_House_HeroL1.et";
			case "bandit":
				return "{85337636900820D7}Prefabs/Structures/Ashfall/ASH_House_BanditL1_S1.et";
			case "banditf":
				return "{744ADD4EF39C7F43}Prefabs/Structures/Ashfall/ASH_House_BanditL1.et";
			case "herok":
				return "{179B457B49C8EC0F}Prefabs/Structures/Ashfall/ASH_House_HeroL1Kit.et";
			case "banditk":
				return "{B6075586AF7A973A}Prefabs/Structures/Ashfall/ASH_House_BanditL1Kit.et";
			case "herol2":
				return "{FDAC7517E1BB3B50}Prefabs/Structures/Ashfall/ASH_House_HeroL2.et";
			case "herol2s":
				return "{04B61AF473D659A8}Prefabs/Structures/Ashfall/ASH_House_HeroL2_S1.et";
			case "banditl2":
				return "{A9E23B31324D4AA0}Prefabs/Structures/Ashfall/ASH_House_BanditL2.et";
			case "banditl2s":
				return "{3C404AEC1FF870B6}Prefabs/Structures/Ashfall/ASH_House_BanditL2_S1.et";
			case "herol3":
				return "{AD7201923F222248}Prefabs/Structures/Ashfall/ASH_House_HeroL3.et";
			case "herol3s":
				return "{6D952A308859FA2E}Prefabs/Structures/Ashfall/ASH_House_HeroL3_S1.et";
			case "banditl3":
				return "{880B52D050C2D820}Prefabs/Structures/Ashfall/ASH_House_BanditL3.et";
			case "banditl3s":
				return "{C0493AD912D8851C}Prefabs/Structures/Ashfall/ASH_House_BanditL3_S1.et";
			case "village":
				return "{3E1F6B0507F1BDA4}Prefabs/Structures/Ashfall/ASH_House_Large.et";
		}

		return ResourceName.Empty;
	}

	static ASH_AdminResult PlaceHouseInFront(int issuerId, ResourceName prefab)
	{
		ASH_HouseManagerComponent houses = ASH_HouseManagerComponent.GetInstance();
		IEntity character = GetCharacter(issuerId);
		if (!houses || !character)
			return NoTarget();

		vector transform[4];
		character.GetWorldTransform(transform);
		vector forward = transform[2];
		forward[1] = 0;
		forward.Normalize();
		vector position = character.GetOrigin() + forward * 12;
		if (!houses.PlaceHouse(character, prefab, position, forward.ToYaw() + 180, 0, true))
			return Fail("Could not place the house");

		position[1] = character.GetWorld().GetSurfaceY(position[0], position[2]);
		ASH_LayoutTool.Anchor(position, forward.ToYaw() + 180);

		return Ok("House placed 12 m ahead");
	}

	static ASH_AdminResult RemoveHousesNear(int issuerId, float range)
	{
		ASH_HouseManagerComponent houses = ASH_HouseManagerComponent.GetInstance();
		IEntity character = GetCharacter(issuerId);
		if (!houses || !character)
			return NoTarget();

		array<ASH_HouseLockComponent> nearby = {};
		foreach (ASH_HouseLockComponent house : houses.GetHouses())
		{
			if (house && !house.IsSafe() && vector.Distance(house.GetOwner().GetOrigin(), character.GetOrigin()) <= range)
				nearby.Insert(house);
		}

		int removed;
		foreach (ASH_HouseLockComponent target : nearby)
		{
			houses.RemoveHouse(target);
			removed++;
		}

		return Ok(string.Format("Removed %1 houses", removed));
	}

	static ASH_AdminResult SendHorde(int targetId)
	{
		ASH_ZombieManagerComponent zombies = ASH_ZombieManagerComponent.GetInstance();
		if (!zombies)
			return Fail("No zombie manager in this scenario");

		IEntity character = GetCharacter(targetId);
		if (!character)
			return NoTarget();

		int count = zombies.SendHordeAt(character);
		if (count == 0)
			return Fail("No room for a horde nearby");

		return Ok(string.Format("Sent a horde of %1", count));
	}

	static ASH_AdminResult SpawnCrashSite(int targetId)
	{
		ASH_CrashSiteManagerComponent crashes = ASH_CrashSiteManagerComponent.GetInstance();
		IEntity character = GetCharacter(targetId);
		if (!crashes)
			return Fail("No crash site manager in this scenario");

		if (!character)
			return NoTarget();

		vector position;
		if (!crashes.SpawnNear(character.GetOrigin(), position))
			return Fail("No flat ground for a crash site nearby");

		return Ok(string.Format("Crash site at X %1 Z %2", WholeNumber(position[0]), WholeNumber(position[2])));
	}

	static ASH_AdminResult RefillVehicles()
	{
		ASH_VehicleManagerComponent vehicles = ASH_VehicleManagerComponent.GetInstance();
		if (!vehicles)
			return Fail("No vehicle manager in this scenario");

		int spawned = vehicles.Refill();
		return Ok(string.Format("Spawned %1 vehicles, %2 abandoned vehicles on the map", spawned, vehicles.GetVehicleCount()));
	}

	static ASH_AdminResult SpawnLoot()
	{
		ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
		if (!loot)
			return Fail("No loot manager in this scenario");

		int spawned = loot.SpawnNow();
		return Ok(string.Format("Spawned %1 loot items nearby, %2 in the world", spawned, loot.GetLootCount()));
	}

	static ASH_AdminResult DiagnoseLoot(int playerId)
	{
		ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
		IEntity character = GetCharacter(playerId);
		if (!loot || !character)
			return Fail("No loot manager or no player");

		return Ok(loot.Diagnose(character.GetOrigin()));
	}

	static ASH_AdminResult ClearLoot()
	{
		ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
		if (!loot)
			return Fail("No loot manager in this scenario");

		return Ok(string.Format("Removed %1 loot items", loot.ClearLoot()));
	}

	static int FindPlayer(string token)
	{
		PlayerManager playerManager = GetGame().GetPlayerManager();
		array<int> playerIds = {};
		playerManager.GetPlayers(playerIds);

		int asNumber = token.ToInt();
		if (asNumber > 0 && playerIds.Contains(asNumber))
			return asNumber;

		string needle = token;
		needle.ToLower();

		foreach (int playerId : playerIds)
		{
			string name = playerManager.GetPlayerName(playerId);
			name.ToLower();
			if (name.Contains(needle))
				return playerId;
		}

		return 0;
	}

	static IEntity GetCharacter(int playerId)
	{
		if (playerId <= 0)
			return null;

		return GetGame().GetPlayerManager().GetPlayerControlledEntity(playerId);
	}

	static ASH_SurvivalComponent GetSurvival(int playerId)
	{
		return ASH_SurvivalComponent.Find(GetCharacter(playerId));
	}

	static string GetPlayerName(int playerId)
	{
		return GetGame().GetPlayerManager().GetPlayerName(playerId);
	}

	static string FileName(ResourceName prefab)
	{
		string path = prefab.GetPath();
		int slash = path.LastIndexOf("/");
		if (slash >= 0)
			path = path.Substring(slash + 1, path.Length() - slash - 1);

		path.Replace(".et", "");
		return path;
	}

	static string WholeNumber(float value)
	{
		int rounded = Math.Round(value);
		return rounded.ToString();
	}

	protected static bool IsVehicle(ResourceName prefab)
	{
		return prefab.Contains("Prefabs/Vehicles/");
	}

	protected static void SpawnOnGround(Resource resource, IEntity character, bool vehicle)
	{
		vector transform[4];
		character.GetWorldTransform(transform);

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[0] = transform[0];
		params.Transform[1] = transform[1];
		params.Transform[2] = transform[2];
		float distance = 1.5;
		if (vehicle)
			distance = 7;

		vector position = transform[3] + transform[2] * distance + Vector(Math.RandomFloat(-0.5, 0.5), 0, Math.RandomFloat(-0.5, 0.5));
		position[1] = character.GetWorld().GetSurfaceY(position[0], position[2]) + 0.3;
		params.Transform[3] = position;
		GetGame().SpawnEntityPrefab(resource, character.GetWorld(), params);
	}

	protected static TimeAndWeatherManagerEntity GetWeatherManager()
	{
		ChimeraWorld world = GetGame().GetWorld();
		if (!world)
			return null;

		return world.GetTimeAndWeatherManager();
	}

	protected static SCR_CharacterDamageManagerComponent GetDamageManager(int playerId)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(GetCharacter(playerId));
		if (!character)
			return null;

		return SCR_CharacterDamageManagerComponent.Cast(character.GetDamageManager());
	}

	protected static ASH_AdminResult NoTarget()
	{
		return Fail("Player not found or not alive");
	}

	protected static ASH_AdminResult Ok(string message)
	{
		return new ASH_AdminResult(true, message);
	}

	protected static ASH_AdminResult Fail(string message)
	{
		return new ASH_AdminResult(false, message);
	}
}
