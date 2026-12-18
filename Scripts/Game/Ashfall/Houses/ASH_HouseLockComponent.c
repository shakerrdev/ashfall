class ASH_HouseLockComponentClass : ScriptComponentClass
{
}

class ASH_HouseLockComponent : ScriptComponent
{
	[Attribute(desc: "Houses of the same type count as one for the one-per-player limit")]
	protected string m_sHouseType;

	[Attribute("1")]
	protected int m_iStage;

	[Attribute("1")]
	protected int m_iStageCount;

	[Attribute(desc: "Prefab of the next build stage", params: "et")]
	protected ResourceName m_sNextStage;

	[Attribute(desc: "Delivery counts in ASH_HouseMaterials order, empty for legacy kits")]
	protected string m_sRecipe;

	protected string m_sDelivered;
	protected int m_iLimestone;
	protected int m_iReinforcedWood;

	[Attribute("0 0 0", desc: "Half size of the fenced yard around the root; zero when there is no fence yet")]
	protected vector m_vYardHalfSize;

	protected static ref array<ASH_HouseLockComponent> s_aAll = {};

	[RplProp(onRplName: "ApplySafeVisibility")]
	protected bool m_bLocked = true;

	// Session only. Rebuilds carry this flag, loading houses.json clears it.
	[RplProp()]
	protected bool m_bWaitingForRestart;

	bool IsWaitingForRestart()
	{
		return m_bWaitingForRestart;
	}

	[RplProp()]
	protected int m_iOwnerId;

	[RplProp()]
	protected ref array<int> m_aAllowedIds = {};

	protected string m_sCode;
	protected string m_sOwner;
	protected ref array<string> m_aAllowedIdentities = {};
	protected int m_iLastUse;

	static ASH_HouseLockComponent FindFor(IEntity entity)
	{
		if (!entity)
			return null;

		IEntity root = entity.GetRootParent();
		return ASH_HouseLockComponent.Cast(root.FindComponent(ASH_HouseLockComponent));
	}

	static string HouseTypeOf(ResourceName prefab)
	{
		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return prefab;

		IEntityComponentSource source = SCR_BaseContainerTools.FindComponentSource(resource, ASH_HouseLockComponent);
		string type;
		if (source)
			source.Get("m_sHouseType", type);

		if (type.IsEmpty())
			return prefab;

		return type;
	}

	static bool BlocksClimbing(IEntity character)
	{
		if (!character)
			return false;

		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(character);
		vector position = character.GetOrigin();
		foreach (ASH_HouseLockComponent house : s_aAll)
		{
			if (house && house.IsInsideYard(position) && house.IsLocked() && !house.IsAllowed(playerId))
				return true;
		}

		return false;
	}

	bool IsInsideYard(vector position)
	{
		if (m_vYardHalfSize[0] <= 0 || m_vYardHalfSize[2] <= 0)
			return false;

		vector local = GetOwner().CoordToLocal(position);
		return Math.AbsFloat(local[0]) <= m_vYardHalfSize[0] && Math.AbsFloat(local[2]) <= m_vYardHalfSize[2] && Math.AbsFloat(local[1]) < 6;
	}

	string GetHouseType()
	{
		if (!m_sHouseType.IsEmpty())
			return m_sHouseType;

		EntityPrefabData data = GetOwner().GetPrefabData();
		if (data)
			return data.GetPrefabName();

		return string.Empty;
	}

	bool NeedsMaterials()
	{
		return !m_sRecipe.IsEmpty();
	}

	string GetDelivered()
	{
		return m_sDelivered;
	}

	void SetDelivered(string delivered)
	{
		m_sDelivered = delivered;
	}

	bool ReadMaterials(ASH_HouseMaterials materials)
	{
		return materials.Load(m_sRecipe, m_sDelivered);
	}

	bool HasWorkshop()
	{
		return GetNextStage().IsEmpty() && (m_sHouseType == "HeroL2" || m_sHouseType == "BanditL2");
	}

	string WorkshopStock()
	{
		return string.Format("%1,%2", m_iLimestone, m_iReinforcedWood);
	}

	void RestoreWorkshop(string stock, bool produce)
	{
		if (!HasWorkshop())
			return;

		array<string> counts = {};
		stock.Split(",", counts, false);
		m_iLimestone = 0;
		m_iReinforcedWood = 0;
		if (counts.Count() == 2)
		{
			m_iLimestone = Math.ClampInt(counts[0].ToInt(), 0, 20);
			m_iReinforcedWood = Math.ClampInt(counts[1].ToInt(), 0, 20);
		}

		// Only the profile load produces supplies. Reconnects and repairs restore stock as-is.
		if (!produce)
			return;

		int stone = 1;
		if (m_sHouseType == "HeroL2")
			stone = 2;

		m_iLimestone = Math.Min(20, m_iLimestone + stone);
		m_iReinforcedWood = Math.Min(20, m_iReinforcedWood + 3 - stone);
	}

	string CraftBlocks(IEntity user)
	{
		if (!Replication.IsServer() || !HasWorkshop() || !user || !IsAllowed(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user)))
			return "No workshop access.";

		if (IsLocked() || vector.Distance(user.GetOrigin(), GetOwner().GetOrigin()) > 10)
			return "Stand near the unlocked workshop.";

		if (m_iLimestone < 10 || m_iReinforcedWood < 10)
			return string.Format("Five blocks need 10 of each. Stock: %1 limestone, %2 reinforced wood.", m_iLimestone, m_iReinforcedWood);

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage || !storage.TrySpawnPrefabToStorage("{9228E0C66BA5EFDF}Prefabs/Items/Building/CinderBlocks/ASH_CinderBlocks.et"))
			return "Make room in your inventory. Workshop stock unchanged.";

		m_iLimestone -= 10;
		m_iReinforcedWood -= 10;
		SetLastUse(System.GetUnixTime());
		return string.Format("Made five blocks. Remaining: %1 limestone, %2 reinforced wood.", m_iLimestone, m_iReinforcedWood);
	}

	int GetStage()
	{
		return m_iStage;
	}

	int GetStageCount()
	{
		return m_iStageCount;
	}

	ResourceName GetNextStage()
	{
		return m_sNextStage;
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		s_aAll.Insert(this);
		if (IsSafe())
			GetGame().GetCallqueue().CallLater(ApplySafeVisibility, 0, false);

		if (GetGame().InPlayMode() && Replication.IsServer())
			GetGame().GetCallqueue().CallLater(RegisterWithManager, 0, false);
	}

	override void OnDelete(IEntity owner)
	{
		if (IsSafe())
			GetGame().GetCallqueue().Remove(ApplySafeVisibility);

		s_aAll.RemoveItem(this);
		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (manager)
			manager.Unregister(this);

		super.OnDelete(owner);
	}

	protected void RegisterWithManager()
	{
		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (manager)
			manager.Register(this);
	}

	bool IsSafe()
	{
		return m_sHouseType == "Safe";
	}

	protected void ApplySafeVisibility()
	{
		if (!IsSafe())
			return;

		// The mound stays interactive. Only change the decorative child, never stored items.
		IEntity child = GetOwner().GetChildren();
		while (child)
		{
			if (!child.FindComponent(InventoryItemComponent))
			{
				if (m_bLocked)
					child.ClearFlags(EntityFlags.VISIBLE, false);
				else
					child.SetFlags(EntityFlags.VISIBLE, false);
			}

			child = child.GetSibling();
		}
	}

	bool IsLocked()
	{
		return m_bLocked;
	}

	bool IsOwner(int playerId)
	{
		return playerId > 0 && playerId == m_iOwnerId;
	}

	bool IsAllowed(int playerId)
	{
		return playerId > 0 && m_aAllowedIds.Contains(playerId);
	}

	bool CanOpen(IEntity user)
	{
		if (!m_bLocked)
			return true;

		return IsAllowed(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user));
	}

	bool HasOwner()
	{
		return !m_sOwner.IsEmpty();
	}

	string GetCode()
	{
		return m_sCode;
	}

	string GetOwnerIdentity()
	{
		return m_sOwner;
	}

	array<string> GetAllowedIdentities()
	{
		return m_aAllowedIdentities;
	}

	void Setup(string owner, string code, array<string> allowed, bool locked, bool waitingForRestart = false)
	{
		ASH_HouseStorageComponent storage = ASH_HouseStorageComponent.Cast(GetOwner().FindComponent(ASH_HouseStorageComponent));
		if (storage)
			storage.TrackStorage();

		m_bWaitingForRestart = waitingForRestart;
		m_sOwner = owner;
		m_sCode = code;
		m_aAllowedIdentities.Clear();
		if (allowed)
			m_aAllowedIdentities.InsertAll(allowed);

		if (!m_aAllowedIdentities.Contains(owner))
			m_aAllowedIdentities.Insert(owner);

		m_bLocked = locked;
		ApplySafeVisibility();
		if (m_iLastUse == 0)
			m_iLastUse = System.GetUnixTime();

		RefreshPlayers();
	}

	int GetLastUse()
	{
		return m_iLastUse;
	}

	void SetLastUse(int unixTime)
	{
		m_iLastUse = unixTime;
	}

	void SetCode(string code)
	{
		m_sCode = code;
		m_aAllowedIdentities.Clear();
		m_aAllowedIdentities.Insert(m_sOwner);
		RefreshPlayers();
	}

	bool TryCode(int playerId, string code)
	{
		if (m_sCode.IsEmpty() || code != m_sCode)
			return false;

		string identity = ASH_HouseManagerComponent.GetIdentity(playerId);
		if (!identity.IsEmpty() && !m_aAllowedIdentities.Contains(identity))
			m_aAllowedIdentities.Insert(identity);

		m_iLastUse = System.GetUnixTime();
		RefreshPlayers();
		return true;
	}

	// Only follow the house hierarchy. A radius query could close a neighbour's gate.
	protected void CloseDoors(IEntity part, RplId instigator)
	{
		BaseDoorComponent door = BaseDoorComponent.Cast(part.FindComponent(BaseDoorComponent));
		if (door)
			door.SetControlValue(0, instigator);

		IEntity child = part.GetChildren();
		while (child)
		{
			if (!child.FindComponent(InventoryItemComponent))
				CloseDoors(child, instigator);
			child = child.GetSibling();
		}
	}

	void SetLocked(bool locked)
	{
		m_bLocked = locked;
		if (IsSafe())
			ApplySafeVisibility();
		else if (locked && Replication.IsServer() && GetNextStage().IsEmpty())
		{
			RplId instigator = RplId.Invalid();
			RplComponent rpl = RplComponent.Cast(GetOwner().FindComponent(RplComponent));
			if (rpl)
				instigator = rpl.Id();

			CloseDoors(GetOwner(), instigator);
		}

		m_iLastUse = System.GetUnixTime();
		Replication.BumpMe();
	}

	void RefreshPlayers()
	{
		m_aAllowedIds.Clear();
		m_iOwnerId = 0;

		array<int> ids = {};
		GetGame().GetPlayerManager().GetPlayers(ids);
		foreach (int id : ids)
		{
			string identity = ASH_HouseManagerComponent.GetIdentity(id);
			if (identity.IsEmpty())
				continue;

			if (m_aAllowedIdentities.Contains(identity))
				m_aAllowedIds.Insert(id);

			if (identity == m_sOwner)
				m_iOwnerId = id;
		}

		Replication.BumpMe();
	}
}
