modded class SCR_CharacterStaminaComponent
{
	protected static const float ASH_WATER_PER_SIP = 0.25;
	protected static const float ASH_MAX_EXTRA_DRAIN = 0.6;

	protected bool m_bAshApplyingPenalty;

	override void OnStaminaDrain(float pDrain)
	{
		super.OnStaminaDrain(pDrain);

		if (pDrain >= 0 || m_bAshApplyingPenalty)
			return;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(GetOwner());
		if (!survival || survival.IsGodMode())
			return;

		float deficit = (1 - Math.Clamp(survival.GetFood(), 0, 1)) * 0.5 + (1 - Math.Clamp(survival.GetWater(), 0, 1)) * 0.5;
		if (survival.GetTemperature() < 34)
			deficit += 0.25;

		float penalty = pDrain * Math.Clamp(deficit, 0, 1) * ASH_MAX_EXTRA_DRAIN;
		if (penalty >= 0)
			return;

		m_bAshApplyingPenalty = true;
		AddStamina(penalty);
		m_bAshApplyingPenalty = false;
	}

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
