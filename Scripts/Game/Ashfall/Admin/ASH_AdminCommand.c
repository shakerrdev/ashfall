class ASH_AdminCommand : ScrServerCommand
{
	override string GetKeyword()
	{
		return "ash";
	}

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
#ifdef WORKBENCH
		return 0;
#else
		return EPlayerRole.ADMINISTRATOR;
#endif
	}

	override ref ScrServerCmdResult OnChatClientExecution(array<string> argv, int playerId)
	{
		array<string> args = NormalizeArgs(argv);
		if (!args.IsEmpty() && args[0] == "debug")
		{
			if (ASH_Debug.Toggle())
				return Ok("Debug overlay on");

			return Ok("Debug overlay off");
		}

		return Ok(string.Empty);
	}

	override ref ScrServerCmdResult OnChatServerExecution(array<string> argv, int playerId)
	{
		return HandleCommand(NormalizeArgs(argv), playerId);
	}

	override ref ScrServerCmdResult OnRCONExecution(array<string> argv)
	{
		return HandleCommand(NormalizeArgs(argv), 0);
	}

	override ref ScrServerCmdResult OnUpdate()
	{
		return Ok(string.Empty);
	}

	ScrServerCmdResult Run(array<string> argv, int issuerId)
	{
		return HandleCommand(NormalizeArgs(argv), issuerId);
	}

	protected ScrServerCmdResult HandleCommand(array<string> args, int issuerId)
	{
		if (args.IsEmpty())
			return Help();

		string sub = args[0];
		sub.ToLower();

		switch (sub)
		{
			case "help":
				return Help();
			case "debug":
				return Ok(string.Empty);
			case "stats":
				return ToCmdResult(ASH_AdminActions.Stats(ResolveTarget(args, 1, issuerId)));
			case "heal":
				return OnTarget(ASH_EAdminAction.HEAL, args, 1, issuerId);
			case "reset":
				return OnTarget(ASH_EAdminAction.RESET_STATS, args, 1, issuerId);
			case "set":
				return SetStat(args, issuerId);
			case "infect":
				return OnTarget(ASH_EAdminAction.INFECT, args, 1, issuerId);
			case "cure":
				return OnTarget(ASH_EAdminAction.CURE, args, 1, issuerId);
			case "flu":
				return OnTarget(ASH_EAdminAction.FLU, args, 1, issuerId);
			case "poison":
				return OnTarget(ASH_EAdminAction.POISON, args, 1, issuerId);
			case "bleed":
				return OnTarget(ASH_EAdminAction.BLEED, args, 1, issuerId);
			case "god":
				return OnTarget(ASH_EAdminAction.GOD, args, 1, issuerId);
			case "kill":
				return OnTarget(ASH_EAdminAction.KILL, args, 1, issuerId);
			case "rate":
				return SetRate(args);
			case "pause":
				return Run(0, ASH_EAdminAction.PAUSE, 0);
			case "tp":
				return Teleport(args, issuerId);
			case "goto":
				return OnOtherPlayer(ASH_EAdminAction.GOTO, args, issuerId, "Usage: #ash goto <player>");
			case "bring":
				return OnOtherPlayer(ASH_EAdminAction.BRING, args, issuerId, "Usage: #ash bring <player>");
			case "time":
				return SetTime(args);
			case "weather":
				return SetWeather(args);
			case "spawn":
				return Spawn(args, issuerId);
			case "zombies":
				if (args.Count() > 1 && args[1] == "clear")
					return Run(0, ASH_EAdminAction.ZOMBIES_CLEAR, 0);

				if (args.Count() > 1 && args[1] == "toggle")
					return Run(0, ASH_EAdminAction.ZOMBIES_TOGGLE, 0);

				float zombieCount = 3;
				if (args.Count() > 1)
					zombieCount = args[1].ToFloat();

				return Run(issuerId, ASH_EAdminAction.ZOMBIES_SPAWN, issuerId, zombieCount);
			case "kit":
				return OnTarget(ASH_EAdminAction.KIT, args, 1, issuerId);
			case "strip":
				return OnTarget(ASH_EAdminAction.STRIP, args, 1, issuerId);
			case "airfield":
				return Airfield(issuerId);
			case "beach":
				return OnTarget(ASH_EAdminAction.BEACH, args, 1, issuerId);
			case "healall":
				return Run(0, ASH_EAdminAction.HEAL_ALL, 0);
			case "say":
				return Say(args);
			case "who":
				return Who();
			case "safe":
				if (args.Count() != 2 || args[1] != "remove")
					return Err("Usage: #ash safe remove (empty safe within 2 m)");

				return ToCmdResult(ASH_AdminActions.RemoveEmptySafe(issuerId));
			case "house":
				string houseAction;
				if (args.Count() > 1)
					houseAction = args[1];

				houseAction.ToLower();
				if (houseAction == "remove")
					return OnTarget(ASH_EAdminAction.HOUSE_REMOVE, args, 2, issuerId);

				if (houseAction == "clear")
					return ToCmdResult(ASH_AdminActions.RemoveHousesNear(issuerId, 60));

				ResourceName housePrefab = ASH_AdminActions.HousePrefabByName(houseAction);
				if (housePrefab.IsEmpty())
					return Err("Usage: #ash house <hero|herof|bandit|banditf|herok|banditk|herol2|banditl2|herol3|banditl3 (+s for foundation)|village|clear|remove [player]>");

				return ToCmdResult(ASH_AdminActions.PlaceHouseInFront(issuerId, housePrefab));
			case "horde":
				return OnTarget(ASH_EAdminAction.HORDE, args, 1, issuerId);
			case "layout":
				return Layout(args, issuerId);
			case "view":
				return Ok(ASH_LayoutTool.View(ASH_AdminActions.GetCharacter(issuerId), args));
			case "showcase":
				if (args.Count() < 2)
					return Err("Usage: #ash showcase <vehicle name> [distance]");

				if (args.Count() > 2)
					return Ok(ASH_LayoutTool.Showcase(ASH_AdminActions.GetCharacter(issuerId), args[1], args[2].ToFloat()));

				return Ok(ASH_LayoutTool.Showcase(ASH_AdminActions.GetCharacter(issuerId), args[1]));
			case "fit":
				if (args.Count() < 2)
					return Err("Usage: #ash fit ram|dozer|plates|none");

				return Ok(ASH_LayoutTool.Fit(args[1]));
			case "seat":
			{
				int seat;
				if (args.Count() > 1)
					seat = args[1].ToInt();

				return Ok(ASH_LayoutTool.Seat(ASH_AdminActions.GetCharacter(issuerId), seat));
			}
			case "bones":
			{
				array<string> names = {};
				for (int i = 1; i < args.Count(); i++)
				{
					names.Insert(args[i]);
				}


				return Ok(ASH_LayoutTool.DumpBones(names));
			}
			case "crash":
				return OnTarget(ASH_EAdminAction.CRASH_SITE, args, 1, issuerId);
			case "vehicles":
				return Run(0, ASH_EAdminAction.VEHICLES_REFILL, 0);
			case "humanity":
				if (args.Count() < 2)
					return Err("Usage: #ash humanity <amount> [player]");

				return Run(issuerId, ASH_EAdminAction.ADD_HUMANITY, ResolveTarget(args, 2, issuerId), args[1].ToFloat());
			case "loot":
				if (args.Count() > 1 && args[1] == "clear")
					return Run(0, ASH_EAdminAction.LOOT_CLEAR, 0);

				if (args.Count() > 1 && args[1] == "debug")
					return ToCmdResult(ASH_AdminActions.DiagnoseLoot(issuerId));

				return Run(0, ASH_EAdminAction.LOOT_SPAWN, 0);
		}

		return Err("Unknown command '" + sub + "'. Try #ash help");
	}

	protected ScrServerCmdResult Layout(array<string> args, int issuerId)
	{
		if (args.Count() < 2)
			return Err("Usage: #ash layout <name|clear> [here]");

		if (args[1] == "clear")
		{
			ASH_LayoutTool.Clear();
			return Ok("Layout cleared");
		}

		IEntity character = ASH_AdminActions.GetCharacter(issuerId);
		if (!character)
			return Err("No character");

		return Ok(ASH_LayoutTool.Load(character, args[1], args.Count() > 2 && args[2] == "here"));
	}

	protected ScrServerCmdResult Help()
	{
		string text = "#ash stats|heal|reset|infect|flu|poison|cure|bleed|god|kill [player]\n";
		text += "#ash set <food|water|blood|temp|wet> <value> [player]\n";
		text += "#ash rate <x> | pause | time <hour> | weather <clear|cloudy|overcast|rainy|dynamic>\n";
		text += "#ash tp <x> <z> [player] | goto <player> | bring <player>\n";
		text += "#ash spawn <prefab> [count] | loot [clear|debug] | humanity <amount> [player] | zombies [count|clear|toggle] | vehicles | crash [player] | horde [player] | house <hero|herof|bandit|banditf|herok|banditk|herol2|banditl2|herol3|banditl3 (+s for foundation)|village|clear|remove [player]> | safe remove | say <message> | who | healall | beach [player] | kit [player] | strip [player] | debug";
		return Ok(text);
	}

	protected ScrServerCmdResult OnTarget(ASH_EAdminAction action, array<string> args, int index, int issuerId)
	{
		return Run(issuerId, action, ResolveTarget(args, index, issuerId));
	}

	protected ScrServerCmdResult SetStat(array<string> args, int issuerId)
	{
		if (args.Count() < 3)
			return Err("Usage: #ash set <food|water|blood|temp|wet> <value> [player]");

		string stat = args[1];
		stat.ToLower();
		return ToCmdResult(ASH_AdminActions.SetStat(ResolveTarget(args, 3, issuerId), stat, args[2].ToFloat()));
	}

	protected ScrServerCmdResult SetRate(array<string> args)
	{
		if (args.Count() < 2)
			return Ok("Stat drain rate is x" + ASH_SurvivalGlobals.s_fRateMultiplier.ToString());

		return Run(0, ASH_EAdminAction.RATE, 0, args[1].ToFloat());
	}

	protected ScrServerCmdResult Teleport(array<string> args, int issuerId)
	{
		if (args.Count() < 3)
			return Err("Usage: #ash tp <x> <z> [player]");

		return Run(issuerId, ASH_EAdminAction.TELEPORT, ResolveTarget(args, 3, issuerId), args[1].ToFloat(), args[2].ToFloat());
	}

	protected ScrServerCmdResult Airfield(int issuerId)
	{
		vector spot;
		string place;
		if (!FindAirfield(spot, place))
			return Err("No runway on this map");

		Run(issuerId, ASH_EAdminAction.TELEPORT, issuerId, spot[0], spot[2]);
		return new ScrServerCmdResult(string.Format("Airfield: %1 at %2 %3", place, spot[0], spot[2]), EServerCmdResultType.OK);
	}

	protected static vector s_vAirfield;
	protected static bool s_bAirfieldFound;
	protected static vector s_vRunwaySum;
	protected static int s_iRunwayCount;

	static bool FindAirfield(out vector spot, out string place)
	{
		place = "runway";
		if (s_bAirfieldFound)
		{
			spot = s_vAirfield;
			return true;
		}

		vector mins, maxs;
		GetGame().GetWorld().GetBoundBox(mins, maxs);
		s_vRunwaySum = vector.Zero;
		s_iRunwayCount = 0;
		GetGame().GetWorld().QueryEntitiesByAABB(mins, maxs, AddRunwayPiece);
		if (s_iRunwayCount == 0)
			return false;

		s_vAirfield = s_vRunwaySum / s_iRunwayCount;
		s_vAirfield[1] = GetGame().GetWorld().GetSurfaceY(s_vAirfield[0], s_vAirfield[2]);
		s_bAirfieldFound = true;
		spot = s_vAirfield;
		return true;
	}

	protected static bool AddRunwayPiece(IEntity entity)
	{
		EntityPrefabData data = entity.GetPrefabData();
		if (!data)
			return true;

		string prefab = data.GetPrefabName();
		prefab.ToLower();
		if (prefab.Contains("runway"))
		{
			s_vRunwaySum += entity.GetOrigin();
			s_iRunwayCount++;
		}

		return true;
	}

	protected ScrServerCmdResult OnOtherPlayer(ASH_EAdminAction action, array<string> args, int issuerId, string usage)
	{
		if (args.Count() < 2)
			return Err(usage);

		return Run(issuerId, action, ASH_AdminActions.FindPlayer(args[1]));
	}

	protected ScrServerCmdResult SetTime(array<string> args)
	{
		if (args.Count() < 2)
			return Err("Usage: #ash time <hour>");

		return Run(0, ASH_EAdminAction.TIME, 0, args[1].ToFloat());
	}

	protected ScrServerCmdResult SetWeather(array<string> args)
	{
		if (args.Count() < 2)
			return Err("Usage: #ash weather <clear|cloudy|overcast|rainy|dynamic>");

		string state = args[1];
		state.ToLower();
		if (state == "dynamic")
			state = string.Empty;

		return Run(0, ASH_EAdminAction.WEATHER, 0, 0, 0, state);
	}

	protected ScrServerCmdResult Spawn(array<string> args, int issuerId)
	{
		if (args.Count() < 2)
			return Err("Usage: #ash spawn <prefab> [count]");

		float count = 1;
		if (args.Count() > 2)
			count = args[2].ToInt();

		return Run(issuerId, ASH_EAdminAction.SPAWN_GROUND, issuerId, count, 0, args[1]);
	}

	protected ScrServerCmdResult Who()
	{
		PlayerManager players = GetGame().GetPlayerManager();
		array<int> ids = {};
		players.GetPlayers(ids);
		string text = string.Format("%1 online", ids.Count());
		foreach (int id : ids)
		{
			text += string.Format("\n#%1 %2", id, players.GetPlayerName(id));
			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(id);
			if (stats)
				text += string.Format(" | humanity %1 | zombies %2 | murders %3 | alive %4 min", stats.GetHumanity(), stats.GetZombieKills(), stats.GetMurders(), Math.Round(stats.GetMinutesAlive()));

			if (!players.GetPlayerControlledEntity(id))
				text += " | dead";
		}

		return Ok(text);
	}

	protected ScrServerCmdResult Say(array<string> args)
	{
		if (args.Count() < 2)
			return Err("Usage: #ash say <message>");

		string text;
		for (int i = 1; i < args.Count(); i++)
		{
			if (i > 1)
				text += " ";

			text += args[i];
		}

		return Run(0, ASH_EAdminAction.BROADCAST, 0, 0, 0, text);
	}

	protected ScrServerCmdResult Run(int issuerId, ASH_EAdminAction action, int targetId, float a = 0, float b = 0, string text = string.Empty)
	{
		return ToCmdResult(ASH_AdminActions.Execute(issuerId, action, targetId, a, b, text));
	}

	protected ScrServerCmdResult ToCmdResult(ASH_AdminResult result)
	{
		if (result.m_bOk)
			return Ok(result.m_sMessage);

		return Err(result.m_sMessage);
	}

	protected array<string> NormalizeArgs(array<string> argv)
	{
		array<string> args = {};
		foreach (int i, string arg : argv)
		{
			if (i == 0)
			{
				string first = arg;
				first.ToLower();
				if (first == "ash" || first == "#ash")
					continue;
			}

			if (!arg.IsEmpty())
				args.Insert(arg);
		}

		return args;
	}

	protected int ResolveTarget(array<string> args, int index, int issuerId)
	{
		if (args.Count() <= index)
			return issuerId;

		return ASH_AdminActions.FindPlayer(args[index]);
	}

	protected ScrServerCmdResult Ok(string message)
	{
		return new ScrServerCmdResult(message, EServerCmdResultType.OK);
	}

	protected ScrServerCmdResult Err(string message)
	{
		return new ScrServerCmdResult(message, EServerCmdResultType.ERR);
	}
}
