class ASH_HouseManagerComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_HouseManagerComponent : SCR_BaseGameModeComponent
{
	static const string HOUSES_FILE = "$profile:Ashfall/houses.json";

	protected static ASH_HouseManagerComponent s_Instance;

	protected ref array<ASH_HouseLockComponent> m_aHouses = {};
	protected ref array<ASH_HouseLockComponent> m_aRemoving = {};
	protected bool m_bLoaded;
	protected ResourceName m_sAdoptPrefab;
	protected IEntity m_Adopted;

	static ASH_HouseManagerComponent GetInstance()
	{
		return s_Instance;
	}

	static string GetIdentity(int playerId)
	{
		string identity = SCR_PlayerIdentityUtils.GetPlayerIdentityId(playerId);
		if (!identity.IsEmpty() || System.IsConsoleApp())
			return identity;

		return "name:" + GetGame().GetPlayerManager().GetPlayerName(playerId);
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		s_Instance = this;
	}

	override void OnGameModeStart()
	{
		super.OnGameModeStart();
		if (!Replication.IsServer())
			return;

		GetGame().GetCallqueue().CallLater(Load, 2000, false);
		GetGame().GetCallqueue().CallLater(Save, 300000, true);
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Load);
		GetGame().GetCallqueue().Remove(Save);
		GetGame().GetCallqueue().Remove(Rebuild);
		if (s_Instance == this)
			s_Instance = null;

		super.OnDelete(owner);
	}

	override void OnPlayerConnected(int playerId)
	{
		super.OnPlayerConnected(playerId);
		if (Replication.IsServer())
			GetGame().GetCallqueue().CallLater(RefreshAll, 1500, false);
	}

	override void OnPlayerDisconnected(int playerId, KickCauseCode cause, int timeout)
	{
		super.OnPlayerDisconnected(playerId, cause, timeout);
		if (Replication.IsServer())
			GetGame().GetCallqueue().CallLater(RefreshAll, 500, false);
	}

	void Register(ASH_HouseLockComponent house)
	{
		if (house && !m_aHouses.Contains(house))
			m_aHouses.Insert(house);
	}

	void Unregister(ASH_HouseLockComponent house)
	{
		m_aHouses.RemoveItem(house);
		if (!house || !house.HasOwner() || m_aRemoving.Contains(house) || !Replication.IsServer() || !GetGame().InPlayMode())
		{
			m_aRemoving.RemoveItem(house);
			return;
		}

		ASH_HouseSnapshot snapshot = ASH_HouseSnapshot.Take(house);
		if (snapshot)
			GetGame().GetCallqueue().CallLater(Rebuild, 60000, false, snapshot);
	}

	protected void Rebuild(ASH_HouseSnapshot snapshot)
	{
		IEntity building = FindExisting(snapshot.m_sPrefab, snapshot.m_vPosition);
		if (!building)
			building = ASH_WorldUtils.SpawnPrefab(snapshot.m_sPrefab, snapshot.m_vPosition, snapshot.m_fYaw);

		ASH_HouseLockComponent house = ASH_HouseLockComponent.FindFor(building);
		if (!house)
			return;

		house.Setup(snapshot.m_sOwner, snapshot.m_sCode, snapshot.m_aAllowed, snapshot.m_bLocked);
		Register(house);
		Save();
	}

	bool OwnsHouse(string identity, ResourceName prefab)
	{
		foreach (ASH_HouseLockComponent house : m_aHouses)
		{
			if (!house || house.GetOwnerIdentity() != identity)
				continue;

			EntityPrefabData data = house.GetOwner().GetPrefabData();
			if (data && data.GetPrefabName() == prefab)
				return true;
		}

		return false;
	}

	ASH_HouseLockComponent FindNearest(vector position, float range)
	{
		ASH_HouseLockComponent nearest;
		float best = range * range;
		foreach (ASH_HouseLockComponent house : m_aHouses)
		{
			if (!house)
				continue;

			float distance = vector.DistanceSq(house.GetOwner().GetOrigin(), position);
			if (distance <= best)
			{
				best = distance;
				nearest = house;
			}
		}

		return nearest;
	}

	void RemoveHouse(ASH_HouseLockComponent house)
	{
		if (!house)
			return;

		m_aRemoving.Insert(house);
		SCR_EntityHelper.DeleteEntityAndChildren(house.GetOwner());
		GetGame().GetCallqueue().CallLater(Save, 100, false);
	}

	array<ASH_HouseLockComponent> GetHouses()
	{
		return m_aHouses;
	}

	protected void RefreshAll()
	{
		foreach (ASH_HouseLockComponent house : m_aHouses)
		{
			if (house)
				house.RefreshPlayers();
		}
	}

	bool PlaceHouse(IEntity user, ResourceName prefab, float distance, float clearRadius)
	{
		vector transform[4];
		user.GetWorldTransform(transform);
		vector forward = transform[2];
		forward[1] = 0;
		forward.Normalize();
		return PlaceHouseAt(user, prefab, user.GetOrigin() + forward * distance, forward, clearRadius);
	}

	bool PlaceHouseAt(IEntity user, ResourceName prefab, vector position, vector forward, float clearRadius)
	{
		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);

		string identity = GetIdentity(playerId);
		if (identity.IsEmpty())
			return false;

		if (OwnsHouse(identity, prefab))
		{
			if (stats)
				stats.ShowMessage("Can't build here", "You already have a house of this size. Each survivor can own one of each.");

			return false;
		}

		BaseWorld world = user.GetWorld();
		position[1] = world.GetSurfaceY(position[0], position[2]);

		string problem = CheckSite(world, position, clearRadius);
		if (!problem.IsEmpty())
		{
			if (stats)
				stats.ShowMessage("Can't build here", problem);

			return false;
		}

		float yaw = forward.ToYaw() + 180;
		IEntity building = ASH_WorldUtils.SpawnPrefab(prefab, position, yaw);
		ASH_HouseLockComponent house = ASH_HouseLockComponent.FindFor(building);
		if (!house)
		{
			if (building)
				SCR_EntityHelper.DeleteEntityAndChildren(building);

			return false;
		}

		string code = RandomCode();
		house.Setup(identity, code, null, true);
		Register(house);
		Save();

		if (stats)
			stats.ShowMessage("House built", string.Format("Your door code is %1. Anyone who enters it can open the doors. Look at the house to lock, unlock, show or change the code.", code));

		return true;
	}

	protected string CheckSite(BaseWorld world, vector position, float radius)
	{
		float sea = 0;
		if (world.IsOcean())
			sea = world.GetOceanBaseHeight();

		if (position[1] < sea + 1)
			return "Too close to the water.";

		float x = position[0];
		float z = position[2];
		float highest = position[1];
		float lowest = position[1];
		for (int i = 0; i < 8; i++)
		{
			float angle = Math.PI2 * i / 8;
			float y = world.GetSurfaceY(x + Math.Cos(angle) * radius, z + Math.Sin(angle) * radius);
			highest = Math.Max(highest, y);
			lowest = Math.Min(lowest, y);
		}

		if (highest - lowest > radius * 0.35)
			return "The ground is too steep.";

		string blocker = FindBlocker(world, position, radius);
		if (!blocker.IsEmpty())
			return string.Format("Something is in the way (%1). Find an open spot.", blocker);

		return string.Empty;
	}

	protected string FindBlocker(BaseWorld world, vector position, float radius)
	{
		float half = radius * 0.8;
		for (float dx = -half; dx <= half; dx += 1.5)
		{
			for (float dz = -half; dz <= half; dz += 1.5)
			{
				float x = position[0] + dx;
				float z = position[2] + dz;
				float ground = world.GetSurfaceY(x, z);

				TraceParam trace = new TraceParam();
				trace.Start = Vector(x, ground + 8, z);
				trace.End = Vector(x, ground + 0.4, z);
				trace.Flags = TraceFlags.ENTS;
				trace.LayerMask = EPhysicsLayerPresets.Projectile;
				if (world.TraceMove(trace, null) >= 1 || !trace.TraceEnt)
					continue;

				IEntity hit = trace.TraceEnt;
				if (ChimeraCharacter.Cast(hit.GetRootParent()) || hit.FindComponent(InventoryItemComponent))
					continue;

				return DescribeEntity(hit);
			}
		}

		return string.Empty;
	}

	protected static string DescribeEntity(IEntity entity)
	{
		EntityPrefabData data = entity.GetRootParent().GetPrefabData();
		if (!data)
			return entity.ClassName();

		string name = FilePath.StripExtension(FilePath.StripPath(data.GetPrefabName()));
		if (name.IsEmpty())
			return entity.ClassName();

		return name;
	}

	protected static string RandomCode()
	{
		string code = Math.RandomInt(0, 10000).ToString();
		while (code.Length() < 4)
		{
			code = "0" + code;
		}

		return code;
	}

	void Save()
	{
		if (!Replication.IsServer() || !m_bLoaded)
			return;

		array<string> prefabs = {};
		array<float> xs = {};
		array<float> ys = {};
		array<float> zs = {};
		array<float> yaws = {};
		array<string> codes = {};
		array<string> owners = {};
		array<string> allowed = {};
		array<bool> locked = {};

		foreach (ASH_HouseLockComponent house : m_aHouses)
		{
			if (!house || !house.HasOwner())
				continue;

			IEntity owner = house.GetOwner();
			EntityPrefabData data = owner.GetPrefabData();
			if (!data)
				continue;

			vector origin = owner.GetOrigin();
			vector angles = owner.GetYawPitchRoll();
			prefabs.Insert(data.GetPrefabName());
			xs.Insert(origin[0]);
			ys.Insert(origin[1]);
			zs.Insert(origin[2]);
			yaws.Insert(angles[0]);
			codes.Insert(house.GetCode());
			owners.Insert(house.GetOwnerIdentity());
			allowed.Insert(JoinIdentities(house.GetAllowedIdentities()));
			locked.Insert(house.IsLocked());
		}

		if (!FileIO.FileExists(ASH_ServerSettings.DIRECTORY))
			FileIO.MakeDirectory(ASH_ServerSettings.DIRECTORY);

		PrettyJsonSaveContext context = new PrettyJsonSaveContext();
		context.WriteValue("prefabs", prefabs);
		context.WriteValue("x", xs);
		context.WriteValue("y", ys);
		context.WriteValue("z", zs);
		context.WriteValue("yaw", yaws);
		context.WriteValue("codes", codes);
		context.WriteValue("owners", owners);
		context.WriteValue("allowed", allowed);
		context.WriteValue("locked", locked);
		if (!context.SaveToFile(HOUSES_FILE))
			Print("[Ashfall] could not write " + HOUSES_FILE, LogLevel.WARNING);
	}

	protected void Load()
	{
		m_bLoaded = true;
		if (!FileIO.FileExists(HOUSES_FILE))
			return;

		JsonLoadContext context = new JsonLoadContext(false);
		if (!context.LoadFromFile(HOUSES_FILE))
			return;

		array<string> prefabs = {};
		array<float> xs = {};
		array<float> ys = {};
		array<float> zs = {};
		array<float> yaws = {};
		array<string> codes = {};
		array<string> owners = {};
		array<string> allowed = {};
		array<bool> locked = {};
		context.ReadValue("prefabs", prefabs);
		context.ReadValue("x", xs);
		context.ReadValue("y", ys);
		context.ReadValue("z", zs);
		context.ReadValue("yaw", yaws);
		context.ReadValue("codes", codes);
		context.ReadValue("owners", owners);
		context.ReadValue("allowed", allowed);
		context.ReadValue("locked", locked);

		int restored;
		for (int i = 0; i < prefabs.Count(); i++)
		{
			if (i >= xs.Count() || i >= ys.Count() || i >= zs.Count() || i >= yaws.Count() || i >= codes.Count() || i >= owners.Count())
				break;

			vector position = Vector(xs[i], ys[i], zs[i]);
			IEntity building = FindExisting(prefabs[i], position);
			if (!building)
				building = ASH_WorldUtils.SpawnPrefab(prefabs[i], position, yaws[i]);

			ASH_HouseLockComponent house = ASH_HouseLockComponent.FindFor(building);
			if (!house)
				continue;

			array<string> identities = {};
			if (i < allowed.Count())
				allowed[i].Split(";", identities, true);

			bool isLocked = true;
			if (i < locked.Count())
				isLocked = locked[i];

			house.Setup(owners[i], codes[i], identities, isLocked);
			Register(house);
			restored++;
		}

		Print(string.Format("[Ashfall] restored %1 player houses", restored), LogLevel.NORMAL);
	}

	protected IEntity FindExisting(ResourceName prefab, vector position)
	{
		m_sAdoptPrefab = prefab;
		m_Adopted = null;
		GetGame().GetWorld().QueryEntitiesBySphere(position, 1, OnAdoptCandidate, null, EQueryEntitiesFlags.ALL);
		return m_Adopted;
	}

	protected bool OnAdoptCandidate(IEntity entity)
	{
		EntityPrefabData data = entity.GetPrefabData();
		if (!data || data.GetPrefabName() != m_sAdoptPrefab)
			return true;

		m_Adopted = entity;
		return false;
	}

	protected static string JoinIdentities(array<string> identities)
	{
		string joined;
		foreach (int i, string identity : identities)
		{
			if (i > 0)
				joined += ";";

			joined += identity;
		}

		return joined;
	}
}

class ASH_HouseSnapshot
{
	ResourceName m_sPrefab;
	vector m_vPosition;
	float m_fYaw;
	string m_sOwner;
	string m_sCode;
	ref array<string> m_aAllowed = {};
	bool m_bLocked;

	static ASH_HouseSnapshot Take(ASH_HouseLockComponent house)
	{
		IEntity owner = house.GetOwner();
		if (!owner || !owner.GetPrefabData())
			return null;

		ASH_HouseSnapshot snapshot = new ASH_HouseSnapshot();
		snapshot.m_sPrefab = owner.GetPrefabData().GetPrefabName();
		snapshot.m_vPosition = owner.GetOrigin();
		snapshot.m_fYaw = owner.GetYawPitchRoll()[0];
		snapshot.m_sOwner = house.GetOwnerIdentity();
		snapshot.m_sCode = house.GetCode();
		snapshot.m_aAllowed.InsertAll(house.GetAllowedIdentities());
		snapshot.m_bLocked = house.IsLocked();
		return snapshot;
	}
}
