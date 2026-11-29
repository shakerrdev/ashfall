[BaseContainerProps()]
class ASH_ConsumableEffect : SCR_ConsumableEffectHealthItems
{
	[Attribute("0", desc: "Food restored, 0-1 where 1 is a full stomach", category: "Ashfall")]
	protected float m_fFood;

	[Attribute("0", desc: "Water restored, 0-1 where 1 is fully hydrated", category: "Ashfall")]
	protected float m_fWater;

	[Attribute("0", desc: "Blood restored on the 12000 blood scale", category: "Ashfall")]
	protected float m_fBlood;

	[Attribute("0", desc: "Body temperature change in degrees Celsius", category: "Ashfall")]
	protected float m_fWarmth;

	[Attribute("0", desc: "Cures infection", category: "Ashfall")]
	protected bool m_bCuresInfection;

	[Attribute("0", desc: "Only allow use when the item would actually help", category: "Ashfall")]
	protected bool m_bOnlyWhenNeeded;

	[Attribute(uiwidget: UIWidgets.SearchComboBox, desc: "Vanilla consumable type, decides the use animation", enums: ParamEnumArray.FromEnum(SCR_EConsumableType), category: "Ashfall")]
	protected SCR_EConsumableType m_eAnimationType;

	override bool CanApplyEffect(notnull IEntity target, notnull IEntity user, out SCR_EConsumableFailReason failReason)
	{
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(target);
		if (!survival)
			return false;

		if (!m_bOnlyWhenNeeded || WouldHelp(survival))
			return true;

		failReason = SCR_EConsumableFailReason.UNDAMAGED;
		return false;
	}

	override bool CanApplyEffectToHZ(notnull IEntity target, notnull IEntity user, ECharacterHitZoneGroup group, out SCR_EConsumableFailReason failReason = SCR_EConsumableFailReason.NONE)
	{
		return CanApplyEffect(target, user, failReason);
	}

	override void ApplyEffect(notnull IEntity target, notnull IEntity user, IEntity item, ItemUseParameters animParams)
	{
		if (!Replication.IsServer())
			return;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(target);
		if (survival)
			survival.ApplyConsumable(m_fFood, m_fWater, m_fBlood, m_fWarmth, m_bCuresInfection);
	}

	protected bool WouldHelp(ASH_SurvivalComponent survival)
	{
		if (m_bCuresInfection && survival.IsInfected())
			return true;

		if (m_fFood > 0 && survival.GetFood() < 1)
			return true;

		if (m_fWater > 0 && survival.GetWater() < 1)
			return true;

		if (m_fBlood > 0 && survival.GetBlood() < ASH_SurvivalComponent.BLOOD_UNITS)
			return true;

		if (m_fWarmth > 0 && survival.GetTemperature() < ASH_SurvivalComponent.TEMPERATURE_START)
			return true;

		return false;
	}

	void ASH_ConsumableEffect()
	{
		m_eConsumableType = m_eAnimationType;
	}
}
