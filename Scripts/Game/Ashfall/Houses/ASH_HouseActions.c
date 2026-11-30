class ASH_HouseAction : ScriptedUserAction
{
	protected ASH_HouseLockComponent GetLock()
	{
		return ASH_HouseLockComponent.FindFor(GetOwner());
	}

	protected static int GetPlayerId(IEntity user)
	{
		return GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user);
	}

	protected static void Tell(IEntity user, string title, string text)
	{
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(GetPlayerId(user));
		if (stats)
			stats.ShowMessage(title, text);
	}
}

class ASH_EnterCodeAction : ASH_HouseAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		return lock && !lock.IsAllowed(GetPlayerId(user));
	}

	override bool HasLocalEffectOnlyScript()
	{
		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (pUserEntity != SCR_PlayerController.GetLocalControlledEntity())
			return;

		ASH_CodeLockMenuUI.OpenFor(pOwnerEntity, false);
	}
}

class ASH_ChangeCodeAction : ASH_HouseAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		return lock && lock.IsOwner(GetPlayerId(user));
	}

	override bool HasLocalEffectOnlyScript()
	{
		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (pUserEntity != SCR_PlayerController.GetLocalControlledEntity())
			return;

		ASH_CodeLockMenuUI.OpenFor(pOwnerEntity, true);
	}
}

class ASH_ToggleLockAction : ASH_HouseAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		return lock && lock.IsAllowed(GetPlayerId(user));
	}

	override bool GetActionNameScript(out string outName)
	{
		ASH_HouseLockComponent lock = GetLock();
		if (lock && lock.IsLocked())
			outName = "Unlock doors";
		else
			outName = "Lock doors";

		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_HouseLockComponent lock = GetLock();
		if (!lock || !lock.IsAllowed(GetPlayerId(pUserEntity)))
			return;

		lock.SetLocked(!lock.IsLocked());
		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (manager)
			manager.Save();
	}
}

class ASH_ShowCodeAction : ASH_HouseAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		return lock && lock.IsOwner(GetPlayerId(user));
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_HouseLockComponent lock = GetLock();
		if (lock && lock.IsOwner(GetPlayerId(pUserEntity)))
			Tell(pUserEntity, "Door code", string.Format("The code is %1.", lock.GetCode()));
	}
}

modded class SCR_DoorUserAction
{
	override bool CanBePerformedScript(IEntity user)
	{
		ASH_HouseLockComponent lock = ASH_HouseLockComponent.FindFor(GetOwner());
		if (lock && !lock.CanOpen(user))
		{
			SetCannotPerformReason("Locked");
			return false;
		}

		return super.CanBePerformedScript(user);
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		ASH_HouseLockComponent lock = ASH_HouseLockComponent.FindFor(pOwnerEntity);
		if (lock && !lock.CanOpen(pUserEntity))
			return;

		super.PerformAction(pOwnerEntity, pUserEntity);
	}
}
