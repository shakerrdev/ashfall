modded class SCR_VehicleHitZone
{
	override float ComputeEffectiveDamage(notnull BaseDamageContext damageContext, bool isDOT)
	{
		float damage = super.ComputeEffectiveDamage(damageContext, isDOT);
		if (damage <= 0 || damageContext.damageType == EDamageType.TRUE)
			return damage;

		ASH_BuggyPlowComponent plow = ASH_BuggyPlowComponent.FindFor(GetOwner());
		if (!plow)
			return damage;

		if (plow.HasPlates())
		{
			EHitZoneGroup group = GetHitZoneGroup();
			if (group == EVehicleHitZoneGroup.ENGINE || group == EVehicleHitZoneGroup.DRIVE_TRAIN || group == EVehicleHitZoneGroup.FUEL_TANKS)
				damage *= plow.GetEngineDamageScale();
		}

		if (!plow.HasPlow())
			return damage;

		if (SCR_WheelHitZone.Cast(this))
			return damage * plow.GetWheelDamageScale();

		if (damageContext.damageType == EDamageType.COLLISION)
			return damage * plow.GetCollisionDamageScale();

		return damage;
	}
}
