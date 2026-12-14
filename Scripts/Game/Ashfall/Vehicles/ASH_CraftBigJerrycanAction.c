class ASH_CraftBigJerrycanAction : ScriptedUserAction
{
	protected static const ResourceName BIG_JERRYCAN = "{B95C77525921B0FD}Prefabs/Items/Fuel/BigJerrycan/ASH_BigJerrycan.et";
	protected static const string SMALL_JERRYCAN = "Jerrycan_01_item.et";

	protected ref array<IEntity> m_aNearby = {};

	override bool CanBeShownScript(IEntity user)
	{
		return ASH_ServerSettings.GetBool("fuelBigJerrycanEnabled", true);
	}

	override bool CanBePerformedScript(IEntity user)
	{
		int needed = ASH_ServerSettings.GetInt("fuelBigJerrycanCans", 4);
		if (CollectCans(user).Count() < needed)
		{
			SetCannotPerformReason(string.Format("Needs %1 jerry cans", needed));
			return false;
		}

		if (!ASH_Restraint.FindItem(user, "ASH_OldRope"))
		{
			SetCannotPerformReason("Needs old rope");
			return false;
		}

		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !CanBePerformedScript(pUserEntity))
			return;

		int needed = ASH_ServerSettings.GetInt("fuelBigJerrycanCans", 4);
		array<IEntity> cans = CollectCans(pUserEntity);
		vector position = pOwnerEntity.GetOrigin();
		float fuel = 0;
		for (int i = 0; i < needed; i++)
		{
			SCR_FuelManagerComponent manager = SCR_FuelManagerComponent.Cast(cans[i].FindComponent(SCR_FuelManagerComponent));
			if (manager)
				fuel += manager.GetTotalFuel();
		}

		if (!ASH_Restraint.ConsumeRope(pUserEntity))
			return;

		for (int i = 0; i < needed; i++)
		{
			RemoveCan(pUserEntity, cans[i]);
		}

		IEntity big = ASH_WorldUtils.SpawnPrefab(BIG_JERRYCAN, position, 0);
		if (!big)
			return;

		SCR_FuelManagerComponent bigFuel = SCR_FuelManagerComponent.Cast(big.FindComponent(SCR_FuelManagerComponent));
		if (bigFuel && bigFuel.GetTotalMaxFuel() > 0)
			bigFuel.SetTotalFuelPercentage(Math.Clamp(fuel / bigFuel.GetTotalMaxFuel(), 0, 1));
	}

	protected array<IEntity> CollectCans(IEntity user)
	{
		array<IEntity> cans = {};
		cans.Insert(GetOwner());

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (storage)
		{
			array<IEntity> items = {};
			storage.GetItems(items);
			foreach (IEntity item : items)
			{
				if (IsSmallCan(item) && !cans.Contains(item))
					cans.Insert(item);
			}
		}

		m_aNearby.Clear();
		GetOwner().GetWorld().QueryEntitiesBySphere(GetOwner().GetOrigin(), 2, OnNearby, null, EQueryEntitiesFlags.DYNAMIC);
		foreach (IEntity item : m_aNearby)
		{
			if (!cans.Contains(item))
				cans.Insert(item);
		}

		return cans;
	}

	protected bool OnNearby(IEntity entity)
	{
		if (IsSmallCan(entity))
			m_aNearby.Insert(entity);

		return true;
	}

	protected static bool IsSmallCan(IEntity item)
	{
		if (!item || !item.GetPrefabData())
			return false;

		string prefab = item.GetPrefabData().GetPrefabName();
		return prefab.EndsWith(SMALL_JERRYCAN);
	}

	protected static void RemoveCan(IEntity user, IEntity can)
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (storage && storage.Contains(can) && storage.TryDeleteItem(can))
			return;

		SCR_EntityHelper.DeleteEntityAndChildren(can);
	}
}
