class ASH_ZombieManagerComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_ZombieManagerComponent : SCR_BaseGameModeComponent
{
	static const ResourceName ZOMBIE_PREFAB = "{8F2D4B6A1C3E5079}Prefabs/Characters/Zombies/ASH_Zombie.et";
	static const ref array<ResourceName> MILITARY_ZOMBIE_PREFABS = {
		"{8F2D4B6A1C3E5081}Prefabs/Characters/Zombies/ASH_Zombie_USSR.et",
		"{8F2D4B6A1C3E5082}Prefabs/Characters/Zombies/ASH_Zombie_US.et"
	};

	[Attribute("0", desc: "Spawn zombies around players", category: "Zombies")]
	protected bool m_bEnabled;

	[Attribute("10", desc: "Seconds between zombie spawn checks", category: "Zombies")]
	protected float m_fInterval;

	[Attribute("8", desc: "Most zombies around one player", category: "Zombies")]
	protected int m_iPerPlayer;

	[Attribute("60", desc: "Most zombies in the world", category: "Zombies")]
	protected int m_iMaxZombies;

	[Attribute("3", desc: "Most zombies spawned per player per check", category: "Zombies")]
	protected int m_iSpawnPerCheck;

	[Attribute("60", desc: "Closest spawn distance to a player", category: "Zombies")]
	protected float m_fMinSpawnDistance;

	[Attribute("130", desc: "Furthest spawn distance from a player", category: "Zombies")]
	protected float m_fMaxSpawnDistance;

	[Attribute("220", desc: "Zombies further than this from every player are removed", category: "Zombies")]
	protected float m_fDespawnDistance;

	[Attribute("300", desc: "Seconds a dead zombie stays", category: "Zombies")]
	protected float m_fBodySeconds;

	[Attribute("0.25", desc: "Chance per missing zombie to spawn one in the wild when no town is near", category: "Zombies")]
	protected float m_fWildernessChance;

	[Attribute("120", desc: "Zombies within this distance of a gunshot go for the shooter", category: "Zombies")]
	protected float m_fGunshotRange;

	[Attribute("1.5", desc: "More zombies around each player at night", category: "Zombies")]
	protected float m_fNightMultiplier;

	[Attribute("0.35", desc: "Chance a killed zombie drops an item", category: "Zombies")]
	protected float m_fDropChance;

	protected ref ASH_LootTable m_DropTable;
	protected ref ASH_LootTable m_MilitaryDropTable;

	protected static ASH_ZombieManagerComponent s_Instance;

	protected ref array<IEntity> m_aZombies = {};
	protected ref map<IEntity, float> m_mDeaths = new map<IEntity, float>();

	static ASH_ZombieManagerComponent GetInstance()
	{
		return s_Instance;
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		s_Instance = this;
		m_DropTable = new ASH_LootTable(ASH_LootTables.RESIDENTIAL);
		m_MilitaryDropTable = new ASH_LootTable(ASH_LootTables.MILITARY);
	}

	override void OnGameModeStart()
	{
		super.OnGameModeStart();

		m_bEnabled = ASH_ServerSettings.GetBool("zombiesEnabled", m_bEnabled);
		m_iPerPlayer = ASH_ServerSettings.GetInt("zombiesPerPlayer", m_iPerPlayer);
		m_iMaxZombies = ASH_ServerSettings.GetInt("zombiesMax", m_iMaxZombies);
		m_fGunshotRange = ASH_ServerSettings.GetFloat("zombiesGunshotRange", m_fGunshotRange);
		m_fDropChance = ASH_ServerSettings.GetFloat("zombiesDropChance", m_fDropChance);
		ASH_ZombieComponent.s_bRunners = ASH_ServerSettings.GetBool("zombiesSprintExperimental", false);
		ASH_ZombieComponent.s_fDamageScale = ASH_ServerSettings.GetFloat("zombiesDamageScale", 1);
		ASH_ZombieComponent.s_fSenseScale = ASH_ServerSettings.GetFloat("zombiesSenseScale", 1);
		ASH_ZombieComponent.s_fInfectScale = ASH_ServerSettings.GetFloat("zombiesInfectScale", 1);
		ASH_ZombieComponent.s_fSpawnGraceSeconds = ASH_ServerSettings.GetFloat("zombiesSpawnGraceSeconds", 60);
		if (!Replication.IsServer())
			return;

		GetGame().GetCallqueue().CallLater(Update, m_fInterval * 1000, true);
		float hordeMinutes = ASH_ServerSettings.GetFloat("zombiesHordeIntervalMinutes", 30);
		m_iHordeSize = ASH_ServerSettings.GetInt("zombiesHordeSize", m_iHordeSize);
		if (hordeMinutes > 0)
			GetGame().GetCallqueue().CallLater(SendHorde, hordeMinutes * 60000, true);
	}

	protected int m_iHordeSize = 8;

	protected void SendHorde()
	{
		if (!m_bEnabled || m_aZombies.Count() + m_iHordeSize > m_iMaxZombies)
			return;

		array<int> ids = {};
		GetGame().GetPlayerManager().GetPlayers(ids);
		array<IEntity> targets = {};
		foreach (int id : ids)
		{
			IEntity entity = GetGame().GetPlayerManager().GetPlayerControlledEntity(id);
			if (entity)
				targets.Insert(entity);
		}

		if (targets.IsEmpty())
			return;

		IEntity target = targets.GetRandomElement();
		SendHordeAt(target);
	}

	int SendHordeAt(IEntity target)
	{
		vector center;
		if (!target || !FindSpawnPosition(target.GetOrigin(), 50, 80, center))
			return 0;

		array<IEntity> horde = {};
		for (int i = 0; i < m_iHordeSize; i++)
		{
			vector position;
			if (!FindSpawnPosition(center, 0, 10, position))
				continue;

			IEntity zombie = SpawnZombie(position);
			if (zombie)
				horde.Insert(zombie);
		}

		if (horde.IsEmpty())
			return 0;

		GetGame().GetCallqueue().CallLater(AlertHorde, 2000, false, horde, target);
		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(target);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (stats)
			stats.ShowMessage("Horde", "You hear a lot of them coming your way.");

		return horde.Count();
	}

	protected void AlertHorde(array<IEntity> horde, IEntity target)
	{
		if (!target)
			return;

		foreach (IEntity zombie : horde)
		{
			ASH_ZombieComponent component = ASH_ZombieComponent.Find(zombie);
			if (component)
				component.Alert(target);
		}
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Update);
		GetGame().GetCallqueue().Remove(SendHorde);
		GetGame().GetCallqueue().Remove(AlertHorde);
		if (s_Instance == this)
			s_Instance = null;

		super.OnDelete(owner);
	}

	override void OnPlayerSpawnFinalize_S(SCR_SpawnRequestComponent requestComponent, SCR_SpawnHandlerComponent handlerComponent, SCR_SpawnData data, IEntity entity)
	{
		super.OnPlayerSpawnFinalize_S(requestComponent, handlerComponent, data, entity);
		if (!entity)
			return;

		EventHandlerManagerComponent events = EventHandlerManagerComponent.Cast(entity.FindComponent(EventHandlerManagerComponent));
		if (events)
		{
			events.RegisterScriptHandler("OnProjectileShot", this, OnPlayerShot);
			events.RegisterScriptHandler("OnGrenadeThrown", this, OnPlayerShot);
		}
	}

	protected void OnPlayerShot(int playerId, BaseWeaponComponent weapon, IEntity entity)
	{
		IEntity shooter = GetGame().GetPlayerManager().GetPlayerControlledEntity(playerId);
		if (!shooter)
			return;

		// Drop fire protection before alerting the horde to the shooter.
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(shooter);
		if (survival)
			survival.InterruptSleep();

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (stats)
			stats.MarkCombat();

		vector origin = shooter.GetOrigin();
		float rangeSq = m_fGunshotRange * m_fGunshotRange;
		foreach (IEntity zombie : m_aZombies)
		{
			if (!zombie || vector.DistanceSqXZ(zombie.GetOrigin(), origin) > rangeSq)
				continue;

			ASH_ZombieComponent component = ASH_ZombieComponent.Find(zombie);
			if (component)
				component.Alert(shooter);
		}
	}

	override void OnControllableDestroyed(notnull SCR_InstigatorContextData instigatorContextData)
	{
		super.OnControllableDestroyed(instigatorContextData);
		if (!Replication.IsServer())
			return;

		IEntity victim = instigatorContextData.GetVictimEntity();
		if (!ASH_ZombieComponent.Find(victim))
			return;

		m_mDeaths.Set(victim, GetGame().GetWorld().GetWorldTime());
		DropLoot(victim);

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(instigatorContextData.GetKillerPlayerID());
		if (stats)
			stats.AddZombieKill();
	}

	bool IsEnabled()
	{
		return m_bEnabled;
	}

	void SetEnabled(bool enabled)
	{
		m_bEnabled = enabled;
	}

	int GetZombies(notnull array<IEntity> zombies)
	{
		Prune();
		zombies.Copy(m_aZombies);
		return zombies.Count();
	}

	int GetZombieCount()
	{
		Prune();
		return m_aZombies.Count();
	}

	void Register(IEntity zombie)
	{
		if (zombie && !m_aZombies.Contains(zombie))
			m_aZombies.Insert(zombie);
	}

	int SpawnAround(vector center, int count)
	{
		int spawned;
		for (int i = 0; i < count; i++)
		{
			vector position;
			if (FindSpawnPosition(center, 8, 25, position) && SpawnZombie(position))
				spawned++;
		}

		return spawned;
	}

	int SpawnSoldiersAround(vector center, int count)
	{
		int spawned;
		for (int i = 0; i < count; i++)
		{
			vector position;
			if (FindSpawnPosition(center, 6, 18, position) && SpawnZombie(position, MILITARY_ZOMBIE_PREFABS.GetRandomElement()))
				spawned++;
		}

		return spawned;
	}

	int RemoveAll()
	{
		Prune();
		int removed = m_aZombies.Count();
		foreach (IEntity zombie : m_aZombies)
		{
			SCR_EntityHelper.DeleteEntityAndChildren(zombie);
		}

		m_aZombies.Clear();
		m_mDeaths.Clear();
		return removed;
	}

	protected void Update()
	{
		Prune();
		RemoveBodies();

		array<vector> players = ASH_WorldUtils.GetPlayerPositions();
		RemoveFarZombies(players);

		if (!m_bEnabled)
			return;

		int perPlayer = m_iPerPlayer;
		if (IsNight())
			perPlayer = Math.Round(m_iPerPlayer * m_fNightMultiplier);

		foreach (vector player : players)
		{
			if (m_aZombies.Count() >= m_iMaxZombies)
				return;

			int nearby = CountZombiesNear(player, m_fMaxSpawnDistance);
			int toSpawn = Math.Min(perPlayer - nearby, m_iSpawnPerCheck);
			if (toSpawn <= 0)
				continue;

			array<IEntity> buildings = {};
			ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
			if (loot)
				loot.CollectBuildings(player, m_fMaxSpawnDistance, buildings);

			for (int i = 0; i < toSpawn; i++)
			{
				vector position;
				IEntity building;
				if (!FindTownPosition(buildings, player, position, building))
				{
					building = null;
					if (Math.RandomFloat01() > m_fWildernessChance)
						continue;

					if (!FindSpawnPosition(player, m_fMinSpawnDistance, m_fMaxSpawnDistance, position))
						continue;
				}

				if (ASH_WorldUtils.IsNearAnyPlayer(position, players, m_fMinSpawnDistance))
					continue;

				SpawnZombie(position, PickPrefab(building));
			}
		}
	}

	protected void DropLoot(IEntity zombie)
	{
		if (Math.RandomFloat01() > m_fDropChance || !m_DropTable)
			return;

		ASH_LootTable table = m_DropTable;
		EntityPrefabData prefabData = zombie.GetPrefabData();
		if (prefabData && MILITARY_ZOMBIE_PREFABS.Contains(prefabData.GetPrefabName()))
			table = m_MilitaryDropTable;

		Resource resource = Resource.Load(table.Pick());
		if (!resource || !resource.IsValid())
			return;

		vector position = zombie.GetOrigin() + Vector(Math.RandomFloat(-0.6, 0.6), 0.3, Math.RandomFloat(-0.6, 0.6));
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[3] = position;
		IEntity item = GetGame().SpawnEntityPrefab(resource, GetGame().GetWorld(), params);

		ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
		if (loot)
			loot.TrackItem(item);
	}

	protected IEntity SpawnZombie(vector position, ResourceName prefab = ZOMBIE_PREFAB)
	{
		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return null;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		vector transform[4];
		Math3D.AnglesToMatrix(Vector(Math.RandomFloat(0, 360), 0, 0), transform);
		transform[3] = position;
		params.Transform = transform;

		IEntity zombie = GetGame().SpawnEntityPrefab(resource, GetGame().GetWorld(), params);
		if (zombie)
			m_aZombies.Insert(zombie);

		return zombie;
	}

	protected bool IsNight()
	{
		ChimeraWorld world = GetGame().GetWorld();
		if (!world)
			return false;

		TimeAndWeatherManagerEntity weather = world.GetTimeAndWeatherManager();
		if (!weather)
			return false;

		return weather.IsNightHour(weather.GetTime().ToTimeOfTheDay());
	}

	protected ResourceName PickPrefab(IEntity building)
	{
		ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
		if (building && loot && loot.GetTable(building) == ASH_ELootTable.MILITARY && Math.RandomFloat01() < 0.7)
			return MILITARY_ZOMBIE_PREFABS.GetRandomElement();

		return ZOMBIE_PREFAB;
	}

	protected bool FindTownPosition(array<IEntity> buildings, vector player, out vector position, out IEntity building)
	{
		if (buildings.IsEmpty())
			return false;

		for (int attempt = 0; attempt < 6; attempt++)
		{
			building = buildings.GetRandomElement();
			if (!building || vector.DistanceXZ(building.GetOrigin(), player) < m_fMinSpawnDistance)
				continue;

			if (FindSpawnPosition(building.GetOrigin(), 5, 10, position))
				return true;
		}

		return false;
	}

	protected bool FindSpawnPosition(vector center, float minDistance, float maxDistance, out vector position)
	{
		BaseWorld world = GetGame().GetWorld();
		float sea = 0;
		if (world.IsOcean())
			sea = world.GetOceanBaseHeight();

		for (int attempt = 0; attempt < 12; attempt++)
		{
			float angle = Math.RandomFloat(0, Math.PI2);
			float distance = Math.RandomFloat(minDistance, maxDistance);
			float x = center[0] + Math.Cos(angle) * distance;
			float z = center[2] + Math.Sin(angle) * distance;
			float y = world.GetSurfaceY(x, z);
			if (y < sea + 0.5)
				continue;

			position = Vector(x, y, z);
			return true;
		}

		return false;
	}

	protected void Prune()
	{
		for (int i = m_aZombies.Count() - 1; i >= 0; i--)
		{
			if (!m_aZombies[i])
				m_aZombies.Remove(i);
		}
	}

	// The death entry doubles as the single claim shared by all three actions.
	bool ClaimBody(IEntity body, out float diedAt)
	{
		if (!body || !m_mDeaths.Contains(body))
			return false;

		diedAt = m_mDeaths.Get(body);
		m_mDeaths.Remove(body);
		return true;
	}

	void ReleaseBody(IEntity body, float diedAt)
	{
		if (body)
			m_mDeaths.Set(body, diedAt);
	}

	void FinishSalvage(IEntity body, IEntity actor)
	{
		m_aZombies.RemoveItem(body);
		foreach (IEntity zombie : m_aZombies)
		{
			if (!zombie || m_mDeaths.Contains(zombie) || vector.DistanceSq(zombie.GetOrigin(), body.GetOrigin()) > 900)
				continue;

			ASH_ZombieComponent brain = ASH_ZombieComponent.Find(zombie);
			if (brain)
				brain.Alert(actor);
		}

		// Defer deletion until the current action has returned.
		GetGame().GetCallqueue().CallLater(DeleteSalvagedBody, 1, false, body);
	}

	protected void DeleteSalvagedBody(IEntity body)
	{
		if (body)
			SCR_EntityHelper.DeleteEntityAndChildren(body);
	}

	protected void RemoveBodies()
	{
		float now = GetGame().GetWorld().GetWorldTime();
		array<IEntity> expired = {};
		foreach (IEntity body, float diedAt : m_mDeaths)
		{
			if (!body || now - diedAt > m_fBodySeconds * 1000)
				expired.Insert(body);
		}

		foreach (IEntity body : expired)
		{
			m_mDeaths.Remove(body);
			if (body)
			{
				m_aZombies.RemoveItem(body);
				SCR_EntityHelper.DeleteEntityAndChildren(body);
			}
		}
	}

	protected void RemoveFarZombies(array<vector> players)
	{
		for (int i = m_aZombies.Count() - 1; i >= 0; i--)
		{
			IEntity zombie = m_aZombies[i];
			if (ASH_WorldUtils.IsNearAnyPlayer(zombie.GetOrigin(), players, m_fDespawnDistance))
				continue;

			m_aZombies.Remove(i);
			m_mDeaths.Remove(zombie);
			SCR_EntityHelper.DeleteEntityAndChildren(zombie);
		}
	}

	protected int CountZombiesNear(vector position, float distance)
	{
		int count;
		float distanceSq = distance * distance;
		foreach (IEntity zombie : m_aZombies)
		{
			if (!m_mDeaths.Contains(zombie) && vector.DistanceSqXZ(zombie.GetOrigin(), position) < distanceSq)
				count++;
		}

		return count;
	}
}
