class ASH_DrinkWaterAction : ScriptedUserAction
{
	override bool CanBeShownScript(IEntity user)
	{
		return ASH_SurvivalComponent.Find(user) != null;
	}

	override bool CanBePerformedScript(IEntity user)
	{
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(user);
		if (!survival)
			return false;

		if (survival.GetWater() >= 0.99)
		{
			SetCannotPerformReason("Not thirsty");
			return false;
		}

		return true;
	}

	override bool HasLocalEffectOnlyScript()
	{
		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		ASH_PlayerRequestsComponent requests = ASH_PlayerRequestsComponent.GetLocal();
		if (requests)
			requests.RequestDrinkFromWell();
	}
}
