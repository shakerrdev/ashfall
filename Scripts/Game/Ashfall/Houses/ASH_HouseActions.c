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
		if (lock && lock.NeedsMaterials())
		{
			outName = "Lock site";
			if (lock.IsLocked())
				outName = "Unlock site";
			return true;
		}

		if (lock && lock.IsLocked())
			outName = "Unlock doors";
		else
			outName = "Lock house and close doors";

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

class ASH_DeliverMaterialsAction : ASH_HouseAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		return lock && lock.NeedsMaterials() && lock.IsAllowed(GetPlayerId(user)) && !lock.IsWaitingForRestart();
	}

	override bool CanBePerformedScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		if (lock && lock.IsLocked())
		{
			SetCannotPerformReason("Unlock the site first");
			return false;
		}
		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (manager)
			Tell(pUserEntity, "Building supplies", manager.DeliverMaterials(GetLock(), pUserEntity));
	}
}

class ASH_BuildStageAction : ASH_HouseAction
{
	override bool CanBePerformedScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		if (!lock)
			return false;

		if (lock.IsWaitingForRestart())
		{
			SetCannotPerformReason("Wait for the next server restart");
			return false;
		}

		return super.CanBePerformedScript(user);
	}

	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		return lock && !lock.GetNextStage().IsEmpty() && lock.IsAllowed(GetPlayerId(user));
	}

	override bool GetActionNameScript(out string outName)
	{
		ASH_HouseLockComponent lock = GetLock();
		if (!lock)
			return false;

		outName = string.Format("Build stage %1 of %2", lock.GetStage() + 1, lock.GetStageCount());
		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_HouseLockComponent lock = GetLock();
		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (!lock || !manager || !lock.IsAllowed(GetPlayerId(pUserEntity)))
			return;

		if (lock.IsWaitingForRestart())
		{
			Tell(pUserEntity, "Foundation", "Build after the next server restart.");
			return;
		}

		string message;
		manager.BuildNextStage(lock, pUserEntity, message);
		Tell(pUserEntity, "House", message);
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

class ASH_CraftBlocksAction : ASH_HouseAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		return lock && lock.HasWorkshop() && lock.IsAllowed(GetPlayerId(user));
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_HouseLockComponent lock = GetLock();
		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (!lock || !manager)
			return;

		string before = lock.WorkshopStock();
		string result = lock.CraftBlocks(pUserEntity);
		if (before != lock.WorkshopStock())
			manager.Save();

		Tell(pUserEntity, "Workshop", result);
	}
}

class ASH_SleepAction : ASH_HouseAction
{
	override bool CanBeShownScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		return lock && lock.GetNextStage().IsEmpty() && lock.IsAllowed(GetPlayerId(user)) && ASH_ServerSettings.GetBool("houseSleepEnabled", true);
	}

	override bool CanBePerformedScript(IEntity user)
	{
		ASH_HouseLockComponent lock = GetLock();
		if (lock && !lock.IsLocked() && ASH_ServerSettings.GetBool("houseSleepNeedsLock", true))
		{
			SetCannotPerformReason("Lock the house first");
			return false;
		}

		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_HouseLockComponent lock = GetLock();
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(pUserEntity);
		if (!lock || !survival || !lock.IsAllowed(GetPlayerId(pUserEntity)) || !ASH_ServerSettings.GetBool("houseSleepEnabled", true))
			return;

		if (!lock.IsLocked() && ASH_ServerSettings.GetBool("houseSleepNeedsLock", true))
			return;

		string result = survival.BeginSleep(lock.GetOwner());
		Tell(pUserEntity, "Sleep", result);
	}
}
