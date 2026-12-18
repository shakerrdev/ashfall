class ASH_CodeLockMenuUI : ChimeraMenuBase
{
	protected static RplId s_HouseId = RplId.Invalid();
	protected static bool s_bChange;

	protected SCR_EditBoxComponent m_Code;

	static void OpenFor(IEntity house, bool change)
	{
		RplComponent rpl = RplComponent.Cast(house.GetRootParent().FindComponent(RplComponent));
		if (!rpl)
			return;

		s_HouseId = rpl.Id();
		s_bChange = change;
		GetGame().GetMenuManager().OpenMenu(ChimeraMenuPreset.ASH_CodeLockMenu);
	}

	override void OnMenuOpen()
	{
		super.OnMenuOpen();

		Widget root = GetRootWidget();
		Widget tabs = root.FindAnyWidget("Tabs");
		if (tabs)
			tabs.SetVisible(false);

		TextWidget title = TextWidget.Cast(root.FindAnyWidget("Title"));
		if (title)
		{
			if (s_bChange)
				title.SetText("CHANGE DOOR CODE");
			else
				title.SetText("DOOR CODE");
		}

		TextWidget hint = TextWidget.Cast(root.FindAnyWidget("Hint"));
		if (hint)
		{
			if (s_bChange)
				hint.SetText("Use 4 to 6 digits. Guests must enter the new code.   Esc closes");
			else
				hint.SetText("Enter the 4 to 6 digit code.   Esc closes");
		}

		Widget content = root.FindAnyWidget("Content");
		Widget row = GetGame().GetWorkspace().CreateWidgets(ASH_DevMenuUI.ROW_LAYOUT, content);
		Widget editRoot = GetGame().GetWorkspace().CreateWidgets(ASH_DevMenuUI.EDIT_LAYOUT, row);
		LayoutSlot.SetSizeMode(editRoot, LayoutSizeMode.Fill);
		m_Code = SCR_EditBoxComponent.Cast(editRoot.FindHandler(SCR_EditBoxComponent));
		if (m_Code)
		{
			m_Code.SetLabel("Code");
			m_Code.SetPlaceholderText("4 to 6 digits");
		}

		Widget buttonRoot = GetGame().GetWorkspace().CreateWidgets(ASH_DevMenuUI.BUTTON_LAYOUT, row);
		SCR_ButtonTextComponent button = SCR_ButtonTextComponent.FindButtonTextComponent(buttonRoot);
		if (button)
		{
			if (s_bChange)
				button.SetText("Set code");
			else
				button.SetText("Unlock");

			button.m_OnClicked.Insert(OnConfirm);
		}

		LayoutSlot.SetPadding(buttonRoot, 12, 0, 0, 0);
	}

	override void OnMenuFocusGained()
	{
		super.OnMenuFocusGained();
		GetGame().GetInputManager().AddActionListener(UIConstants.MENU_ACTION_BACK, EActionTrigger.DOWN, Close);
#ifdef WORKBENCH
		GetGame().GetInputManager().AddActionListener(UIConstants.MENU_ACTION_BACK_WB, EActionTrigger.DOWN, Close);
#endif
	}

	override void OnMenuFocusLost()
	{
		super.OnMenuFocusLost();
		GetGame().GetInputManager().RemoveActionListener(UIConstants.MENU_ACTION_BACK, EActionTrigger.DOWN, Close);
#ifdef WORKBENCH
		GetGame().GetInputManager().RemoveActionListener(UIConstants.MENU_ACTION_BACK_WB, EActionTrigger.DOWN, Close);
#endif
	}

	protected void OnConfirm(SCR_ButtonBaseComponent button)
	{
		if (!m_Code)
			return;

		string code = m_Code.GetValue();
		if (!ASH_PlayerRequestsComponent.IsValidHouseCode(code))
		{
			TextWidget hint = TextWidget.Cast(GetRootWidget().FindAnyWidget("Hint"));
			if (hint)
				hint.SetText("Use 4 to 6 digits without spaces.   Esc closes");

			return;
		}

		ASH_PlayerRequestsComponent requests = ASH_PlayerRequestsComponent.GetLocal();
		if (requests)
			requests.RequestHouseCode(s_HouseId, code, s_bChange);

		Close();
	}
}
