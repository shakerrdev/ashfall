class ASH_BuildHouseAction : ScriptedUserAction
{
	override bool CanBeShownScript(IEntity user)
	{
		return GetEffect() && !GetOwner().GetParent();
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_ConsumableEffect effect = GetEffect();
		ASH_HouseManagerComponent houses = ASH_HouseManagerComponent.GetInstance();
		if (!effect || !houses)
			return;

		vector forward = pOwnerEntity.GetOrigin() - pUserEntity.GetOrigin();
		forward[1] = 0;
		if (forward.LengthSq() < 0.01)
			forward = Vector(0, 0, 1);

		forward.Normalize();
		vector center = pOwnerEntity.GetOrigin() + forward * effect.GetClearRadius();
		if (houses.PlaceHouseAt(pUserEntity, effect.GetHousePrefab(), center, forward, effect.GetClearRadius()))
			SCR_EntityHelper.DeleteEntityAndChildren(pOwnerEntity);
	}

	protected ASH_ConsumableEffect GetEffect()
	{
		SCR_ConsumableItemComponent consumable = SCR_ConsumableItemComponent.Cast(GetOwner().FindComponent(SCR_ConsumableItemComponent));
		if (!consumable)
			return null;

		ASH_ConsumableEffect effect = ASH_ConsumableEffect.Cast(consumable.GetConsumableEffect());
		if (!effect || effect.GetHousePrefab().IsEmpty())
			return null;

		return effect;
	}
}
