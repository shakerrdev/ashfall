class ASH_SuvStowGunAction : ScriptedUserAction
{
	[Attribute("1", desc: "Lower the gun and close the hatch; off raises it again")]
	protected bool m_bStow;

	override bool CanBeShownScript(IEntity user)
	{
		ASH_SuvTurretComponent turret = ASH_SuvTurretComponent.FindFor(GetOwner());
		if (!turret || turret.IsStowed() == m_bStow)
			return false;

		return CompartmentAccessComponent.GetVehicleIn(user) == GetOwner().GetRootParent();
	}

	override bool CanBePerformedScript(IEntity user)
	{
		ASH_SuvTurretComponent turret = ASH_SuvTurretComponent.FindFor(GetOwner());
		if (turret.IsMoving())
		{
			SetCannotPerformReason("Hatch is moving");
			return false;
		}

		if (m_bStow && turret.HasGunner())
		{
			SetCannotPerformReason("Gunner has to leave the gun first");
			return false;
		}

		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_SuvTurretComponent turret = ASH_SuvTurretComponent.FindFor(pOwnerEntity);
		if (!turret || turret.IsMoving() || (m_bStow && turret.HasGunner()))
			return;

		turret.SetStowed_S(m_bStow);
	}
}

modded class SCR_GetInUserAction
{
	override bool CanBePerformedScript(IEntity user)
	{
		if (ASH_SuvTurretComponent.BlocksCompartment(GetCompartmentSlot()))
		{
			SetCannotPerformReason("Hatch is closed");
			return false;
		}

		return super.CanBePerformedScript(user);
	}
}

modded class SCR_SwitchSeatAction
{
	override bool CanBePerformedScript(IEntity user)
	{
		if (ASH_SuvTurretComponent.BlocksCompartment(GetCompartmentSlot()))
		{
			SetCannotPerformReason("Hatch is closed");
			return false;
		}

		return super.CanBePerformedScript(user);
	}
}
