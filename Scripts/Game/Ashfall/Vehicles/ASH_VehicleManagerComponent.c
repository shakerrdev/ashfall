class ASH_VehicleManagerComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_VehicleManagerComponent : SCR_BaseGameModeComponent
{
	[Attribute("1", desc: "Spawn abandoned vehicles in towns", category: "Vehicles")]
	protected bool m_bEnabled;

	[Attribute("10", desc: "How many abandoned vehicles the map should have", category: "Vehicles")]
	protected int m_iTargetCount;

	[Attribute("0.05", desc: "Least fuel in a spawned vehicle (0..1)", category: "Vehicles")]
	protected float m_fMinFuel;

	[Attribute("0.25", desc: "Most fuel in a spawned vehicle (0..1)", category: "Vehicles")]
	protected float m_fMaxFuel;

	[Attribute("0.4", desc: "Chance each vehicle part starts damaged", category: "Vehicles")]
	protected float m_fPartDamageChance;

	[Attribute("30", desc: "Minutes between checks that refill missing vehicles", category: "Vehicles")]
	protected float m_fRespawnMinutes;

	[Attribute(desc: "Vehicle prefabs to pick from", params: "et", category: "Vehicles")]
	protected ref array<ResourceName> m_aPrefabs;

	protected ref array<ResourceName> m_aDefaultPrefabs = {
		"{128253A267BE9424}Prefabs/Vehicles/Wheeled/S105/S105_randomized.et",
		"{49C909AFD66E90A1}Prefabs/Vehicles/Wheeled/S1203/S1203_transport_randomized.et",
		"{57A441224AC02CF3}Prefabs/Vehicles/Wheeled/UAZ469/UAZ469_covered_CIV_Randomized.et",
		"{16A674FE31B0921C}Prefabs/Vehicles/Wheeled/UAZ469/UAZ469_uncovered.et"
	};

	protected static const float START_DELAY_MS = 15000;
	protected static const float PARKING_DISTANCE = 9;
	protected static const float CLEARANCE = 3;

	protected static ASH_VehicleManagerComponent s_Instance;

	protected ref array<IEntity> m_aVehicles = {};
	protected ref array<IEntity> m_aBuildings = {};
	protected bool m_bBlocked;

	static ASH_VehicleManagerComponent GetInstance()
	{
		return s_Instance;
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
		m_iTargetCount = ASH_ServerSettings.GetInt("vehiclesCount", m_iTargetCount);
		m_fMaxFuel = ASH_ServerSettings.GetFloat("vehiclesMaxFuel", m_fMaxFuel);
		if (!Replication.IsServer() || !m_bEnabled)
			return;

		GetGame().GetCallqueue().CallLater(Refill, START_DELAY_MS, false);
		GetGame().GetCallqueue().CallLater(Refill, m_fRespawnMinutes * 60000, true);
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Refill);
		super.OnDelete(owner);
	}

	int Refill()
	{
		for (int i = m_aVehicles.Count() - 1; i >= 0; i--)
		{
			if (!IsUsable(m_aVehicles[i]))
				m_aVehicles.Remove(i);
		}

		if (m_aBuildings.IsEmpty())
		{
			CollectBuildings();
			AdoptExistingVehicles();
		}

		int spawned;
		int attempts;
		while (m_aVehicles.Count() < m_iTargetCount && attempts < m_iTargetCount * 6 && !m_aBuildings.IsEmpty())
		{
			attempts++;
			IEntity building = m_aBuildings.GetRandomElement();
			vector position;
			if (!FindParking(building, position))
				continue;

			IEntity vehicle = SpawnVehicle(position);
			if (!vehicle)
				continue;

			m_aVehicles.Insert(vehicle);
			spawned++;
		}

		return spawned;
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

		array<ResourceName> prefabs = m_aPrefabs;
		if (!prefabs || prefabs.IsEmpty())
			prefabs = m_aDefaultPrefabs;

		if (prefabs.Contains(prefabData.GetPrefabName()) && IsUsable(entity))
			m_aVehicles.Insert(entity);

		return true;
	}

	protected bool OnBuilding(IEntity entity)
	{
		ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
		if (loot && loot.GetTable(entity) == ASH_ELootTable.RESIDENTIAL)
			m_aBuildings.Insert(entity);

		return true;
	}

	protected bool FindParking(IEntity building, out vector position)
	{
		BaseWorld world = GetGame().GetWorld();
		float sea = 0;
		if (world.IsOcean())
			sea = world.GetOceanBaseHeight();

		for (int i = 0; i < 6; i++)
		{
			float angle = Math.RandomFloat(0, Math.PI2);
			vector candidate = building.GetOrigin() + Vector(Math.Cos(angle), 0, Math.Sin(angle)) * PARKING_DISTANCE;
			candidate[1] = world.GetSurfaceY(candidate[0], candidate[2]);
			if (candidate[1] < sea + 1)
				continue;

			if (!IsFlat(world, candidate) || !IsClear(world, candidate))
				continue;

			position = candidate;
			return true;
		}

		return false;
	}

	protected bool IsFlat(BaseWorld world, vector position)
	{
		float heightA = world.GetSurfaceY(position[0] + 2, position[2]);
		float heightB = world.GetSurfaceY(position[0] - 2, position[2]);
		float heightC = world.GetSurfaceY(position[0], position[2] + 2);
		float heightD = world.GetSurfaceY(position[0], position[2] - 2);
		float highest = Math.Max(Math.Max(heightA, heightB), Math.Max(heightC, heightD));
		float lowest = Math.Min(Math.Min(heightA, heightB), Math.Min(heightC, heightD));
		return highest - lowest < 0.8;
	}

	protected bool IsClear(BaseWorld world, vector position)
	{
		m_bBlocked = false;
		world.QueryEntitiesBySphere(position + Vector(0, 1, 0), CLEARANCE, OnObstacle, null, EQueryEntitiesFlags.ALL);
		return !m_bBlocked;
	}

	protected bool OnObstacle(IEntity entity)
	{
		if (!entity.GetVObject() || GenericTerrainEntity.Cast(entity))
			return true;

		m_bBlocked = true;
		return false;
	}

	protected IEntity SpawnVehicle(vector position)
	{
		array<ResourceName> prefabs = m_aPrefabs;
		if (!prefabs || prefabs.IsEmpty())
			prefabs = m_aDefaultPrefabs;

		Resource resource = Resource.Load(prefabs.GetRandomElement());
		if (!resource || !resource.IsValid())
			return null;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		vector transform[4];
		Math3D.AnglesToMatrix(Vector(Math.RandomFloat(0, 360), 0, 0), transform);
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
