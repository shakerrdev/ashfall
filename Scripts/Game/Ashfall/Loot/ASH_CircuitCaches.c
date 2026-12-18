class ASH_SearchCircuitCacheAction : ScriptedUserAction
{
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		ASH_LootManagerComponent manager = ASH_LootManagerComponent.GetInstance();
		if (manager)
			manager.SearchCache(pOwnerEntity, pUserEntity);
	}
}

// Server session state only. The crate survives searches but never enters ordinary loot cleanup.
class ASH_CircuitCache
{
	IEntity m_Box;
	bool m_bStocked;

	void ASH_CircuitCache(IEntity box)
	{
		m_Box = box;
		m_bStocked = Math.RandomIntInclusive(0, 1) == 1;
	}

	void Take(SCR_InventoryStorageManagerComponent storage, ASH_PlayerStatsComponent stats)
	{
		if (!m_bStocked)
		{
			stats.ShowMessage("Electronics cache", "Empty.");
			return;
		}

		m_bStocked = false;
		if (!storage.TrySpawnPrefabToStorage(ASH_CircuitCaches.CIRCUIT))
		{
			m_bStocked = true;
			stats.ShowMessage("Electronics cache", "Make room in your inventory and try again.");
			return;
		}

		stats.ShowMessage("Electronics cache", "Recovered an electrical circuit.");
	}
}

class ASH_CircuitCaches
{
	static const ResourceName CIRCUIT = "{E553418A61B65CBB}Prefabs/Items/Building/ElectricalCircuit/ASH_ElectricalCircuit.et";
	protected static const ResourceName BOX = "{8C3A5A301E21D746}Prefabs/Props/Ashfall/ASH_CircuitCache.et";
	protected static const ref array<ResourceName> RADIOS = {
		"{73950FBA2D7DB5C5}Prefabs/Items/Equipment/Radios/Radio_ANPRC68.et",
		"{9B6B61BB3FE3DFB0}Prefabs/Items/Equipment/Radios/Radio_ANPRC77.et",
		"{C44F542754C0C46F}Prefabs/Items/Equipment/Radios/Radio_ANPRC77_COK.et",
		"{54C68E438DD34265}Prefabs/Items/Equipment/Radios/Radio_R107M.et",
		"{4181B1C8B5E56392}Prefabs/Items/Equipment/Radios/Radio_R107M_FIA.et",
		"{E1A5D4B878AA8980}Prefabs/Items/Equipment/Radios/Radio_R148.et",
		"{540C08AD5F21A5FA}Prefabs/Items/Equipment/Radios/Radio_R148_FIA.et",
		"{73EFD7591F4134D3}Prefabs/Items/Equipment/Radios/Radio_RF10/Radio_RF10.et"
	};

	protected ref array<ref ASH_CircuitCache> m_aSites = {};

	// Repeatable probes within each sector, independent of the random stock roll.
	void Place()
	{
		BaseWorld world = GetGame().GetWorld();
		vector mins, maxs;
		world.GetBoundBox(mins, maxs);
		for (int sector = 0; sector < 25; sector++)
		{
			int row = sector / 5;
			int column = sector % 5;
			for (int probe = 0; probe < 16; probe++)
			{
				int slot = (sector * 7 + probe * 5) % 16;
				int band = slot / 4;
				float x = mins[0] + (maxs[0] - mins[0]) * (column * 4 + (slot - band * 4) + 0.5) / 20;
				float z = mins[2] + (maxs[2] - mins[2]) * (row * 4 + band + 0.5) / 20;
				vector pos = Vector(x, world.GetSurfaceY(x, z), z);
				if (Near(pos, 220) || !ASH_HouseManagerComponent.CheckSite(world, pos, 1.875).IsEmpty())
					continue;

				IEntity box = ASH_WorldUtils.SpawnPrefab(BOX, pos, slot * 23);
				if (box)
					m_aSites.Insert(new ASH_CircuitCache(box));
				break;
			}
		}

		Print(string.Format("[Ashfall] Placed %1 electronics caches", m_aSites.Count()));
	}

	protected bool Near(vector pos, float radius)
	{
		foreach (ASH_CircuitCache site : m_aSites)
		{
			if (site.m_Box && vector.Distance(pos, site.m_Box.GetOrigin()) <= radius)
				return true;
		}

		return false;
	}

	protected SCR_InventoryStorageManagerComponent LivingStorage(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!character || !character.GetCharacterController() || character.GetCharacterController().GetLifeState() != ECharacterLifeState.ALIVE)
			return null;

		return SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
	}

	void Search(IEntity box, IEntity user)
	{
		if (!box || !user || vector.Distance(user.GetOrigin(), box.GetOrigin()) > 3)
			return;

		SCR_InventoryStorageManagerComponent storage = LivingStorage(user);
		int id = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(id);
		if (!storage || !stats)
			return;

		foreach (ASH_CircuitCache site : m_aSites)
		{
			if (site.m_Box == box)
			{
				site.Take(storage, stats);
				return;
			}
		}
	}

	protected bool HasRadio(SCR_InventoryStorageManagerComponent storage)
	{
		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (item && item.GetPrefabData() && RADIOS.Contains(item.GetPrefabData().GetPrefabName()))
				return true;
		}

		return false;
	}

	void Signal()
	{
		PlayerManager players = GetGame().GetPlayerManager();
		array<int> ids = {};
		players.GetPlayers(ids);
		foreach (int id : ids)
		{
			IEntity user = players.GetPlayerControlledEntity(id);
			if (!user || !Near(user.GetOrigin(), 100))
				continue;

			SCR_InventoryStorageManagerComponent storage = LivingStorage(user);
			if (!storage || !HasRadio(storage))
				continue;

			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(id);
			if (stats)
				stats.SignalCircuitCache();
		}
	}
}
