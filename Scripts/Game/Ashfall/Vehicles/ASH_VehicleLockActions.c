class ASH_VehiclePinAction : ScriptedUserAction
{
	override bool HasLocalEffectOnlyScript()
	{
		return true;
	}

	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter actor = ChimeraCharacter.Cast(user);
		ASH_WreckSalvageComponent wreck = ASH_WreckSalvageComponent.Find(GetOwner());
		return actor && !actor.IsInVehicle() && (!wreck || !wreck.IsWreck()) && ASH_VehicleLockComponent.Find(GetOwner()) != null;
	}

	override bool GetActionNameScript(out string outName)
	{
		ASH_VehicleLockComponent locker = ASH_VehicleLockComponent.Find(GetOwner());
		if (!locker)
			return false;

		int operation = locker.NextOperation();
		if (operation == ASH_VehicleLockComponent.INSTALL)
			outName = "Install vehicle locker";
		else if (operation == ASH_VehicleLockComponent.LOCK)
			outName = "Lock vehicle";
		else
			outName = "Unlock vehicle";

		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		ASH_VehicleLockComponent locker = ASH_VehicleLockComponent.Find(pOwnerEntity);
		if (locker && pUserEntity == SCR_PlayerController.GetLocalControlledEntity())
			ASH_CodeLockMenuUI.OpenFor(pOwnerEntity, false, locker.NextOperation());
	}
}

class ASH_DecodeVehicleAction : ScriptedUserAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_WreckSalvageComponent wreck = ASH_WreckSalvageComponent.Find(GetOwner());
		return (!wreck || !wreck.IsWreck()) && ASH_VehicleLockComponent.Blocks(GetOwner());
	}

	override bool CanBePerformedScript(IEntity user)
	{
		if (!user || !CanBeShownScript(user))
			return false;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return false;

		array<IEntity> items = {};
		storage.GetItems(items);
		if (ASH_VehicleLockComponent.Supply(items, ASH_VehicleLockComponent.DECODER) && ASH_VehicleLockComponent.Supply(items, ASH_Safe.BATTERY))
			return true;

		SetCannotPerformReason("Need a locker decoder and a lock battery");
		return false;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !pUserEntity || pOwnerEntity != GetOwner())
			return;

		ASH_VehicleLockComponent locker = ASH_VehicleLockComponent.Find(pOwnerEntity);
		int id = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(pUserEntity);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(id);
		if (locker && stats)
			stats.ShowMessage("Vehicle locker", locker.Submit(pUserEntity, string.Empty, ASH_VehicleLockComponent.DECODE));
	}
}

// Preserve other restrictions such as spawn protection when the PIN lock is open.
modded class SCR_BaseLockComponent
{
	override bool IsLocked(IEntity user, BaseCompartmentSlot compartmentSlot)
	{
		return ASH_VehicleLockComponent.Blocks(GetOwner()) || super.IsLocked(user, compartmentSlot);
	}

	override LocalizedString GetCannotPerformReason(IEntity user)
	{
		if (ASH_VehicleLockComponent.Blocks(GetOwner()))
			return "Vehicle locked";

		return super.GetCannotPerformReason(user);
	}
}

modded class SCR_GetInUserAction
{
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!ASH_VehicleLockComponent.Blocks(pOwnerEntity))
			super.PerformAction(pOwnerEntity, pUserEntity);
	}
}

modded class SCR_OpenVehicleDoorUserAction
{
	override bool CanBePerformedScript(IEntity user)
	{
		if (ASH_VehicleLockComponent.Blocks(GetOwner()))
		{
			SetCannotPerformReason("Vehicle locked");
			return false;
		}

		return super.CanBePerformedScript(user);
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!ASH_VehicleLockComponent.Blocks(pOwnerEntity))
			super.PerformAction(pOwnerEntity, pUserEntity);
	}
}

#ifndef DISABLE_INVENTORY
modded class SCR_OpenVehicleStorageAction
{
	override bool CanBeShownScript(IEntity user)
	{
		return !ASH_VehicleLockComponent.Blocks(m_Vehicle) && super.CanBeShownScript(user);
	}

	override protected void PerformActionInternal(SCR_InventoryStorageManagerComponent manager, IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!ASH_VehicleLockComponent.Blocks(m_Vehicle))
			super.PerformActionInternal(manager, pOwnerEntity, pUserEntity);
	}
}

modded class SCR_UniversalInventoryStorageComponent
{
	// Override switches are cached. Only opt in the actual vehicle cargo component.
	protected bool ASH_IsVehicleCargo()
	{
		IEntity owner = GetOwner();
		return owner && owner.FindComponent(ASH_VehicleLockComponent) != null;
	}

	protected bool ASH_CargoBlocked()
	{
		return ASH_IsVehicleCargo() && ASH_VehicleLockComponent.Blocks(GetOwner()) && !(Replication.IsServer() && SCR_PersistenceSystem.IsLoadInProgress(0));
	}

	override bool OnOverrideCanStoreItem() { return ASH_Legacy.RegisterChecks() || ASH_IsVehicleCargo() || super.OnOverrideCanStoreItem(); }
	override bool OnOverrideCanStoreResource() { return ASH_Legacy.RegisterChecks() || ASH_IsVehicleCargo() || super.OnOverrideCanStoreResource(); }
	override bool OnOverrideCanReplaceItem() { return ASH_Legacy.RegisterChecks() || ASH_IsVehicleCargo() || super.OnOverrideCanReplaceItem(); }
	override bool OnOverrideCanRemoveItem() { return ASH_Legacy.RegisterChecks() || ASH_IsVehicleCargo() || super.OnOverrideCanRemoveItem(); }

	protected override bool ShouldHideInVicinity()
	{
		return ASH_CargoBlocked() || (ASH_Legacy.Slots() && !ASH_LegacyStorage.Accessible(this)) || super.ShouldHideInVicinity();
	}

	override bool CanStoreItem(IEntity item, int slotID)
	{
		if (ASH_CargoBlocked())
			return false;
		if (ASH_Legacy.Slots() && ASH_LegacyStorage.Managed(this))
			return ASH_LegacyStorage.Restoring() || (item && item != GetOwner() && ASH_LegacyStorage.Fits(this, ASH_Legacy.Prefab(item), item));
		return super.CanStoreItem(item, slotID);
	}

	override bool CanStoreResource(ResourceName resourceName, int slotID)
	{
		if (ASH_CargoBlocked())
			return false;
		if (ASH_Legacy.Slots() && ASH_LegacyStorage.Managed(this))
			return ASH_LegacyStorage.Restoring() || (ASH_LegacyStorage.Fits(this, resourceName));
		return super.CanStoreResource(resourceName, slotID);
	}

	override bool CanReplaceItem(IEntity nextItem, int slotID)
	{
		if (ASH_CargoBlocked())
			return false;
		if (ASH_Legacy.Slots() && ASH_LegacyStorage.Managed(this))
			return ASH_LegacyStorage.Restoring() || (nextItem && slotID >= 0 && slotID < GetSlotsCount() && ASH_LegacyStorage.CanRelease(this, Get(slotID)) && ASH_LegacyStorage.Fits(this, ASH_Legacy.Prefab(nextItem), nextItem, Get(slotID)));
		return super.CanReplaceItem(nextItem, slotID);
	}

	override bool CanRemoveItem(IEntity item)
	{
		if (ASH_Legacy.Slots() && !ASH_LegacyStorage.Restoring() && (!ASH_LegacyStorage.Accessible(this) || !ASH_LegacyStorage.CanRelease(this, item)))
			return false;
		return !ASH_CargoBlocked() && super.CanRemoveItem(item);
	}
}
#endif
