class ASH_TeleportMapMenuUI : SCR_MapMenuUI
{
	static const ResourceName OVERLAY_LAYOUT = "{9E27B4D1A35C6F08}UI/layouts/Menus/Ashfall/ASH_TeleportOverlay.layout";
	protected static const float START_ZOOM = 0.6;

	protected static int s_iTargetId;

	protected Widget m_wOverlay;
	protected ref array<ref SCR_MapMarkerBase> m_aPlayerMarkers = {};
	protected TextWidget m_wInfo;
	protected bool m_bHasPick;
	protected float m_fPickX;
	protected float m_fPickZ;

	static void Open(int targetId)
	{
		s_iTargetId = targetId;
		GetGame().GetMenuManager().OpenMenu(ChimeraMenuPreset.ASH_TeleportMapMenu);
	}

	override void OnMenuOpen()
	{
		super.OnMenuOpen();

		m_wOverlay = GetGame().GetWorkspace().CreateWidgets(OVERLAY_LAYOUT, GetRootWidget());
		FrameSlot.SetAnchorMin(m_wOverlay, 0, 0);
		FrameSlot.SetAnchorMax(m_wOverlay, 1, 1);
		FrameSlot.SetOffsets(m_wOverlay, 0, 0, 0, 0);

		m_wInfo = TextWidget.Cast(m_wOverlay.FindAnyWidget("Info"));
		Widget buttons = m_wOverlay.FindAnyWidget("Buttons");
		AddButton(buttons, "Teleport here").m_OnClicked.Insert(OnTeleport);
		AddButton(buttons, "Back").m_OnClicked.Insert(OnBack);
		UpdateInfo();

		SCR_MapEntity.GetOnSelection().Insert(OnMapSelection);
		SCR_MapEntity.GetOnMapOpen().Insert(OnMapOpened);
		ASH_AdminComponent.GetOnPoints().Insert(OnPoints);
		ASH_AdminComponent admin = ASH_AdminComponent.GetLocal();
		if (admin)
			admin.RequestPoints();

		InputManager input = GetGame().GetInputManager();
		input.AddActionListener("MapEscape", EActionTrigger.DOWN, OnBack);
		input.AddActionListener(UIConstants.MENU_ACTION_BACK, EActionTrigger.DOWN, OnBack);
	}

	override void OnMenuClose()
	{
		RemovePlayerMarkers();
		SCR_MapEntity.GetOnSelection().Remove(OnMapSelection);
		SCR_MapEntity.GetOnMapOpen().Remove(OnMapOpened);
		ASH_AdminComponent.GetOnPoints().Remove(OnPoints);

		InputManager input = GetGame().GetInputManager();
		input.RemoveActionListener("MapEscape", EActionTrigger.DOWN, OnBack);
		input.RemoveActionListener(UIConstants.MENU_ACTION_BACK, EActionTrigger.DOWN, OnBack);

		super.OnMenuClose();
	}

	override void OnMenuUpdate(float tDelta)
	{
		super.OnMenuUpdate(tDelta);
		GetGame().GetInputManager().ActivateContext(ASH_AdminComponent.INPUT_CONTEXT);
	}

	protected void AddPlayerMarkers()
	{
		SCR_MapMarkerManagerComponent markers = SCR_MapMarkerManagerComponent.GetInstance();
		if (!markers)
			return;

		array<string> names = {};
		array<vector> positions = {};
		ASH_AdminComponent.GetPoints("player", names, positions);
		ASH_AdminComponent.GetPoints("zombie", names, positions);
		ASH_AdminComponent.GetPoints("helicopter", names, positions);
		ASH_AdminComponent.GetPoints("crash", names, positions);
		ASH_AdminComponent.GetPoints("house", names, positions);
		foreach (int i, vector position : positions)
		{
			AddLabel(markers, position, names[i]);
		}
	}

	protected void OnPoints()
	{
		RemovePlayerMarkers();
		AddPlayerMarkers();
	}

	protected void AddLabel(SCR_MapMarkerManagerComponent markers, vector position, string text)
	{
		SCR_MapMarkerBase marker = new SCR_MapMarkerBase();
		marker.SetType(SCR_EMapMarkerType.PLACED_CUSTOM);
		marker.SetWorldPos(position[0], position[2]);
		marker.SetCustomText(text);
		markers.InsertStaticMarker(marker, true);
		m_aPlayerMarkers.Insert(marker);
	}

	protected void RemovePlayerMarkers()
	{
		SCR_MapMarkerManagerComponent markers = SCR_MapMarkerManagerComponent.GetInstance();
		if (markers)
		{
			foreach (SCR_MapMarkerBase marker : m_aPlayerMarkers)
			{
				markers.RemoveStaticMarker(marker);
			}
		}

		m_aPlayerMarkers.Clear();
	}

	protected void OnMapOpened(MapConfiguration config)
	{
		OnPoints();

		if (!m_MapEntity)
			return;

		vector position;
		IEntity target = GetGame().GetPlayerManager().GetPlayerControlledEntity(s_iTargetId);
		if (target)
		{
			position = target.GetOrigin();
		}
		else
		{
			array<string> names = {};
			array<vector> positions = {};
			ASH_AdminComponent.GetPoints("player", names, positions);
			int index = names.Find(GetGame().GetPlayerManager().GetPlayerName(s_iTargetId));
			if (index < 0)
				return;

			position = positions[index];
		}

		m_MapEntity.ZoomPanSmooth(START_ZOOM, position[0], position[2]);
	}

	protected void OnMapSelection(vector screenPosition)
	{
		if (!m_MapEntity || IsOverOverlay())
			return;

		float x, z;
		m_MapEntity.ScreenToWorld(screenPosition[0], screenPosition[2], x, z);
		m_fPickX = x;
		m_fPickZ = z;
		m_bHasPick = true;
		UpdateInfo();
	}

	protected bool IsOverOverlay()
	{
		Widget hovered = WidgetManager.GetWidgetUnderCursor();
		while (hovered)
		{
			if (hovered == m_wOverlay.FindAnyWidget("Panel"))
				return true;

			hovered = hovered.GetParent();
		}

		return false;
	}

	protected void OnTeleport()
	{
		if (!m_bHasPick)
		{
			SetInfo("Click the map first to pick a spot", false);
			return;
		}

		ASH_AdminComponent admin = ASH_AdminComponent.GetLocal();
		if (!admin)
			return;

		admin.Request(ASH_EAdminAction.TELEPORT, s_iTargetId, m_fPickX, m_fPickZ);
		Close();
	}

	protected void OnBack()
	{
		Close();
	}

	protected void UpdateInfo()
	{
		string name = ASH_AdminActions.GetPlayerName(s_iTargetId);
		if (!m_bHasPick)
		{
			SetInfo(string.Format("Teleport %1: click the map to pick a spot", name), true);
			return;
		}

		float height = GetGame().GetWorld().GetSurfaceY(m_fPickX, m_fPickZ);
		SetInfo(string.Format("Teleport %1 to X %2  Z %3  (%4 m)", name, ASH_AdminActions.WholeNumber(m_fPickX), ASH_AdminActions.WholeNumber(m_fPickZ), ASH_AdminActions.WholeNumber(height)), true);
	}

	protected void SetInfo(string text, bool ok)
	{
		if (!m_wInfo)
			return;

		m_wInfo.SetText(text);
		if (ok)
			m_wInfo.SetColor(Color.FromSRGBA(235, 235, 235, 255));
		else
			m_wInfo.SetColor(Color.FromSRGBA(255, 120, 100, 255));
	}

	protected SCR_ButtonTextComponent AddButton(Widget parent, string label)
	{
		Widget root = GetGame().GetWorkspace().CreateWidgets(ASH_DevMenuUI.BUTTON_LAYOUT, parent);
		SCR_ButtonTextComponent button = SCR_ButtonTextComponent.FindButtonTextComponent(root);
		button.SetText(label);
		LayoutSlot.SetPadding(root, 0, 0, 8, 0);
		return button;
	}
}
