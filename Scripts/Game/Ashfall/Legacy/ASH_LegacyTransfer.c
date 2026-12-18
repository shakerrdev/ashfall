class ASH_LegacyOperation : ScriptedInventoryOperationCallback
{
	ASH_PlayerRequestsComponent Requests;
	ChimeraCharacter Actor;
	IEntity Anchor;
	IEntity Child;
	int MoveNumber;
	ASH_LegacyGearUI Menu;
	IEntity Item;
	BaseInventoryStorageComponent Destination;
	IEntity Other;
	bool Swapping;
	BaseInventoryStorageComponent Original;

	override protected void OnComplete()
	{
		if (Requests)
			Requests.ASH_Finish(this, true);
	}

	override protected void OnFailed()
	{
		if (Requests)
			Requests.ASH_Finish(this, false);
	}
}

// A null store means loose ground only when the endpoint explicitly says so.
class ASH_LegacyEndpoint
{
	IEntity Actor;
	BaseInventoryStorageComponent Store;
	bool Ground;
	ref array<IEntity> Items = {};

	void Read()
	{
		Items.Clear();
		if (Actor)
			ASH_LegacyStorage.Personal(Actor, Items);
		else if (Store)
			Store.GetAll(Items, false);
	}

	bool Contains(IEntity item)
	{
		if (!item || !Items.Contains(item))
			return false;
		BaseInventoryStorageComponent parent = ASH_Legacy.Parent(item);
		if (Ground)
			return !parent && !item.GetParent();
		if (Actor)
			return parent && ASH_LegacyStorage.PersonalStore(parent, Actor);
		return Store && Store == parent && ASH_LegacyStorage.Accessible(Store);
	}

	IEntity Exchange(IEntity item)
	{
		ASH_LegacyRule rule = ASH_Legacy.Item(item);
		if (!Actor || !rule || (!rule.Weapon() && rule.Kind != "pack"))
			return null;
		foreach (IEntity other : Items)
		{
			ASH_LegacyRule existing = ASH_Legacy.Item(other);
			if (existing && existing.Kind == rule.Kind && other != item)
				return other;
		}
		return null;
	}

	BaseInventoryStorageComponent Resolve(SCR_InventoryStorageManagerComponent manager, IEntity item, bool loose)
	{
		if (Store)
			return Store;
		if (!Actor)
			return null;

		InventoryStorageManagerComponent target = InventoryStorageManagerComponent.Cast(Actor.FindComponent(InventoryStorageManagerComponent));
		if (!target)
			return null;
		array<BaseInventoryStorageComponent> stores = {};
		target.GetStorages(stores);
		ASH_LegacyRule rule = ASH_Legacy.Item(item);
		foreach (BaseInventoryStorageComponent storage : stores)
		{
			if (!storage || !ASH_LegacyStorage.PersonalStore(storage, Actor) || SCR_HandSlotStorageComponent.Cast(storage))
				continue;
			if (rule && rule.Weapon())
			{
				if (!EquipedWeaponStorageComponent.Cast(storage))
					continue;
			}
			else if (rule && (rule.Kind == "pack" || rule.Kind == "clothing"))
			{
				if (!EquipedLoadoutStorageComponent.Cast(storage))
					continue;
			}
			else if (!SCR_UniversalInventoryStorageComponent.Cast(storage) && !SCR_EquipmentStorageComponent.Cast(storage))
				continue;

			if (loose && manager.CanInsertItemInStorage(item, storage))
				return storage;
			if (!loose && manager.CanMoveItemToStorage(item, storage))
				return storage;
		}
		return null;
	}

	bool Move(SCR_InventoryStorageManagerComponent manager, ASH_LegacyEndpoint to, ASH_LegacyOperation op)
	{
		IEntity item = op.Item;
		if (!Replication.IsServer() || !Contains(item) || !manager.IsAnimationReady() || manager.IsInventoryLocked())
			return false;
		op.Original = ASH_Legacy.Parent(item);
		if (op.Original && !ASH_LegacyStorage.Accessible(op.Original))
			return false;
		if (to.Ground)
		{
			if (!op.Original || !manager.CanRemoveItemFromStorage(item, op.Original))
				return false;
			return manager.TryRemoveItemFromStorage(item, op.Original, op);
		}

		IEntity other = to.Exchange(item);
		if (other)
		{
			// Never simulate a swap with two independent drops.
			if (!to.Contains(other))
				return false;
			op.Other = other;
			op.Swapping = true;
			op.Destination = ASH_Legacy.Parent(other);
			if (!op.Destination || !ASH_LegacyStorage.Accessible(op.Destination))
				return false;
			if (Ground)
			{
				// EquipAny uses replace for a loose entity and swap for two occupied stores.
				InventoryStorageSlot target = op.Destination.FindItemSlot(other);
				if (!target || target.GetAttachedEntity() != other || !manager.CanReplaceItem(item, op.Destination, target.GetID()))
					return false;
				return manager.TryReplaceItem(item, op.Destination, target.GetID(), op);
			}
			if (!manager.CanSwapItemStorages(item, other))
				return false;
			if (Store && ASH_Legacy.Slots() && !ASH_LegacyStorage.Fits(Store, ASH_Legacy.Prefab(other), other, item))
				return false;
			return manager.TrySwapItemStorages(item, other, op);
		}

		op.Destination = to.Resolve(manager, item, Ground);
		if (!op.Destination || op.Destination == op.Original || !ASH_LegacyStorage.Accessible(op.Destination))
			return false;
		if (Ground)
			return manager.CanInsertItemInStorage(item, op.Destination) && manager.TryInsertItemInStorage(item, op.Destination, -1, op);
		return manager.CanMoveItemToStorage(item, op.Destination) && manager.TryMoveItemToStorage(item, op.Destination, -1, op);
	}
}
