class ASH_Restraint
{
	static bool IsEnabled()
	{
		return ASH_ServerSettings.GetBool("restrainEnabled", true);
	}

	static bool IsHelpless(IEntity target)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(target);
		if (!character || !character.GetCharacterController())
			return false;

		ECharacterLifeState state = character.GetCharacterController().GetLifeState();
		if (state == ECharacterLifeState.DEAD)
			return false;

		if (state == ECharacterLifeState.INCAPACITATED)
			return true;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(target);
		return survival && survival.IsSurrendered();
	}

	static IEntity FindItem(IEntity user, string prefabPart)
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return null;

		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (item && item.GetPrefabData() && item.GetPrefabData().GetPrefabName().Contains(prefabPart))
				return item;
		}

		return null;
	}

	static bool HasBlade(IEntity user)
	{
		if (FindItem(user, "Knife"))
			return true;

		return FindItem(user, "Bayonet") != null;
	}

	static bool ConsumeRope(IEntity user)
	{
		IEntity rope = FindItem(user, "ASH_OldRope");
		if (!rope)
			return false;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		return storage && storage.TryDeleteItem(rope);
	}

	static string Struggle(IEntity character)
	{
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(character);
		if (!survival || !survival.IsRestrained())
			return "You are not tied up.";

		if (!survival.CanStruggle(ASH_ServerSettings.GetFloat("restrainStruggleSeconds", 30)))
			return "You are still catching your breath. Try again in a moment.";

		float chance = ASH_ServerSettings.GetFloat("restrainSelfUntieChance", 0.1);
		if (HasBlade(character))
			chance = ASH_ServerSettings.GetFloat("restrainSelfUntieKnifeChance", 0.9);

		if (Math.RandomFloat01() >= chance)
			return "You struggle, but the rope holds.";

		survival.SetRestrained(false);
		return "You got free.";
	}
}

class ASH_TieUpAction : ScriptedUserAction
{
	override bool CanBeShownScript(IEntity user)
	{
		if (!user || user == GetOwner() || !ASH_Restraint.IsEnabled())
			return false;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(GetOwner());
		return survival && !survival.IsRestrained() && ASH_Restraint.IsHelpless(GetOwner());
	}

	override bool CanBePerformedScript(IEntity user)
	{
		if (ASH_Restraint.FindItem(user, "ASH_OldRope"))
			return true;

		SetCannotPerformReason("Needs old rope");
		return false;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !ASH_Restraint.IsEnabled() || !ASH_Restraint.IsHelpless(pOwnerEntity))
			return;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(pOwnerEntity);
		if (survival && ASH_Restraint.ConsumeRope(pUserEntity))
			survival.SetRestrained(true);
	}
}

class ASH_UntieAction : ScriptedUserAction
{
	override bool CanBeShownScript(IEntity user)
	{
		if (!user || user == GetOwner())
			return false;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(GetOwner());
		return survival && survival.IsRestrained();
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer())
			return;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(pOwnerEntity);
		if (survival)
			survival.SetRestrained(false);
	}
}

class ASH_PlayerCommand : ScrServerCommand
{
	override bool IsServerSide()
	{
		return true;
	}

	override int RequiredRCONPermission()
	{
		return ERCONPermissions.PERMISSIONS_ADMIN;
	}

	override int RequiredChatPermission()
	{
		return 0;
	}

	override ref ScrServerCmdResult OnChatClientExecution(array<string> argv, int playerId)
	{
		return new ScrServerCmdResult(string.Empty, EServerCmdResultType.OK);
	}

	override ref ScrServerCmdResult OnRCONExecution(array<string> argv)
	{
		return new ScrServerCmdResult("Players only", EServerCmdResultType.ERR);
	}

	override ref ScrServerCmdResult OnUpdate()
	{
		return new ScrServerCmdResult(string.Empty, EServerCmdResultType.OK);
	}

	override ref ScrServerCmdResult OnChatServerExecution(array<string> argv, int playerId)
	{
		IEntity character = GetGame().GetPlayerManager().GetPlayerControlledEntity(playerId);
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(character);
		if (!survival)
			return new ScrServerCmdResult("You are not alive.", EServerCmdResultType.ERR);

		return new ScrServerCmdResult(Run(character, survival), EServerCmdResultType.OK);
	}

	protected string Run(IEntity character, ASH_SurvivalComponent survival)
	{
		return string.Empty;
	}
}

class ASH_SurrenderCommand : ASH_PlayerCommand
{
	override string GetKeyword()
	{
		return "surrender";
	}

	override protected string Run(IEntity character, ASH_SurvivalComponent survival)
	{
		if (survival.IsRestrained())
			return "You are tied up. Type #struggle to try to get free.";

		survival.SetSurrendered(!survival.IsSurrendered());
		if (survival.IsSurrendered())
			return "You surrender: weapons down, hands up. Others can tie you up. Type #surrender again to stop.";

		return "You stop surrendering.";
	}
}

class ASH_StruggleCommand : ASH_PlayerCommand
{
	override string GetKeyword()
	{
		return "struggle";
	}

	override protected string Run(IEntity character, ASH_SurvivalComponent survival)
	{
		return ASH_Restraint.Struggle(character);
	}
}
