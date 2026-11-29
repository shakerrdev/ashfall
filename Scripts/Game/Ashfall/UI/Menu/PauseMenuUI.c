modded class PauseMenuUI
{
	protected static const ResourceName ASH_BUTTON_LAYOUT = "{9ECCD201BCF07E95}UI/layouts/Menus/PauseMenu/PauseMenuButton.layout";

	override void OnMenuOpen()
	{
		super.OnMenuOpen();
		ASH_AddDevMenuButton();
	}

	protected void ASH_AddDevMenuButton()
	{
		if (!ASH_AdminComponent.IsLocalAdmin())
			return;

		Widget column = GetRootWidget().FindAnyWidget("ButtonRow");
		if (!column)
			return;

		Widget root = GetGame().GetWorkspace().CreateWidgets(ASH_BUTTON_LAYOUT, column);
		SCR_ButtonTextComponent button = SCR_ButtonTextComponent.FindButtonTextComponent(root);
		if (!button)
			return;

		button.SetText("Ashfall Dev Menu");
		button.m_OnClicked.Insert(ASH_OnDevMenu);
	}

	protected void ASH_OnDevMenu()
	{
		Close();
		ASH_DevMenuUI.Open();
	}
}
