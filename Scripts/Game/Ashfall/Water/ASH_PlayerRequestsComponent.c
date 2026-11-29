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
