class ASH_GiveItemAction : ScriptedUserAction
{
	[Attribute(desc: "Item the user needs to carry", params: "et")]
	protected ResourceName m_sItem;

	[Attribute("0", desc: "Blood given to the target")]
	protected float m_fBlood;

	[Attribute("0", desc: "Cures the target's infection")]
	protected bool m_bCuresInfection;

	override bool CanBeShownScript(IEntity user)
	{
		if (!user || user == GetOwner())
			return false;

		ChimeraCharacter target = ChimeraCharacter.Cast(GetOwner());
		if (!target || !target.GetCharacterController() || target.GetCharacterController().GetLifeState() == ECharacterLifeState.DEAD)
			return false;

		return FindItem(user) != null;
	}

	override bool CanBePerformedScript(IEntity user)
	{
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(GetOwner());
		if (!survival)
			return false;

		if (m_bCuresInfection && survival.IsInfected())
			return true;

		if (m_fBlood > 0 && survival.GetBlood() < ASH_SurvivalComponent.BLOOD_UNITS)
			return true;

		SetCannotPerformReason("Not needed");
		return false;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		IEntity item = FindItem(pUserEntity);
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(pOwnerEntity);
		if (!item || !survival)
			return;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(pUserEntity.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage || !storage.TryDeleteItem(item))
			return;

		survival.ApplyConsumable(0, 0, m_fBlood, 0, m_bCuresInfection);

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(pUserEntity));
		if (stats)
			stats.AddHumanity(ASH_ServerSettings.GetInt("humanityHelpReward", 250));
	}

	protected IEntity FindItem(IEntity user)
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return null;

		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			EntityPrefabData data = item.GetPrefabData();
			if (data && data.GetPrefabName() == m_sItem)
				return item;
		}

		return null;
	}
}
