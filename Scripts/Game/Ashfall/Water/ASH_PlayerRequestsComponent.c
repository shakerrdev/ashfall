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

	void RequestHouseCode(RplId houseId, string code, bool change)
	{
		if (Replication.IsServer())
		{
			RpcAsk_HouseCode(houseId, code, change);
			return;
		}

		Rpc(RpcAsk_HouseCode, houseId, code, change);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void RpcAsk_HouseCode(RplId houseId, string code, bool change)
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
		ASH_HouseLockComponent lock = ASH_HouseLockComponent.FindFor(building);
		if (!lock || vector.Distance(building.GetOrigin(), character.GetOrigin()) > 30)
			return;

		int playerId = controller.GetPlayerId();
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (change)
		{
			if (!lock.IsOwner(playerId) || !IsFourDigits(code))
			{
				if (stats)
					stats.ShowMessage("Door code", "Use four digits.");

				return;
			}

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

	protected static bool IsFourDigits(string code)
	{
		if (code.Length() != 4)
			return false;

		for (int i = 0; i < 4; i++)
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
			if (container)
				container.AddWater_S(container.GetMaximumWater());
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
