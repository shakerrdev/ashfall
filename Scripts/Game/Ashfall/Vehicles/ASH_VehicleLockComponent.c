class ASH_VehicleLockComponentClass : ScriptComponentClass
{
}

class ASH_VehicleLockComponent : ScriptComponent
{
	static const int INSTALL = 10;
	static const int LOCK = 11;
	static const int UNLOCK = 12;
	static const int DECODE = 13;
	static const ResourceName DECODER = "{FFF6316E0AC2B9C8}Prefabs/Items/Misc/LockerDecoder/ASH_LockerDecoder.et";
	protected static const ResourceName PLIERS = "{03AAD36D680FFDA4}Prefabs/Items/Misc/OldPliers/ASH_OldPliers.et";
	protected static const ResourceName DRIVERS = "{6A336993E13702E9}Prefabs/Items/Misc/ScrewdriverSet/ASH_ScrewdriverSet.et";
	protected static const ResourceName KEYPAD = "{397AECC7B978CF29}Prefabs/Items/Building/CodeLock/ASH_CodeLock.et";

	protected static const ResourceName PIPE = "{C250BFD8FAA5436C}Prefabs/Items/Misc/HydraulicPipe/ASH_HydraulicPipe.et";
	protected static const ResourceName CHIP = "{FA7FF751F9E178E2}Prefabs/Items/Misc/ComputerChip/ASH_ComputerChip.et";

	[Attribute("0")]
	protected bool m_bAircraft;

	// Only the state travels to clients. The PIN stays in the server's vehicle save.
	[RplProp()]
	protected int m_iState;
	protected string m_sPin;
	protected bool m_bBusy;

	static ASH_VehicleLockComponent Find(IEntity entity)
	{
		if (!entity)
			return null;

		return ASH_VehicleLockComponent.Cast(entity.GetRootParent().FindComponent(ASH_VehicleLockComponent));
	}

	static bool Blocks(IEntity entity)
	{
		ASH_VehicleLockComponent locker = Find(entity);
		return locker && locker.IsLocked();
	}

	bool IsLocked()
	{
		return m_iState == 2;
	}

	int NextOperation()
	{
		if (m_iState == 0)
			return INSTALL;

		if (IsLocked())
			return UNLOCK;

		return LOCK;
	}

	string SavedPin()
	{
		return m_sPin;
	}

	bool Restore(string pin, bool locked)
	{
		if (!Replication.IsServer() || !ASH_PlayerRequestsComponent.IsValidHouseCode(pin))
			return false;

		m_sPin = pin;
		m_iState = 1;
		if (locked)
			m_iState = 2;

		Replication.BumpMe();
		return true;
	}

	protected bool SoundParts(DamageManagerComponent damage)
	{
		if (m_bAircraft)
			return AircraftParts(damage);

		HitZone hull = damage.GetHitZoneByName("Hull");
		if (!hull)
			hull = damage.GetDefaultHitZone();

		if (!hull || hull.GetHealthScaled() < 0.35)
			return false;

		array<HitZone> zones = {};
		damage.GetAllHitZonesInHierarchy(zones);
		bool engine;
		bool fuel;
		foreach (HitZone zone : zones)
		{
			if (SCR_EngineHitZone.Cast(zone))
				engine = true;
			else if (SCR_FuelHitZone.Cast(zone))
				fuel = true;
			else
				continue;

			if (zone.GetHealthScaled() < 0.35)
				return false;
		}

		return engine && fuel;
	}

	protected bool AircraftParts(DamageManagerComponent damage)
	{
		// Stock UH-1H and Mi-8 have a gearbox but no separate avionics zone.
		HitZone systems = damage.GetHitZoneByName("Avionics");
		if (!systems)
			systems = damage.GetHitZoneByName("Gearbox_01");

		if (!systems || systems.GetHealthScaled() < 0.48)
			return false;

		array<HitZone> zones = {};
		damage.GetAllHitZonesInHierarchy(zones);
		int rotors;
		bool engine;
		foreach (HitZone zone : zones)
		{
			if (SCR_EngineHitZone.Cast(zone))
				engine = true;
			else if (SCR_RotorHitZone.Cast(zone))
				rotors++;
			else
				continue;

			if (zone.GetHealthScaled() < 0.48)
				return false;
		}

		return engine && rotors >= 2;
	}

	static IEntity Supply(array<IEntity> items, ResourceName resource)
	{
		foreach (IEntity item : items)
		{
			if (item && item.GetPrefabData() && item.GetPrefabData().GetPrefabName() == resource)
				return item;
		}

		return null;
	}

	protected bool Spend(IEntity user, SCR_InventoryStorageManagerComponent storage, array<IEntity> items, array<ResourceName> costs)
	{
		array<IEntity> selected = {};
		foreach (ResourceName cost : costs)
		{
			IEntity part = Supply(items, cost);
			if (!part || selected.Contains(part))
				return false;

			selected.Insert(part);
			items.RemoveItem(part);
		}

		for (int i = 0; i < selected.Count(); i++)
		{
			if (storage.TryDeleteItem(selected[i]))
				continue;

			for (int j = 0; j < i; j++)
			{
				if (!storage.TrySpawnPrefabToStorage(costs[j]))
					ASH_WorldUtils.SpawnPrefab(costs[j], user.GetOrigin());
			}

			return false;
		}

		return true;
	}

	string Submit(IEntity user, string pin, int operation)
	{
		if (!Replication.IsServer() || m_bBusy || SCR_PersistenceSystem.IsLoadInProgress(0))
			return "Vehicle unavailable.";

		IEntity vehicle = GetOwner();
		ChimeraCharacter actor = ChimeraCharacter.Cast(user);
		if (!actor || actor.IsInVehicle() || !actor.GetCharacterController() || actor.GetCharacterController().GetLifeState() != ECharacterLifeState.ALIVE)
			return "Stand beside the vehicle on foot.";

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(actor);
		if (!survival || survival.IsRestrained() || survival.IsSurrendered() || vector.Distance(vehicle.GetOrigin(), actor.GetOrigin()) > 4)
			return "Stand within four metres with your hands free.";

		if (operation == DECODE)
		{
			if (!IsLocked())
				return "Vehicle is not locked.";
		}
		else if (operation != NextOperation() || !ASH_PlayerRequestsComponent.IsValidHouseCode(pin))
			return "Check the lock state and enter 4 to 6 digits.";

		DamageManagerComponent damage = DamageManagerComponent.Cast(vehicle.FindComponent(DamageManagerComponent));
		if (!damage || damage.GetState() == EDamageState.DESTROYED)
			return "Vehicle unavailable.";

		if (operation == LOCK || operation == INSTALL)
		{
			SCR_BaseCompartmentManagerComponent seats = SCR_BaseCompartmentManagerComponent.Cast(vehicle.FindComponent(SCR_BaseCompartmentManagerComponent));
			Physics physics = vehicle.GetPhysics();
			if (!seats || seats.AnyCompartmentsOccupiedOrLocked() || (physics && physics.GetVelocity().Length() > 0.5))
				return "Stop the vehicle and wait for everyone to get out.";
		}

		if (operation == LOCK || operation == UNLOCK)
		{
			if (pin != m_sPin)
				return "Incorrect vehicle PIN.";

			Restore(pin, operation == LOCK);
			if (IsLocked())
				return "Vehicle locked.";

			return "Vehicle unlocked.";
		}

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(actor.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return "Inventory unavailable.";

		array<IEntity> items = {};
		storage.GetItems(items);
		array<ResourceName> costs = {ASH_Safe.BATTERY};
		if (operation == INSTALL)
		{
			if (!SoundParts(damage))
			{
				if (m_bAircraft)
					return "Engines, rotors and avionics or gearbox need at least 48% health.";

				return "Hull, engine and fuel tank must each have at least 35% health.";
			}

			if (!Supply(items, PLIERS) || !Supply(items, DRIVERS))
				return "Carry old pliers and a screwdriver set.";

			costs.Insert(KEYPAD);
			costs.Insert(ASH_CircuitCaches.CIRCUIT);
			if (m_bAircraft)
			{
				costs.Insert(ASH_Safe.BATTERY);
				costs.Insert(ASH_Safe.BATTERY);
				costs.Insert(PIPE);
				costs.Insert(PIPE);
				costs.Insert(PIPE);
				costs.Insert(CHIP);
				costs.Insert(CHIP);
			}
		}
		else if (!Supply(items, DECODER))
			return "Carry a locker decoder and a lock battery.";

		m_bBusy = true;
		if (!Spend(actor, storage, items, costs))
		{
			m_bBusy = false;
			if (operation == INSTALL && m_bAircraft)
				return "Need 3 lock batteries, a code lock, a circuit, 3 hydraulic pipes and 2 computer chips.";

			if (operation == INSTALL)
				return "Need a lock battery, code lock and electrical circuit.";

			return "Need a lock battery.";
		}

		if (operation == INSTALL)
			Restore(pin, true);
		else
			Restore(m_sPin, false);

		m_bBusy = false;
		if (operation == INSTALL)
			return "Locker installed. Vehicle locked.";

		return "Vehicle unlocked. The original PIN still applies.";
	}
}
