enum ASH_ELootTable
{
	NONE,
	RESIDENTIAL,
	INDUSTRIAL,
	MILITARY,
	COMMERCIAL,
	MEDICAL
}

class ASH_LootTable
{
	ref array<ResourceName> m_aPrefabs = {};
	ref array<float> m_aWeights = {};
	ref array<ResourceName> m_aCompanions = {};
	float m_fTotalWeight;

	void ASH_LootTable(array<string> entries)
	{
		foreach (string entry : entries)
		{
			array<string> parts = {};
			entry.Split("|", parts, false);
			if (parts.Count() < 2)
				continue;

			float weight = parts[0].ToFloat();
			m_aPrefabs.Insert(parts[1]);
			m_aWeights.Insert(weight);

			ResourceName companion;
			if (parts.Count() > 2)
				companion = parts[2];

			m_aCompanions.Insert(companion);
			m_fTotalWeight += weight;
		}
	}

	int PickIndex()
	{
		float roll = Math.RandomFloat(0, m_fTotalWeight);
		foreach (int i, float weight : m_aWeights)
		{
			roll -= weight;
			if (roll <= 0)
				return i;
		}

		return m_aPrefabs.Count() - 1;
	}

	ResourceName Pick()
	{
		return m_aPrefabs[PickIndex()];
	}
}

class ASH_LootRecord
{
	IEntity m_Item;
	IEntity m_Building;
	float m_fSpawnedAt;
	vector m_vSpawnedAt;

	bool WasMoved()
	{
		return !m_Item || m_Item.GetParent() || vector.DistanceSq(m_Item.GetOrigin(), m_vSpawnedAt) > 1;
	}
}

class ASH_LootManagerComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_LootManagerComponent : SCR_BaseGameModeComponent
{
	[Attribute("1", desc: "Spawn loot in buildings near players", category: "Loot")]
	protected bool m_bEnabled;

	[Attribute("10", desc: "Seconds between loot scans", category: "Loot")]
	protected float m_fScanInterval;

	[Attribute("120", desc: "Buildings within this distance of a player get loot", category: "Loot")]
	protected float m_fSpawnRadius;

	[Attribute("20", desc: "No loot spawns in buildings closer than this to any player", category: "Loot")]
	protected float m_fMinPlayerDistance;

	[Attribute("4", desc: "Most loot piles one building gets per spawn", category: "Loot")]
	protected int m_iMaxPerBuilding;

	[Attribute("20", desc: "Minutes before a building can spawn loot again", category: "Loot")]
	protected float m_fRespawnMinutes;

	[Attribute("25", desc: "Minutes before untouched loot is removed when nobody is near", category: "Loot")]
	protected float m_fCleanupMinutes;

	[Attribute("1500", desc: "Most loot items in the world at once", category: "Loot")]
	protected int m_iMaxLoot;

	[Attribute("12", desc: "Most buildings filled per scan", category: "Loot")]
	protected int m_iBuildingsPerScan;

	protected static const float CLEANUP_PLAYER_DISTANCE = 60;
	protected static const float MIN_HEADROOM = 1.8;
	protected static const float WALL_CLEARANCE = 0.6;
	protected static const int MAX_SURFACES = 6;

	protected static ASH_LootManagerComponent s_Instance;

	protected ref map<ASH_ELootTable, ref ASH_LootTable> m_mTables = new map<ASH_ELootTable, ref ASH_LootTable>();
	protected ref map<ResourceName, ASH_ELootTable> m_mPrefabTables = new map<ResourceName, ASH_ELootTable>();
	protected ref map<IEntity, float> m_mNextSpawn = new map<IEntity, float>();
	protected ref array<ref ASH_LootRecord> m_aLoot = {};
	protected ref array<IEntity> m_aFoundBuildings = {};
	protected ref array<IEntity> m_aDiagEntities = {};
	protected bool m_bDiagTrace;
	protected ref set<ResourceName> m_aLootPrefabs = new set<ResourceName>();
	protected ref map<IEntity, bool> m_mCoastal = new map<IEntity, bool>();

	protected static const float COAST_DISTANCE = 250;

	protected static const int ADOPT_DELAY_MS = 20000;

	static ASH_LootManagerComponent GetInstance()
	{
		return s_Instance;
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		s_Instance = this;

		m_mTables.Insert(ASH_ELootTable.RESIDENTIAL, new ASH_LootTable(ASH_LootTables.RESIDENTIAL));
		m_mTables.Insert(ASH_ELootTable.INDUSTRIAL, new ASH_LootTable(ASH_LootTables.INDUSTRIAL));
		m_mTables.Insert(ASH_ELootTable.MILITARY, new ASH_LootTable(ASH_LootTables.MILITARY));
		m_mTables.Insert(ASH_ELootTable.COMMERCIAL, new ASH_LootTable(ASH_LootTables.COMMERCIAL));
		m_mTables.Insert(ASH_ELootTable.MEDICAL, new ASH_LootTable(ASH_LootTables.MEDICAL));
	}

	protected ref ASH_CircuitCaches m_Caches;

	void SearchCache(IEntity box, IEntity user)
	{
		if (Replication.IsServer() && m_Caches)
			m_Caches.Search(box, user);
	}

	protected void StartCaches()
	{
		if (!m_bEnabled || m_Caches)
			return;

		m_Caches = new ASH_CircuitCaches();
		m_Caches.Place();
		GetGame().GetCallqueue().CallLater(m_Caches.Signal, 6000, true);
	}

	override void OnGameModeStart()
	{
		super.OnGameModeStart();

		m_bEnabled = ASH_ServerSettings.GetBool("lootEnabled", m_bEnabled);
		m_fSpawnRadius = ASH_ServerSettings.GetFloat("lootSpawnRadius", m_fSpawnRadius);
		m_iMaxPerBuilding = ASH_ServerSettings.GetInt("lootMaxPerBuilding", m_iMaxPerBuilding);
		m_fRespawnMinutes = ASH_ServerSettings.GetFloat("lootRespawnMinutes", m_fRespawnMinutes);
		m_fCleanupMinutes = ASH_ServerSettings.GetFloat("lootCleanupMinutes", m_fCleanupMinutes);
		m_iMaxLoot = ASH_ServerSettings.GetInt("lootMaxItems", m_iMaxLoot);

		if (!Replication.IsServer())
			return;

		GetGame().GetCallqueue().CallLater(OnScanTimer, m_fScanInterval * 1000, true);
		GetGame().GetCallqueue().CallLater(AdoptExistingLoot, ADOPT_DELAY_MS, false);
		GetGame().GetCallqueue().CallLater(StartCaches, ADOPT_DELAY_MS, false);
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(OnScanTimer);
		GetGame().GetCallqueue().Remove(AdoptExistingLoot);
		GetGame().GetCallqueue().Remove(StartCaches);
		if (m_Caches)
			GetGame().GetCallqueue().Remove(m_Caches.Signal);
		if (s_Instance == this)
			s_Instance = null;

		super.OnDelete(owner);
	}

	int GetLootCount()
	{
		return m_aLoot.Count();
	}

	int CollectBuildings(vector center, float radius, notnull array<IEntity> buildings)
	{
		m_aFoundBuildings.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(center, radius, OnEntityFound, null, EQueryEntitiesFlags.STATIC);
		buildings.Copy(m_aFoundBuildings);
		m_aFoundBuildings.Clear();
		return buildings.Count();
	}

	void TrackItem(IEntity item)
	{
		if (!item)
			return;

		ASH_LootRecord record = new ASH_LootRecord();
		record.m_Item = item;
		record.m_fSpawnedAt = GetGame().GetWorld().GetWorldTime();
		record.m_vSpawnedAt = item.GetOrigin();
		m_aLoot.Insert(record);
	}

	void ResetCooldowns()
	{
		m_mNextSpawn.Clear();
	}

	int ClearLoot()
	{
		int removed;
		foreach (ASH_LootRecord record : m_aLoot)
		{
			if (!record.WasMoved())
			{
				SCR_EntityHelper.DeleteEntityAndChildren(record.m_Item);
				removed++;
			}
		}

		m_aLoot.Clear();
		m_mNextSpawn.Clear();
		return removed;
	}

	int SpawnNow()
	{
		ResetCooldowns();
		return Scan(true);
	}

	string Diagnose(vector position)
	{
		m_aDiagEntities.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(position, m_fSpawnRadius, OnDiagEntity, null, EQueryEntitiesFlags.STATIC);

		int withPrefab;
		int structures;
		int buildings;
		int spots;
		array<string> printed = {};
		foreach (IEntity entity : m_aDiagEntities)
		{
			EntityPrefabData prefabData = entity.GetPrefabData();
			if (!prefabData)
				continue;

			string prefab = prefabData.GetPrefabName();
			if (prefab.IsEmpty())
				continue;

			withPrefab++;
			if (!prefab.Contains("Structures"))
				continue;

			structures++;
			if (!printed.Contains(prefab) && printed.Count() < 40)
			{
				printed.Insert(prefab);
				Print(string.Format("[Ashfall] loot diag: %1 -> %2", prefab, typename.EnumToString(ASH_ELootTable, GetTable(entity))), LogLevel.NORMAL);
			}

			if (GetTable(entity) == ASH_ELootTable.NONE)
				continue;

			buildings++;
			m_bDiagTrace = buildings == 1;
			if (m_bDiagTrace)
			{
				vector mins, maxs;
				entity.GetBounds(mins, maxs);
				Print(string.Format("[Ashfall] loot building %1 at %2 bounds %3 %4", entity.ClassName(), entity.GetOrigin(), mins, maxs), LogLevel.NORMAL);
			}

			spots += FindSpots(entity).Count();
			m_bDiagTrace = false;
		}

		string nearest = FindNearestLootBuilding(position);
		return string.Format("%1 static entities, %2 with prefab, %3 structures, %4 loot buildings, %5 floor spots. %6", m_aDiagEntities.Count(), withPrefab, structures, buildings, spots, nearest);
	}

	protected string FindNearestLootBuilding(vector position)
	{
		m_aDiagEntities.Clear();
		GetGame().GetWorld().QueryEntitiesBySphere(position, 1500, OnDiagEntity, null, EQueryEntitiesFlags.STATIC);

		IEntity best;
		float bestDistance = float.MAX;
		foreach (IEntity entity : m_aDiagEntities)
		{
			if (GetTable(entity) != ASH_ELootTable.RESIDENTIAL)
				continue;

			float distance = vector.DistanceXZ(position, entity.GetOrigin());
			if (distance < 150 || distance >= bestDistance)
				continue;

			best = entity;
			bestDistance = distance;
		}

		if (!best)
			return "No house within 1.5 km";

		vector origin = best.GetOrigin();
		return string.Format("Nearest house further than 150 m: X %1 Z %2", Math.Round(origin[0]), Math.Round(origin[2]));
	}

	protected bool OnDiagEntity(IEntity entity)
	{
		m_aDiagEntities.Insert(entity);
		return true;
	}

	protected void AdoptExistingLoot()
	{
		m_aLootPrefabs.Clear();
		foreach (ASH_ELootTable type, ASH_LootTable table : m_mTables)
		{
			foreach (ResourceName prefab : table.m_aPrefabs)
			{
				m_aLootPrefabs.Insert(prefab);
			}

			foreach (ResourceName companion : table.m_aCompanions)
			{
				if (!companion.IsEmpty())
					m_aLootPrefabs.Insert(companion);
			}
		}

		BaseWorld world = GetGame().GetWorld();
		vector center;
		float radius;
		ASH_WorldUtils.GetMapCircle(center, radius);
		world.QueryEntitiesBySphere(center, radius, OnExistingLoot, null, EQueryEntitiesFlags.DYNAMIC);
	}

	protected bool OnExistingLoot(IEntity entity)
	{
		if (entity.GetParent())
			return true;

		EntityPrefabData prefabData = entity.GetPrefabData();
		if (!prefabData || !m_aLootPrefabs.Contains(prefabData.GetPrefabName()))
			return true;

		foreach (ASH_LootRecord record : m_aLoot)
		{
			if (record.m_Item == entity)
				return true;
		}

		TrackItem(entity);
		return true;
	}

	protected void OnScanTimer()
	{
		Scan(false);
	}

	protected int Scan(bool force)
	{
		if (!m_bEnabled && !force)
			return 0;

		float now = GetGame().GetWorld().GetWorldTime();
		Cleanup(now);

		array<vector> players = ASH_WorldUtils.GetPlayerPositions();
		if (players.IsEmpty())
			return 0;

		m_aFoundBuildings.Clear();
		BaseWorld world = GetGame().GetWorld();
		foreach (vector position : players)
		{
			world.QueryEntitiesBySphere(position, m_fSpawnRadius, OnEntityFound, null, EQueryEntitiesFlags.STATIC);
		}

		int filled;
		int spawned;
		foreach (IEntity building : m_aFoundBuildings)
		{
			if (filled >= m_iBuildingsPerScan || m_aLoot.Count() >= m_iMaxLoot)
				break;

			float next;
			if (m_mNextSpawn.Find(building, next) && now < next)
				continue;

			if (ASH_WorldUtils.IsNearAnyPlayer(building.GetOrigin(), players, m_fMinPlayerDistance))
				continue;

			m_mNextSpawn.Set(building, now + m_fRespawnMinutes * 60000);
			if (CountLootIn(building) >= m_iMaxPerBuilding)
				continue;

			spawned += FillBuilding(building, GetTable(building), now);
			filled++;
		}

		return spawned;
	}

	protected bool OnEntityFound(IEntity entity)
	{
		if (GetTable(entity) != ASH_ELootTable.NONE && !m_aFoundBuildings.Contains(entity))
			m_aFoundBuildings.Insert(entity);

		return true;
	}

	ASH_ELootTable GetTable(IEntity entity)
	{
		EntityPrefabData prefabData = entity.GetPrefabData();
		if (!prefabData)
			return ASH_ELootTable.NONE;

		ResourceName prefab = prefabData.GetPrefabName();
		if (prefab.IsEmpty())
			return ASH_ELootTable.NONE;

		ASH_ELootTable table;
		if (m_mPrefabTables.Find(prefab, table))
			return table;

		table = Classify(prefab);
		m_mPrefabTables.Insert(prefab, table);
		return table;
	}

	protected ASH_ELootTable Classify(string prefab)
	{
		string lower = prefab;
		lower.ToLower();
		if (lower.Contains("ruin") || lower.Contains("_base") || lower.Contains("furniture") || lower.Contains("addons/") || lower.Contains("/dst/") || lower.Contains("probe_"))
			return ASH_ELootTable.NONE;

		if (lower.Contains("drugstore") || lower.Contains("hospital") || lower.Contains("clinic"))
			return ASH_ELootTable.MEDICAL;

		if (lower.Contains("structures/military/houses/") || lower.Contains("structures/military/bunkers/") || lower.Contains("structures/military/camps/"))
			return ASH_ELootTable.MILITARY;

		if (lower.Contains("structures/commercial/shops/") || lower.Contains("structures/commercial/pubs/"))
			return ASH_ELootTable.COMMERCIAL;

		if (lower.Contains("structures/industrial/houses/") || lower.Contains("structures/industrial/sheds/") || lower.Contains("structures/houses/garage/") || lower.Contains("structures/houses/farm/") || lower.Contains("structures/agriculture/") || lower.Contains("structures/commercial/fuelstations/"))
			return ASH_ELootTable.INDUSTRIAL;

		if (lower.Contains("structures/houses/") || lower.Contains("structures/recreation/houses/") || lower.Contains("structures/cultural/churches/"))
			return ASH_ELootTable.RESIDENTIAL;

		return ASH_ELootTable.NONE;
	}

	protected int PickForBuilding(ASH_LootTable table, ASH_ELootTable tableType, IEntity building)
	{
		int index = table.PickIndex();
		if (tableType == ASH_ELootTable.MILITARY || !IsCoastal(building))
			return index;

		for (int attempt = 0; attempt < 3; attempt++)
		{
			string prefab = table.m_aPrefabs[index];
			if (!prefab.Contains("Prefabs/Weapons/"))
				return index;

			index = table.PickIndex();
		}

		return index;
	}

	protected bool IsCoastal(IEntity building)
	{
		bool coastal;
		if (m_mCoastal.Find(building, coastal))
			return coastal;

		BaseWorld world = GetGame().GetWorld();
		coastal = false;
		if (world.IsOcean())
		{
			float sea = world.GetOceanBaseHeight();
			vector origin = building.GetOrigin();
			for (int i = 0; i < 8; i++)
			{
				float angle = i * Math.PI2 / 8;
				if (world.GetSurfaceY(origin[0] + Math.Cos(angle) * COAST_DISTANCE, origin[2] + Math.Sin(angle) * COAST_DISTANCE) < sea)
				{
					coastal = true;
					break;
				}
			}
		}

		m_mCoastal.Insert(building, coastal);
		return coastal;
	}

	protected int CountLootIn(IEntity building)
	{
		int count;
		foreach (ASH_LootRecord record : m_aLoot)
		{
			if (record.m_Building == building && !record.WasMoved())
				count++;
		}

		return count;
	}

	protected int FillBuilding(IEntity building, ASH_ELootTable tableType, float now)
	{
		ASH_LootTable table = m_mTables.Get(tableType);
		if (!table || table.m_aPrefabs.IsEmpty())
			return 0;

		array<vector> spots = FindSpots(building);
		if (spots.IsEmpty())
			return 0;

		int count = Math.RandomIntInclusive(1, m_iMaxPerBuilding);
		int spawned;
		for (int i = 0; i < count; i++)
		{
			vector spot = spots.GetRandomElement();

			int index = PickForBuilding(table, tableType, building);
			if (!SpawnRecorded(table.m_aPrefabs[index], spot, building, now))
				continue;

			spawned++;
			ResourceName companion = table.m_aCompanions[index];
			if (companion.IsEmpty())
				continue;

			int extras = Math.RandomIntInclusive(1, 2);
			for (int j = 0; j < extras; j++)
			{
				if (SpawnRecorded(companion, spot + Vector(0, 0.05 * (j + 1), 0), building, now))
					spawned++;
			}
		}

		return spawned;
	}

	protected bool SpawnRecorded(ResourceName prefab, vector spot, IEntity building, float now)
	{
		IEntity item = SpawnItem(prefab, spot);
		if (!item)
			return false;

		ASH_LootRecord record = new ASH_LootRecord();
		record.m_Item = item;
		record.m_Building = building;
		record.m_fSpawnedAt = now;
		record.m_vSpawnedAt = spot;
		m_aLoot.Insert(record);
		return true;
	}

	protected array<vector> FindSpots(IEntity building)
	{
		array<vector> spots = {};
		vector mins, maxs;
		building.GetBounds(mins, maxs);

		for (int attempt = 0; attempt < 6; attempt++)
		{
			float x = Math.RandomFloat(Math.Lerp(mins[0], maxs[0], 0.15), Math.Lerp(mins[0], maxs[0], 0.85));
			float z = Math.RandomFloat(Math.Lerp(mins[2], maxs[2], 0.15), Math.Lerp(mins[2], maxs[2], 0.85));
			CollectFloors(building, x, z, mins[1], maxs[1], spots);
		}

		return spots;
	}

	protected void CollectFloors(IEntity building, float x, float z, float bottom, float top, array<vector> spots)
	{
		BaseWorld world = building.GetWorld();
		vector start = building.CoordToParent(Vector(x, top - 0.1, z));
		vector bottomPoint = building.CoordToParent(Vector(x, bottom - 0.5, z));
		float ceiling = -1;

		for (int i = 0; i < MAX_SURFACES; i++)
		{
			TraceParam trace = new TraceParam();
			trace.Start = start;
			trace.End = bottomPoint;
			trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
			trace.LayerMask = EPhysicsLayerPresets.Projectile;

			float fraction = world.TraceMove(trace, null);
			if (m_bDiagTrace)
				PrintTrace(building, start, bottomPoint, fraction, trace.TraceEnt);

			if (fraction >= 1)
				return;

			vector hit = start + (bottomPoint - start) * fraction;
			IEntity hitEntity = trace.TraceEnt;
			bool onBuilding = hitEntity && (hitEntity == building || hitEntity.GetRootParent() == building);

			if (ceiling >= 0 && ceiling - hit[1] >= MIN_HEADROOM && HasElbowRoom(world, hit + Vector(0, 0.3, 0)))
				spots.Insert(hit + Vector(0, 0.05, 0));

			if (!onBuilding)
				return;

			ceiling = hit[1];
			start = hit - Vector(0, 0.25, 0);
		}
	}

	protected void PrintTrace(IEntity building, vector start, vector end, float fraction, IEntity hitEntity)
	{
		string hitName = "nothing";
		if (hitEntity)
		{
			hitName = hitEntity.ClassName();
			if (hitEntity.GetPrefabData())
				hitName += " " + hitEntity.GetPrefabData().GetPrefabName();

			if (hitEntity.GetRootParent() == building)
				hitName += " (building)";
		}

		Print(string.Format("[Ashfall] loot trace %1 -> %2 fraction %3 hit %4", start, end, fraction, hitName), LogLevel.NORMAL);
	}

	protected bool HasElbowRoom(BaseWorld world, vector center)
	{
		for (int i = 0; i < 4; i++)
		{
			float angle = i * Math.PI_HALF;
			TraceParam trace = new TraceParam();
			trace.Start = center;
			trace.End = center + Vector(Math.Cos(angle), 0, Math.Sin(angle)) * WALL_CLEARANCE;
			trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
			trace.LayerMask = EPhysicsLayerPresets.Projectile;
			if (world.TraceMove(trace, null) < 1)
				return false;
		}

		return true;
	}

	protected IEntity SpawnItem(ResourceName prefab, vector position)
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

		return GetGame().SpawnEntityPrefab(resource, GetGame().GetWorld(), params);
	}

	protected void Cleanup(float now)
	{
		array<vector> players = ASH_WorldUtils.GetPlayerPositions();
		float maxAge = m_fCleanupMinutes * 60000;

		for (int i = m_aLoot.Count() - 1; i >= 0; i--)
		{
			ASH_LootRecord record = m_aLoot[i];
			if (record.WasMoved())
			{
				m_aLoot.Remove(i);
				continue;
			}

			if (now - record.m_fSpawnedAt < maxAge || ASH_WorldUtils.IsNearAnyPlayer(record.m_Item.GetOrigin(), players, CLEANUP_PLAYER_DISTANCE))
				continue;

			SCR_EntityHelper.DeleteEntityAndChildren(record.m_Item);
			m_aLoot.Remove(i);
		}
	}
}
