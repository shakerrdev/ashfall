class ASH_FreshSpawnComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_FreshSpawnComponent : SCR_BaseGameModeComponent
{
	protected static const int APPLY_DELAY_MS = 250;

	[Attribute("1", desc: "Remove everything the spawned character carries except clothing and bags", category: "Fresh spawn")]
	protected bool m_bStripLoadout;

	[Attribute(desc: "Items every fresh spawn gets. Leave empty to use the default bandage, painkillers and flashlight", params: "et", category: "Fresh spawn")]
	protected ref array<ResourceName> m_aStartingItems;

	protected ref array<ResourceName> m_aDefaultItems = {
		"{A81F501D3EF6F38E}Prefabs/Items/Medicine/FieldDressing_01/FieldDressing_US_01.et",
		"{0D9A5DCF89AE7AA9}Prefabs/Items/Medicine/MorphineInjection_01/MorphineInjection_01.et",
		"{575EA58E67448C2A}Prefabs/Items/Equipment/Flashlights/Flashlight_Soviet_01/Flashlight_Soviet_01.et"
	};

	override void OnPlayerSpawnFinalize_S(SCR_SpawnRequestComponent requestComponent, SCR_SpawnHandlerComponent handlerComponent, SCR_SpawnData data, IEntity entity)
	{
		super.OnPlayerSpawnFinalize_S(requestComponent, handlerComponent, data, entity);

		if (!entity)
			return;

		GetGame().GetCallqueue().CallLater(ApplyLoadout, APPLY_DELAY_MS, false, entity);
	}

	protected void ApplyLoadout(IEntity character)
	{
		if (!character)
			return;

		SCR_InventoryStorageManagerComponent storageManager = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storageManager)
			return;

		if (m_bStripLoadout)
			StripLoadout(storageManager);

		array<ResourceName> items = m_aStartingItems;
		if (!items || items.IsEmpty())
			items = m_aDefaultItems;

		foreach (ResourceName item : items)
		{
			if (!item.IsEmpty())
				storageManager.TrySpawnPrefabToStorage(item);
		}
	}

	protected void StripLoadout(SCR_InventoryStorageManagerComponent storageManager)
	{
		array<IEntity> items = {};
		storageManager.GetItems(items);

		foreach (IEntity item : items)
		{
			if (!item || IsWearable(item))
				continue;

			storageManager.TryDeleteItem(item);
		}
	}

	protected bool IsWearable(IEntity item)
	{
		return item.FindComponent(BaseLoadoutClothComponent) != null;
	}
}
