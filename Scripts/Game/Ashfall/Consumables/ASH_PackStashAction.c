class ASH_PackStashAction : ScriptedUserAction
{
	static const ResourceName CRATE_ITEM = "{5C44D8777DE0AB0B}Prefabs/Items/Misc/StashCrate/ASH_StashCrate.et";

	override bool CanBePerformedScript(IEntity user)
	{
		if (!IsEmpty(GetOwner()))
		{
			SetCannotPerformReason("Empty it first");
			return false;
		}

		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !IsEmpty(pOwnerEntity))
			return;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(pUserEntity.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage || !storage.TrySpawnPrefabToStorage(CRATE_ITEM))
			ASH_WorldUtils.SpawnPrefab(CRATE_ITEM, pOwnerEntity.GetOrigin() + Vector(0, 0.3, 0));

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(pUserEntity));
		if (stats)
			stats.SetStashMarker(pOwnerEntity.GetOrigin(), false);

		SCR_EntityHelper.DeleteEntityAndChildren(pOwnerEntity);
	}

	protected static bool IsEmpty(IEntity box)
	{
		BaseInventoryStorageComponent storage = BaseInventoryStorageComponent.Cast(box.FindComponent(BaseInventoryStorageComponent));
		if (!storage)
			return true;

		array<IEntity> items = {};
		storage.GetAll(items);
		return items.IsEmpty();
	}
}
