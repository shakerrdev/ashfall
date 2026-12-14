modded enum ChimeraMenuPreset
{
	ASH_DevMenu,
	ASH_TeleportMapMenu,
	ASH_CodeLockMenu
}

class ASH_DevButton : Managed
{
	string m_sCommand;
	bool m_bRemote;
	ASH_EAdminAction m_eAction;
	float m_fA;
	float m_fB;
	string m_sText;
	int m_iTarget = -1;

	static ASH_DevButton Local(string command, float a = 0, string text = string.Empty)
	{
		ASH_DevButton data = new ASH_DevButton();
		data.m_sCommand = command;
		data.m_fA = a;
		data.m_sText = text;
		return data;
	}

	static ASH_DevButton Remote(ASH_EAdminAction action, float a = 0, float b = 0, string text = string.Empty, int target = -1)
	{
		ASH_DevButton data = new ASH_DevButton();
		data.m_bRemote = true;
		data.m_eAction = action;
		data.m_fA = a;
		data.m_fB = b;
		data.m_sText = text;
		data.m_iTarget = target;
		return data;
	}
}

enum ASH_EDevTab
{
	PLAYER,
	TELEPORT,
	ITEMS,
	WORLD
}

class ASH_DevMenuUI : ChimeraMenuBase
{
	static const ResourceName BUTTON_LAYOUT = "{75C912A1C89BE6C2}UI/layouts/WidgetLibrary/Buttons/WLib_ButtonText.layout";
	static const ResourceName SLIDER_LAYOUT = "{4A41296C0E9A889F}UI/layouts/WidgetLibrary/WLib_Slider.layout";
	static const ResourceName EDIT_LAYOUT = "{0022F0B45ADBC5AC}UI/layouts/WidgetLibrary/EditBox/WLib_EditBox.layout";
	static const ResourceName SEARCH_LAYOUT = "{67B4F07635959DC7}UI/layouts/WidgetLibrary/EditBox/WLib_EditBoxSearch.layout";
	static const ResourceName TEXT_LAYOUT = "{5B90E2C4D17A3F6E}UI/layouts/Menus/Ashfall/ASH_DevText.layout";
	static const ResourceName HEADING_LAYOUT = "{49E53FCB0ADB1CF7}UI/layouts/WidgetLibrary/RichTextWidgets/RichText_Heading4.layout";
	static const ResourceName ROW_LAYOUT = "{3D8C51A7E6F20B94}UI/layouts/Menus/Ashfall/ASH_DevRow.layout";

	protected static const int MAX_ITEM_RESULTS = 60;
	protected static const float SLIDER_SEND_DELAY = 0.35;
	protected static const float STATS_INTERVAL = 0.25;
	protected static const ref array<string> TAB_NAMES = {"PLAYER", "TELEPORT", "ITEMS", "WORLD"};
	protected static const ref array<int> SPAWN_AMOUNTS = {1, 5, 10, 20};
	protected static const ref array<string> HOUSE_LABELS = {"Hero L1 foundation", "Hero L1 finished", "Bandit L1 foundation", "Bandit L1 finished", "Hero L1 kitbash", "Bandit L1 kitbash", "Hero L2", "Bandit L2", "Hero L3", "Bandit L3", "Village house"};
	protected static const ref array<ResourceName> HOUSE_PREFABS = {
		"{6C78C4ABA01F9E8A}Prefabs/Structures/Ashfall/ASH_House_HeroL1_S1.et",
		"{2C5E92046A9E5B9D}Prefabs/Structures/Ashfall/ASH_House_HeroL1.et",
		"{85337636900820D7}Prefabs/Structures/Ashfall/ASH_House_BanditL1_S1.et",
		"{744ADD4EF39C7F43}Prefabs/Structures/Ashfall/ASH_House_BanditL1.et",
		"{179B457B49C8EC0F}Prefabs/Structures/Ashfall/ASH_House_HeroL1Kit.et",
		"{B6075586AF7A973A}Prefabs/Structures/Ashfall/ASH_House_BanditL1Kit.et",
		"{FDAC7517E1BB3B50}Prefabs/Structures/Ashfall/ASH_House_HeroL2.et",
		"{A9E23B31324D4AA0}Prefabs/Structures/Ashfall/ASH_House_BanditL2.et",
		"{AD7201923F222248}Prefabs/Structures/Ashfall/ASH_House_HeroL3.et",
		"{880B52D050C2D820}Prefabs/Structures/Ashfall/ASH_House_BanditL3.et",
		"{3E1F6B0507F1BDA4}Prefabs/Structures/Ashfall/ASH_House_Large.et"
	};
	protected static const ref array<ResourceName> HOUSE_PREVIEWS = {
		"{2C5E92046A9E5B9D}Prefabs/Structures/Ashfall/ASH_House_HeroL1.et",
		"{2C5E92046A9E5B9D}Prefabs/Structures/Ashfall/ASH_House_HeroL1.et",
		"{744ADD4EF39C7F43}Prefabs/Structures/Ashfall/ASH_House_BanditL1.et",
		"{744ADD4EF39C7F43}Prefabs/Structures/Ashfall/ASH_House_BanditL1.et",
		"{179B457B49C8EC0F}Prefabs/Structures/Ashfall/ASH_House_HeroL1Kit.et",
		"{B6075586AF7A973A}Prefabs/Structures/Ashfall/ASH_House_BanditL1Kit.et",
		"{FDAC7517E1BB3B50}Prefabs/Structures/Ashfall/ASH_House_HeroL2.et",
		"{A9E23B31324D4AA0}Prefabs/Structures/Ashfall/ASH_House_BanditL2.et",
		"{AD7201923F222248}Prefabs/Structures/Ashfall/ASH_House_HeroL3.et",
		"{880B52D050C2D820}Prefabs/Structures/Ashfall/ASH_House_BanditL3.et",
		"{3E1F6B0507F1BDA4}Prefabs/Structures/Ashfall/ASH_House_Large.et"
	};
	protected static const ref array<float> HOUSE_RADII = {8, 8, 8, 8, 8, 8, 9, 9, 10, 10, 10};

	protected static ASH_EDevTab s_eTab;
	protected static int s_iTargetId;
	protected static int s_iSpawnCount = 1;
	protected static bool s_bSpawnOnGround;
	protected static string s_sSearch;
	protected static string s_sCategory;
	protected static const ref array<string> CATEGORY_FILTERS = {"All", "Ashfall", "Weapons", "Ammo", "Medical", "Food", "Gear", "Clothing", "Vehicles"};

	protected Widget m_wTabs;
	protected Widget m_wContent;
	protected TextWidget m_wStatus;
	protected TextWidget m_wStats;
	protected TextWidget m_wTargetName;
	protected TextWidget m_wTargetPosition;
	protected TextWidget m_wClock;
	protected Widget m_wItemList;
	protected SCR_EditBoxComponent m_Search;
	protected SCR_EditBoxComponent m_CoordX;
	protected SCR_EditBoxComponent m_CoordZ;
	protected SCR_EditBoxComponent m_Broadcast;

	protected ref array<SCR_ButtonTextComponent> m_aTabButtons = {};
	protected ref map<SCR_SliderComponent, int> m_mSliders = new map<SCR_SliderComponent, int>();
	protected SCR_SliderComponent m_PendingSlider;
	protected float m_fPendingValue;
	protected float m_fPendingTimer;
	protected float m_fStatsTimer;
	protected bool m_bSyncing;

	static void Toggle()
	{
		if (ASH_FreeCamera.IsActive())
		{
			ASH_FreeCamera.Stop();
			return;
		}

		MenuManager menuManager = GetGame().GetMenuManager();
		MenuBase mapMenu = menuManager.FindMenuByPreset(ChimeraMenuPreset.ASH_TeleportMapMenu);
		if (mapMenu)
			mapMenu.Close();

		MenuBase menu = menuManager.FindMenuByPreset(ChimeraMenuPreset.ASH_DevMenu);
		if (menu)
		{
			menu.Close();
			return;
		}

		Open();
	}

	static void Open()
	{
		if (!ASH_AdminComponent.IsLocalAdmin())
			return;

		GetGame().GetMenuManager().OpenMenu(ChimeraMenuPreset.ASH_DevMenu);
	}

	static int GetTargetId()
	{
		int localId = SCR_PlayerController.GetLocalPlayerId();
		if (s_iTargetId <= 0 || GetGame().GetPlayerManager().GetPlayerName(s_iTargetId).IsEmpty())
			s_iTargetId = localId;

		return s_iTargetId;
	}

	override void OnMenuOpen()
	{
		super.OnMenuOpen();

		Widget root = GetRootWidget();
		m_wTabs = root.FindAnyWidget("Tabs");
		m_wContent = root.FindAnyWidget("Content");
		m_wStatus = TextWidget.Cast(root.FindAnyWidget("Status"));

		BuildTabs();
		ShowTab(s_eTab);

		ASH_AdminComponent.GetOnResult().Insert(OnResult);
		ASH_AdminComponent.GetOnPoints().Insert(OnPoints);
		ASH_AdminComponent admin = ASH_AdminComponent.GetLocal();
		if (admin)
			admin.RequestPoints();
	}

	protected void OnPoints()
	{
		if (s_eTab == ASH_EDevTab.TELEPORT)
			ShowTab(s_eTab);
	}

	override void OnMenuClose()
	{
		super.OnMenuClose();
		FlushPendingSlider();
		ASH_AdminComponent.GetOnResult().Remove(OnResult);
		ASH_AdminComponent.GetOnPoints().Remove(OnPoints);
	}

	override void OnMenuFocusGained()
	{
		super.OnMenuFocusGained();
		GetGame().GetInputManager().AddActionListener(UIConstants.MENU_ACTION_BACK, EActionTrigger.DOWN, Close);
		GetGame().GetInputManager().AddActionListener("MenuTabLeft", EActionTrigger.DOWN, PreviousTab);
		GetGame().GetInputManager().AddActionListener("MenuTabRight", EActionTrigger.DOWN, NextTab);
#ifdef WORKBENCH
		GetGame().GetInputManager().AddActionListener(UIConstants.MENU_ACTION_BACK_WB, EActionTrigger.DOWN, Close);
#endif
	}

	override void OnMenuFocusLost()
	{
		super.OnMenuFocusLost();
		GetGame().GetInputManager().RemoveActionListener(UIConstants.MENU_ACTION_BACK, EActionTrigger.DOWN, Close);
		GetGame().GetInputManager().RemoveActionListener("MenuTabLeft", EActionTrigger.DOWN, PreviousTab);
		GetGame().GetInputManager().RemoveActionListener("MenuTabRight", EActionTrigger.DOWN, NextTab);
#ifdef WORKBENCH
		GetGame().GetInputManager().RemoveActionListener(UIConstants.MENU_ACTION_BACK_WB, EActionTrigger.DOWN, Close);
#endif
	}

	override void OnMenuUpdate(float tDelta)
	{
		super.OnMenuUpdate(tDelta);

		GetGame().GetInputManager().ActivateContext(ASH_AdminComponent.INPUT_CONTEXT);

		if (m_PendingSlider)
		{
			m_fPendingTimer -= tDelta;
			if (m_fPendingTimer <= 0)
				FlushPendingSlider();
		}

		m_fStatsTimer -= tDelta;
		if (m_fStatsTimer > 0)
			return;

		m_fStatsTimer = STATS_INTERVAL;
		UpdateLiveText();
	}

	protected void BuildTabs()
	{
		foreach (int index, string name : TAB_NAMES)
		{
			SCR_ButtonTextComponent button = AddButton(m_wTabs, name, ASH_DevButton.Local("tab", index), true);
			button.SetToggleable(true);
			m_aTabButtons.Insert(button);
		}
	}

	protected void PreviousTab()
	{
		ShowTab((s_eTab + TAB_NAMES.Count() - 1) % TAB_NAMES.Count());
	}

	protected void NextTab()
	{
		ShowTab((s_eTab + 1) % TAB_NAMES.Count());
	}

	protected void ShowTab(ASH_EDevTab tab)
	{
		FlushPendingSlider();
		s_eTab = tab;

		foreach (int index, SCR_ButtonTextComponent button : m_aTabButtons)
		{
			button.SetToggled(index == tab, false, false);
		}

		ClearContent();

		switch (tab)
		{
			case ASH_EDevTab.PLAYER:
				BuildPlayerTab();
				break;
			case ASH_EDevTab.TELEPORT:
				BuildTeleportTab();
				break;
			case ASH_EDevTab.ITEMS:
				BuildItemsTab();
				break;
			case ASH_EDevTab.WORLD:
				BuildWorldTab();
				break;
		}

		m_fStatsTimer = 0;
		if (tab < m_aTabButtons.Count())
			GetGame().GetWorkspace().SetFocusedWidget(m_aTabButtons[tab].GetRootWidget());
	}

	protected void ClearContent()
	{
		m_wStats = null;
		m_wTargetName = null;
		m_wTargetPosition = null;
		m_wClock = null;
		m_wItemList = null;
		m_Search = null;
		m_CoordX = null;
		m_CoordZ = null;
		m_Broadcast = null;
		m_mSliders.Clear();

		Widget child = m_wContent.GetChildren();
		while (child)
		{
			Widget next = child.GetSibling();
			child.RemoveFromHierarchy();
			child = next;
		}
	}

	protected void BuildTargetRow()
	{
		Widget row = AddRow();
		m_wTargetName = AddText(row, string.Empty, TEXT_LAYOUT, true);
		AddButton(row, "Previous", ASH_DevButton.Local("target", -1), false);
		AddButton(row, "Next", ASH_DevButton.Local("target", 1), false);
		AddButton(row, "Me", ASH_DevButton.Local("target", 0), false);
	}

	protected void BuildPlayerTab()
	{
		BuildTargetRow();

		m_wStats = AddText(m_wContent, string.Empty);

		Widget row = AddRow();
		AddButton(row, "Heal", ASH_DevButton.Remote(ASH_EAdminAction.HEAL));
		AddButton(row, "Reset stats", ASH_DevButton.Remote(ASH_EAdminAction.RESET_STATS));
		AddButton(row, "God mode", ASH_DevButton.Remote(ASH_EAdminAction.GOD));
		AddButton(row, "Kill", ASH_DevButton.Remote(ASH_EAdminAction.KILL));

		row = AddRow();
		AddButton(row, "Infect", ASH_DevButton.Remote(ASH_EAdminAction.INFECT));
		AddButton(row, "Flu", ASH_DevButton.Remote(ASH_EAdminAction.FLU));
		AddButton(row, "Poison", ASH_DevButton.Remote(ASH_EAdminAction.POISON));
		AddButton(row, "Cure", ASH_DevButton.Remote(ASH_EAdminAction.CURE));
		AddButton(row, "Start bleeding", ASH_DevButton.Remote(ASH_EAdminAction.BLEED));

		row = AddRow();
		AddButton(row, "Give test kit", ASH_DevButton.Remote(ASH_EAdminAction.KIT));
		AddButton(row, "Strip inventory", ASH_DevButton.Remote(ASH_EAdminAction.STRIP));

		row = AddRow();
		AddButton(row, "Humanity -2500", ASH_DevButton.Remote(ASH_EAdminAction.ADD_HUMANITY, -2500));
		AddButton(row, "Humanity +2500", ASH_DevButton.Remote(ASH_EAdminAction.ADD_HUMANITY, 2500));

		AddHeading("Set stats");
		ASH_SurvivalComponent survival = GetTargetSurvival();

		float blood = ASH_SurvivalComponent.BLOOD_UNITS;
		float food = 100;
		float water = 100;
		float temperature = ASH_SurvivalComponent.TEMPERATURE_START;
		float wetness;
		if (survival)
		{
			blood = survival.GetBlood();
			food = survival.GetFood() * 100;
			water = survival.GetWater() * 100;
			temperature = survival.GetTemperature();
			wetness = survival.GetWetness() * 100;
		}

		AddSlider("Blood", ASH_EAdminAction.SET_BLOOD, 0, ASH_SurvivalComponent.BLOOD_UNITS, 100, blood, "%1");
		AddSlider("Food", ASH_EAdminAction.SET_FOOD, 0, 100, 1, food, "%1 %");
		AddSlider("Water", ASH_EAdminAction.SET_WATER, 0, 100, 1, water, "%1 %");
		AddSlider("Temperature", ASH_EAdminAction.SET_TEMPERATURE, ASH_SurvivalComponent.TEMPERATURE_MIN, ASH_SurvivalComponent.TEMPERATURE_MAX, 0.5, temperature, "%1 C");
		AddSlider("Wetness", ASH_EAdminAction.SET_WETNESS, 0, 100, 1, wetness, "%1 %");

		AddHeading("Debug");
		row = AddRow();
		AddButton(row, "Toggle debug overlay", ASH_DevButton.Local("debug"));
	}

	protected void BuildTeleportTab()
	{
		BuildTargetRow();
		m_wTargetPosition = AddText(m_wContent, string.Empty);

		Widget row = AddRow();
		AddButton(row, "Open map and pick a spot", ASH_DevButton.Local("map"), true);
		AddButton(row, "Random beach", ASH_DevButton.Remote(ASH_EAdminAction.BEACH), false);

		AddHeading("Coordinates");
		row = AddRow();
		m_CoordX = AddEditBox(row, "X");
		m_CoordZ = AddEditBox(row, "Z");
		AddButton(row, "Teleport", ASH_DevButton.Local("coords"), false);

		AddPlaces();
		AddCrashSites();

		AddHeading("Players");
		PlayerManager playerManager = GetGame().GetPlayerManager();
		array<int> playerIds = {};
		playerManager.GetPlayers(playerIds);
		int localId = SCR_PlayerController.GetLocalPlayerId();

		foreach (int playerId : playerIds)
		{
			row = AddRow();
			string name = playerManager.GetPlayerName(playerId);
			if (playerId == localId)
				name += " (you)";

			AddText(row, name, TEXT_LAYOUT, true);
			AddButton(row, "Select", ASH_DevButton.Local("select", playerId), false);
			if (playerId == localId)
				continue;

			AddButton(row, "Watch", ASH_DevButton.Local("watch", playerId), false);
			AddButton(row, "Go to", ASH_DevButton.Remote(ASH_EAdminAction.GOTO, target: playerId), false);
			AddButton(row, "Bring", ASH_DevButton.Remote(ASH_EAdminAction.BRING, target: playerId), false);
		}
	}

	protected void AddCrashSites()
	{
		array<string> names = {};
		array<vector> positions = {};
		ASH_AdminComponent.GetPoints("helicopter", names, positions);
		ASH_AdminComponent.GetPoints("crash", names, positions);
		ASH_AdminComponent.GetPoints("house", names, positions);
		if (positions.IsEmpty())
			return;

		AddHeading("Crash sites, helicopters and player houses");
		Widget row = AddRow();
		foreach (int i, vector position : positions)
		{
			string label = string.Format("%1 (X %2 Z %3)", names[i], ASH_AdminActions.WholeNumber(position[0]), ASH_AdminActions.WholeNumber(position[2]));
			AddButton(row, label, ASH_DevButton.Remote(ASH_EAdminAction.TELEPORT, position[0] + 12, position[2]));
		}
	}

	protected void AddPlaces()
	{
		SCR_EditableEntityCore core = SCR_EditableEntityCore.Cast(SCR_EditableEntityCore.GetInstance(SCR_EditableEntityCore));
		if (!core)
			return;

		set<SCR_EditableEntityComponent> entities = new set<SCR_EditableEntityComponent>();
		core.GetAllEntities(entities);

		map<string, vector> places = new map<string, vector>();
		foreach (SCR_EditableEntityComponent editable : entities)
		{
			if (!editable || editable.GetEntityType() != EEditableEntityType.COMMENT)
				continue;

			IEntity owner = editable.GetOwner();
			SCR_MapDescriptorComponent descriptor = SCR_MapDescriptorComponent.Cast(owner.FindComponent(SCR_MapDescriptorComponent));
			if (!descriptor || !descriptor.Item())
				continue;

			string name = WidgetManager.Translate(descriptor.Item().GetDisplayName());
			if (name.IsEmpty() || places.Contains(name))
				continue;

			places.Insert(name, owner.GetOrigin());
		}

		if (places.IsEmpty())
			return;

		array<string> names = {};
		foreach (string placeName, vector position : places)
		{
			names.Insert(placeName);
		}

		names.Sort();
		AddHeading("Places");

		Widget row;
		foreach (int i, string placeName : names)
		{
			if (i % 4 == 0)
				row = AddRow();

			vector position = places.Get(placeName);
			AddButton(row, placeName, ASH_DevButton.Remote(ASH_EAdminAction.TELEPORT, position[0], position[2]));
		}
	}

	protected void BuildItemsTab()
	{
		BuildTargetRow();

		Widget row = AddRow();
		Widget searchRoot = GetGame().GetWorkspace().CreateWidgets(SEARCH_LAYOUT, row);
		LayoutSlot.SetSizeMode(searchRoot, LayoutSizeMode.Fill);
		m_Search = SCR_EditBoxComponent.Cast(searchRoot.FindHandler(SCR_EditBoxComponent));
		if (m_Search)
		{
			m_Search.SetValue(s_sSearch);
			m_Search.m_OnTextChange.Insert(OnSearchChanged);
			m_Search.m_OnConfirm.Insert(OnSearchConfirmed);
		}

		row = AddRow();
		AddText(row, "Amount", TEXT_LAYOUT);
		foreach (int amount : SPAWN_AMOUNTS)
		{
			SCR_ButtonTextComponent button = AddButton(row, string.Format(" x%1 ", amount), ASH_DevButton.Local("count", amount));
			button.SetToggleable(true);
			button.SetToggled(amount == s_iSpawnCount, false, false);
		}

		string mode = "Into inventory";
		if (s_bSpawnOnGround)
			mode = "On the ground";

		AddButton(row, "Place: " + mode, ASH_DevButton.Local("place"));

		row = AddRow();
		foreach (string category : CATEGORY_FILTERS)
		{
			SCR_ButtonTextComponent filter = AddButton(row, category, ASH_DevButton.Local("category", 0, category));
			filter.SetToggleable(true);
			filter.SetToggled(category == s_sCategory || (category == "All" && s_sCategory.IsEmpty()), false, false);
		}

		m_wItemList = GetGame().GetWorkspace().CreateWidget(WidgetType.VerticalLayoutWidgetTypeID, WidgetFlags.VISIBLE, new Color(1, 1, 1, 1), 0, m_wContent);
		RefreshItemList();
	}

	protected void RefreshItemList()
	{
		if (!m_wItemList)
			return;

		Widget child = m_wItemList.GetChildren();
		while (child)
		{
			Widget next = child.GetSibling();
			child.RemoveFromHierarchy();
			child = next;
		}

		array<string> needles = {};
		string search = s_sSearch;
		search.ToLower();
		search.Split(" ", needles, true);

		ASH_EAdminAction action = ASH_EAdminAction.SPAWN;
		if (s_bSpawnOnGround)
			action = ASH_EAdminAction.SPAWN_GROUND;

		int shown;
		int matches;
		foreach (string entry : ASH_ItemCatalog.ENTRIES)
		{
			string haystack = entry;
			haystack.ToLower();

			bool matched = true;
			foreach (string needle : needles)
			{
				if (!haystack.Contains(needle))
				{
					matched = false;
					break;
				}
			}

			if (!matched)
				continue;

			if (!MatchesCategory(entry))
				continue;

			matches++;
			if (shown >= MAX_ITEM_RESULTS)
				continue;

			array<string> parts = {};
			entry.Split("|", parts, false);
			if (parts.Count() < 3)
				continue;

			Widget row = AddRow(m_wItemList);
			AddButton(row, parts[1], ASH_DevButton.Remote(action, s_iSpawnCount, 0, parts[2]), true);
			AddText(row, parts[0], TEXT_LAYOUT);
			shown++;
		}

		if (matches > shown)
			AddText(m_wItemList, string.Format("%1 more, type to narrow it down", matches - shown));
		else if (matches == 0)
			AddText(m_wItemList, "Nothing found");
	}

	protected bool MatchesCategory(string entry)
	{
		if (s_sCategory.IsEmpty() || s_sCategory == "All")
			return true;

		int separator = entry.IndexOf("|");
		string group = entry.Substring(0, separator);
		switch (s_sCategory)
		{
			case "Ashfall":
				return group == "Ashfall";
			case "Weapons":
				return group == "Rifles" || group == "Machine guns" || group == "Handguns" || group == "Launchers" || group == "Grenades" || group == "Explosives" || group == "Attachments";
			case "Ammo":
				return group == "Magazines" || group == "Ammo";
			case "Medical":
				return group == "Medicine";
			case "Food":
				return group == "Food";
			case "Gear":
				return group == "Equipment" || group == "Misc" || group == "Tools";
			case "Clothing":
				return group == "Backpacks" || group == "Vests" || group == "Headgear" || group == "Uniforms" || group == "Footwear";
			case "Vehicles":
				return group == "Vehicles";
		}

		return true;
	}

	protected void BuildWorldTab()
	{
		AddHeading("Time");
		m_wClock = AddText(m_wContent, string.Empty);

		Widget row = AddRow();
		AddButton(row, "Night 00:00", ASH_DevButton.Remote(ASH_EAdminAction.TIME, 0));
		AddButton(row, "Dawn 06:00", ASH_DevButton.Remote(ASH_EAdminAction.TIME, 6));
		AddButton(row, "Noon 12:00", ASH_DevButton.Remote(ASH_EAdminAction.TIME, 12));
		AddButton(row, "Dusk 18:00", ASH_DevButton.Remote(ASH_EAdminAction.TIME, 18));
		AddButton(row, "Evening 21:00", ASH_DevButton.Remote(ASH_EAdminAction.TIME, 21));
		AddSlider("Hour", ASH_EAdminAction.TIME, 0, 23.75, 0.25, GetCurrentHour(), "%1 h");

		AddHeading("Weather");
		row = AddRow();
		foreach (string state : ASH_AdminActions.WEATHER_STATES)
		{
			AddButton(row, state, ASH_DevButton.Remote(ASH_EAdminAction.WEATHER, text: state));
		}

		AddButton(row, "Dynamic", ASH_DevButton.Remote(ASH_EAdminAction.WEATHER));

		AddHeading("Survival");
		AddSlider("Drain rate", ASH_EAdminAction.RATE, 0, 50, 0.5, ASH_SurvivalGlobals.s_fRateMultiplier, "x%1");
		row = AddRow();
		AddButton(row, "Pause / resume drain", ASH_DevButton.Remote(ASH_EAdminAction.PAUSE));
		AddButton(row, "Toggle debug overlay", ASH_DevButton.Local("debug"));

		AddHeading("Loot");
		row = AddRow();
		AddButton(row, "Spawn loot nearby now", ASH_DevButton.Remote(ASH_EAdminAction.LOOT_SPAWN));
		AddButton(row, "Remove all loot", ASH_DevButton.Remote(ASH_EAdminAction.LOOT_CLEAR));

		AddHeading("Zombies");
		row = AddRow();
		AddButton(row, "Spawn 3 near target", ASH_DevButton.Remote(ASH_EAdminAction.ZOMBIES_SPAWN, 3));
		AddButton(row, "Remove all zombies", ASH_DevButton.Remote(ASH_EAdminAction.ZOMBIES_CLEAR));
		AddButton(row, "Spawning on / off", ASH_DevButton.Remote(ASH_EAdminAction.ZOMBIES_TOGGLE));
		AddButton(row, "Horde at target", ASH_DevButton.Remote(ASH_EAdminAction.HORDE));

		AddHeading("Houses (place anywhere, no kit or limit)");
		row = AddRow();
		foreach (int houseIndex, string houseLabel : HOUSE_LABELS)
		{
			if (houseIndex == 4 || houseIndex == 6 || houseIndex == 10)
				row = AddRow();

			AddButton(row, houseLabel, ASH_DevButton.Local("house", houseIndex));
		}

		AddButton(row, "Remove house near target", ASH_DevButton.Remote(ASH_EAdminAction.HOUSE_REMOVE));

		AddHeading("Vehicles");
		row = AddRow();
		AddButton(row, "Refill abandoned vehicles", ASH_DevButton.Remote(ASH_EAdminAction.VEHICLES_REFILL));
		AddButton(row, "Crash site near target", ASH_DevButton.Remote(ASH_EAdminAction.CRASH_SITE));

		AddHeading("All players");
		row = AddRow();
		AddButton(row, "Heal everyone", ASH_DevButton.Remote(ASH_EAdminAction.HEAL_ALL));

		AddHeading("Message all players");
		row = AddRow();
		m_Broadcast = AddEditBox(row, "Text", "Server restart in 10 minutes");
		AddButton(row, "Send", ASH_DevButton.Local("say"), false);

		AddHeading("Camera and editor");
		row = AddRow();
		AddButton(row, "Free camera (F6 to leave)", ASH_DevButton.Local("freecam"));
		AddButton(row, "Game Master", ASH_DevButton.Local("gamemaster"));
		AddButton(row, "Photo mode", ASH_DevButton.Local("photo"));
	}

	protected void OnButtonClicked(SCR_ButtonBaseComponent button)
	{
		ASH_DevButton data = ASH_DevButton.Cast(button.GetData());
		if (!data)
			return;

		if (!data.m_bRemote)
		{
			HandleLocal(data);
			return;
		}

		int target = data.m_iTarget;
		if (target < 0)
			target = GetTargetId();

		Send(data.m_eAction, target, data.m_fA, data.m_fB, data.m_sText);
	}

	protected void HandleLocal(ASH_DevButton data)
	{
		switch (data.m_sCommand)
		{
			case "tab":
				ShowTab(data.m_fA);
				return;
			case "target":
				CycleTarget(data.m_fA);
				return;
			case "select":
				s_iTargetId = data.m_fA;
				ShowTab(s_eTab);
				return;
			case "count":
				s_iSpawnCount = data.m_fA;
				ShowTab(s_eTab);
				return;
			case "category":
				s_sCategory = data.m_sText;
				ShowTab(s_eTab);
				return;
			case "place":
				s_bSpawnOnGround = !s_bSpawnOnGround;
				ShowTab(s_eTab);
				return;
			case "debug":
				if (ASH_Debug.Toggle())
					SetStatus(true, "Debug overlay on");
				else
					SetStatus(true, "Debug overlay off");
				return;
			case "map":
				ASH_TeleportMapMenuUI.Open(GetTargetId());
				return;
			case "coords":
				TeleportToCoordinates();
				return;
			case "say":
				if (m_Broadcast && !m_Broadcast.GetValue().IsEmpty())
					Send(ASH_EAdminAction.BROADCAST, 0, 0, 0, m_Broadcast.GetValue());
				return;
			case "watch":
				WatchPlayer(data.m_fA);
				return;
			case "freecam":
				ToggleFreeCamera();
				return;
			case "house":
				PlaceHouse(data.m_fA);
				return;
			case "gamemaster":
				OpenEditor(false);
				return;
			case "photo":
				OpenEditor(true);
				return;
		}
	}

	protected void PlaceHouse(int index)
	{
		if (index < 0 || index >= HOUSE_PREFABS.Count())
			return;

		Close();
		ASH_HousePlacement.StartAdmin(HOUSE_PREFABS[index], HOUSE_PREVIEWS[index], HOUSE_RADII[index]);
	}

	protected void CycleTarget(int direction)
	{
		if (direction == 0)
		{
			s_iTargetId = SCR_PlayerController.GetLocalPlayerId();
			ShowTab(s_eTab);
			return;
		}

		array<int> playerIds = {};
		GetGame().GetPlayerManager().GetPlayers(playerIds);
		if (playerIds.IsEmpty())
			return;

		int index = playerIds.Find(GetTargetId());
		index = (index + direction + playerIds.Count()) % playerIds.Count();
		s_iTargetId = playerIds[index];
		ShowTab(s_eTab);
	}

	protected void TeleportToCoordinates()
	{
		if (!m_CoordX || !m_CoordZ)
			return;

		string x = m_CoordX.GetValue();
		string z = m_CoordZ.GetValue();
		if (x.IsEmpty() || z.IsEmpty())
		{
			SetStatus(false, "Enter both X and Z");
			return;
		}

		Send(ASH_EAdminAction.TELEPORT, GetTargetId(), x.ToFloat(), z.ToFloat());
	}

	protected void WatchPlayer(int playerId)
	{
		IEntity character = GetGame().GetPlayerManager().GetPlayerControlledEntity(playerId);
		if (!character)
		{
			SetStatus(false, "That player is dead or too far away to watch");
			return;
		}

		if (!ASH_FreeCamera.StartAt(character.GetOrigin() + Vector(0, 3, -6)))
		{
			SetStatus(false, "Free camera could not start");
			return;
		}

		Close();
	}

	protected void ToggleFreeCamera()
	{
		if (!ASH_FreeCamera.Toggle())
		{
			SetStatus(false, "Free camera could not start");
			return;
		}

		Close();
	}

	protected void OpenEditor(bool photo)
	{
		SCR_EditorManagerEntity editorManager = SCR_EditorManagerEntity.GetInstance();
		if (!editorManager)
		{
			SetStatus(false, "The editor is not available in this scenario");
			return;
		}

		if (photo)
		{
			if (Replication.IsRunning())
			{
				SetStatus(false, "Photo mode only works in single player");
				return;
			}

			editorManager.SetCurrentMode(EEditorMode.PHOTO);
		}
		else
		{
			if (editorManager.IsLimited())
			{
				SetStatus(false, "You have no Game Master rights here");
				return;
			}

			editorManager.SetCurrentMode(false);
		}

		Close();
		editorManager.Open();
	}

	protected void OnSliderChanged(SCR_SliderComponent slider, float value)
	{
		if (m_bSyncing || !m_mSliders.Contains(slider))
			return;

		if (m_PendingSlider && m_PendingSlider != slider)
			FlushPendingSlider();

		m_PendingSlider = slider;
		m_fPendingValue = value;
		m_fPendingTimer = SLIDER_SEND_DELAY;
	}

	protected void FlushPendingSlider()
	{
		if (!m_PendingSlider)
			return;

		int action;
		if (m_mSliders.Find(m_PendingSlider, action))
			Send(action, GetTargetId(), m_fPendingValue);

		m_PendingSlider = null;
	}

	protected void OnSearchChanged(string text)
	{
		if (!m_Search)
			return;

		s_sSearch = m_Search.GetValue();
		RefreshItemList();
	}

	protected void OnSearchConfirmed(SCR_EditBoxComponent editBox, string text)
	{
		OnSearchChanged(text);
	}

	protected void Send(ASH_EAdminAction action, int target, float a = 0, float b = 0, string text = string.Empty)
	{
		ASH_AdminComponent admin = ASH_AdminComponent.GetLocal();
		if (!admin)
		{
			SetStatus(false, "No admin component on the player controller");
			return;
		}

		SetStatus(true, "...");
		admin.Request(action, target, a, b, text);
	}

	protected void OnResult(bool ok, string message)
	{
		SetStatus(ok, message);
	}

	protected void SetStatus(bool ok, string message)
	{
		if (!m_wStatus)
			return;

		m_wStatus.SetText(message);
		if (ok)
			m_wStatus.SetColor(Color.FromSRGBA(200, 220, 200, 255));
		else
			m_wStatus.SetColor(Color.FromSRGBA(255, 120, 100, 255));
	}

	protected void UpdateLiveText()
	{
		int targetId = GetTargetId();
		IEntity target = GetGame().GetPlayerManager().GetPlayerControlledEntity(targetId);

		if (m_wTargetName)
			m_wTargetName.SetText(string.Format("Target: %1  (#%2)", ASH_AdminActions.GetPlayerName(targetId), targetId));

		if (m_wTargetPosition)
		{
			if (target)
			{
				vector position = target.GetOrigin();
				m_wTargetPosition.SetText(string.Format("Position: X %1   Z %2   height %3 m", ASH_AdminActions.WholeNumber(position[0]), ASH_AdminActions.WholeNumber(position[2]), ASH_AdminActions.WholeNumber(position[1])));
			}
			else
			{
				m_wTargetPosition.SetText("Position: unknown (dead or too far away)");
			}
		}

		if (m_wStats)
			m_wStats.SetText(FormatStats(ASH_SurvivalComponent.Find(target)) + FormatHumanity(targetId));

		if (m_wClock)
		{
			float hour = GetCurrentHour();
			int hours = Math.Floor(hour);
			int minutes = Math.Floor((hour - hours) * 60);
			m_wClock.SetText(string.Format("World time %1:%2   drain x%3%4", hours.ToString(2), minutes.ToString(2), ASH_SurvivalGlobals.s_fRateMultiplier, PausedSuffix()) + FormatWorldCounts());
		}
	}

	protected string FormatWorldCounts()
	{
		string text;
		ASH_ZombieManagerComponent zombies = ASH_ZombieManagerComponent.GetInstance();
		if (zombies && Replication.IsServer())
			text += string.Format("   zombies %1", zombies.GetZombieCount());

		ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
		if (loot && Replication.IsServer())
			text += string.Format("   loot %1", loot.GetLootCount());

		ASH_VehicleManagerComponent vehicles = ASH_VehicleManagerComponent.GetInstance();
		if (vehicles && Replication.IsServer())
			text += string.Format("   vehicles %1", vehicles.GetVehicleCount());

		return text;
	}

	protected string PausedSuffix()
	{
		if (ASH_SurvivalGlobals.s_bPaused)
			return " (paused)";

		return string.Empty;
	}

	protected string FormatStats(ASH_SurvivalComponent survival)
	{
		if (!survival)
			return "No survival data (dead or too far away)";

		string text = string.Format("Blood %1   Food %2%   Water %3%   Temp %4 C   Wet %5%",
			ASH_AdminActions.WholeNumber(survival.GetBlood()),
			ASH_AdminActions.WholeNumber(survival.GetFood() * 100),
			ASH_AdminActions.WholeNumber(survival.GetWater() * 100),
			survival.GetTemperature().ToString(-1, 1),
			ASH_AdminActions.WholeNumber(survival.GetWetness() * 100));

		array<string> flags = {};
		if (survival.IsInfected())
			flags.Insert("infected");

		if (survival.HasFlu())
			flags.Insert("flu");

		if (survival.IsPoisoned())
			flags.Insert("poisoned");

		if (survival.HasFlag(ASH_ESurvivalFlags.BLEEDING))
			flags.Insert("bleeding");

		if (survival.IsGodMode())
			flags.Insert("god mode");

		if (survival.HasFlag(ASH_ESurvivalFlags.SHELTERED))
			flags.Insert("sheltered");

		if (survival.HasFlag(ASH_ESurvivalFlags.IN_RAIN))
			flags.Insert("in rain");

		if (flags.IsEmpty())
			return text;

		string joined;
		foreach (int i, string flag : flags)
		{
			if (i > 0)
				joined += ", ";

			joined += flag;
		}

		return text + "\n" + joined;
	}

	protected string FormatHumanity(int playerId)
	{
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (!stats)
			return string.Empty;

		return string.Format("\nHumanity %1 (%2)   murders %3   bandit kills %4   zombie kills %5   alive %6 min   life #%7", stats.GetHumanity(), stats.GetStanding(), stats.GetMurders(), stats.GetBanditKills(), stats.GetZombieKills(), ASH_AdminActions.WholeNumber(stats.GetMinutesAlive()), stats.GetLives());
	}

	protected ASH_SurvivalComponent GetTargetSurvival()
	{
		return ASH_SurvivalComponent.Find(GetGame().GetPlayerManager().GetPlayerControlledEntity(GetTargetId()));
	}

	protected float GetCurrentHour()
	{
		ChimeraWorld world = GetGame().GetWorld();
		if (!world)
			return 12;

		TimeAndWeatherManagerEntity weather = world.GetTimeAndWeatherManager();
		if (!weather)
			return 12;

		return weather.GetTime().ToTimeOfTheDay();
	}

	protected Widget AddRow(Widget parent = null)
	{
		if (!parent)
			parent = m_wContent;

		Widget row = GetGame().GetWorkspace().CreateWidgets(ROW_LAYOUT, parent);
		LayoutSlot.SetPadding(row, 0, 3, 0, 3);
		return row;
	}

	protected TextWidget AddText(Widget parent, string text, ResourceName layout = TEXT_LAYOUT, bool fill = false)
	{
		Widget root = GetGame().GetWorkspace().CreateWidgets(layout, parent);
		TextWidget widget = TextWidget.Cast(root);
		if (!widget)
			widget = TextWidget.Cast(root.FindAnyWidget("Text"));

		if (widget)
			widget.SetText(text);

		LayoutSlot.SetPadding(root, 0, 2, 12, 2);
		LayoutSlot.SetVerticalAlign(root, LayoutVerticalAlign.Center);
		if (fill)
			LayoutSlot.SetSizeMode(root, LayoutSizeMode.Fill);

		return widget;
	}

	protected void AddHeading(string text)
	{
		Widget root = GetGame().GetWorkspace().CreateWidgets(HEADING_LAYOUT, m_wContent);
		TextWidget widget = TextWidget.Cast(root);
		if (widget)
			widget.SetText(text);

		LayoutSlot.SetPadding(root, 0, 16, 0, 4);
	}

	protected SCR_ButtonTextComponent AddButton(Widget parent, string label, ASH_DevButton data, bool fill = true)
	{
		Widget root = GetGame().GetWorkspace().CreateWidgets(BUTTON_LAYOUT, parent);
		SCR_ButtonTextComponent button = SCR_ButtonTextComponent.FindButtonTextComponent(root);
		button.SetText(label);
		button.SetData(data);
		button.m_OnClicked.Insert(OnButtonClicked);

		LayoutSlot.SetPadding(root, 0, 0, 8, 0);
		if (fill)
			LayoutSlot.SetSizeMode(root, LayoutSizeMode.Fill);

		Widget sizeLayout = root.FindAnyWidget("SizeLayout");
		SizeLayoutWidget size = SizeLayoutWidget.Cast(sizeLayout);
		if (size)
		{
			size.EnableHeightOverride(true);
			size.SetHeightOverride(36);
			if (!fill)
			{
				size.EnableWidthOverride(true);
				size.SetWidthOverride(130);
			}
		}

		return button;
	}

	protected SCR_EditBoxComponent AddEditBox(Widget parent, string label, string placeholder = "0")
	{
		Widget root = GetGame().GetWorkspace().CreateWidgets(EDIT_LAYOUT, parent);
		LayoutSlot.SetSizeMode(root, LayoutSizeMode.Fill);
		LayoutSlot.SetPadding(root, 0, 0, 12, 0);

		SCR_EditBoxComponent editBox = SCR_EditBoxComponent.Cast(root.FindHandler(SCR_EditBoxComponent));
		if (editBox)
		{
			editBox.SetLabel(label);
			editBox.SetPlaceholderText(placeholder);
		}

		return editBox;
	}

	protected void AddSlider(string label, ASH_EAdminAction action, float min, float max, float step, float value, string format)
	{
		Widget root = GetGame().GetWorkspace().CreateWidgets(SLIDER_LAYOUT, m_wContent);
		LayoutSlot.SetPadding(root, 0, 3, 0, 3);

		SCR_SliderComponent slider = SCR_SliderComponent.Cast(root.FindHandler(SCR_SliderComponent));
		if (!slider)
			return;

		m_bSyncing = true;
		slider.SetLabel(label);
		slider.SetMin(min);
		slider.SetMax(max);
		slider.SetStep(step);
		slider.SetFormatText(format);
		slider.SetValue(Math.Round(value / step) * step, false);
		m_bSyncing = false;

		m_mSliders.Insert(slider, action);
		slider.m_OnChanged.Insert(OnSliderChanged);
	}
}
