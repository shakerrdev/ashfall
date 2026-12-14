class ASH_Water
{
	protected static ref map<RplId, bool> s_mBoiled = new map<RplId, bool>();

	static bool IsBoilingRequired()
	{
		return ASH_ServerSettings.GetBool("waterBoilingRequired", true);
	}

	static bool IsBoiled(IEntity item)
	{
		if (!item)
			return true;

		bool boiled;
		if (s_mBoiled.Find(Replication.FindItemId(item), boiled))
			return boiled;

		return ASH_ServerSettings.GetBool("waterFoundCanteensAreSafe", true);
	}

	static void SetBoiled(IEntity item, bool boiled)
	{
		if (!item)
			return;

		RplId id = Replication.FindItemId(item);
		if (id == RplId.Invalid())
			return;

		s_mBoiled.Set(id, boiled);
	}

	static bool IsContainer(IEntity item)
	{
		if (!item)
			return false;

		return item.FindComponent(SCR_WaterContainerComponent) != null;
	}

	static int BoilAll(IEntity character)
	{
		int boiled = 0;
		array<IEntity> items = {};
		GetContainers(character, items);
		foreach (IEntity item : items)
		{
			SCR_WaterContainerComponent container = SCR_WaterContainerComponent.Cast(item.FindComponent(SCR_WaterContainerComponent));
			if (!container || container.IsEmpty() || IsBoiled(item))
				continue;

			SetBoiled(item, true);
			boiled++;
		}

		return boiled;
	}

	static bool HasUnboiled(IEntity character)
	{
		array<IEntity> items = {};
		GetContainers(character, items);
		foreach (IEntity item : items)
		{
			SCR_WaterContainerComponent container = SCR_WaterContainerComponent.Cast(item.FindComponent(SCR_WaterContainerComponent));
			if (container && !container.IsEmpty() && !IsBoiled(item))
				return true;
		}

		return false;
	}

	static void GetContainers(IEntity character, notnull array<IEntity> containers)
	{
		if (!character)
			return;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return;

		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (IsContainer(item))
				containers.Insert(item);
		}
	}
}
