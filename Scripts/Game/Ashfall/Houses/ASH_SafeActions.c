class ASH_Safe
{
	static const ResourceName KIT = "{9874C246459ADFBD}Prefabs/Items/Building/OldSafe/ASH_OldSafe.et";
	static const ResourceName PLACED = "{6583A49AF5A8E3A6}Prefabs/Props/Ashfall/ASH_BuriedSafe.et";
	static const ResourceName BATTERY = "{0D124CDBF168F06F}Prefabs/Items/Building/LockBattery/ASH_LockBattery.et";
	static const ResourceName SHOVEL = "{4B000BC3E2F9DD85}Prefabs/Items/Misc/WoodSaw/ASH_WoodSaw.et";
	static const int PLACE = 1;
	static const int DIG = 2;
	static const int BURY = 3;
	static const int CHANGE = 4;

	protected static IEntity FindSupply(SCR_InventoryStorageManagerComponent storage, ResourceName prefab)
	{
		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (item && item.GetPrefabData() && item.GetPrefabData().GetPrefabName() == prefab)
				return item;
		}

		return null;
	}

	static string Submit(IEntity target, IEntity user, string code, int operation)
	{
		if (!Replication.IsServer() || !target || !user || target.GetParent() || !target.GetPrefabData())
			return "Safe unavailable.";

		if (vector.Distance(target.GetOrigin(), user.GetOrigin()) > 3 || !ASH_PlayerRequestsComponent.IsValidHouseCode(code))
			return "Stand within three metres and enter 4 to 6 digits.";

		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!character || character.IsInVehicle() || !character.GetCharacterController() || character.GetCharacterController().GetLifeState() != ECharacterLifeState.ALIVE)
			return "Stand beside the safe on foot.";

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(user);
		if (survival && (survival.IsRestrained() || survival.IsSurrendered()))
			return "Your hands must be free.";

		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		int id = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user);
		if (!manager || !manager.IsHouseDataLoaded() || id <= 0)
			return "Storage data is still loading.";

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return "Inventory unavailable.";

		ResourceName prefab = target.GetPrefabData().GetPrefabName();
		if (operation == PLACE && prefab == KIT)
			return PlaceSafe(manager, target, user, storage, id, code);

		if (prefab != PLACED)
			return "Safe unavailable.";

		ASH_HouseLockComponent lock = ASH_HouseLockComponent.FindFor(target);
		if (!lock || !lock.IsSafe() || !lock.HasOwner())
			return "Safe unavailable.";

		if (operation == CHANGE)
		{
			if (lock.IsLocked() || !lock.IsOwner(id))
				return "Only the owner can change an exposed safe's PIN.";

			string previous = lock.GetCode();
			lock.SetCode(code);
			if (!manager.SaveNow())
			{
				lock.SetCode(previous);
				return "Could not save. Previous PIN retained.";
			}

			return "PIN changed. Remember the new PIN.";
		}

		// A repeated submission must never reverse another player's operation.
		if ((operation != DIG && operation != BURY) || lock.IsLocked() != (operation == DIG))
			return "Safe state changed. Try again.";

		if (!FindSupply(storage, SHOVEL))
			return "Carry a camp shovel to dig or bury the safe.";

		if (lock.GetCode() != code)
			return "Wrong PIN.";

		lock.SetLocked(operation == BURY);
		if (!manager.SaveNow())
		{
			lock.SetLocked(operation == DIG);
			return "Could not save. Safe state unchanged.";
		}

		if (operation == BURY)
			return "Safe locked and buried.";

		return "Safe exposed. Anyone can use it until you bury it again.";
	}

	protected static string PlaceSafe(ASH_HouseManagerComponent manager, IEntity kit, IEntity user, SCR_InventoryStorageManagerComponent storage, int id, string code)
	{
		InventoryItemComponent itemComponent = InventoryItemComponent.Cast(kit.FindComponent(InventoryItemComponent));
		if (!itemComponent || itemComponent.GetParentSlot())
			return "Drop the safe on the ground first.";

		string identity = ASH_HouseManagerComponent.GetIdentity(id);
		if (identity.IsEmpty() || manager.OwnsHouse(identity, "Safe"))
			return "You can own one safe.";

		IEntity battery = FindSupply(storage, BATTERY);
		if (!battery || !FindSupply(storage, SHOVEL))
			return "Carry a camp shovel and a lock battery.";

		vector position = kit.GetOrigin();
		BaseWorld world = user.GetWorld();
		float ground = world.GetSurfaceY(position[0], position[2]);
		if (Math.AbsFloat(position[1] - ground) > 0.8)
			return "Drop the safe on the ground first.";

		position[1] = ground;
		string problem = ASH_HouseManagerComponent.CheckSite(world, position, 1.5);
		if (!problem.IsEmpty())
			return problem;

		foreach (ASH_HouseLockComponent existing : manager.GetHouses())
		{
			if (existing && existing.IsSafe() && vector.DistanceSq(existing.GetOwner().GetOrigin(), position) < 9)
				return "Choose another spot at least three metres from other safes.";
		}

		IEntity safe = ASH_WorldUtils.SpawnPrefab(PLACED, position, user.GetYawPitchRoll()[0] + 180);
		ASH_HouseLockComponent lock = ASH_HouseLockComponent.FindFor(safe);
		if (!lock || !lock.IsSafe() || !safe.FindComponent(ASH_HouseStorageComponent))
		{
			if (safe)
				SCR_EntityHelper.DeleteEntityAndChildren(safe);

			return "Could not place safe. Supplies kept.";
		}

		if (!storage.TryDeleteItem(battery))
		{
			SCR_EntityHelper.DeleteEntityAndChildren(safe);
			return "Could not use the battery. Safe kept.";
		}

		lock.Setup(identity, code, null, true);
		manager.Register(lock);
		if (!manager.SaveNow())
		{
			manager.RemoveHouse(lock);
			if (!storage.TrySpawnPrefabToStorage(BATTERY))
				ASH_WorldUtils.SpawnPrefab(BATTERY, user.GetOrigin() + Vector(0, 0.3, 0));

			return "Could not save. Placement cancelled.";
		}

		SCR_EntityHelper.DeleteEntityAndChildren(kit);
		return "Safe buried. Remember its location and PIN. Dig here with a camp shovel.";
	}
}

class ASH_SafePinAction : ASH_HouseAction
{
	override bool HasLocalEffectOnlyScript()
	{
		return true;
	}

	override bool CanBeShownScript(IEntity user)
	{
		return !GetOwner().GetParent();
	}

	override bool GetActionNameScript(out string outName)
	{
		ASH_HouseLockComponent lock = GetLock();
		if (!lock)
			outName = "Set PIN and bury";
		else if (lock.IsLocked())
			outName = "Dig up and unlock safe";
		else
			outName = "Lock and bury safe";

		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (pUserEntity != SCR_PlayerController.GetLocalControlledEntity())
			return;

		ASH_HouseLockComponent lock = GetLock();
		int operation = ASH_Safe.PLACE;
		if (lock && lock.IsLocked())
			operation = ASH_Safe.DIG;
		else if (lock)
			operation = ASH_Safe.BURY;

		ASH_CodeLockMenuUI.OpenFor(pOwnerEntity, false, operation);
	}
}

class ASH_ChangeSafePinAction : ASH_HouseAction
{
	override bool HasLocalEffectOnlyScript()
	{
		return true;
	}

	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		return lock && !lock.IsLocked() && lock.IsOwner(GetPlayerId(user));
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (pUserEntity == SCR_PlayerController.GetLocalControlledEntity())
			ASH_CodeLockMenuUI.OpenFor(pOwnerEntity, true, ASH_Safe.CHANGE);
	}
}

class ASH_SafeOpenAction : ASH_OpenHouseStorageAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = ASH_HouseLockComponent.FindFor(GetOwner());
		return lock && !lock.IsLocked() && super.CanBeShownScript(user);
	}
}
