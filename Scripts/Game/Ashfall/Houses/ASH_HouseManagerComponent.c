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
	protected bool m_bWaitForRestart;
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

		m_bWaitForRestart = ASH_ServerSettings.GetBool("houseWaitForRestart", true) && RplSession.Mode() == RplMode.Dedicated;
		GetGame().GetCallqueue().CallLater(Load, 2000, false);
		GetGame().GetCallqueue().CallLater(Save, 300000, true);
		GetGame().GetCallqueue().CallLater(RemoveAbandoned, 3600000, true);
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Load);
		GetGame().GetCallqueue().Remove(Save);
		GetGame().GetCallqueue().Remove(RemoveAbandoned);
		GetGame().GetCallqueue().Remove(Rebuild);
		GetGame().GetCallqueue().Remove(RefreshAll);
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

		house.Setup(snapshot.m_sOwner, snapshot.m_sCode, snapshot.m_aAllowed, snapshot.m_bLocked, snapshot.m_bWaitingForRestart);
		house.SetLastUse(snapshot.m_iLastUse);
		house.SetDelivered(snapshot.m_sDelivered);
		house.RestoreWorkshop(snapshot.m_sWorkshop, false);
		Register(house);
		Save();
	}

	bool OwnsHouse(string identity, string houseType)
	{
		foreach (ASH_HouseLockComponent house : m_aHouses)
		{
			if (house && house.GetOwnerIdentity() == identity && house.GetHouseType() == houseType)
				return true;
		}

		return false;
	}

	static int HouseLevelOf(string houseType)
	{
		int marker = houseType.LastIndexOf("L");
		if (marker < 0 || marker != houseType.Length() - 2)
			return 0;

		return houseType.Substring(marker + 1, 1).ToInt();
	}

	bool OwnsHouseLevel(string identity, int level, bool finished = false)
	{
		foreach (ASH_HouseLockComponent house : m_aHouses)
		{
			if (house && house.GetOwnerIdentity() == identity && HouseLevelOf(house.GetHouseType()) == level && (!finished || house.GetNextStage().IsEmpty()))
				return true;
		}

		return false;
	}

	string CheckHouseRules(string identity, string houseType, ASH_PlayerStatsComponent stats)
	{
		int level = HouseLevelOf(houseType);
		if (level <= 0)
			return string.Empty;

		bool heroHouse = houseType.StartsWith("Hero");
		if (stats)
		{
			int playerLevel = stats.GetBanditLevel();
			string faction = "bandit";
			if (heroHouse)
			{
				playerLevel = stats.GetHeroLevel();
				faction = "hero";
			}

			if (playerLevel < level)
				return string.Format("You need to be a level %1 %2 to build this house. Your humanity decides which houses you can build.", level, faction);
		}

		if (OwnsHouseLevel(identity, level))
			return string.Format("You already have a level %1 house. Each survivor can own one house of each level.", level);

		if (level > 1 && !OwnsHouseLevel(identity, level - 1, true))
			return string.Format("Finish a level %1 house first.", level - 1);

		return string.Empty;
	}

	protected bool CanWorkOn(ASH_HouseLockComponent house, IEntity user)
	{
		if (!Replication.IsServer() || !m_bLoaded || !user || !house || !m_aHouses.Contains(house) || m_aRemoving.Contains(house))
			return false;

		if (house.IsWaitingForRestart() || house.GetNextStage().IsEmpty())
			return false;

		int id = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user);
		return house.IsAllowed(id) && vector.Distance(user.GetOrigin(), house.GetOwner().GetOrigin()) <= 12;
	}

	string DeliverMaterials(ASH_HouseLockComponent house, IEntity user)
	{
		if (!CanWorkOn(house, user) || !house.NeedsMaterials())
			return "This site is not ready for deliveries.";

		if (house.IsLocked())
			return "Unlock the site first.";

		ASH_HouseMaterials materials = new ASH_HouseMaterials();
		if (!house.ReadMaterials(materials))
			return "Invalid building recipe.";

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return "Inventory unavailable.";

		int added = materials.Deliver(storage);
		if (added > 0)
		{
			house.SetDelivered(materials.Save());
			house.SetLastUse(System.GetUnixTime());
			Save();
		}

		string missing = materials.Missing();
		if (missing.IsEmpty())
			return "All supplies delivered. Build with a camp shovel and wrench.";

		return string.Format("Delivered %1. Still needed: %2.", added, missing);
	}

	bool BuildNextStage(ASH_HouseLockComponent house, IEntity user, out string message)
	{
		message = "Unable to build here.";
		if (!CanWorkOn(house, user))
			return false;

		if (house.NeedsMaterials())
		{
			message = "Unlock the site first.";
			if (house.IsLocked())
				return false;

			ASH_HouseMaterials materials = new ASH_HouseMaterials();
			message = "Invalid building recipe.";
			if (!house.ReadMaterials(materials))
				return false;

			string missing = materials.Missing();
			if (!missing.IsEmpty())
			{
				message = "Still needed: " + missing;
				return false;
			}

			message = "Bring a camp shovel and wrench.";
			if (!ASH_HouseMaterials.HasTools(user))
				return false;
		}

		message = "Could not create the next stage. Supplies retained.";

		IEntity old = house.GetOwner();
		vector angles = old.GetYawPitchRoll();
		IEntity building = ASH_WorldUtils.SpawnPrefab(house.GetNextStage(), old.GetOrigin(), angles[0]);
		ASH_HouseLockComponent next = ASH_HouseLockComponent.FindFor(building);
		if (!next)
		{
			if (building)
				SCR_EntityHelper.DeleteEntityAndChildren(building);

			return false;
		}

		bool waitForRestart = m_bWaitForRestart && next.GetStage() == 1 && !next.GetNextStage().IsEmpty();
		bool locked = house.IsLocked() || (house.NeedsMaterials() && next.GetNextStage().IsEmpty());
		next.Setup(house.GetOwnerIdentity(), house.GetCode(), house.GetAllowedIdentities(), locked, waitForRestart);
		message = string.Format("Stage %1 of %2 built.", house.GetStage() + 1, house.GetStageCount());
		if (waitForRestart)
			message += " Continue after the next server restart.";
		else if (house.NeedsMaterials() && next.GetNextStage().IsEmpty())
			message += " House locked. Your site code still works.";
		next.SetLastUse(System.GetUnixTime());
		m_aRemoving.Insert(house);
		DeleteHouseEntity(old);
		Register(next);
		Save();
		return true;
	}

	ASH_HouseLockComponent FindNearest(vector position, float range)
	{
		ASH_HouseLockComponent nearest;
		float best = range * range;
		foreach (ASH_HouseLockComponent house : m_aHouses)
		{
			if (!house || house.IsSafe())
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

	protected int m_iTownBuildings;

	bool IsInTown(BaseWorld world, vector position)
	{
		float distance = ASH_ServerSettings.GetFloat("houseTownDistance", 150);
		if (distance <= 0)
			return false;

		m_iTownBuildings = 0;
		world.QueryEntitiesBySphere(position, distance, OnTownBuilding, null, EQueryEntitiesFlags.STATIC);
		return m_iTownBuildings >= ASH_ServerSettings.GetInt("houseTownMinBuildings", 8);
	}

	protected bool OnTownBuilding(IEntity entity)
	{
		EntityPrefabData data = entity.GetPrefabData();
		if (!data || entity.GetParent())
			return true;

		string prefab = data.GetPrefabName();
		if (prefab.Contains("Structures/Houses/") && !prefab.Contains("Ashfall"))
			m_iTownBuildings++;

		return true;
	}

	void RemoveAbandoned()
	{
		float days = ASH_ServerSettings.GetFloat("houseAbandonDays", 14);
		if (days <= 0 || !m_bLoaded)
			return;

		float cutoff = System.GetUnixTime() - days * 86400;
		array<ASH_HouseLockComponent> abandoned = {};
		foreach (ASH_HouseLockComponent house : m_aHouses)
		{
			if (house && !house.IsSafe() && house.HasOwner() && house.GetLastUse() > 0 && house.GetLastUse() < cutoff)
				abandoned.Insert(house);
		}

		foreach (ASH_HouseLockComponent house : abandoned)
		{
			Print(string.Format("[Ashfall] removing house of %1 at %2: not opened or locked for %3 days", house.GetOwnerIdentity(), house.GetOwner().GetOrigin(), days), LogLevel.NORMAL);
			RemoveHouse(house);
		}
	}

	void RemoveHouse(ASH_HouseLockComponent house)
	{
		if (!house)
			return;

		m_aRemoving.Insert(house);
		if (house.IsSafe())
			SCR_EntityHelper.DeleteEntityAndChildren(house.GetOwner());
		else
			DeleteHouseEntity(house.GetOwner());
		GetGame().GetCallqueue().CallLater(Save, 100, false);
	}

	static void DeleteHouseEntity(IEntity root)
	{
		if (!root)
			return;

		set<string> parts = new set<string>();
		EntityPrefabData data = root.GetPrefabData();
		if (data)
		{
			Resource resource = Resource.Load(data.GetPrefabName());
			if (resource && resource.IsValid())
			{
				IEntitySource source = resource.GetResource().ToEntitySource();
				for (int i = 0, count = source.GetNumChildren(); i < count; i++)
				{
					BaseContainer ancestor = source.GetChild(i).GetAncestor();
					if (ancestor)
						parts.Insert(ancestor.GetResourceName());
				}
			}
		}

		array<IEntity> loose = {};
		vector origin = root.GetOrigin();
		IEntity child = root.GetChildren();
		while (child)
		{
			loose.Insert(child);
			child = child.GetSibling();
		}

		s_aLooseParts = parts;
		s_aLooseFound = {};
		s_Root = root;
		root.GetWorld().QueryEntitiesBySphere(origin, 9, OnLoosePart, null, EQueryEntitiesFlags.ALL);
		foreach (IEntity found : s_aLooseFound)
		{
			if (loose.Find(found) < 0)
				loose.Insert(found);
		}

		s_aLooseFound = null;
		s_aLooseParts = null;
		s_Root = null;
		foreach (IEntity entity : loose)
		{
			if (entity)
				SCR_EntityHelper.DeleteEntityAndChildren(entity);
		}

		SCR_EntityHelper.DeleteEntityAndChildren(root);
	}

	protected static ref set<string> s_aLooseParts;
	protected static ref array<IEntity> s_aLooseFound;
	protected static IEntity s_Root;

	protected static bool OnLoosePart(IEntity entity)
	{
		if (entity == s_Root || entity.GetParent() == s_Root)
			return true;

		EntityPrefabData data = entity.GetPrefabData();
		if (!data)
			return true;

		BaseContainer prefab = data.GetPrefab();
		for (int depth = 0; prefab && depth < 4; depth++)
		{
			if (s_aLooseParts.Contains(prefab.GetResourceName()))
			{
				s_aLooseFound.Insert(entity);
				return true;
			}

			prefab = prefab.GetAncestor();
		}

		return true;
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

	bool PlaceHouse(IEntity user, ResourceName prefab, vector position, float yaw, float clearRadius, bool force = false)
	{
		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);

		if (!m_bLoaded)
		{
			if (stats)
				stats.ShowMessage("Houses", "House data is still loading. Try again shortly.");

			return false;
		}

		string identity = GetIdentity(playerId);
		if (identity.IsEmpty())
			return false;

		string houseType = ASH_HouseLockComponent.HouseTypeOf(prefab);
		if (houseType == "Safe")
			return false;

		if (!force && OwnsHouse(identity, houseType))
		{
			if (stats)
				stats.ShowMessage("Can't build here", "You already have a house of this kind. Each survivor can own one of each.");

			return false;
		}

		if (!force)
		{
			string rule = CheckHouseRules(identity, houseType, stats);
			if (!rule.IsEmpty())
			{
				if (stats)
					stats.ShowMessage("Can't build here", rule);

				return false;
			}
		}

		BaseWorld world = user.GetWorld();
		position[1] = world.GetSurfaceY(position[0], position[2]);

		if (!force && IsInTown(world, position))
		{
			if (stats)
				stats.ShowMessage("Can't build here", string.Format("Too close to a town. Build at least %1 m away from towns and villages.", ASH_ServerSettings.GetFloat("houseTownDistance", 150)));

			return false;
		}

		string problem;
		if (!force)
			problem = CheckSite(world, position, clearRadius);

		if (!problem.IsEmpty())
		{
			if (stats)
				stats.ShowMessage("Can't build here", problem);

			return false;
		}

		IEntity building = ASH_WorldUtils.SpawnPrefab(prefab, position, yaw);
		ASH_HouseLockComponent house = ASH_HouseLockComponent.FindFor(building);
		if (!house)
		{
			if (building)
				SCR_EntityHelper.DeleteEntityAndChildren(building);

			return false;
		}

		string code = RandomCode();
		bool waitForRestart = m_bWaitForRestart && !force && house.GetStage() == 1 && !house.GetNextStage().IsEmpty();
		house.Setup(identity, code, null, true, waitForRestart);
		Register(house);
		Save();

		if (stats && house.NeedsMaterials())
			stats.ShowMessage("Cement mixer placed", string.Format("Site code %1. Unlock the mixer and deliver supplies. Use Build stage to check what is missing.", code));
		else if (stats && waitForRestart)
			stats.ShowMessage("Foundation placed", string.Format("Your door code is %1. Build stage 2 after the next server restart.", code));
		else if (stats)
			stats.ShowMessage("House built", string.Format("Your door code is %1. Anyone who enters it can open the doors. Look at the house to lock, unlock, show or change the code.", code));

		return true;
	}

	static string CheckSite(BaseWorld world, vector position, float radius)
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

		string blocker = ASH_WorldUtils.FindBlocker(world, position, radius * 0.8, 1.5);
		if (!blocker.IsEmpty())
			return string.Format("Something is in the way (%1). Find an open spot.", blocker);

		return string.Empty;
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

	bool IsHouseDataLoaded()
	{
		return m_bLoaded;
	}

	void Save()
	{
		SaveNow();
	}

	bool SaveNow()
	{
		if (!Replication.IsServer() || !m_bLoaded)
			return false;

		array<string> prefabs = {};
		array<float> xs = {};
		array<float> ys = {};
		array<float> zs = {};
		array<float> yaws = {};
		array<string> codes = {};
		array<string> owners = {};
		array<string> allowed = {};
		array<bool> locked = {};
		array<int> lastUse = {};
		array<string> delivered = {};
		array<string> workshops = {};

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
			lastUse.Insert(house.GetLastUse());
			delivered.Insert(house.GetDelivered());
			workshops.Insert(house.WorkshopStock());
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
		context.WriteValue("lastUse", lastUse);
		context.WriteValue("delivered", delivered);
		context.WriteValue("workshops", workshops);
		if (context.SaveToFile(HOUSES_FILE))
			return true;

		Print("[Ashfall] could not write " + HOUSES_FILE, LogLevel.WARNING);
		return false;
	}

	protected void Load()
	{
		// Native storage restoration can spawn the house root. Adopt it after world load.
		if (SCR_PersistenceSystem.IsLoadInProgress())
		{
			GetGame().GetCallqueue().CallLater(Load, 500, false);
			return;
		}

		if (!FileIO.FileExists(HOUSES_FILE))
		{
			m_bLoaded = true;
			return;
		}

		JsonLoadContext context = new JsonLoadContext(false);
		if (!context.LoadFromFile(HOUSES_FILE))
		{
			Print("[Ashfall] Cannot load houses.json. Keeping the original file and disabling saves.", LogLevel.ERROR);
			return;
		}

		array<string> prefabs = {};
		array<float> xs = {};
		array<float> ys = {};
		array<float> zs = {};
		array<float> yaws = {};
		array<string> codes = {};
		array<string> owners = {};
		array<string> allowed = {};
		array<bool> locked = {};
		array<int> lastUse = {};
		if (!context.ReadValue("prefabs", prefabs))
		{
			Print("[Ashfall] Missing house prefab list. Saves disabled.", LogLevel.ERROR);
			return;
		}
		context.ReadValue("x", xs);
		context.ReadValue("y", ys);
		context.ReadValue("z", zs);
		context.ReadValue("yaw", yaws);
		context.ReadValue("codes", codes);
		context.ReadValue("owners", owners);
		context.ReadValue("allowed", allowed);
		context.ReadValue("locked", locked);
		context.ReadValue("lastUse", lastUse);
		array<string> delivered = {};
		context.ReadValue("delivered", delivered);
		array<string> workshops = {};
		context.ReadValue("workshops", workshops);

		int rows = prefabs.Count();
		if (xs.Count() != rows || ys.Count() != rows || zs.Count() != rows || yaws.Count() != rows || codes.Count() != rows || owners.Count() != rows)
		{
			Print("[Ashfall] Incomplete house positions, owners or codes. Saves disabled.", LogLevel.ERROR);
			return;
		}

		bool produced;
		int restored;
		for (int i = 0; i < prefabs.Count(); i++)
		{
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
			if (i < delivered.Count())
				house.SetDelivered(delivered[i]);
			string stock = string.Empty;
			if (i < workshops.Count())
				stock = workshops[i];

			house.RestoreWorkshop(stock, true);
			if (house.HasWorkshop())
				produced = true;

			if (i < lastUse.Count() && lastUse[i] > 0)
				house.SetLastUse(lastUse[i]);

			Register(house);
			restored++;
		}

		// This gate covers periodic saves too. Never discard an unread house or safe.
		if (restored != rows)
		{
			Print(string.Format("[Ashfall] Restored %1 of %2 buildings. Check missing prefabs before saving.", restored, rows), LogLevel.ERROR);
			return;
		}

		m_bLoaded = true;
		if (produced)
			Save();

		Print(string.Format("[Ashfall] restored %1 player houses", restored), LogLevel.NORMAL);
		GetGame().GetCallqueue().CallLater(RemoveAbandoned, 5000, false);
	}

	protected IEntity FindExisting(ResourceName prefab, vector position)
	{
		// Registered roots may be absent from physics queries (e.g. unloaded colliders).
		foreach (ASH_HouseLockComponent candidate : m_aHouses)
		{
			if (!candidate || candidate.HasOwner())
				continue;

			IEntity root = candidate.GetOwner();
			if (!root || !root.GetPrefabData() || root.GetPrefabData().GetPrefabName() != prefab)
				continue;

			if (vector.DistanceSq(root.GetOrigin(), position) <= 1)
				return root;
		}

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

		ASH_HouseLockComponent lock = ASH_HouseLockComponent.FindFor(entity);
		if (!lock || lock.HasOwner() || lock.GetOwner() != entity)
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
	string m_sDelivered;
	string m_sWorkshop;
	ref array<string> m_aAllowed = {};
	bool m_bLocked;
	bool m_bWaitingForRestart;
	int m_iLastUse;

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
		snapshot.m_sDelivered = house.GetDelivered();
		snapshot.m_sWorkshop = house.WorkshopStock();
		snapshot.m_aAllowed.InsertAll(house.GetAllowedIdentities());
		snapshot.m_bLocked = house.IsLocked();
		snapshot.m_bWaitingForRestart = house.IsWaitingForRestart();
		snapshot.m_iLastUse = house.GetLastUse();
		return snapshot;
	}
}
