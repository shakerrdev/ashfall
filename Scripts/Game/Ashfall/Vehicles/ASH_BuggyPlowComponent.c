enum ASH_EPlowType
{
	NONE,
	RAM,
	DOZER
}

class ASH_BuggyPlowComponentClass : ScriptComponentClass
{
}

class ASH_BuggyPlowComponent : ScriptComponent
{
	static const ResourceName REINFORCING_MATERIAL = "{6F0B2C9E4A7D1835}Prefabs/Items/Misc/ReinforcingMaterial/ASH_ReinforcingMaterial.et";

	[Attribute("1", desc: "Allow buggy plow and plate upgrades")]
	protected bool m_bAllowBuggyUpgrades;

	[Attribute("Plow", desc: "Slot in the SlotManagerComponent the plow is attached to")]
	protected string m_sSlotName;

	[Attribute(desc: "Ram plow part", params: "et")]
	protected ResourceName m_sRamPrefab;

	[Attribute(desc: "Dozer plow part", params: "et")]
	protected ResourceName m_sDozerPrefab;

	[Attribute("2", desc: "Reinforcing material needed to weld a plow on")]
	protected int m_iMaterialCost;

	[Attribute("0.1", desc: "Damage taken by the wheels while a plow is fitted")]
	protected float m_fWheelDamageScale;

	[Attribute("0.5", desc: "Collision damage taken by the rest of the vehicle while a plow is fitted")]
	protected float m_fCollisionDamageScale;

	[Attribute("Plates", desc: "Slot the engine plates are attached to")]
	protected string m_sPlatesSlotName;

	[Attribute(desc: "Engine bay plates part; leave empty when the vehicle can't take plates", params: "et")]
	protected ResourceName m_sPlatesPrefab;

	[Attribute("2", desc: "Reinforcing material needed to weld the engine plates on")]
	protected int m_iPlatesCost;

	[Attribute("0.4", desc: "Damage taken by the engine, drive train and fuel tank while the plates are fitted")]
	protected float m_fEngineDamageScale;

	[RplProp(onRplName: "ApplyPlow")]
	protected ASH_EPlowType m_ePlow;

	[RplProp(onRplName: "ApplyPlates")]
	protected bool m_bPlates;

	protected IEntity m_Plow;
	protected IEntity m_Plates;

	static ASH_BuggyPlowComponent FindFor(IEntity entity)
	{
		if (!entity)
			return null;

		ASH_BuggyPlowComponent component = ASH_BuggyPlowComponent.Cast(entity.GetRootParent().FindComponent(ASH_BuggyPlowComponent));
		if (!component || !component.m_bAllowBuggyUpgrades)
			return null;

		return component;
	}

	ASH_EPlowType GetPlow()
	{
		return m_ePlow;
	}

	bool HasPlow()
	{
		return m_ePlow != ASH_EPlowType.NONE;
	}

	int GetMaterialCost()
	{
		return m_iMaterialCost;
	}

	float GetWheelDamageScale()
	{
		return m_fWheelDamageScale;
	}

	float GetCollisionDamageScale()
	{
		return m_fCollisionDamageScale;
	}

	bool CanTakePlates()
	{
		return !m_sPlatesPrefab.IsEmpty();
	}

	bool HasPlates()
	{
		return m_bPlates;
	}

	int GetPlatesCost()
	{
		return m_iPlatesCost;
	}

	float GetEngineDamageScale()
	{
		return m_fEngineDamageScale;
	}

	void SetPlates_S(bool plates)
	{
		if (!Replication.IsServer() || plates == m_bPlates || !CanTakePlates())
			return;

		m_bPlates = plates;
		Replication.BumpMe();
		ApplyPlates();
	}

	void SetPlow_S(ASH_EPlowType plow)
	{
		if (!Replication.IsServer() || plow == m_ePlow)
			return;

		m_ePlow = plow;
		Replication.BumpMe();
		ApplyPlow();
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	override void EOnInit(IEntity owner)
	{
		ApplyPlow();
		ApplyPlates();
	}

	override void OnDelete(IEntity owner)
	{
		m_Plow = RemovePart(m_sSlotName, m_Plow);
		m_Plates = RemovePart(m_sPlatesSlotName, m_Plates);
		super.OnDelete(owner);
	}

	protected ResourceName PrefabFor(ASH_EPlowType plow)
	{
		switch (plow)
		{
			case ASH_EPlowType.RAM:
				return m_sRamPrefab;
			case ASH_EPlowType.DOZER:
				return m_sDozerPrefab;
		}

		return ResourceName.Empty;
	}

	protected EntitySlotInfo GetSlot(string slotName)
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return null;

		return slots.GetSlotByName(slotName);
	}

	protected IEntity RemovePart(string slotName, IEntity part)
	{
		if (!part)
			return null;

		EntitySlotInfo slot = GetSlot(slotName);
		if (slot && slot.GetAttachedEntity() == part)
			slot.DetachEntity();

		SCR_EntityHelper.DeleteEntityAndChildren(part);
		return null;
	}

	protected IEntity AttachPart(string slotName, ResourceName prefab)
	{
		if (prefab.IsEmpty())
			return null;

		Resource resource = Resource.Load(prefab);
		EntitySlotInfo slot = GetSlot(slotName);
		if (!resource.IsValid() || !slot)
			return null;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		GetOwner().GetWorldTransform(params.Transform);
		IEntity part = GetGame().SpawnEntityPrefabLocal(resource, GetOwner().GetWorld(), params);
		if (part)
			slot.AttachEntity(part);

		return part;
	}

	protected void ApplyPlow()
	{
		m_Plow = RemovePart(m_sSlotName, m_Plow);
		m_Plow = AttachPart(m_sSlotName, PrefabFor(m_ePlow));
	}

	protected void ApplyPlates()
	{
		m_Plates = RemovePart(m_sPlatesSlotName, m_Plates);
		if (m_bPlates)
			m_Plates = AttachPart(m_sPlatesSlotName, m_sPlatesPrefab);
	}

	static int FindMaterial(IEntity user, notnull array<IEntity> found)
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return 0;

		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (!item)
				continue;

			EntityPrefabData data = item.GetPrefabData();
			if (data && data.GetPrefabName() == REINFORCING_MATERIAL)
				found.Insert(item);
		}

		return found.Count();
	}

	static bool ConsumeMaterial(IEntity user, int count)
	{
		array<IEntity> found = {};
		if (FindMaterial(user, found) < count)
			return false;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		for (int i = 0; i < count; i++)
		{
			if (!storage.TryDeleteItem(found[i]))
				return false;
		}

		return true;
	}

	static void GiveMaterial(IEntity user, int count)
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		for (int i = 0; i < count; i++)
		{
			if (!storage || !storage.TrySpawnPrefabToStorage(REINFORCING_MATERIAL))
				ASH_WorldUtils.SpawnPrefab(REINFORCING_MATERIAL, user.GetOrigin() + Vector(0, 0.3, 0));
		}
	}
}
