class ASH_WreckSalvageComponentClass : ScriptComponentClass
{
}

class ASH_WreckSalvageComponent : ScriptComponent
{
	static const ResourceName WRENCH = "{33B2DFDCD0EBA3DB}Prefabs/Items/Equipment/Kits/RepairKit_01/RepairKit_01_wrench.et";
	protected static const ResourceName METAL = "{6F0B2C9E4A7D1835}Prefabs/Items/Misc/ReinforcingMaterial/ASH_ReinforcingMaterial.et";
	protected static const ResourceName PIPE = "{C250BFD8FAA5436C}Prefabs/Items/Misc/HydraulicPipe/ASH_HydraulicPipe.et";

	[Attribute("0")]
	protected bool m_bAircraft;

	[Attribute("0")]
	protected bool m_bCrashSite;

	[RplProp()]
	protected bool m_bStripped;

	static ASH_WreckSalvageComponent Find(IEntity owner)
	{
		if (!owner)
			return null;

		return ASH_WreckSalvageComponent.Cast(owner.FindComponent(ASH_WreckSalvageComponent));
	}

	bool IsStripped()
	{
		return m_bStripped;
	}

	void RestoreStripped()
	{
		m_bStripped = true;
		Replication.BumpMe();
	}

	bool IsWreck()
	{
		if (m_bCrashSite)
			return true;

		DamageManagerComponent damage = DamageManagerComponent.Cast(GetOwner().FindComponent(DamageManagerComponent));
		return damage && damage.GetState() == EDamageState.DESTROYED;
	}

	bool HasWrench(SCR_InventoryStorageManagerComponent storage)
	{
		if (!storage)
			return false;

		array<IEntity> items = {};
		storage.GetItems(items);
		return ASH_VehicleLockComponent.Supply(items, WRENCH) != null;
	}

	string Recover(IEntity user)
	{
		if (!Replication.IsServer() || SCR_PersistenceSystem.IsLoadInProgress(0) || m_bStripped || !IsWreck())
			return "No usable parts remain.";

		ChimeraCharacter actor = ChimeraCharacter.Cast(user);
		if (!actor || actor.IsInVehicle() || !actor.GetCharacterController() || actor.GetCharacterController().GetLifeState() != ECharacterLifeState.ALIVE)
			return "Stand beside the wreck on foot.";

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(actor);
		if (!survival || survival.IsRestrained() || survival.IsSurrendered() || vector.Distance(actor.GetOrigin(), GetOwner().GetOrigin()) > 4)
			return "Stand within four metres with your hands free.";

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(actor.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!HasWrench(storage))
			return "Carry a wrench.";

		ResourceName part = METAL;
		if (m_bAircraft)
			part = PIPE;

		// Reserve before dispatch so a simultaneous completion cannot claim the same part.
		m_bStripped = true;
		if (!storage.TrySpawnPrefabToStorage(part))
		{
			m_bStripped = false;
			return "Make room in your inventory and try again.";
		}

		Replication.BumpMe();
		if (m_bAircraft)
			return "Recovered one hydraulic pipe.";

		return "Recovered one reinforcing material.";
	}
}

class ASH_StripWreckAction : ScriptedUserAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_WreckSalvageComponent wreck = ASH_WreckSalvageComponent.Find(GetOwner());
		return wreck && !wreck.IsStripped() && wreck.IsWreck();
	}

	override bool CanBePerformedScript(IEntity user)
	{
		ASH_WreckSalvageComponent wreck = ASH_WreckSalvageComponent.Find(GetOwner());
		if (!user || !wreck || wreck.IsStripped() || !wreck.IsWreck())
			return false;

		if (wreck.HasWrench(SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent))))
			return true;

		SetCannotPerformReason("Carry a wrench");
		return false;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !pUserEntity || pOwnerEntity != GetOwner())
			return;

		ASH_WreckSalvageComponent wreck = ASH_WreckSalvageComponent.Find(pOwnerEntity);
		int id = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(pUserEntity);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(id);
		if (wreck && stats)
			stats.ShowMessage("Wreck salvage", wreck.Recover(pUserEntity));
	}
}
