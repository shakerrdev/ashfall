class ASH_FreshSpawnComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_FreshSpawnComponent : SCR_BaseGameModeComponent
{
	protected static const int APPLY_DELAY_MS = 250;
	protected static const int BEACH_SEARCH_ATTEMPTS = 400;
	protected static const float BEACH_SHORE_DISTANCE = 40;
	protected static const float MAP_EDGE_MARGIN = 50;
	protected static const float SPAWN_CLEARANCE = 1.5;

	[Attribute("1", desc: "Remove everything the spawned character carries except clothing and bags", category: "Fresh spawn")]
	protected bool m_bStripLoadout;

	[Attribute("1", desc: "Move fresh spawns to a random beach", category: "Fresh spawn")]
	protected bool m_bRandomBeachSpawn;

	[Attribute("0.5", desc: "Lowest ground height above sea level for a beach spawn", category: "Fresh spawn")]
	protected float m_fBeachMinHeight;

	[Attribute("4", desc: "Highest ground height above sea level for a beach spawn", category: "Fresh spawn")]
	protected float m_fBeachMaxHeight;

	[Attribute(desc: "Items every fresh spawn gets. Leave empty to use the default bandage, painkillers and flashlight", params: "et", category: "Fresh spawn")]
	protected ref array<ResourceName> m_aStartingItems;

	protected bool m_bSpawnBlocked;

	protected static ASH_FreshSpawnComponent s_Instance;

	protected static const ref array<ResourceName> HERO_ITEMS = {
		"{11C398696DE64673}Prefabs/Items/Food/FieldRation/ASH_FieldRation.et",
		"{630FB4AD4A735264}Prefabs/Items/Equipment/Canteens/Canteen_US_01.et",
		"{A81F501D3EF6F38E}Prefabs/Items/Medicine/FieldDressing_01/FieldDressing_US_01.et"
	};

	protected static const ref array<ResourceName> BANDIT_ITEMS = {
		"{8B853CDD11BA916E}Prefabs/Weapons/Magazines/Magazine_9x18_PM_8rnd_Ball.et",
		"{8B853CDD11BA916E}Prefabs/Weapons/Magazines/Magazine_9x18_PM_8rnd_Ball.et"
	};

	protected static const ref array<ResourceName> PISTOL_ITEMS = {
		"{C0F7DD85A86B2900}Prefabs/Weapons/Handguns/PM/Handgun_PM.et",
		"{8B853CDD11BA916E}Prefabs/Weapons/Magazines/Magazine_9x18_PM_8rnd_Ball.et"
	};

	protected ref array<ResourceName> m_aDefaultItems = {
		"{A81F501D3EF6F38E}Prefabs/Items/Medicine/FieldDressing_01/FieldDressing_US_01.et",
		"{C98FCC6CA6C56069}Prefabs/Items/Medicine/AspirinBottle.et",
		"{575EA58E67448C2A}Prefabs/Items/Equipment/Flashlights/Flashlight_Soviet_01/Flashlight_Soviet_01.et"
	};

	override void OnPlayerSpawnFinalize_S(SCR_SpawnRequestComponent requestComponent, SCR_SpawnHandlerComponent handlerComponent, SCR_SpawnData data, IEntity entity)
	{
		super.OnPlayerSpawnFinalize_S(requestComponent, handlerComponent, data, entity);

		if (!entity)
			return;

		GetGame().GetCallqueue().CallLater(ApplyLoadout, APPLY_DELAY_MS, false, entity);
	}

	protected void ApplyLoadout(IEntity character)
	{
		if (!character)
			return;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(character);
		if (survival && survival.WasRestored())
			return;

		SCR_InventoryStorageManagerComponent storageManager = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storageManager)
			return;

		if (m_bRandomBeachSpawn)
			MoveToBeach(character);

		if (m_bStripLoadout)
			StripLoadout(storageManager);

		array<ResourceName> items = m_aStartingItems;
		if (!items || items.IsEmpty())
			items = m_aDefaultItems;

		foreach (ResourceName item : items)
		{
			if (!item.IsEmpty())
				storageManager.TrySpawnPrefabToStorage(item);
		}

		if (ASH_ServerSettings.GetBool("spawnWithPistol", true))
		{
			foreach (ResourceName pistolItem : PISTOL_ITEMS)
			{
				storageManager.TrySpawnPrefabToStorage(pistolItem);
			}
		}

		string extra = ASH_ServerSettings.GetString("spawnExtraItems", "");
		if (!extra.IsEmpty())
		{
			array<string> extraItems = {};
			extra.Split(",", extraItems, true);
			foreach (string extraItem : extraItems)
			{
				extraItem.TrimInPlace();
				if (!extraItem.IsEmpty())
					storageManager.TrySpawnPrefabToStorage(extraItem);
			}
		}

		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(character);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (!stats)
			return;

		array<ResourceName> bonus;
		if (stats.IsHero())
			bonus = HERO_ITEMS;
		else if (stats.IsBandit())
			bonus = BANDIT_ITEMS;

		if (!bonus)
			return;

		foreach (ResourceName bonusItem : bonus)
		{
			storageManager.TrySpawnPrefabToStorage(bonusItem);
		}
	}

	protected void MoveToBeach(IEntity character)
	{
		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(character);
		if (playerId == 0)
			return;

		vector position;
		if (FindBeachPosition(character.GetWorld(), position))
			SCR_Global.TeleportPlayer(playerId, position);
	}

	static ASH_FreshSpawnComponent GetInstance()
	{
		return s_Instance;
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		s_Instance = this;
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(ApplyLoadout);
		if (s_Instance == this)
			s_Instance = null;

		super.OnDelete(owner);
	}

	bool FindRandomBeach(out vector position)
	{
		return FindBeachPosition(GetGame().GetWorld(), position);
	}

	protected bool FindBeachPosition(BaseWorld world, out vector position)
	{
		if (!world || !world.IsOcean())
			return false;

		float sea = world.GetOceanBaseHeight();
		vector min, max;
		world.GetBoundBox(min, max);

		for (int attempt = 0; attempt < BEACH_SEARCH_ATTEMPTS; attempt++)
		{
			float x = Math.RandomFloat(min[0] + MAP_EDGE_MARGIN, max[0] - MAP_EDGE_MARGIN);
			float z = Math.RandomFloat(min[2] + MAP_EDGE_MARGIN, max[2] - MAP_EDGE_MARGIN);
			float y = world.GetSurfaceY(x, z);

			if (y < sea + m_fBeachMinHeight || y > sea + m_fBeachMaxHeight)
				continue;

			if (!IsNextToSea(world, x, z, sea))
				continue;

			position = Vector(x, y, z);
			if (!IsClear(world, position))
				continue;

			return true;
		}

		return false;
	}

	protected bool IsClear(BaseWorld world, vector position)
	{
		m_bSpawnBlocked = false;
		world.QueryEntitiesBySphere(position + Vector(0, 1, 0), SPAWN_CLEARANCE, OnSpawnObstacle);
		return !m_bSpawnBlocked;
	}

	protected bool OnSpawnObstacle(IEntity entity)
	{
		if (!entity.GetVObject() || GenericTerrainEntity.Cast(entity) || ChimeraCharacter.Cast(entity))
			return true;

		m_bSpawnBlocked = true;
		return false;
	}

	protected bool IsNextToSea(BaseWorld world, float x, float z, float sea)
	{
		for (int i = 0; i < 8; i++)
		{
			float angle = i * Math.PI2 / 8;
			float sampleX = x + Math.Cos(angle) * BEACH_SHORE_DISTANCE;
			float sampleZ = z + Math.Sin(angle) * BEACH_SHORE_DISTANCE;
			if (world.GetSurfaceY(sampleX, sampleZ) < sea - 1)
				return true;
		}

		return false;
	}

	protected void StripLoadout(SCR_InventoryStorageManagerComponent storageManager)
	{
		array<IEntity> items = {};
		storageManager.GetItems(items);

		foreach (IEntity item : items)
		{
			if (!item || IsWearable(item))
				continue;

			storageManager.TryDeleteItem(item);
		}
	}

	protected bool IsWearable(IEntity item)
	{
		return item.FindComponent(BaseLoadoutClothComponent) != null;
	}
}
