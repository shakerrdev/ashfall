class ASH_VehicleManagerComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_VehicleEntry
{
	string m_sName;
	ResourceName m_sPrefab;
	ASH_EVehiclePlace m_ePlace;
	float m_fWeight;
}

class ASH_VehicleManagerComponent : SCR_BaseGameModeComponent
{
	[Attribute("1", desc: "Spawn abandoned vehicles", category: "Vehicles")]
	protected bool m_bEnabled;

	[Attribute("14", desc: "Civilian vehicles around towns", category: "Vehicles")]
	protected int m_iTownCount;

	[Attribute("5", desc: "Military vehicles around military buildings", category: "Vehicles")]
	protected int m_iMilitaryCount;

	[Attribute("2", desc: "Helicopters at military sites", category: "Vehicles")]
	protected int m_iAirCount;

	[Attribute("2", desc: "Boats along the coast", category: "Vehicles")]
	protected int m_iWaterCount;

	[Attribute("0.05", desc: "Least fuel in a spawned vehicle (0..1)", category: "Vehicles")]
	protected float m_fMinFuel;

	[Attribute("0.25", desc: "Most fuel in a spawned vehicle (0..1)", category: "Vehicles")]
	protected float m_fMaxFuel;

	[Attribute("0.4", desc: "Chance each vehicle part starts damaged", category: "Vehicles")]
	protected float m_fPartDamageChance;

	[Attribute("30", desc: "Minutes between checks that refill missing vehicles", category: "Vehicles")]
	protected float m_fRespawnMinutes;

	protected static const float START_DELAY_MS = 15000;
	protected static const float PARKING_DISTANCE = 9;
	protected static const float HELIPAD_DISTANCE = 22;
	protected static const float CLEARANCE = 3;
	protected static const float HELIPAD_CLEARANCE = 9;
	protected static const int PLACES = 4;

	protected static ASH_VehicleManagerComponent s_Instance;
	protected static ref array<ref ASH_VehicleEntry> s_aEntries;

	protected ref array<IEntity> m_aVehicles = {};
	protected ref array<int> m_aPlaces = {};
	protected ref array<IEntity> m_aTownBuildings = {};
	protected ref array<IEntity> m_aMilitaryBuildings = {};

	static ASH_VehicleManagerComponent GetInstance()
	{
		return s_Instance;
	}

	static array<ref ASH_VehicleEntry> GetEntries()
	{
		if (s_aEntries)
			return s_aEntries;

		s_aEntries = {};
		foreach (string line : ASH_VehicleTable.ENTRIES)
		{
			array<string> parts = {};
			line.Split("|", parts, false);
			if (parts.Count() < 4)
				continue;

			ASH_VehicleEntry entry = new ASH_VehicleEntry();
			entry.m_sName = parts[0];
			entry.m_sPrefab = parts[1];
			entry.m_ePlace = typename.StringToEnum(ASH_EVehiclePlace, parts[2]);
			entry.m_fWeight = parts[3].ToFloat();
			s_aEntries.Insert(entry);
		}

		return s_aEntries;
	}

	static ASH_VehicleEntry FindEntry(ResourceName prefab)
	{
		foreach (ASH_VehicleEntry entry : GetEntries())
		{
			if (entry.m_sPrefab == prefab)
				return entry;
		}

		return null;
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		s_Instance = this;
	}

	int GetVehicleCount()
	{
		return m_aVehicles.Count();
	}

	override void OnGameModeStart()
	{
		super.OnGameModeStart();

		m_bEnabled = ASH_ServerSettings.GetBool("vehiclesEnabled", m_bEnabled);
		m_iTownCount = ASH_ServerSettings.GetInt("vehiclesCount", m_iTownCount);
		m_iMilitaryCount = ASH_ServerSettings.GetInt("vehiclesMilitaryCount", m_iMilitaryCount);
		m_iAirCount = ASH_ServerSettings.GetInt("vehiclesHelicopterCount", m_iAirCount);
		m_iWaterCount = ASH_ServerSettings.GetInt("vehiclesBoatCount", m_iWaterCount);
		m_fMaxFuel = ASH_ServerSettings.GetFloat("vehiclesMaxFuel", m_fMaxFuel);
		if (!Replication.IsServer() || !m_bEnabled)
			return;

		GetGame().GetCallqueue().CallLater(Refill, START_DELAY_MS, false);
		GetGame().GetCallqueue().CallLater(Refill, m_fRespawnMinutes * 60000, true);
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Refill);
		if (s_Instance == this)
			s_Instance = null;

		super.OnDelete(owner);
	}

	int Refill()
	{
		for (int i = m_aVehicles.Count() - 1; i >= 0; i--)
		{
			if (!IsUsable(m_aVehicles[i]))
			{
				m_aVehicles.Remove(i);
				m_aPlaces.Remove(i);
			}
		}

		if (m_aTownBuildings.IsEmpty())
		{
			CollectBuildings();
			AdoptExistingVehicles();
		}

		int spawned;
		for (int place = 0; place < PLACES; place++)
			spawned += RefillPlace(place);

		return spawned;
	}

	protected int TargetFor(ASH_EVehiclePlace place)
	{
		switch (place)
		{
			case ASH_EVehiclePlace.TOWN: return m_iTownCount;
			case ASH_EVehiclePlace.MILITARY: return m_iMilitaryCount;
			case ASH_EVehiclePlace.AIR: return m_iAirCount;
			case ASH_EVehiclePlace.WATER: return m_iWaterCount;
		}

		return 0;
	}

	protected int CountAt(ASH_EVehiclePlace place)
	{
		int count;
		foreach (int vehiclePlace : m_aPlaces)
		{
			if (vehiclePlace == place)
				count++;
		}

		return count;
	}

	protected int RefillPlace(ASH_EVehiclePlace place)
	{
		int target = TargetFor(place);
		int spawned;
		int attempts;
		while (CountAt(place) < target && attempts < target * 8)
		{
			attempts++;
			ASH_VehicleEntry entry = PickEntry(place);
			if (!entry)
				return spawned;

			vector position;
			float yaw = Math.RandomFloat(0, 360);
			if (!FindSpot(place, position, yaw))
				continue;

			IEntity vehicle = SpawnVehicle(entry.m_sPrefab, position, yaw);
			if (!vehicle)
				continue;

			m_aVehicles.Insert(vehicle);
			m_aPlaces.Insert(place);
			spawned++;
		}

		return spawned;
	}

	protected ASH_VehicleEntry PickEntry(ASH_EVehiclePlace place)
	{
		array<ASH_VehicleEntry> candidates = {};
		float total;
		foreach (ASH_VehicleEntry entry : GetEntries())
		{
			if (entry.m_ePlace != place || !IsLoadable(entry.m_sPrefab))
				continue;

			candidates.Insert(entry);
			total += entry.m_fWeight;
		}

		if (candidates.IsEmpty() || total <= 0)
			return null;

		float roll = Math.RandomFloat(0, total);
		foreach (ASH_VehicleEntry candidate : candidates)
		{
			roll -= candidate.m_fWeight;
			if (roll <= 0)
				return candidate;
		}

		return candidates[candidates.Count() - 1];
	}

	protected bool IsLoadable(ResourceName prefab)
	{
		Resource resource = Resource.Load(prefab);
		return resource && resource.IsValid();
	}

	protected bool FindSpot(ASH_EVehiclePlace place, out vector position, inout float yaw)
	{
		switch (place)
		{
			case ASH_EVehiclePlace.TOWN:
				return FindParking(m_aTownBuildings, PARKING_DISTANCE, CLEARANCE, position);
			case ASH_EVehiclePlace.MILITARY:
				return FindParking(m_aMilitaryBuildings, PARKING_DISTANCE, CLEARANCE, position);
			case ASH_EVehiclePlace.AIR:
				return FindParking(m_aMilitaryBuildings, HELIPAD_DISTANCE, HELIPAD_CLEARANCE, position);
			case ASH_EVehiclePlace.WATER:
				return FindShore(position, yaw);
		}

		return false;
	}

	protected bool IsUsable(IEntity vehicle)
	{
		if (!vehicle)
			return false;

		DamageManagerComponent damage = DamageManagerComponent.Cast(vehicle.FindComponent(DamageManagerComponent));
		return !damage || damage.GetState() != EDamageState.DESTROYED;
	}

	protected void CollectBuildings()
	{
		BaseWorld world = GetGame().GetWorld();
		vector center;
		float radius;
		ASH_WorldUtils.GetMapCircle(center, radius);

		world.QueryEntitiesBySphere(center, radius, OnBuilding, null, EQueryEntitiesFlags.STATIC);
	}

	protected void AdoptExistingVehicles()
	{
		BaseWorld world = GetGame().GetWorld();
		vector center;
		float radius;
		ASH_WorldUtils.GetMapCircle(center, radius);
		world.QueryEntitiesBySphere(center, radius, OnVehicleFound, null, EQueryEntitiesFlags.DYNAMIC);
	}

	protected bool OnVehicleFound(IEntity entity)
	{
		if (!Vehicle.Cast(entity) || m_aVehicles.Contains(entity))
			return true;

		EntityPrefabData prefabData = entity.GetPrefabData();
		if (!prefabData)
			return true;

		ASH_VehicleEntry entry = FindEntry(prefabData.GetPrefabName());
		if (entry && IsUsable(entity))
		{
			m_aVehicles.Insert(entity);
			m_aPlaces.Insert(entry.m_ePlace);
		}

		return true;
	}

	protected bool OnBuilding(IEntity entity)
	{
		ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
		if (!loot)
			return true;

		ASH_ELootTable table = loot.GetTable(entity);
		if (table == ASH_ELootTable.RESIDENTIAL || table == ASH_ELootTable.COMMERCIAL)
			m_aTownBuildings.Insert(entity);
		else if (table == ASH_ELootTable.MILITARY)
			m_aMilitaryBuildings.Insert(entity);

		return true;
	}

	protected bool FindParking(array<IEntity> buildings, float distance, float clearance, out vector position)
	{
		if (buildings.IsEmpty())
			return false;

		BaseWorld world = GetGame().GetWorld();
		float sea = SeaLevel(world);
		IEntity building = buildings.GetRandomElement();
		for (int i = 0; i < 6; i++)
		{
			float angle = Math.RandomFloat(0, Math.PI2);
			vector candidate = building.GetOrigin() + Vector(Math.Cos(angle), 0, Math.Sin(angle)) * distance;
			candidate[1] = world.GetSurfaceY(candidate[0], candidate[2]);
			if (candidate[1] < sea + 1)
				continue;

			if (!IsFlat(world, candidate, clearance * 0.7) || !IsClear(world, candidate, clearance) || IsTaken(candidate, clearance * 2))
				continue;

			position = candidate;
			return true;
		}

		return false;
	}

	protected bool FindShore(out vector position, out float yaw)
	{
		BaseWorld world = GetGame().GetWorld();
		if (!world.IsOcean())
			return false;

		float sea = world.GetOceanBaseHeight();
		vector center;
		float radius;
		ASH_WorldUtils.GetMapCircle(center, radius);
		for (int i = 0; i < 60; i++)
		{
			vector candidate = center + Vector(Math.RandomFloat(-radius, radius), 0, Math.RandomFloat(-radius, radius));
			float depth = sea - world.GetSurfaceY(candidate[0], candidate[2]);
			if (depth < 1.2 || depth > 4)
				continue;

			float landAngle;
			if (!FindLandNearby(world, candidate, sea, landAngle) || IsTaken(candidate, 30))
				continue;

			candidate[1] = sea;
			position = candidate;
			yaw = landAngle * Math.RAD2DEG + 90;
			return true;
		}

		return false;
	}

	protected bool FindLandNearby(BaseWorld world, vector point, float sea, out float angle)
	{
		for (int step = 0; step < 12; step++)
		{
			float candidate = step * Math.PI2 / 12;
			vector probe = point + Vector(Math.Cos(candidate), 0, Math.Sin(candidate)) * 14;
			if (world.GetSurfaceY(probe[0], probe[2]) > sea + 0.5)
			{
				angle = candidate;
				return true;
			}
		}

		return false;
	}

	protected float SeaLevel(BaseWorld world)
	{
		if (world.IsOcean())
			return world.GetOceanBaseHeight();

		return 0;
	}

	protected bool IsFlat(BaseWorld world, vector position, float reach)
	{
		reach = Math.Max(reach, 2);
		float heightA = world.GetSurfaceY(position[0] + reach, position[2]);
		float heightB = world.GetSurfaceY(position[0] - reach, position[2]);
		float heightC = world.GetSurfaceY(position[0], position[2] + reach);
		float heightD = world.GetSurfaceY(position[0], position[2] - reach);
		float highest = Math.Max(Math.Max(heightA, heightB), Math.Max(heightC, heightD));
		float lowest = Math.Min(Math.Min(heightA, heightB), Math.Min(heightC, heightD));
		return highest - lowest < 0.4 * reach;
	}

	protected bool IsClear(BaseWorld world, vector position, float clearance)
	{
		return ASH_WorldUtils.FindBlocker(world, position, clearance, 1).IsEmpty();
	}

	protected bool IsTaken(vector position, float distance)
	{
		foreach (IEntity vehicle : m_aVehicles)
		{
			if (vehicle && vector.DistanceXZ(vehicle.GetOrigin(), position) < distance)
				return true;
		}

		return false;
	}

	protected IEntity SpawnVehicle(ResourceName prefab, vector position, float yaw)
	{
		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return null;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		vector transform[4];
		Math3D.AnglesToMatrix(Vector(yaw, 0, 0), transform);
		transform[3] = position + Vector(0, 0.5, 0);
		params.Transform = transform;

		IEntity vehicle = GetGame().SpawnEntityPrefab(resource, GetGame().GetWorld(), params);
		if (!vehicle)
			return null;

		SCR_FuelManagerComponent fuel = SCR_FuelManagerComponent.Cast(vehicle.FindComponent(SCR_FuelManagerComponent));
		if (fuel)
			fuel.SetTotalFuelPercentage(Math.RandomFloat(m_fMinFuel, m_fMaxFuel));

		DamageParts(vehicle);
		return vehicle;
	}

	protected void DamageParts(IEntity vehicle)
	{
		DamageManagerComponent damage = DamageManagerComponent.Cast(vehicle.FindComponent(DamageManagerComponent));
		if (!damage)
			return;

		HitZone root = damage.GetDefaultHitZone();
		array<HitZone> hitZones = {};
		damage.GetAllHitZonesInHierarchy(hitZones);
		foreach (HitZone hitZone : hitZones)
		{
			if (hitZone == root || Math.RandomFloat01() > m_fPartDamageChance)
				continue;

			hitZone.SetHealthScaled(Math.RandomFloat(0.25, 0.6));
		}
	}
}
