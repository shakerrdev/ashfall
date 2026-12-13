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

	[RplProp(onRplName: "ApplyPlow")]
	protected ASH_EPlowType m_ePlow;

	protected IEntity m_Plow;

	static ASH_BuggyPlowComponent FindFor(IEntity entity)
	{
		if (!entity)
			return null;

		return ASH_BuggyPlowComponent.Cast(entity.GetRootParent().FindComponent(ASH_BuggyPlowComponent));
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
	}

	override void OnDelete(IEntity owner)
	{
		RemovePlowEntity();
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

	protected EntitySlotInfo GetSlot()
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return null;

		return slots.GetSlotByName(m_sSlotName);
	}

	protected void RemovePlowEntity()
	{
		if (!m_Plow)
			return;

		EntitySlotInfo slot = GetSlot();
		if (slot && slot.GetAttachedEntity() == m_Plow)
			slot.DetachEntity();

		SCR_EntityHelper.DeleteEntityAndChildren(m_Plow);
		m_Plow = null;
	}

	protected void ApplyPlow()
	{
		RemovePlowEntity();

		ResourceName prefab = PrefabFor(m_ePlow);
		if (prefab.IsEmpty())
			return;

		Resource resource = Resource.Load(prefab);
		EntitySlotInfo slot = GetSlot();
		if (!resource.IsValid() || !slot)
			return;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		GetOwner().GetWorldTransform(params.Transform);
		m_Plow = GetGame().SpawnEntityPrefabLocal(resource, GetOwner().GetWorld(), params);
		if (m_Plow)
			slot.AttachEntity(m_Plow);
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
