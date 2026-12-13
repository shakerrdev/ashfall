class ASH_AttachPlowAction : ScriptedUserAction
{
	[Attribute(ASH_EPlowType.RAM.ToString(), UIWidgets.ComboBox, enums: ParamEnumArray.FromEnum(ASH_EPlowType))]
	protected ASH_EPlowType m_ePlow;

	override bool CanBeShownScript(IEntity user)
	{
		ASH_BuggyPlowComponent plow = ASH_BuggyPlowComponent.FindFor(GetOwner());
		return plow && !plow.HasPlow();
	}

	override bool CanBePerformedScript(IEntity user)
	{
		ASH_BuggyPlowComponent plow = ASH_BuggyPlowComponent.FindFor(GetOwner());
		array<IEntity> found = {};
		if (ASH_BuggyPlowComponent.FindMaterial(user, found) < plow.GetMaterialCost())
		{
			SetCannotPerformReason(string.Format("Needs %1 Reinforcing Material", plow.GetMaterialCost()));
			return false;
		}

		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_BuggyPlowComponent plow = ASH_BuggyPlowComponent.FindFor(pOwnerEntity);
		if (!plow || plow.HasPlow() || !ASH_BuggyPlowComponent.ConsumeMaterial(pUserEntity, plow.GetMaterialCost()))
			return;

		plow.SetPlow_S(m_ePlow);
	}
}

class ASH_RemovePlowAction : ScriptedUserAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_BuggyPlowComponent plow = ASH_BuggyPlowComponent.FindFor(GetOwner());
		return plow && plow.HasPlow();
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_BuggyPlowComponent plow = ASH_BuggyPlowComponent.FindFor(pOwnerEntity);
		if (!plow || !plow.HasPlow())
			return;

		plow.SetPlow_S(ASH_EPlowType.NONE);
		ASH_BuggyPlowComponent.GiveMaterial(pUserEntity, 1);
	}
}
