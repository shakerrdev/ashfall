class ASH_HouseMaterials
{
	// Stable order shared by the generated site recipes and houses.json.
	protected static const ref array<string> PREFABS = {
		"{76738431BFF17518}Prefabs/Items/Building/RockSack/ASH_RockSack.et",
		"{74B8AA54313F8DEF}Prefabs/Items/Misc/Firewood/ASH_Firewood.et",
		"{F74AC71E6360CC66}Prefabs/Items/Building/CementBag/ASH_CementBag.et",
		"{6F0B2C9E4A7D1835}Prefabs/Items/Misc/ReinforcingMaterial/ASH_ReinforcingMaterial.et",
		"{9228E0C66BA5EFDF}Prefabs/Items/Building/CinderBlocks/ASH_CinderBlocks.et",
		"{0D124CDBF168F06F}Prefabs/Items/Building/LockBattery/ASH_LockBattery.et",
		"{397AECC7B978CF29}Prefabs/Items/Building/CodeLock/ASH_CodeLock.et"
	};
	protected static const ref array<string> LABELS = {
		"rock sacks", "firewood", "cement", "reinforcing", "block packs", "battery", "code lock"
	};

	protected ref array<int> m_aNeeded = {};
	protected ref array<int> m_aPaid = {};

	bool Load(string recipe, string paid)
	{
		array<string> costs = {};
		array<string> counts = {};
		recipe.Split(",", costs, false);
		if (!paid.IsEmpty())
			paid.Split(",", counts, false);

		if (costs.Count() != PREFABS.Count())
			return false;

		m_aNeeded.Clear();
		m_aPaid.Clear();
		foreach (int i, string cost : costs)
		{
			int target = cost.ToInt();
			if (target < 0 || target.ToString() != cost)
				return false;

			int delivered = 0;
			if (counts.Count() == costs.Count())
				delivered = Math.ClampInt(counts[i].ToInt(), 0, target);

			m_aNeeded.Insert(target);
			m_aPaid.Insert(delivered);
		}

		return true;
	}

	string Save()
	{
		string result;
		foreach (int i, int count : m_aPaid)
		{
			if (i > 0)
				result += ",";

			result += count.ToString();
		}
		return result;
	}

	string Missing()
	{
		string result;
		foreach (int i, int target : m_aNeeded)
		{
			int remaining = target - m_aPaid[i];
			if (remaining <= 0)
				continue;

			if (!result.IsEmpty())
				result += ", ";

			result += string.Format("%1 %2", remaining, LABELS[i]);
		}
		return result;
	}

	int Deliver(SCR_InventoryStorageManagerComponent storage)
	{
		array<IEntity> items = {};
		storage.GetItems(items);
		int added = 0;
		foreach (IEntity item : items)
		{
			if (!item || !item.GetPrefabData())
				continue;

			int index = PREFABS.Find(item.GetPrefabData().GetPrefabName());
			if (index < 0 || m_aPaid[index] >= m_aNeeded[index])
				continue;

			if (!storage.TryDeleteItem(item))
				continue;

			m_aPaid[index] = m_aPaid[index] + 1;
			added++;
		}
		return added;
	}

	static bool HasTools(IEntity user)
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return false;

		bool shovel;
		bool wrench;
		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (!item || !item.GetPrefabData())
				continue;

			ResourceName prefab = item.GetPrefabData().GetPrefabName();
			if (prefab == "{4B000BC3E2F9DD85}Prefabs/Items/Misc/WoodSaw/ASH_WoodSaw.et")
				shovel = true;
			if (prefab == "{33B2DFDCD0EBA3DB}Prefabs/Items/Equipment/Kits/RepairKit_01/RepairKit_01_wrench.et")
				wrench = true;
		}

		return shovel && wrench;
	}
}
