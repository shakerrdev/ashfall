modded class SCR_CharacterStaminaComponent
{
	protected static const float ASH_WATER_PER_SIP = 0.25;

	override float ApplyHydrationRecovery(float amount)
	{
		if (amount > 0 && Replication.IsServer())
		{
			ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(GetOwner());
			if (survival)
				survival.SetWater(survival.GetWater() + ASH_WATER_PER_SIP);
		}

		return super.ApplyHydrationRecovery(amount);
	}
}
