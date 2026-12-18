class ASH_PlayerRequestsComponentClass : ScriptComponentClass
{
}

class ASH_PlayerRequestsComponent : ScriptComponent
{
	protected static const float WELL_REACH = 4;
	protected static const float WATER_PER_DRINK = 0.35;

	protected bool m_bWellFound;

	static ASH_PlayerRequestsComponent GetLocal()
	{
		PlayerController controller = GetGame().GetPlayerController();
		if (!controller)
			return null;

		return ASH_PlayerRequestsComponent.Cast(controller.FindComponent(ASH_PlayerRequestsComponent));
	}

	static ASH_PlayerRequestsComponent Find(int playerId)
	{
		PlayerController controller = GetGame().GetPlayerManager().GetPlayerController(playerId);
		if (!controller)
			return null;

		return ASH_PlayerRequestsComponent.Cast(controller.FindComponent(ASH_PlayerRequestsComponent));
	}

	void StartHousePlacement(ResourceName kit, ResourceName house, float clearRadius)
	{
		if (GetOwner() == GetGame().GetPlayerController())
		{
			RpcDo_StartHousePlacement(kit, house, clearRadius);
			return;
		}

		Rpc(RpcDo_StartHousePlacement, kit, house, clearRadius);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_StartHousePlacement(ResourceName kit, ResourceName house, float clearRadius)
	{
		ASH_HousePlacement.Start(kit, house, clearRadius);
	}

	protected static const float PLACE_REACH = 35;
	protected static const float KIT_REACH = 6;
	protected static const float PLACE_COOLDOWN_MS = 2000;
	protected float m_fNextPlace;
	protected ResourceName m_sSearchedKit;
	protected IEntity m_FoundKit;

	void RequestPlaceHouse(ResourceName kit, vector position, float yaw)
	{
		if (Replication.IsServer())
		{
			RpcAsk_PlaceHouse(kit, position, yaw);
			return;
		}

		Rpc(RpcAsk_PlaceHouse, kit, position, yaw);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void RpcAsk_PlaceHouse(ResourceName kit, vector position, float yaw)
	{
		float now = GetGame().GetWorld().GetWorldTime();
		if (now < m_fNextPlace)
			return;

		m_fNextPlace = now + PLACE_COOLDOWN_MS;
		PlayerController controller = PlayerController.Cast(GetOwner());
		IEntity character = controller.GetControlledEntity();
		ASH_HouseManagerComponent houses = ASH_HouseManagerComponent.GetInstance();
		if (!character || !houses || vector.DistanceXZ(character.GetOrigin(), position) > PLACE_REACH)
			return;

		IEntity item = FindKit(character, kit);
		if (!item)
		{
			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(controller.GetPlayerId());
			if (stats)
				stats.ShowMessage("Can't build here", "You need the house kit with you or on the ground next to you.");

			return;
		}

		ASH_ConsumableEffect effect = ASH_ConsumableEffect.FromItem(item);
		if (!effect || !houses.PlaceHouse(character, effect.GetHousePrefab(), position, yaw, effect.GetClearRadius()))
			return;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));
		if (item.GetParent() && storage && storage.TryDeleteItem(item))
			return;

		SCR_EntityHelper.DeleteEntityAndChildren(item);
	}

	protected IEntity FindKit(IEntity character, ResourceName kit)
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));
		if (storage)
		{
			array<IEntity> items = {};
			storage.GetItems(items);
			foreach (IEntity item : items)
			{
				if (IsKit(item, kit))
					return item;
			}
		}

		m_sSearchedKit = kit;
		m_FoundKit = null;
		GetGame().GetWorld().QueryEntitiesBySphere(character.GetOrigin(), KIT_REACH, OnKitEntity, null, EQueryEntitiesFlags.ALL);
		return m_FoundKit;
	}

	protected bool OnKitEntity(IEntity entity)
	{
		if (entity.GetParent() || !IsKit(entity, m_sSearchedKit))
			return true;

		m_FoundKit = entity;
		return false;
	}

	protected static bool IsKit(IEntity item, ResourceName kit)
	{
		if (!item || kit.IsEmpty())
			return false;

		EntityPrefabData data = item.GetPrefabData();
		return data && data.GetPrefabName() == kit && ASH_ConsumableEffect.FromItem(item);
	}

	void RequestDrinkFromWell()
	{
		if (Replication.IsServer())
		{
			RpcAsk_DrinkFromWell();
			return;
		}

		Rpc(RpcAsk_DrinkFromWell);
	}

	protected static const float CODE_TRY_COOLDOWN_MS = 3000;
	protected float m_fNextCodeTry;

	void RequestHouseCode(RplId houseId, string code, bool change, int safeOperation = 0)
	{
		if (Replication.IsServer())
		{
			RpcAsk_HouseCode(houseId, code, change, safeOperation);
			return;
		}

		Rpc(RpcAsk_HouseCode, houseId, code, change, safeOperation);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void RpcAsk_HouseCode(RplId houseId, string code, bool change, int safeOperation)
	{
		float now = GetGame().GetWorld().GetWorldTime();
		if (now < m_fNextCodeTry)
			return;

		m_fNextCodeTry = now + CODE_TRY_COOLDOWN_MS;
		PlayerController controller = PlayerController.Cast(GetOwner());
		IEntity character = controller.GetControlledEntity();
		RplComponent rpl = RplComponent.Cast(Replication.FindItem(houseId));
		if (!character || !rpl)
			return;

		IEntity building = rpl.GetEntity();
		int playerId = controller.GetPlayerId();
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (safeOperation >= ASH_VehicleLockComponent.INSTALL && safeOperation <= ASH_VehicleLockComponent.UNLOCK)
		{
			ASH_VehicleLockComponent locker = ASH_VehicleLockComponent.Find(building);
			if (locker && stats && building == locker.GetOwner())
				stats.ShowMessage("Vehicle locker", locker.Submit(character, code, safeOperation));

			return;
		}

		if (safeOperation != 0)
		{
			string result = ASH_Safe.Submit(building, character, code, safeOperation);
			if (stats)
				stats.ShowMessage("Safe", result);

			return;
		}

		ASH_HouseLockComponent lock = ASH_HouseLockComponent.FindFor(building);
		if (!lock || lock.IsSafe() || vector.Distance(building.GetOrigin(), character.GetOrigin()) > 30)
			return;

		if (!IsValidHouseCode(code))
		{
			if (stats)
				stats.ShowMessage("Door code", "Use 4 to 6 digits.");

			return;
		}

		if (change)
		{
			if (!lock.IsOwner(playerId))
				return;

			lock.SetCode(code);
			if (stats)
				stats.ShowMessage("Door code", string.Format("The new code is %1.", code));
		}
		else if (lock.TryCode(playerId, code))
		{
			if (stats)
				stats.ShowMessage("Door code", "Code accepted. You can open the doors now.");
		}
		else
		{
			if (stats)
				stats.ShowMessage("Door code", "Wrong code.");

			return;
		}

		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (manager)
			manager.Save();
	}

	static bool IsValidHouseCode(string code)
	{
		if (code.Length() < 4 || code.Length() > 6)
			return false;

		for (int i = 0; i < code.Length(); i++)
		{
			if (!"0123456789".Contains(code.Get(i)))
				return false;
		}

		return true;
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void RpcAsk_DrinkFromWell()
	{
		PlayerController controller = PlayerController.Cast(GetOwner());
		IEntity character = controller.GetControlledEntity();
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(character);
		if (!survival || !IsNearWell(character.GetOrigin()))
			return;

		survival.SetWater(Math.Min(1, survival.GetWater() + WATER_PER_DRINK));
		RefillContainers(character);
	}

	protected void RefillContainers(IEntity character)
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return;

		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (!item)
				continue;

			SCR_WaterContainerComponent container = SCR_WaterContainerComponent.Cast(item.FindComponent(SCR_WaterContainerComponent));
			if (container && container.AddWater_S(container.GetMaximumWater()) > 0 && ASH_ServerSettings.GetBool("waterWellNeedsBoiling", true))
				ASH_Water.SetBoiled(item, false);
		}
	}

	protected bool IsNearWell(vector position)
	{
		m_bWellFound = false;
		GetGame().GetWorld().QueryEntitiesBySphere(position, WELL_REACH, OnEntity, null, EQueryEntitiesFlags.STATIC);
		return m_bWellFound;
	}

	protected bool OnEntity(IEntity entity)
	{
		EntityPrefabData prefabData = entity.GetPrefabData();
		if (!prefabData)
			return true;

		string prefab = prefabData.GetPrefabName();
		if (!prefab.Contains("Waterworks/Well"))
			return true;

		m_bWellFound = true;
		return false;
	}
}
