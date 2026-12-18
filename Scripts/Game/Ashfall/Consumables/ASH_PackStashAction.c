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
		if (!Replication.IsServer() || !pOwnerEntity || !pUserEntity || !IsEmpty(pOwnerEntity))
			return;

		if (vector.Distance(pOwnerEntity.GetOrigin(), pUserEntity.GetOrigin()) > 4 || !pOwnerEntity.GetPrefabData())
			return;

		ResourceName packed = CRATE_ITEM;
		if (pOwnerEntity.GetPrefabData().GetPrefabName() == ASH_PitchTentAction.TENT)
			packed = ASH_PitchTentAction.KIT;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(pUserEntity.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage || !storage.TrySpawnPrefabToStorage(packed))
		{
			if (!ASH_WorldUtils.SpawnPrefab(packed, pUserEntity.GetOrigin() + Vector(0, 0.3, 0)))
				return;
		}

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(pUserEntity));
		if (stats && packed == CRATE_ITEM)
			stats.SetStashMarker(pOwnerEntity.GetOrigin(), false);

		SCR_EntityHelper.DeleteEntityAndChildren(pOwnerEntity);
	}

	protected static bool IsEmpty(IEntity box)
	{
		BaseInventoryStorageComponent storage = BaseInventoryStorageComponent.Cast(box.FindComponent(BaseInventoryStorageComponent));
		if (!storage)
			return false;

		array<IEntity> items = {};
		storage.GetAll(items);
		return items.IsEmpty();
	}
}
