class ASH_AdminCommand : ScrServerCommand
{
	protected static const int MAX_SPAWN_COUNT = 20;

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
		return EPlayerRole.NONE;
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
				return Stats(args, issuerId);
			case "heal":
				return Heal(args, issuerId);
			case "set":
				return SetStat(args, issuerId);
			case "infect":
				return SetInfected(args, issuerId, true);
			case "cure":
				return SetInfected(args, issuerId, false);
			case "bleed":
				return Bleed(args, issuerId);
			case "god":
				return ToggleGod(args, issuerId);
			case "kill":
				return Kill(args, issuerId);
			case "rate":
				return SetRate(args);
			case "pause":
				return TogglePause();
			case "tp":
				return Teleport(args, issuerId);
			case "goto":
				return GoTo(args, issuerId);
			case "bring":
				return Bring(args, issuerId);
			case "time":
				return SetTime(args);
			case "spawn":
				return Spawn(args, issuerId);
		}

		return Err("Unknown command '" + sub + "'. Try #ash help");
	}

	protected ScrServerCmdResult Help()
	{
		string text = "#ash stats|heal|infect|cure|bleed|god|kill [player]\n";
		text += "#ash set <food|water|blood|temp|wet> <value> [player]\n";
		text += "#ash rate <x> | pause | time <hour>\n";
		text += "#ash tp <x> <z> [player] | goto <player> | bring <player>\n";
		text += "#ash spawn <prefab> [count] | debug";
		return Ok(text);
	}

	protected ScrServerCmdResult Stats(array<string> args, int issuerId)
	{
		int targetId = ResolveTarget(args, 1, issuerId);
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		string text = string.Format("%1: blood %2, food %3%, water %4%, temp %5 C, wet %6%",
			GetGame().GetPlayerManager().GetPlayerName(targetId),
			WholeNumber(survival.GetBlood()),
			WholeNumber(survival.GetFood() * 100),
			WholeNumber(survival.GetWater() * 100),
			survival.GetTemperature().ToString(-1, 1),
			WholeNumber(survival.GetWetness() * 100));

		if (survival.IsInfected())
			text += ", infected";

		if (survival.HasFlag(ASH_ESurvivalFlags.BLEEDING))
			text += ", bleeding";

		if (survival.IsGodMode())
			text += ", god mode";

		return Ok(text);
	}

	protected ScrServerCmdResult Heal(array<string> args, int issuerId)
	{
		int targetId = ResolveTarget(args, 1, issuerId);
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		survival.FullHeal();
		return Ok("Healed " + GetGame().GetPlayerManager().GetPlayerName(targetId));
	}

	protected ScrServerCmdResult SetStat(array<string> args, int issuerId)
	{
		if (args.Count() < 3)
			return Err("Usage: #ash set <food|water|blood|temp|wet> <value> [player]");

		string stat = args[1];
		stat.ToLower();
		float value = args[2].ToFloat();

		int targetId = ResolveTarget(args, 3, issuerId);
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		switch (stat)
		{
			case "food":
				survival.SetFood(value / 100);
				break;
			case "water":
				survival.SetWater(value / 100);
				break;
			case "blood":
				survival.SetBlood(value);
				break;
			case "temp":
				survival.SetTemperature(value);
				break;
			case "wet":
				survival.SetWetness(value / 100);
				break;
			default:
				return Err("Unknown stat '" + stat + "'. Use food, water, blood, temp or wet");
		}

		return Ok(string.Format("Set %1 to %2 for %3", stat, args[2], GetGame().GetPlayerManager().GetPlayerName(targetId)));
	}

	protected ScrServerCmdResult SetInfected(array<string> args, int issuerId, bool infected)
	{
		int targetId = ResolveTarget(args, 1, issuerId);
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		survival.SetInfected(infected);

		string name = GetGame().GetPlayerManager().GetPlayerName(targetId);
		if (infected)
			return Ok(name + " is now infected");

		return Ok(name + " is cured");
	}

	protected ScrServerCmdResult Bleed(array<string> args, int issuerId)
	{
		int targetId = ResolveTarget(args, 1, issuerId);
		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager(targetId);
		if (!damageManager)
			return NoTarget();

		damageManager.AddRandomBleeding();
		return Ok(GetGame().GetPlayerManager().GetPlayerName(targetId) + " is bleeding");
	}

	protected ScrServerCmdResult ToggleGod(array<string> args, int issuerId)
	{
		int targetId = ResolveTarget(args, 1, issuerId);
		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (!survival)
			return NoTarget();

		bool enabled = !survival.IsGodMode();
		survival.SetGodMode(enabled);

		string name = GetGame().GetPlayerManager().GetPlayerName(targetId);
		if (enabled)
			return Ok("God mode on for " + name);

		return Ok("God mode off for " + name);
	}

	protected ScrServerCmdResult Kill(array<string> args, int issuerId)
	{
		int targetId = ResolveTarget(args, 1, issuerId);
		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager(targetId);
		if (!damageManager)
			return NoTarget();

		ASH_SurvivalComponent survival = GetSurvival(targetId);
		if (survival && survival.IsGodMode())
			survival.SetGodMode(false);

		damageManager.Kill(damageManager.GetInstigator());
		return Ok("Killed " + GetGame().GetPlayerManager().GetPlayerName(targetId));
	}

	protected ScrServerCmdResult SetRate(array<string> args)
	{
		if (args.Count() < 2)
			return Ok("Stat drain rate is x" + ASH_SurvivalGlobals.s_fRateMultiplier.ToString());

		float rate = args[1].ToFloat();
		if (rate < 0 || rate > 1000)
			return Err("Rate must be between 0 and 1000");

		ASH_SurvivalGlobals.s_fRateMultiplier = rate;
		return Ok("Stat drain rate set to x" + rate.ToString());
	}

	protected ScrServerCmdResult TogglePause()
	{
		ASH_SurvivalGlobals.s_bPaused = !ASH_SurvivalGlobals.s_bPaused;
		if (ASH_SurvivalGlobals.s_bPaused)
			return Ok("Stat drain paused");

		return Ok("Stat drain resumed");
	}

	protected ScrServerCmdResult Teleport(array<string> args, int issuerId)
	{
		if (args.Count() < 3)
			return Err("Usage: #ash tp <x> <z> [player]");

		int targetId = ResolveTarget(args, 3, issuerId);
		if (!GetCharacter(targetId))
			return NoTarget();

		float x = args[1].ToFloat();
		float z = args[2].ToFloat();
		vector position = Vector(x, GetGame().GetWorld().GetSurfaceY(x, z), z);

		SCR_Global.TeleportPlayer(targetId, position);
		return Ok(string.Format("Teleported %1 to %2 %3", GetGame().GetPlayerManager().GetPlayerName(targetId), args[1], args[2]));
	}

	protected ScrServerCmdResult GoTo(array<string> args, int issuerId)
	{
		if (args.Count() < 2)
			return Err("Usage: #ash goto <player>");

		int targetId = FindPlayer(args[1]);
		IEntity target = GetCharacter(targetId);
		if (!target || !GetCharacter(issuerId))
			return NoTarget();

		SCR_Global.TeleportPlayer(issuerId, target.GetOrigin() + Vector(1, 0, 1));
		return Ok("Teleported to " + GetGame().GetPlayerManager().GetPlayerName(targetId));
	}

	protected ScrServerCmdResult Bring(array<string> args, int issuerId)
	{
		if (args.Count() < 2)
			return Err("Usage: #ash bring <player>");

		int targetId = FindPlayer(args[1]);
		IEntity issuer = GetCharacter(issuerId);
		if (!issuer || !GetCharacter(targetId))
			return NoTarget();

		SCR_Global.TeleportPlayer(targetId, issuer.GetOrigin() + Vector(1, 0, 1));
		return Ok("Brought " + GetGame().GetPlayerManager().GetPlayerName(targetId));
	}

	protected ScrServerCmdResult SetTime(array<string> args)
	{
		if (args.Count() < 2)
			return Err("Usage: #ash time <hour>");

		ChimeraWorld world = GetGame().GetWorld();
		if (!world)
			return Err("No world");

		TimeAndWeatherManagerEntity weather = world.GetTimeAndWeatherManager();
		if (!weather)
			return Err("No time and weather manager in this world");

		float hour = Math.Clamp(args[1].ToFloat(), 0, 23.99);
		int hours = Math.Floor(hour);
		int minutes = Math.Floor((hour - hours) * 60);
		weather.SetTime(TimeContainer.FromHoursMinutesSeconds(hours, minutes, 0));
		return Ok(string.Format("Time set to %1:%2", hours, minutes.ToString(2)));
	}

	protected ScrServerCmdResult Spawn(array<string> args, int issuerId)
	{
		if (args.Count() < 2)
			return Err("Usage: #ash spawn <prefab> [count]");

		IEntity issuer = GetCharacter(issuerId);
		if (!issuer)
			return NoTarget();

		Resource resource = Resource.Load(args[1]);
		if (!resource || !resource.IsValid())
			return Err("Prefab not found: " + args[1]);

		int count = 1;
		if (args.Count() > 2)
			count = Math.ClampInt(args[2].ToInt(), 1, MAX_SPAWN_COUNT);

		vector transform[4];
		issuer.GetWorldTransform(transform);
		vector forward = transform[2];

		for (int i = 0; i < count; i++)
		{
			EntitySpawnParams params = new EntitySpawnParams();
			params.TransformMode = ETransformMode.WORLD;
			params.Transform[0] = transform[0];
			params.Transform[1] = transform[1];
			params.Transform[2] = transform[2];
			vector position = transform[3] + forward * 1.5 + Vector(Math.RandomFloat(-0.5, 0.5), 0.3, Math.RandomFloat(-0.5, 0.5));
			params.Transform[3] = position;
			GetGame().SpawnEntityPrefab(resource, issuer.GetWorld(), params);
		}

		return Ok(string.Format("Spawned %1x %2", count, args[1]));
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

		return FindPlayer(args[index]);
	}

	protected int FindPlayer(string token)
	{
		PlayerManager playerManager = GetGame().GetPlayerManager();
		array<int> playerIds = {};
		playerManager.GetPlayers(playerIds);

		int asNumber = token.ToInt();
		if (asNumber > 0 && playerIds.Contains(asNumber))
			return asNumber;

		string needle = token;
		needle.ToLower();

		foreach (int playerId : playerIds)
		{
			string name = playerManager.GetPlayerName(playerId);
			name.ToLower();
			if (name.Contains(needle))
				return playerId;
		}

		return 0;
	}

	protected IEntity GetCharacter(int playerId)
	{
		if (playerId <= 0)
			return null;

		return GetGame().GetPlayerManager().GetPlayerControlledEntity(playerId);
	}

	protected ASH_SurvivalComponent GetSurvival(int playerId)
	{
		return ASH_SurvivalComponent.Find(GetCharacter(playerId));
	}

	protected SCR_CharacterDamageManagerComponent GetDamageManager(int playerId)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(GetCharacter(playerId));
		if (!character)
			return null;

		return SCR_CharacterDamageManagerComponent.Cast(character.GetDamageManager());
	}

	protected string WholeNumber(float value)
	{
		int rounded = Math.Round(value);
		return rounded.ToString();
	}

	protected ScrServerCmdResult NoTarget()
	{
		return Err("Player not found or not alive");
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
