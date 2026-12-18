// Count direct children once. A weapon's magazine and a stored pack's contents travel with it.
class ASH_LegacyStorage
{
	static bool Reach(ChimeraCharacter actor, IEntity target)
	{
		CharacterVicinityComponent vicinity = CharacterVicinityComponent.Cast(actor.FindComponent(CharacterVicinityComponent));
		if (!vicinity || vector.Distance(actor.GetOrigin(), target.GetOrigin()) > Math.Min(5, vicinity.GetDiscoveryRadius()))
			return false;
		TraceParam ray = new TraceParam();
		ray.Start = actor.GetOrigin() + Vector(0, 1.3, 0);
		ray.End = target.GetOrigin() + Vector(0, 0.1, 0);
		ray.Exclude = actor;
		ray.LayerMask = EPhysicsLayerPresets.Projectile;
		ray.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		if (actor.GetWorld().TraceMove(ray, null) >= 1)
			return true;
		return ray.TraceEnt && ray.TraceEnt.GetRootParent() == target.GetRootParent();
	}

	static bool Loose(ChimeraCharacter actor, IEntity item)
	{
		if (!item || item.GetParent() || ASH_Legacy.Parent(item) || Vehicle.Cast(item) || ChimeraCharacter.Cast(item) || item.FindComponent(ASH_LimitedStorageComponent))
			return false;
		InventoryItemComponent component = InventoryItemComponent.Cast(item.FindComponent(InventoryItemComponent));
		return component && !component.IsLocked() && Reach(actor, item);
	}

	static bool WorldAccess(ChimeraCharacter actor, IEntity anchor)
	{
		if (!anchor || anchor == actor || ASH_Legacy.Parent(anchor) || ASH_VehicleLockComponent.Blocks(anchor) || !Reach(actor, anchor))
			return false;
		ChimeraCharacter body = ChimeraCharacter.Cast(anchor);
		if (body)
			return !body.IsInVehicle() && body.GetCharacterController().GetLifeState() == ECharacterLifeState.DEAD;
		ASH_LimitedStorageComponent limited = ASH_LimitedStorageComponent.Cast(anchor.FindComponent(ASH_LimitedStorageComponent));
		if (limited)
			return limited.ASH_Accessible();
		if (IsPack(anchor))
			return Loose(actor, anchor);
		if (!Vehicle.Cast(anchor))
			return false;
		ActionsManagerComponent actions = ActionsManagerComponent.Cast(anchor.FindComponent(ActionsManagerComponent));
		if (!actions)
			return false;
		array<BaseUserAction> list = {};
		actions.GetActionsList(list);
		foreach (BaseUserAction action : list)
		{
			if (SCR_OpenVehicleStorageAction.Cast(action) && action.CanBeShown(actor))
				return true;
		}
		return false;
	}

	static bool Restoring()
	{
		return Replication.IsServer() && SCR_PersistenceSystem.IsLoadInProgress(0);
	}

	static bool IsPack(IEntity entity)
	{
		ASH_LegacyRule rule = ASH_Legacy.Item(entity);
		return (rule && rule.Kind == "pack") || ASH_Legacy.Prefab(entity).Contains("/Backpacks/");
	}

	static bool IsCargo(BaseInventoryStorageComponent storage)
	{
		return storage && (ASH_LimitedStorageComponent.Cast(storage) || Vehicle.Cast(storage.GetOwner()));
	}

	static bool Accessible(BaseInventoryStorageComponent storage)
	{
		// Follow inventory ancestry rather than transform parents (a seated player is not cargo).
		for (int depth = 0; storage && depth < 16; depth++)
		{
			IEntity owner = storage.GetOwner();
			if (!owner || (Vehicle.Cast(owner) && ASH_VehicleLockComponent.Blocks(owner)))
				return false;

			ASH_LimitedStorageComponent limited = ASH_LimitedStorageComponent.Cast(storage);
			if (limited && !limited.ASH_Accessible())
				return false;

			BaseInventoryStorageComponent parent = ASH_Legacy.Parent(owner);
			if (IsPack(owner) && parent && !EquipedLoadoutStorageComponent.Cast(parent))
			{
				if (!IsCargo(parent) || !ASH_Legacy.Settings().OpenCargoPacks)
					return false;
			}
			storage = parent;
		}
		return !storage;
	}

	static IEntity Character(BaseInventoryStorageComponent storage)
	{
		InventoryStorageManagerComponent manager = storage.GetHierarchyManager();
		if (manager)
			return ChimeraCharacter.Cast(manager.GetOwner());
		return null;
	}

	static bool Managed(BaseInventoryStorageComponent storage)
	{
		return IsCargo(storage) || IsPack(storage.GetOwner()) || Character(storage) != null;
	}

	static ASH_LegacyCapacity Limits(BaseInventoryStorageComponent storage)
	{
		IEntity owner = storage.GetOwner();
		ASH_LimitedStorageComponent limited = ASH_LimitedStorageComponent.Cast(storage);
		if (limited)
			return limited.ASH_Capacity();

		if (Vehicle.Cast(owner))
		{
			ASH_LegacyCapacity specific = ASH_Legacy.Profile(ASH_Legacy.Key(ASH_Legacy.Prefab(owner)));
			if (specific)
				return specific;

			ASH_LegacySettings cfg = ASH_Legacy.Settings();
			return new ASH_LegacyCapacity(cfg.VehicleSlots, cfg.VehicleWeapons, cfg.VehiclePacks);
		}

		ASH_LegacyRule rule = ASH_Legacy.Item(owner);
		if (rule && rule.Kind == "pack")
			return ASH_Legacy.Profile(rule.Profile);
		return null;
	}

	static bool PersonalStore(BaseInventoryStorageComponent store, IEntity actor)
	{
		for (int depth = 0; depth < 16 && store; depth++)
		{
			if (store.GetOwner() == actor)
				return true;
			if (IsPack(store.GetOwner()) || IsCargo(store))
				return false;
			store = ASH_Legacy.Parent(store.GetOwner());
		}
		return false;
	}

	static void Personal(IEntity actor, array<IEntity> result)
	{
		InventoryStorageManagerComponent manager = InventoryStorageManagerComponent.Cast(actor.FindComponent(InventoryStorageManagerComponent));
		if (!manager)
			return;
		array<BaseInventoryStorageComponent> stores = {};
		manager.GetStorages(stores);
		foreach (BaseInventoryStorageComponent store : stores)
		{
			if (!store || IsPack(store.GetOwner()) || !PersonalStore(store, actor))
				continue;
			if (store.GetOwner() != actor && !SCR_UniversalInventoryStorageComponent.Cast(store))
				continue;

			array<IEntity> children = {};
			store.GetAll(children, false);
			foreach (IEntity child : children)
			{
				if (child && !result.Contains(child) && ASH_Legacy.Parent(child) == store)
					result.Insert(child);
			}
		}
	}

	static int PersonalLimit(string kind)
	{
		ASH_LegacySettings cfg = ASH_Legacy.Settings();
		switch (kind)
		{
			case "upper": return cfg.Upper;
			case "lower": return cfg.Lower;
			case "tool": return cfg.Belt;
			case "clothing": return 0;
		}
		return 1;
	}

	static int Cost(ASH_LegacyRule rule)
	{
		if (rule.Kind == "upper" || rule.Kind == "lower")
			return rule.Cost;
		return 1;
	}

	// The first unit of each supported treatment uses a kit cell. Extras stay in upper pockets.
	static bool Medical(array<IEntity> items, array<IEntity> reserved, IEntity moving = null, IEntity replaced = null)
	{
		bool kit;
		array<string> used = {};
		foreach (IEntity entity : items)
		{
			if (!entity || entity == moving || entity == replaced)
				continue;
			ASH_LegacyRule rule = ASH_Legacy.Item(entity);
			if (!rule)
				continue;
			if (rule.Kind == "medical")
				kit = true;
			if (rule.Profile.StartsWith("med-") && used.Count() < 6 && !used.Contains(rule.Profile))
			{
				used.Insert(rule.Profile);
				reserved.Insert(entity);
			}
		}
		if (!kit)
			reserved.Clear();
		return kit;
	}

	static bool CanRelease(BaseInventoryStorageComponent store, IEntity item)
	{
		ASH_LegacyRule rule = ASH_Legacy.Item(item);
		if (!rule || rule.Kind != "medical")
			return true;
		IEntity actor = Character(store);
		if (!actor || !PersonalStore(store, actor))
			return true;
		array<IEntity> items = {};
		Personal(actor, items);
		int upper;
		foreach (IEntity child : items)
		{
			ASH_LegacyRule other = ASH_Legacy.Item(child);
			if (other && other.Kind == "upper")
				upper += other.Cost;
		}
		return upper <= PersonalLimit("upper");
	}

	static bool FitsPersonal(IEntity actor, ASH_LegacyRule incoming, IEntity moving, IEntity replaced)
	{
		array<IEntity> items = {};
		Personal(actor, items);
		array<IEntity> reserved = {};
		bool kit = Medical(items, reserved, moving, replaced);
		int cost = Cost(incoming);
		if (kit && incoming.Profile.StartsWith("med-") && reserved.Count() < 6)
		{
			cost = 0;
			foreach (IEntity treatment : reserved)
			{
				if (ASH_Legacy.Item(treatment).Profile == incoming.Profile)
					cost = Cost(incoming);
			}
		}

		int remaining = PersonalLimit(incoming.Kind) - cost;
		foreach (IEntity child : items)
		{
			if (child == moving || child == replaced || reserved.Contains(child))
				continue;
			ASH_LegacyRule other = ASH_Legacy.Item(child);
			if (!other)
			{
				if (SCR_UniversalInventoryStorageComponent.Cast(ASH_Legacy.Parent(child)))
					return false;
				continue;
			}
			if (other.Kind != incoming.Kind)
				continue;
			if (other.Kind == "tool" && other.Label == incoming.Label)
				return false;
			remaining -= Cost(other);
		}
		return remaining >= 0;
	}

	static bool Fits(BaseInventoryStorageComponent store, ResourceName prefab, IEntity moving = null, IEntity replaced = null)
	{
		ASH_LegacyRule incoming = ASH_Legacy.Rule(prefab);
		if (!incoming || !Accessible(store))
			return false;
		BaseInventoryStorageComponent node = store;
		while (node)
		{
			if (node.GetOwner() == moving)
				return false;
			node = ASH_Legacy.Parent(node.GetOwner());
		}

		// A full jacket is another cargo store. Do not let it conceal nested bags or bypass pocket costs.
		if (moving && incoming.Kind == "clothing")
		{
			SCR_UniversalInventoryStorageComponent contents = SCR_UniversalInventoryStorageComponent.Cast(moving.FindComponent(SCR_UniversalInventoryStorageComponent));
			array<IEntity> cargo = {};
			if (contents && contents.GetAll(cargo, false) > 0)
				return false;
		}

		bool bag = IsPack(store.GetOwner());
		if (!bag && !IsCargo(store))
		{
			IEntity actor = Character(store);
			if (!actor || !PersonalStore(store, actor) || incoming.Kind == "pack" || incoming.Weapon())
				return false;
			return FitsPersonal(actor, incoming, moving, replaced);
		}

		ASH_LegacyCapacity limit = Limits(store);
		if (!limit || (bag && incoming.Kind == "pack"))
			return false;

		int cells, weapons, packs;
		array<IEntity> items = {};
		store.GetAll(items, false);
		for (int n = -1; n < items.Count(); n++)
		{
			ASH_LegacyRule rule = incoming;
			if (n >= 0)
			{
				IEntity item = items[n];
				if (!item || item == moving || item == replaced)
					continue;
				rule = ASH_Legacy.Item(item);
				if (!rule)
					return false;
			}
			if (rule.Kind == "pack")
				packs++;
			else if (rule.Weapon())
			{
				weapons++;
				if (bag)
					cells += rule.Cost;
			}
			else
				cells += rule.Cost;
		}
		return cells <= limit.Cells && weapons <= limit.Weapons && packs <= limit.Packs;
	}
}

modded class EquipedWeaponStorageComponent
{
	override bool OnOverrideCanStoreItem() { return ASH_Legacy.RegisterChecks() || super.OnOverrideCanStoreItem(); }
	override bool OnOverrideCanStoreResource() { return ASH_Legacy.RegisterChecks() || super.OnOverrideCanStoreResource(); }
	override bool OnOverrideCanReplaceItem() { return ASH_Legacy.RegisterChecks() || super.OnOverrideCanReplaceItem(); }

	protected bool ASH_WeaponFits(ResourceName prefab, IEntity item, int slot = -1)
	{
		if (!ASH_Legacy.Slots() || ASH_LegacyStorage.Restoring())
			return true;
		ASH_LegacyRule rule = ASH_Legacy.Rule(prefab);
		if (!rule)
			return false;
		if (!rule.Weapon())
			return rule.Kind == "upper" && ASH_LegacyStorage.FitsPersonal(GetOwner(), rule, item, null);

		IEntity replaced;
		if (slot >= 0 && slot < GetSlotsCount())
			replaced = Get(slot);
		return ASH_LegacyStorage.FitsPersonal(GetOwner(), rule, item, replaced);
	}

	override bool CanStoreItem(IEntity item, int slotID)
	{
		return super.CanStoreItem(item, slotID) && ASH_WeaponFits(ASH_Legacy.Prefab(item), item);
	}

	override bool CanStoreResource(ResourceName resourceName, int slotID)
	{
		return super.CanStoreResource(resourceName, slotID) && ASH_WeaponFits(resourceName, null);
	}

	override bool CanReplaceItem(IEntity nextItem, int slotID)
	{
		return super.CanReplaceItem(nextItem, slotID) && ASH_WeaponFits(ASH_Legacy.Prefab(nextItem), nextItem, slotID);
	}
}


// The shipped filtered class returns true early if it has no configured types.
modded class SCR_FilteredInventoryStorageComponent
{
	override bool CanStoreItem(IEntity item, int slotID)
	{
		if (ASH_Legacy.GuardStorage() && !ASH_LegacyStorage.Restoring() && !ASH_LegacyStorage.Accessible(this))
			return false;
		if (ASH_Legacy.Slots() && ASH_LegacyStorage.Managed(this) && !ASH_LegacyStorage.Restoring() && !ASH_LegacyStorage.Fits(this, ASH_Legacy.Prefab(item), item))
			return false;
		return super.CanStoreItem(item, slotID);
	}

	override bool CanStoreResource(ResourceName resourceName, int slotID)
	{
		if (ASH_Legacy.GuardStorage() && !ASH_LegacyStorage.Restoring() && !ASH_LegacyStorage.Accessible(this))
			return false;
		if (ASH_Legacy.Slots() && ASH_LegacyStorage.Managed(this) && !ASH_LegacyStorage.Restoring() && !ASH_LegacyStorage.Fits(this, resourceName))
			return false;
		return super.CanStoreResource(resourceName, slotID);
	}
}

modded class SCR_HandSlotStorageComponent
{
	override bool CanStoreItem(IEntity item, int slotID)
	{
		if (!super.CanStoreItem(item, slotID))
			return false;
		if (!ASH_Legacy.Slots() || ASH_LegacyStorage.Restoring())
			return true;
		ASH_LegacyRule rule = ASH_Legacy.Item(item);
		return rule && ASH_LegacyStorage.FitsPersonal(GetOwner(), rule, item, null);
	}

	override bool CanStoreResource(ResourceName resourceName, int slotID)
	{
		if (!super.CanStoreResource(resourceName, slotID))
			return false;
		if (!ASH_Legacy.Slots() || ASH_LegacyStorage.Restoring())
			return true;
		ASH_LegacyRule rule = ASH_Legacy.Rule(resourceName);
		return rule && ASH_LegacyStorage.FitsPersonal(GetOwner(), rule, null, null);
	}
}

// A carried pack has its own ledger. Other clothes must be emptied before equipping
// if they contain loose items that would otherwise enter without an admission check.
modded class SCR_CharacterInventoryStorageComponent
{
	override bool OnOverrideCanStoreItem() { return ASH_Legacy.RegisterChecks() || super.OnOverrideCanStoreItem(); }
	override bool OnOverrideCanReplaceItem() { return ASH_Legacy.RegisterChecks() || super.OnOverrideCanReplaceItem(); }

	protected bool ASH_AdmitLoadout(IEntity item)
	{
		if (!item || !ASH_Legacy.Slots() || ASH_LegacyStorage.Restoring() || ASH_LegacyStorage.IsPack(item))
			return true;
		SCR_UniversalInventoryStorageComponent contents = SCR_UniversalInventoryStorageComponent.Cast(item.FindComponent(SCR_UniversalInventoryStorageComponent));
		if (!contents)
			return true;
		array<IEntity> clothing = {};
		return contents.GetAll(clothing, false) == 0;
	}

	override bool CanStoreItem(IEntity item, int slotID)
	{
		return ASH_AdmitLoadout(item) && super.CanStoreItem(item, slotID);
	}

	override bool CanReplaceItem(IEntity nextItem, int slotID)
	{
		return ASH_AdmitLoadout(nextItem) && super.CanReplaceItem(nextItem, slotID);
	}
}

// The stock menu can still be active with slot enforcement alone. Do not populate
// inaccessible pages, including a pack below a newly locked vehicle or house.
#ifndef DISABLE_INVENTORY
modded class SCR_InventoryStorageBaseUI
{
	override void Traverse(BaseInventoryStorageComponent storage)
	{
		if (ASH_Legacy.GuardStorage() && (!storage || !ASH_LegacyStorage.Accessible(storage)))
			return;
		super.Traverse(storage);
	}

	override void GetAllItems(out notnull array<IEntity> pItemsInStorage, BaseInventoryStorageComponent pStorage = null)
	{
		BaseInventoryStorageComponent source = pStorage;
		if (!source)
			source = GetStorage();
		if (ASH_Legacy.GuardStorage() && source && !ASH_LegacyStorage.Accessible(source))
		{
			pItemsInStorage.Clear();
			return;
		}
		super.GetAllItems(pItemsInStorage, pStorage);
	}

	bool ASH_PageBlocked()
	{
		BaseInventoryStorageComponent root = GetStorage();
		BaseInventoryStorageComponent page = GetCurrentNavigationStorage();
		return (root && !ASH_LegacyStorage.Accessible(root)) || (page && page != root && !ASH_LegacyStorage.Accessible(page));
	}
}

modded class SCR_InventoryMenuUI
{
	override void OpenStorageAsContainer(BaseInventoryStorageComponent storage, bool showVicinity = true, bool hideCloseButton = false)
	{
		if (ASH_Legacy.GuardStorage() && (!storage || !ASH_LegacyStorage.Accessible(storage)))
			return;
		super.OpenStorageAsContainer(storage, showVicinity, hideCloseButton);
	}

	// Close the whole menu on revocation so inspection, hover and drag state also end.
	protected bool ASH_LostAccess()
	{
		if (m_pStorageLootUI && m_pStorageLootUI.ASH_PageBlocked())
			return true;
		foreach (SCR_InventoryOpenedStorageUI view : m_aOpenedStoragesUI)
		{
			if (view && (!view.GetStorage() || view.ASH_PageBlocked()))
				return true;
		}
		return false;
	}

	override void OnMenuUpdate(float tDelta)
	{
		if (ASH_Legacy.GuardStorage() && ASH_LostAccess())
		{
			Action_CloseInventory();
			return;
		}
		super.OnMenuUpdate(tDelta);
	}
}
#endif
