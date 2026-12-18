class ASH_PitchTentAction : ScriptedUserAction
{
	static const ResourceName TENT = "{033115D8E531CFB3}Prefabs/Props/Ashfall/ASH_PitchedTent.et";
	static const ResourceName KIT = "{4006A4C22792AE5D}Prefabs/Items/Building/CampingTent/ASH_CampingTent.et";
	protected static const ResourceName WOOD = "{74B8AA54313F8DEF}Prefabs/Items/Misc/Firewood/ASH_Firewood.et";

	override bool CanBeShownScript(IEntity user)
	{
		return !GetOwner().GetParent();
	}

	protected IEntity FindWood(SCR_InventoryStorageManagerComponent storage)
	{
		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (item && item.GetPrefabData() && item.GetPrefabData().GetPrefabName() == WOOD)
				return item;
		}

		return null;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !pOwnerEntity || !pUserEntity || pOwnerEntity.GetParent())
			return;

		if (vector.Distance(pOwnerEntity.GetOrigin(), pUserEntity.GetOrigin()) > 4)
			return;

		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(pUserEntity);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(pUserEntity.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage || !stats)
			return;

		IEntity wood = FindWood(storage);
		if (!wood || !ASH_HouseMaterials.HasTools(pUserEntity))
		{
			stats.ShowMessage("Camping tent", "Carry a camp shovel, wrench and one firewood.");
			return;
		}

		vector transform[4];
		pUserEntity.GetWorldTransform(transform);
		vector position = transform[3] + transform[2] * 2.5;
		BaseWorld world = pUserEntity.GetWorld();
		position[1] = world.GetSurfaceY(position[0], position[2]);
		string problem = ASH_HouseManagerComponent.CheckSite(world, position, 2);
		if (!problem.IsEmpty() || Math.AbsFloat(position[1] - pUserEntity.GetOrigin()[1]) > 1.5)
		{
			stats.ShowMessage("Camping tent", "Face a flat, dry clearing and try again.");
			return;
		}

		IEntity tent = ASH_WorldUtils.SpawnPrefab(TENT, position, pUserEntity.GetYawPitchRoll()[0]);
		if (!tent)
		{
			stats.ShowMessage("Camping tent", "Could not pitch the tent. Supplies kept.");
			return;
		}

		ASH_CampStorageComponent camp = ASH_CampStorageComponent.Cast(tent.FindComponent(ASH_CampStorageComponent));
		if (!camp || !storage.TryDeleteItem(wood))
		{
			SCR_EntityHelper.DeleteEntityAndChildren(tent);
			stats.ShowMessage("Camping tent", "Could not use the firewood. Tent kept.");
			return;
		}

		camp.TrackStorage();
		SCR_EntityHelper.DeleteEntityAndChildren(pOwnerEntity);
		stats.ShowMessage("Camping tent", "Anyone can sleep here or open the tent. Empty it before packing.");
	}
}

class ASH_TentSleepAction : ScriptedUserAction
{
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !pOwnerEntity || !pUserEntity || vector.Distance(pOwnerEntity.GetOrigin(), pUserEntity.GetOrigin()) > 4)
			return;

		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(pUserEntity);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(pUserEntity);
		if (!stats || !survival)
			return;

		if (!ASH_ServerSettings.GetBool("tentSleepEnabled", true))
		{
			stats.ShowMessage("Camping tent", "Tent sleeping is disabled.");
			return;
		}

		stats.ShowMessage("Sleep", survival.BeginSleep(pOwnerEntity));
	}
}
