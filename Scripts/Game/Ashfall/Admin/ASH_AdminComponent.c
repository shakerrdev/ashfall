class ASH_AdminComponentClass : ScriptComponentClass
{
}

class ASH_AdminComponent : ScriptComponent
{
	static const string TOGGLE_ACTION = "ASH_ToggleDevMenu";
	static const string INPUT_CONTEXT = "ASH_DevContext";
	static const string MONITOR_ACTION = "ASH_ToggleMonitor";

	protected static ref ScriptInvoker<bool, string> s_OnResult = new ScriptInvoker<bool, string>();

	protected bool m_bListening;

	protected static ref array<string> s_aPointKinds = {};
	protected static ref array<string> s_aPointNames = {};
	protected static ref array<vector> s_aPointPositions = {};
	protected static ref ScriptInvoker s_OnPoints = new ScriptInvoker();

	static ScriptInvoker GetOnPoints()
	{
		return s_OnPoints;
	}

	static int GetPoints(string kind, notnull array<string> names, notnull array<vector> positions)
	{
		foreach (int i, string pointKind : s_aPointKinds)
		{
			if (pointKind != kind)
				continue;

			names.Insert(s_aPointNames[i]);
			positions.Insert(s_aPointPositions[i]);
		}

		return positions.Count();
	}

	void RequestPoints()
	{
		if (Replication.IsServer())
		{
			RpcAsk_Points();
			return;
		}

		Rpc(RpcAsk_Points);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void RpcAsk_Points()
	{
		PlayerController controller = PlayerController.Cast(GetOwner());
		if (!ASH_AdminActions.IsAdmin(controller.GetPlayerId()))
			return;

		array<string> kinds = {};
		array<string> names = {};
		array<float> xs = {};
		array<float> zs = {};

		PlayerManager players = GetGame().GetPlayerManager();
		array<int> ids = {};
		players.GetPlayers(ids);
		foreach (int id : ids)
		{
			IEntity character = players.GetPlayerControlledEntity(id);
			if (character)
				AddPoint(kinds, names, xs, zs, "player", players.GetPlayerName(id), character.GetOrigin());
		}

		ASH_ZombieManagerComponent zombieManager = ASH_ZombieManagerComponent.GetInstance();
		if (zombieManager)
		{
			array<IEntity> zombies = {};
			zombieManager.GetZombies(zombies);
			foreach (IEntity zombie : zombies)
			{
				if (zombie)
					AddPoint(kinds, names, xs, zs, "zombie", "Z", zombie.GetOrigin());
			}
		}

		ASH_CrashSiteManagerComponent crashes = ASH_CrashSiteManagerComponent.GetInstance();
		if (crashes)
		{
			foreach (int heliIndex, IEntity heli : crashes.GetHelicopters())
			{
				if (heli)
					AddPoint(kinds, names, xs, zs, "helicopter", string.Format("Helicopter %1", heliIndex + 1), heli.GetOrigin());
			}

			array<vector> sites = {};
			crashes.GetSitePositions(sites);
			foreach (int siteIndex, vector site : sites)
			{
				AddPoint(kinds, names, xs, zs, "crash", string.Format("Crash site %1", siteIndex + 1), site);
			}
		}

		ASH_HouseManagerComponent houses = ASH_HouseManagerComponent.GetInstance();
		if (houses)
		{
			foreach (ASH_HouseLockComponent house : houses.GetHouses())
			{
				if (house && !house.IsSafe())
					AddPoint(kinds, names, xs, zs, "house", "House", house.GetOwner().GetOrigin());
			}
		}

		if (GetOwner() == GetGame().GetPlayerController())
		{
			RpcDo_Points(kinds, names, xs, zs);
			return;
		}

		Rpc(RpcDo_Points, kinds, names, xs, zs);
	}

	protected static void AddPoint(array<string> kinds, array<string> names, array<float> xs, array<float> zs, string kind, string name, vector position)
	{
		kinds.Insert(kind);
		names.Insert(name);
		xs.Insert(position[0]);
		zs.Insert(position[2]);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_Points(array<string> kinds, array<string> names, array<float> xs, array<float> zs)
	{
		s_aPointKinds.Clear();
		s_aPointNames.Clear();
		s_aPointPositions.Clear();
		foreach (int i, string kind : kinds)
		{
			s_aPointKinds.Insert(kind);
			s_aPointNames.Insert(names[i]);
			s_aPointPositions.Insert(Vector(xs[i], 0, zs[i]));
		}

		s_OnPoints.Invoke();
	}

	static ASH_AdminComponent GetLocal()
	{
		PlayerController controller = GetGame().GetPlayerController();
		if (!controller)
			return null;

		return ASH_AdminComponent.Cast(controller.FindComponent(ASH_AdminComponent));
	}

	static ScriptInvoker<bool, string> GetOnResult()
	{
		return s_OnResult;
	}

	static bool IsLocalAdmin()
	{
		return ASH_AdminActions.IsAdmin(SCR_PlayerController.GetLocalPlayerId());
	}

	void Request(ASH_EAdminAction action, int targetId, float a = 0, float b = 0, string text = string.Empty)
	{
		if (Replication.IsServer())
		{
			RpcAsk_Execute(action, targetId, a, b, text);
			return;
		}

		Rpc(RpcAsk_Execute, action, targetId, a, b, text);
	}

	override void OnPostInit(IEntity owner)
	{
		SetEventMask(owner, EntityEvent.FRAME);
	}

	override void EOnFrame(IEntity owner, float timeSlice)
	{
		if (owner != GetGame().GetPlayerController())
			return;

		InputManager input = GetGame().GetInputManager();
		input.ActivateContext(INPUT_CONTEXT);

		if (m_bListening)
			return;

		input.AddActionListener(TOGGLE_ACTION, EActionTrigger.DOWN, OnToggleAction);
		input.AddActionListener(MONITOR_ACTION, EActionTrigger.DOWN, OnMonitorAction);
		m_bListening = true;
	}

	override void OnDelete(IEntity owner)
	{
		if (!m_bListening)
			return;

		GetGame().GetInputManager().RemoveActionListener(TOGGLE_ACTION, EActionTrigger.DOWN, OnToggleAction);
		GetGame().GetInputManager().RemoveActionListener(MONITOR_ACTION, EActionTrigger.DOWN, OnMonitorAction);
	}

	protected void OnMonitorAction()
	{
		ASH_SurvivalHUD.s_bShowMonitor = !ASH_SurvivalHUD.s_bShowMonitor;
	}

	protected void OnToggleAction()
	{
		ASH_DevMenuUI.Toggle();
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void RpcAsk_Execute(int action, int targetId, float a, float b, string text)
	{
		PlayerController controller = PlayerController.Cast(GetOwner());
		int issuerId = controller.GetPlayerId();

		ASH_AdminResult result;
		if (ASH_AdminActions.IsAdmin(issuerId))
			result = ASH_AdminActions.Execute(issuerId, action, targetId, a, b, text);
		else
			result = new ASH_AdminResult(false, "Admins only");

		Print(string.Format("[Ashfall] admin %1 (%2): %3", ASH_AdminActions.GetPlayerName(issuerId), typename.EnumToString(ASH_EAdminAction, action), result.m_sMessage), LogLevel.NORMAL);

		if (GetOwner() == GetGame().GetPlayerController())
		{
			RpcDo_Result(result.m_bOk, result.m_sMessage);
			return;
		}

		Rpc(RpcDo_Result, result.m_bOk, result.m_sMessage);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_Result(bool ok, string message)
	{
		s_OnResult.Invoke(ok, message);
	}
}
