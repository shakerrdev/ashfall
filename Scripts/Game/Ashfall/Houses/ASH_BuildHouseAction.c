class ASH_BuildHouseAction : ScriptedUserAction
{
	override bool CanBeShownScript(IEntity user)
	{
		return GetEffect() && !GetOwner().GetParent();
	}

	override bool HasLocalEffectOnlyScript()
	{
		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (pUserEntity != SCR_PlayerController.GetLocalControlledEntity())
			return;

		ASH_ConsumableEffect effect = GetEffect();
		EntityPrefabData data = pOwnerEntity.GetPrefabData();
		if (effect && data)
			ASH_HousePlacement.Start(data.GetPrefabName(), effect.GetPreviewPrefab(), effect.GetClearRadius());
	}

	protected ASH_ConsumableEffect GetEffect()
	{
		return ASH_ConsumableEffect.FromItem(GetOwner());
	}
}
