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
