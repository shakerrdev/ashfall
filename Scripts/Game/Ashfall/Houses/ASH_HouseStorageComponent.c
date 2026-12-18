class ASH_LimitedStorageComponentClass : SCR_UniversalInventoryStorageComponentClass
{
}

class ASH_LimitedStorageComponent : SCR_UniversalInventoryStorageComponent
{
	bool ASH_Accessible() { return Unlocked(); }

	ASH_LegacyCapacity ASH_Capacity()
	{
		return new ASH_LegacyCapacity(m_iCargoLimit, m_iWeaponLimit, m_iPackLimit);
	}

	[Attribute("500", desc: "General cargo slots")]
	protected int m_iCargoLimit;

	[Attribute("15", desc: "Weapon slots")]
	protected int m_iWeaponLimit;

	[Attribute("5", desc: "Backpack slots")]
	protected int m_iPackLimit;

	protected static const int CARGO = 0;
	protected static const int WEAPON = 1;
	protected static const int PACK = 2;

	// Engine caches the override switches. Check the current lock inside each operation.
	override bool OnOverrideCanStoreItem() { return true; }
	override bool OnOverrideCanStoreResource() { return true; }
	override bool OnOverrideCanReplaceItem() { return true; }
	override bool OnOverrideCanRemoveItem() { return true; }

	protected bool Unlocked()
	{
		return false;
	}

	protected override bool ShouldHideInVicinity()
	{
		return !Unlocked();
	}

	protected bool Restoring()
	{
		return Replication.IsServer() && SCR_PersistenceSystem.IsLoadInProgress(0);
	}

	void TrackStorage()
	{
		if (!Replication.IsServer())
			return;

		PersistenceSystem persistence = PersistenceSystem.GetInstance();
		IEntity container = GetOwner();
		if (!persistence || (!persistence.IsTracked(container) && !persistence.StartTracking(container, false)))
			Print("[Ashfall] Storage inventory is not tracked. Check the mission persistence configuration.", LogLevel.WARNING);
	}

	protected static bool IsPack(ResourceName prefab)
	{
		return prefab.Contains("/Backpacks/") || prefab.Contains("/Backpack_");
	}

	protected static int Category(IEntity item)
	{
		EntityPrefabData data = item.GetPrefabData();
		if (data && IsPack(data.GetPrefabName()))
			return PACK;

		if (item.FindComponent(BaseWeaponComponent))
			return WEAPON;

		return CARGO;
	}

	protected int Limit(int category)
	{
		if (category == PACK)
			return m_iPackLimit;

		if (category == WEAPON)
			return m_iWeaponLimit;

		return m_iCargoLimit;
	}

	// Count direct contents only. Attachments and items inside bags stay with their parent.
	protected bool HasRoom(int category, IEntity replacing = null)
	{
		int remaining = Limit(category);
		array<IEntity> items = {};
		GetAll(items, false);
		foreach (IEntity item : items)
		{
			if (item && item != replacing && Category(item) == category)
				remaining--;

			if (remaining <= 0)
				return false;
		}

		return remaining > 0;
	}

	override bool CanStoreItem(IEntity item, int slotID)
	{
		if (!item || item == GetOwner())
			return false;

		if (!Restoring() && (!Unlocked() || !HasRoom(Category(item))))
			return false;

		return super.CanStoreItem(item, slotID);
	}

	override bool CanStoreResource(ResourceName resourceName, int slotID)
	{
		if (Restoring())
			return super.CanStoreResource(resourceName, slotID);

		if (!Unlocked())
			return false;

		int category = CARGO;
		if (IsPack(resourceName))
			category = PACK;
		else if (SCR_BaseContainerTools.FindComponentSource(Resource.Load(resourceName), BaseWeaponComponent))
			category = WEAPON;

		return HasRoom(category) && super.CanStoreResource(resourceName, slotID);
	}

	override bool CanReplaceItem(IEntity nextItem, int slotID)
	{
		if (!nextItem || nextItem == GetOwner() || slotID < 0 || slotID >= GetSlotsCount())
			return false;

		if (!Restoring() && (!Unlocked() || !HasRoom(Category(nextItem), Get(slotID))))
			return false;

		return super.CanReplaceItem(nextItem, slotID);
	}

	override bool CanRemoveItem(IEntity item)
	{
		return Unlocked() && super.CanRemoveItem(item);
	}
}

class ASH_CampStorageComponentClass : ASH_LimitedStorageComponentClass
{
}

class ASH_CampStorageComponent : ASH_LimitedStorageComponent
{
	protected override bool Unlocked()
	{
		return true;
	}
}

class ASH_HouseStorageComponentClass : ASH_LimitedStorageComponentClass
{
}

class ASH_HouseStorageComponent : ASH_LimitedStorageComponent
{
	protected override bool Unlocked()
	{
		ASH_HouseLockComponent house = ASH_HouseLockComponent.FindFor(GetOwner());
		return house && !house.IsLocked() && house.GetNextStage().IsEmpty();
	}

	string CapacityLabel()
	{
		return string.Format("Open storage (%1 items / %2 weapons / %3 packs)", m_iCargoLimit, m_iWeaponLimit, m_iPackLimit);
	}
}

class ASH_OpenHouseStorageAction : SCR_OpenStorageAction
{
	override bool CanBePerformedScript(IEntity user)
	{
		ASH_HouseLockComponent house = ASH_HouseLockComponent.FindFor(GetOwner());
		if (!house || house.IsLocked())
		{
			SetCannotPerformReason("Unlock the house first");
			return false;
		}

		return super.CanBePerformedScript(user);
	}

	override bool GetActionNameScript(out string outName)
	{
		ASH_HouseStorageComponent storage = ASH_HouseStorageComponent.Cast(GetOwner().FindComponent(ASH_HouseStorageComponent));
		if (!storage)
			return false;

		outName = storage.CapacityLabel();
		return true;
	}
}
