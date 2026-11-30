class ASH_CrashSiteRecord
{
	IEntity m_Wreck;
	IEntity m_Smoke;
	ref array<IEntity> m_aLoot = {};
	float m_fSpawnedAt;
	bool m_bGuarded;
}

class ASH_CrashSiteManagerComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_CrashSiteManagerComponent : SCR_BaseGameModeComponent
{
	[Attribute("1", desc: "Spawn helicopter crash sites with military loot", category: "Crash sites")]
	protected bool m_bEnabled;

	[Attribute("45", desc: "Minutes between new crash sites", category: "Crash sites")]
	protected float m_fIntervalMinutes;

	[Attribute("60", desc: "Minutes a crash site stays", category: "Crash sites")]
	protected float m_fLifetimeMinutes;

	[Attribute("2", desc: "Most crash sites at once", category: "Crash sites")]
	protected int m_iMaxSites;

	[Attribute("8", desc: "Loot items around a crash site", category: "Crash sites")]
	protected int m_iLootCount;

	[Attribute("300", desc: "No crash site spawns closer than this to a player", category: "Crash sites")]
	protected float m_fMinPlayerDistance;

	protected static const ref array<ResourceName> WRECKS = {
		"{9668B6C528DCECBD}Prefabs/Props/Wrecks/Mi8MT_wreck/Mi8MT_wreck_static.et",
		"{74DCE1AEC6832E18}Prefabs/Props/Wrecks/UH1H_wreck/UH1H_wreck_static.et",
		"{E98385D7F126474C}Prefabs/Props/Wrecks/UH1H_wreck/UH1H_wreck_02_static.et"
	};

	protected static const ResourceName SMOKE_PREFAB = "{E931C0A6240D4D27}Prefabs/Particles/Smoke/Smoke_Smokestack_Medium.et";

	protected static ASH_CrashSiteManagerComponent s_Instance;

	protected ref ASH_LootTable m_Table;
	protected ref array<ref ASH_CrashSiteRecord> m_aSites = {};

	static ASH_CrashSiteManagerComponent GetInstance()
	{
		return s_Instance;
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		s_Instance = this;
		m_Table = new ASH_LootTable(ASH_LootTables.CRASH);
	}

	override void OnGameModeStart()
	{
		super.OnGameModeStart();

		m_bEnabled = ASH_ServerSettings.GetBool("crashSitesEnabled", m_bEnabled);
		m_fIntervalMinutes = ASH_ServerSettings.GetFloat("crashSitesIntervalMinutes", m_fIntervalMinutes);
		m_fLifetimeMinutes = ASH_ServerSettings.GetFloat("crashSitesLifetimeMinutes", m_fLifetimeMinutes);
		m_iMaxSites = ASH_ServerSettings.GetInt("crashSitesMax", m_iMaxSites);

		if (!Replication.IsServer())
			return;

		GetGame().GetCallqueue().CallLater(Update, 60000, true);
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Update);
		super.OnDelete(owner);
	}

	int GetSitePositions(notnull array<vector> positions)
	{
		positions.Clear();
		foreach (ASH_CrashSiteRecord site : m_aSites)
		{
			if (site.m_Wreck)
				positions.Insert(site.m_Wreck.GetOrigin());
		}

		return positions.Count();
	}

	int GetSiteCount()
	{
		return m_aSites.Count();
	}

	bool SpawnNear(vector center, out vector position)
	{
		if (!FindSite(center, 40, 120, 0, position))
			return false;

		return SpawnSite(position);
	}

	protected void Update()
	{
		float now = GetGame().GetWorld().GetWorldTime();
		RemoveExpired(now);
		SpawnGuards();
		KeepHelicopters();

		if (!m_bEnabled || m_aSites.Count() >= m_iMaxSites)
			return;

		float last = 0;
		foreach (ASH_CrashSiteRecord site : m_aSites)
		{
			last = Math.Max(last, site.m_fSpawnedAt);
		}

		if (!m_aSites.IsEmpty() && now - last < m_fIntervalMinutes * 60000)
			return;

		if (m_aSites.IsEmpty() && now < m_fIntervalMinutes * 30000)
			return;

		BaseWorld world = GetGame().GetWorld();
		vector mins, maxs;
		world.GetBoundBox(mins, maxs);
		vector center = (mins + maxs) * 0.5;
		float radius = Math.Min(maxs[0] - mins[0], maxs[2] - mins[2]) * 0.45;

		vector position;
		if (FindSite(center, 0, radius, m_fMinPlayerDistance, position))
			SpawnSite(position);
	}

	protected static const ref array<ResourceName> HELICOPTERS = {
		"{70BAEEFC2D3FEE64}Prefabs/Vehicles/Helicopters/UH1H/UH1H.et",
		"{DF5CCB7C0FF049F4}Prefabs/Vehicles/Helicopters/Mi8MT/Mi8MT_unarmed_transport.et"
	};

	protected ref array<IEntity> m_aHelicopters = {};
	protected bool m_bBlocked;

	protected void KeepHelicopters()
	{
		for (int i = m_aHelicopters.Count() - 1; i >= 0; i--)
		{
			IEntity heli = m_aHelicopters[i];
			DamageManagerComponent damage;
			if (heli)
				damage = DamageManagerComponent.Cast(heli.FindComponent(DamageManagerComponent));

			if (!heli || (damage && damage.GetState() == EDamageState.DESTROYED))
				m_aHelicopters.Remove(i);
		}

		int wanted = ASH_ServerSettings.GetInt("helicoptersCount", 1);
		if (m_aHelicopters.Count() >= wanted)
			return;

		BaseWorld world = GetGame().GetWorld();
		vector mins, maxs;
		world.GetBoundBox(mins, maxs);
		vector center = (mins + maxs) * 0.5;
		float radius = Math.Min(maxs[0] - mins[0], maxs[2] - mins[2]) * 0.45;

		for (int attempt = 0; attempt < 5; attempt++)
		{
			vector position;
			if (!FindSite(center, 0, radius, m_fMinPlayerDistance, position) || !IsOpen(position))
				continue;

			IEntity spawned = ASH_WorldUtils.SpawnPrefab(HELICOPTERS.GetRandomElement(), position + Vector(0, 0.3, 0), Math.RandomFloat(0, 360));
			if (!spawned)
				return;

			SCR_FuelManagerComponent fuel = SCR_FuelManagerComponent.Cast(spawned.FindComponent(SCR_FuelManagerComponent));
			if (fuel)
				fuel.SetTotalFuelPercentage(Math.RandomFloat(0.05, 0.2));

			DamageManagerComponent hull = DamageManagerComponent.Cast(spawned.FindComponent(DamageManagerComponent));
			if (hull)
			{
				array<HitZone> hitZones = {};
				hull.GetAllHitZonesInHierarchy(hitZones);
				foreach (HitZone hitZone : hitZones)
				{
					if (hitZone != hull.GetDefaultHitZone() && Math.RandomFloat01() < 0.5)
						hitZone.SetHealthScaled(Math.RandomFloat(0.2, 0.5));
				}
			}

			m_aHelicopters.Insert(spawned);
			Print(string.Format("[Ashfall] helicopter at %1", position), LogLevel.NORMAL);
			return;
		}
	}

	protected bool IsOpen(vector position)
	{
		m_bBlocked = false;
		GetGame().GetWorld().QueryEntitiesBySphere(position, 11, OnObstacle, null, EQueryEntitiesFlags.STATIC);
		return !m_bBlocked;
	}

	protected bool OnObstacle(IEntity entity)
	{
		if (GenericTerrainEntity.Cast(entity))
			return true;

		if (Tree.Cast(entity) || entity.GetPhysics())
		{
			m_bBlocked = true;
			return false;
		}

		return true;
	}

	array<IEntity> GetHelicopters()
	{
		return m_aHelicopters;
	}

	protected bool FindSite(vector center, float minDistance, float maxDistance, float playerDistance, out vector position)
	{
		BaseWorld world = GetGame().GetWorld();
		float sea = 0;
		if (world.IsOcean())
			sea = world.GetOceanBaseHeight();

		array<vector> players = ASH_WorldUtils.GetPlayerPositions();
		for (int attempt = 0; attempt < 40; attempt++)
		{
			float angle = Math.RandomFloat(0, Math.PI2);
			float distance = Math.RandomFloat(minDistance, maxDistance);
			float x = center[0] + Math.Cos(angle) * distance;
			float z = center[2] + Math.Sin(angle) * distance;
			float y = world.GetSurfaceY(x, z);
			if (y < sea + 2)
				continue;

			float slope = Math.AbsFloat(world.GetSurfaceY(x + 4, z) - world.GetSurfaceY(x - 4, z)) + Math.AbsFloat(world.GetSurfaceY(x, z + 4) - world.GetSurfaceY(x, z - 4));
			if (slope > 2.5)
				continue;

			position = Vector(x, y, z);
			if (playerDistance > 0 && ASH_WorldUtils.IsNearAnyPlayer(position, players, playerDistance))
				continue;

			return true;
		}

		return false;
	}

	protected bool SpawnSite(vector position)
	{
		IEntity wreck = ASH_WorldUtils.SpawnPrefab(WRECKS.GetRandomElement(), position, Math.RandomFloat(0, 360));
		if (!wreck)
			return false;

		ASH_CrashSiteRecord site = new ASH_CrashSiteRecord();
		site.m_Wreck = wreck;
		site.m_Smoke = ASH_WorldUtils.SpawnPrefab(SMOKE_PREFAB, position + Vector(0, 1, 0), 0);
		site.m_fSpawnedAt = GetGame().GetWorld().GetWorldTime();

		BaseWorld world = GetGame().GetWorld();
		for (int i = 0; i < m_iLootCount; i++)
		{
			float angle = Math.RandomFloat(0, Math.PI2);
			float distance = Math.RandomFloat(5, 11);
			float x = position[0] + Math.Cos(angle) * distance;
			float z = position[2] + Math.Sin(angle) * distance;
			vector spot = Vector(x, world.GetSurfaceY(x, z) + 0.1, z);

			int index = m_Table.PickIndex();
			IEntity item = ASH_WorldUtils.SpawnPrefab(m_Table.m_aPrefabs[index], spot, Math.RandomFloat(0, 360));
			if (item)
				site.m_aLoot.Insert(item);

			ResourceName companion = m_Table.m_aCompanions[index];
			if (companion.IsEmpty())
				continue;

			IEntity extra = ASH_WorldUtils.SpawnPrefab(companion, spot + Vector(0.2, 0.05, 0.2), Math.RandomFloat(0, 360));
			if (extra)
				site.m_aLoot.Insert(extra);
		}

		m_aSites.Insert(site);
		Print(string.Format("[Ashfall] crash site at %1", position), LogLevel.NORMAL);
		return true;
	}

	protected void SpawnGuards()
	{
		ASH_ZombieManagerComponent zombies = ASH_ZombieManagerComponent.GetInstance();
		if (!zombies || !zombies.IsEnabled())
			return;

		int guards = ASH_ServerSettings.GetInt("crashSitesGuards", 4);
		array<vector> players = ASH_WorldUtils.GetPlayerPositions();
		foreach (ASH_CrashSiteRecord site : m_aSites)
		{
			if (site.m_bGuarded || !site.m_Wreck)
				continue;

			if (!ASH_WorldUtils.IsNearAnyPlayer(site.m_Wreck.GetOrigin(), players, 180))
				continue;

			site.m_bGuarded = true;
			zombies.SpawnSoldiersAround(site.m_Wreck.GetOrigin(), guards);
		}
	}

	protected void RemoveExpired(float now)
	{
		float lifetime = m_fLifetimeMinutes * 60000;
		for (int i = m_aSites.Count() - 1; i >= 0; i--)
		{
			ASH_CrashSiteRecord site = m_aSites[i];
			if (now - site.m_fSpawnedAt < lifetime)
				continue;

			if (site.m_Wreck && ASH_WorldUtils.IsNearAnyPlayer(site.m_Wreck.GetOrigin(), ASH_WorldUtils.GetPlayerPositions(), 150))
				continue;

			foreach (IEntity item : site.m_aLoot)
			{
				if (item && !item.GetParent())
					SCR_EntityHelper.DeleteEntityAndChildren(item);
			}

			if (site.m_Smoke)
				SCR_EntityHelper.DeleteEntityAndChildren(site.m_Smoke);

			if (site.m_Wreck)
				SCR_EntityHelper.DeleteEntityAndChildren(site.m_Wreck);

			m_aSites.Remove(i);
		}
	}

}
