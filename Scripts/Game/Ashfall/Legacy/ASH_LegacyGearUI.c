modded enum ChimeraMenuPreset
{
	ASH_LegacyGear
}

modded class SCR_InventoryStorageManagerComponent
{
	bool ASH_Allowed()
	{
		ChimeraCharacter actor = ChimeraCharacter.Cast(GetOwner());
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(actor);
		return actor && survival && !survival.IsRestrained() && !survival.IsSurrendered() && m_bInventoryAccessAllowed && actor.GetCharacterController().GetLifeState() == ECharacterLifeState.ALIVE;
	}

	bool ASH_CanOpen()
	{
		ChimeraCharacter actor = ChimeraCharacter.Cast(GetOwner());
		return ASH_Allowed() && actor == SCR_PlayerController.GetLocalControlledEntity() && !ASH_HousePlacement.IsActive();
	}

	override void OpenInventory()
	{
		if (!ASH_Legacy.Gear())
		{
			super.OpenInventory();
			return;
		}

		MenuManager menus = GetGame().GetMenuManager();
		if (!ASH_CanOpen() || menus.IsAnyMenuOpen() || menus.IsAnyDialogOpen())
		{
			GetStorageToOpen();
			return;
		}
		menus.OpenMenu(ChimeraMenuPreset.ASH_LegacyGear);
	}

	override void CloseInventory()
	{
		if (ASH_Legacy.Gear())
			GetGame().GetMenuManager().CloseMenuByPreset(ChimeraMenuPreset.ASH_LegacyGear);
		else
			super.CloseInventory();
	}
}

// Group only single-use supplies with no per-instance health, magazine or child state.
// Both arrows retain a real entity index. Grouping never mutates quantities.
class ASH_LegacyRow
{
	int Left = -1;
	int Right = -1;
	int Outside;
	int Carried;
	int Focus;
}

class ASH_LegacyGearUI : ChimeraMenuBase
{
	protected SCR_InventoryStorageManagerComponent m_Manager;
	protected SCR_CharacterInventoryStorageComponent m_Kit;
	protected CharacterVicinityComponent m_Near;
	protected ChimeraCharacter m_Player;
	protected IEntity m_Anchor;
	protected IEntity m_Child;
	protected IEntity m_Worn;
	protected bool m_External;
	protected bool m_FromGround;
	protected bool m_Inside;
	protected bool m_Bag;
	protected bool m_Raised;
	protected bool m_Opened;
	protected bool m_KeyHeld;
	protected bool m_Popup;
	protected float m_Tick;
	protected float m_Age;
	protected string m_Message;
	protected int m_First;
	protected int m_Grid;
	protected int m_MaxGrid;
	protected IEntity m_Selected;
	protected ref ASH_LegacyTiles m_UI;
	protected ref ASH_LegacyEndpoint m_Left = new ASH_LegacyEndpoint();
	protected ref ASH_LegacyEndpoint m_Right = new ASH_LegacyEndpoint();
	protected ref array<IEntity> m_List = {};
	protected ref array<IEntity> m_Medical = {};
	protected ref array<ref ASH_LegacyRow> m_Rows = {};
	protected ref ASH_LegacyOperation m_Pending;

	override void OnMenuOpen()
	{
		super.OnMenuOpen();
		m_Player = ChimeraCharacter.Cast(SCR_PlayerController.GetLocalControlledEntity());
		if (!m_Player)
			return;
		m_Manager = SCR_InventoryStorageManagerComponent.Cast(m_Player.FindComponent(SCR_InventoryStorageManagerComponent));
		m_Near = CharacterVicinityComponent.Cast(m_Player.FindComponent(CharacterVicinityComponent));
		if (!m_Manager || !m_Near)
			return;
		m_Kit = m_Manager.GetCharacterStorage();
		if (!m_Kit)
			return;

		m_Anchor = m_Manager.GetStorageToOpen();
		if (!m_Anchor)
			m_Anchor = m_Near.GetItemOfInterest();
		m_External = m_Anchor != null;
		m_UI = new ASH_LegacyTiles(GetRootWidget(), this);
		float width, height;
		WorkspaceWidget workspace = GetGame().GetWorkspace();
		workspace.GetScreenSize(width, height);
		m_UI.Scale = Math.Min(m_UI.Scale, Math.Min(workspace.DPIUnscale(width) / 1180, workspace.DPIUnscale(height) / 756));
		CharacterControllerComponent controller = m_Player.GetCharacterController();
		m_Raised = controller.IsWeaponRaised();
		controller.SetWeaponADS(false);
		controller.SetGadgetRaisedModeWanted(false);
		if (controller.GetInputContext() && controller.GetInputContext().GetThrow())
			controller.SetThrow(false, true);
		controller.SetWeaponRaised(false);
		m_Opened = true;
		m_KeyHeld = true;
		m_Manager.m_OnInventoryOpenInvoker.Invoke(true);
		Refresh();
	}

	override void OnMenuClose()
	{
		if (m_Pending)
			m_Pending.Menu = null;
		if (m_Near)
		{
			m_Near.SetItemOfInterest(null);
			m_Near.ManipulationComplete();
		}
		if (m_Manager && m_Opened)
		{
			m_Manager.SetLootStorage(null);
			m_Manager.m_OnInventoryOpenInvoker.Invoke(false);
			if (m_Manager.ASH_CanOpen() && m_Player)
				m_Player.GetCharacterController().SetWeaponRaised(m_Raised);
		}
		if (m_UI)
		{
			m_UI.Begin();
			m_UI.End();
		}
		super.OnMenuClose();
	}

	override void OnMenuFocusGained()
	{
		super.OnMenuFocusGained();
		GetGame().GetInputManager().AddActionListener(UIConstants.MENU_ACTION_BACK, EActionTrigger.DOWN, Back);
	}

	override void OnMenuFocusLost()
	{
		GetGame().GetInputManager().RemoveActionListener(UIConstants.MENU_ACTION_BACK, EActionTrigger.DOWN, Back);
		super.OnMenuFocusLost();
	}

	protected void Back()
	{
		if (m_Popup)
			m_Popup = false;
		else if (m_FromGround)
		{
			m_FromGround = false;
			m_Anchor = null;
			m_External = false;
			m_Bag = false;
			ResetSelection();
		}
		else if (m_Inside)
		{
			m_Child = null;
			m_Inside = false;
			m_Bag = false;
			ResetSelection();
		}
		else
		{
			Close();
			return;
		}
		Refresh();
	}

	protected BaseInventoryStorageComponent Store(IEntity entity)
	{
		if (!entity)
			return null;
		return BaseInventoryStorageComponent.Cast(entity.FindComponent(SCR_UniversalInventoryStorageComponent));
	}

	protected bool Valid()
	{
		if (!m_Player || !m_Manager || !m_Kit || !m_Near || !m_Manager.ASH_CanOpen())
			return false;
		if (m_Bag && (!m_Worn || !Store(m_Worn) || m_Worn != m_Kit.GetClothFromArea(LoadoutBackpackArea)))
			return false;
		if (!m_External)
			return true;
		if (!m_Anchor || ASH_Legacy.Parent(m_Anchor) || ASH_VehicleLockComponent.Blocks(m_Anchor))
			return false;
		if (vector.Distance(m_Player.GetOrigin(), m_Anchor.GetOrigin()) > m_Near.GetDiscoveryRadius())
			return false;
		ChimeraCharacter corpse = ChimeraCharacter.Cast(m_Anchor);
		if (corpse)
			return corpse.GetCharacterController().GetLifeState() == ECharacterLifeState.DEAD;
		BaseInventoryStorageComponent storage = Store(m_Anchor);
		if (!storage || !ASH_LegacyStorage.Accessible(storage))
			return false;
		if (m_Inside)
			return m_Child && ASH_Legacy.Settings().OpenCargoPacks && ASH_Legacy.Parent(m_Child) == storage && Store(m_Child) && ASH_LegacyStorage.Accessible(Store(m_Child));
		return true;
	}

	override void OnMenuUpdate(float tDelta)
	{
		super.OnMenuUpdate(tDelta);
		if (!m_Opened || !Valid())
		{
			Close();
			return;
		}
		InputManager input = GetGame().GetInputManager();
		input.ActivateContext("ASH_LegacyGearContext");
		bool held = input.GetActionValue("ASH_LegacyGear") > 0;
		if (held && !m_KeyHeld)
		{
			Close();
			return;
		}
		m_KeyHeld = held;
		m_Tick += tDelta;
		if (m_Pending)
		{
			m_Age += tDelta;
			if (m_Age > 8)
				m_Message = "Awaiting server confirmation";
		}
		if (m_Tick >= 0.4)
			Refresh();
	}

	protected void ResetSelection()
	{
		m_Selected = null;
		m_Popup = false;
		m_Message = "";
		m_First = 0;
		m_Grid = 0;
	}

	protected void Refresh()
	{
		if (!Valid() || (m_External && !ASH_LegacyStorage.WorldAccess(m_Player, m_Anchor)))
		{
			Close();
			return;
		}
		m_Tick = 0;
		m_Worn = m_Kit.GetClothFromArea(LoadoutBackpackArea);
		m_Left = new ASH_LegacyEndpoint();
		m_Right = new ASH_LegacyEndpoint();
		m_Right.Actor = m_Player;
		if (m_External)
		{
			if (m_Inside)
				m_Left.Store = Store(m_Child);
			else if (ChimeraCharacter.Cast(m_Anchor))
				m_Left.Actor = m_Anchor;
			else
				m_Left.Store = Store(m_Anchor);
			if (m_Bag)
			{
				m_Right.Actor = null;
				m_Right.Store = Store(m_Worn);
			}
		}
		else if (m_Bag)
			m_Left.Store = Store(m_Worn);
		else
			m_Left.Ground = true;

		if (m_Left.Ground)
		{
			array<IEntity> nearby = {};
			m_Near.GetAvailableItems(nearby);
			foreach (IEntity entity : nearby)
			{
				if (!entity || entity.GetParent() || ASH_Legacy.Parent(entity) || !entity.FindComponent(InventoryItemComponent))
					continue;
				if (ChimeraCharacter.Cast(entity) || Vehicle.Cast(entity) || ASH_LimitedStorageComponent.Cast(Store(entity)))
					continue;
				m_Left.Items.Insert(entity);
			}
		}
		else
			m_Left.Read();
		m_Right.Read();
		m_List.Clear();
		m_List.InsertAll(m_Left.Items);
		foreach (IEntity item : m_Right.Items)
		{
			if (item && !m_List.Contains(item))
				m_List.Insert(item);
		}
		if (!m_List.Contains(m_Selected))
		{
			m_Selected = null;
			m_Popup = false;
		}
		Rows();
		m_First = Math.Clamp(m_First, 0, Math.Max(0, m_Rows.Count() - 17));
		Paint();
	}

	protected void Rows()
	{
		m_Rows.Clear();
		map<string, ASH_LegacyRow> grouped = new map<string, ASH_LegacyRow>();
		foreach (int n, IEntity item : m_List)
		{
			if (!item)
				continue;
			string key = ASH_Legacy.Prefab(item);
			bool unit = (key.Contains("/Food/") || key.Contains("/Drinks/")) && key.Contains("/ASH_") && !item.FindComponent(DamageManagerComponent) && !item.FindComponent(BaseInventoryStorageComponent) && !item.FindComponent(BaseMagazineComponent);
			ASH_LegacyRow row;
			if (unit)
				row = grouped.Get(key);
			if (!row)
			{
				row = new ASH_LegacyRow();
				m_Rows.Insert(row);
				row.Focus = n;
				if (unit)
					grouped.Set(key, row);
			}
			if (m_Left.Items.Contains(item))
			{
				row.Outside++;
				if (row.Left < 0 || item == m_Selected)
					row.Left = n;
			}
			else
			{
				row.Carried++;
				if (row.Right < 0 || item == m_Selected)
					row.Right = n;
			}
			if (item == m_Selected)
				row.Focus = n;
		}
	}

	void Finished(ASH_LegacyOperation operation, bool success)
	{
		if (m_Pending != operation)
			return;
		m_Pending = null;
		m_Message = "";
		if (!success)
			m_Message = "Transfer refused. Check room and access.";
		else if (!operation.Item)
			m_Message = "Waiting for inventory update";
		m_Tick = 1;
	}

	protected void Transfer(bool take)
	{
		if (m_Pending || !m_Selected || !Valid())
			return;
		ASH_LegacyEndpoint from = m_Right;
		ASH_LegacyEndpoint to = m_Left;
		if (take)
		{
			from = m_Left;
			to = m_Right;
		}
		if (!from.Contains(m_Selected) || (m_Bag && m_Selected == m_Worn))
			return;
		ASH_LegacyOperation operation = new ASH_LegacyOperation();
		operation.Item = m_Selected;
		operation.Menu = this;
		m_Age = 0;
		m_Pending = operation;
		m_Message = "Moving " + NameOf(m_Selected);
		operation.Other = to.Exchange(m_Selected);
		ASH_PlayerRequestsComponent requests = ASH_PlayerRequestsComponent.GetLocal();
		IEntity bag;
		if (m_Bag)
			bag = m_Worn;
		if (!requests || !requests.ASH_Move(operation, m_Anchor, m_Child, bag, take))
			Finished(operation, false);
	}

	protected string Verb(IEntity item)
	{
		if (!item)
			return "";
		if (ASH_LegacyStorage.IsPack(item))
		{
			if (item == m_Worn && Store(item) && !m_Bag)
				return "Open bag";
			if (m_Left.Contains(item) && Store(item) && (m_Left.Ground || (ASH_LegacyStorage.IsCargo(m_Left.Store) && ASH_Legacy.Settings().OpenCargoPacks)))
				return "Open pack";
			return "";
		}
		if (!m_Right.Actor || !m_Right.Contains(item))
			return "";
		BaseInventoryStorageComponent mount = ASH_LegacyUse.Mount(m_Player);
		if (mount && ASH_LegacyUse.Accessory(item) && m_Manager.CanMoveItemToStorage(item, mount))
			return "Attach";
		if (item.FindComponent(BaseWeaponComponent) && m_Kit.CanUseItem(item))
			return "Equip";
		SCR_ConsumableEffectHealthItems effect = ASH_LegacyUse.Effect(item);
		if (effect && !effect.AllowsInventoryUseWithoutHitZone())
		{
			if (!ASH_LegacyUse.Zone(m_Player, effect))
				return "";
		}
		else if (!m_Kit.CanUseItem_Inventory(item) && !m_Kit.CanUseItem(item))
			return "";
		if (item.FindComponent(MagazineComponent))
			return "Reload";
		ResourceName name = ASH_Legacy.Prefab(item);
		if (name.Contains("/Food/"))
			return "Eat";
		if (name.Contains("/Drinks/") || name.Contains("/Canteens/"))
			return "Drink";
		return "Use";
	}

	protected IEntity Removable()
	{
		BaseInventoryStorageComponent mount = ASH_LegacyUse.Mount(m_Player);
		if (!mount || !m_Right.Actor || mount.GetOwner() != m_Selected || !m_Right.Contains(m_Selected))
			return null;
		array<IEntity> attached = {};
		mount.GetAll(attached, false);
		foreach (IEntity part : attached)
		{
			if (part && ASH_LegacyUse.Accessory(part) && m_Manager.CanRemoveItemFromStorage(part, mount))
				return part;
		}
		return null;
	}

	protected void AccessoryMove(IEntity part, bool detach)
	{
		BaseInventoryStorageComponent mount = ASH_LegacyUse.Mount(m_Player);
		if (!part || !mount || m_Pending)
			return;
		ASH_LegacyOperation operation = new ASH_LegacyOperation();
		operation.Item = part;
		operation.Menu = this;
		m_Pending = operation;
		m_Age = 0;
		ASH_PlayerRequestsComponent requests = ASH_PlayerRequestsComponent.GetLocal();
		if (!requests || !requests.ASH_Move(operation, mount.GetOwner(), null, null, detach))
			Finished(operation, false);
	}

	protected void Use()
	{
		string action = Verb(m_Selected);
		if (action.IsEmpty())
			return;
		if (action == "Open pack")
		{
			if (m_Left.Ground)
			{
				m_Anchor = m_Selected;
				m_FromGround = true;
				m_External = true;
			}
			else
			{
				m_Child = m_Selected;
				m_Inside = true;
			}
			m_Bag = false;
			ResetSelection();
		}
		else if (action == "Open bag")
		{
			m_Bag = !m_Bag;
			ResetSelection();
		}
		else if (action == "Attach")
			AccessoryMove(m_Selected, false);
		else if (ASH_LegacyUse.Effect(m_Selected))
		{
			if (ASH_LegacyUse.Begin(m_Player, m_Selected))
				Close();
			else
				m_Message = "Cannot use this item now";
		}
		else if (m_Kit.UseItem(m_Selected, ESlotFunction.TYPE_GENERIC, SCR_EUseContext.FROM_INVENTORY))
			Close();
		else
			m_Message = "Cannot use this item now";
	}

	void Click(string command, int index, int button)
	{
		if (!Valid() || button > 1)
			return;
		if (command == "close")
		{
			Close();
			return;
		}
		if (m_Pending)
			return;
		if (m_External && !ASH_LegacyStorage.WorldAccess(m_Player, m_Anchor))
		{
			Close();
			return;
		}
		m_Message = "";
		m_Popup = false;
		if (index >= 0 && m_List.IsIndexValid(index))
			m_Selected = m_List[index];
		if (button == 1)
			m_Popup = !Verb(m_Selected).IsEmpty();
		else if (command == "take" || command == "give")
			Transfer(command == "take");
		else if (command == "bag")
		{
			m_Bag = !m_Bag;
			ResetSelection();
		}
		else if (command == "back")
		{
			Back();
			return;
		}
		else if (command == "detach")
			AccessoryMove(Removable(), true);
		else if (command == "use")
		{
			Use();
			m_Tick = 1;
			return;
		}
		Refresh();
	}

	void Scroll(int wheel, int index)
	{
		int step = 1;
		if (wheel > 0)
			step = -1;
		if (index == -2 || index == -3)
			m_Grid = Math.Clamp(m_Grid + step, 0, m_MaxGrid);
		else
			m_First += step;
		m_Popup = false;
		Refresh();
	}

	protected UIInfo Info(IEntity item)
	{
		InventoryItemComponent comp = InventoryItemComponent.Cast(item.FindComponent(InventoryItemComponent));
		if (comp && comp.GetAttributes())
			return comp.GetAttributes().GetUIInfo();
		return null;
	}

	protected string NameOf(IEntity item)
	{
		if (!item)
			return "";
		UIInfo info = Info(item);
		string name;
		if (info)
			name = WidgetManager.Translate(info.GetName());
		ASH_LegacyRule rule = ASH_Legacy.Item(item);
		if (name.IsEmpty() && rule)
			name = rule.Label;
		if (name.IsEmpty())
			name = FilePath.StripExtension(FilePath.StripPath(ASH_Legacy.Prefab(item)));
		BaseMagazineComponent mag = BaseMagazineComponent.Cast(item.FindComponent(BaseMagazineComponent));
		BaseWeaponComponent weapon = BaseWeaponComponent.Cast(item.FindComponent(BaseWeaponComponent));
		if (weapon)
		{
			mag = weapon.GetCurrentMagazine();
			BaseWeaponManagerComponent weapons = m_Player.GetCharacterController().GetWeaponManagerComponent();
			if (weapons && weapons.GetCurrentWeapon() == weapon)
				name = "* " + name;
		}
		if (mag)
			name += string.Format("  [%1/%2]", mag.GetAmmoCount(), mag.GetMaxAmmoCount());
		return name;
	}
	protected string Summary(BaseInventoryStorageComponent storage)
	{
		string label = NameOf(storage.GetOwner());
		ASH_LegacyCapacity cap = ASH_LegacyStorage.Limits(storage);
		if (!cap || !ASH_Legacy.Slots())
			return label;
		int used, guns, bags;
		foreach (IEntity entity : m_Left.Items)
		{
			ASH_LegacyRule rule = ASH_Legacy.Item(entity);
			if (!rule)
				return label + "   /   unmapped contents";
			if (rule.Kind == "pack")
				bags++;
			else if (rule.Weapon())
			{
				guns++;
				if (ASH_LegacyStorage.IsPack(storage.GetOwner()))
					used += rule.Cost;
			}
			else
				used += rule.Cost;
		}
		return label + string.Format("   %1/%2   W %3/%4   B %5/%6", used, cap.Cells, guns, cap.Weapons, bags, cap.Packs);
	}

	protected void Paint()
	{
		m_UI.Begin();
		m_MaxGrid = 0;
		m_UI.Draw(-562,-347,1124,694,"",0xF5090C07);
		m_UI.Draw(-562,-347,1124,39,"  GEAR",0xFF303A1A,"",-1,null,25);
		m_Medical.Clear();
		if (m_Right.Actor && ASH_Legacy.Slots() && ASH_LegacyStorage.Medical(m_Right.Items, m_Medical))
		{
			m_UI.Draw(72,-345,140,34,"MEDICAL",0x00596540,"",-1,null,16);
			for (int k = 0; k < 6; k++)
			{
				if (k < m_Medical.Count())
					Cell(m_Medical[k],214 + k * 56,-345,53,34);
				else
					m_UI.Draw(214 + k * 56,-345,53,34,"",0xFF161C0F);
			}
		}
		if (m_Right.Store)
			m_UI.Draw(232,-346,317,36,NameOf(m_Right.Store.GetOwner()),0x00596540);
		string source = "Ground";
		if (m_Left.Store)
			source = Summary(m_Left.Store);
		else if (m_Left.Actor)
			source = "Body";
		m_UI.Draw(-549,-303,432,30,source,0xFF161C0F);
		string heading = "Kit";
		if (m_Right.Store)
			heading = "Bag";
		m_UI.Draw(-113,-303,48,30,heading,0xFF161C0F);
		int end = Math.Min(m_Rows.Count(), m_First + 17);
		for (int n = m_First; n < end; n++)
		{
			ASH_LegacyRow row = m_Rows[n];
			IEntity item = m_List[row.Focus];
			if (!item)
				continue;
			int y = -271 + (n - m_First) * 29;
			int tint = 0xCE141A0D;
			if (item == m_Selected)
				tint = 0xFF334418;
			m_UI.Draw(-482,y,350,28,NameOf(item),tint,"select",row.Focus);
			if (row.Outside)
			{
				m_UI.Draw(-549,y,32,28,row.Outside.ToString(),tint,"select",row.Left);
				if (!m_Pending && !(m_Right.Store && ASH_LegacyStorage.IsPack(item)))
					m_UI.Draw(-131,y,34,28," >",0xFF253317,"take",row.Left);
			}
			if (row.Carried)
			{
				m_UI.Draw(-96,y,31,28,row.Carried.ToString(),tint,"select",row.Right);
				if (!m_Pending && (!m_Bag || item != m_Worn) && !(m_Left.Store && ASH_LegacyStorage.IsPack(m_Left.Store.GetOwner()) && ASH_LegacyStorage.IsPack(item)))
					m_UI.Draw(-516,y,33,28," <",0xFF253317,"give",row.Right);
			}
		}

		string counts = string.Format("  %1 items     /     %2 carried", m_Left.Items.Count(), m_Right.Items.Count());
		if (m_Left.Items.Count() == 1)
			counts = string.Format("  1 item     /     %1 carried", m_Right.Items.Count());
		if (m_Rows.Count() > 17)
			counts += string.Format("       %1-%2 / %3", m_First + 1, end, m_Rows.Count());
		m_UI.Draw(-549,225,484,28,counts,0xFF121A0D);
		if (m_Right.Store)
			Group(NameOf(m_Worn), "bag", -298, 8, 8);
		else
		{
			m_UI.Draw(-48,-303,592,26,"EQUIPMENT",0xFF161C0F);
			Position("primary","Primary",-48,-274,242);
			Position("sidearm","Sidearm",197,-274,157);
			Position("pack","Pack",357,-274,187);
			array<string> devices = {"map","compass","watch","binoculars","medical"};
			array<string> titles = {"Map","Compass","Watch","Optics","Medical"};
			foreach (int d, string device : devices)
			{
				Position(device,titles[d],-48 + 119*d,-194,116);
			}
			Group("UPPER","upper",-110,6,2);
			Group("LOWER","lower",54,8,1);
			Group("TOOLBELT","tool",150,12,1);
		}
		string detail = m_Message;
		string verb = Verb(m_Selected);
		if (m_Selected && detail.IsEmpty())
		{
			detail = NameOf(m_Selected);
			ASH_LegacyRule rule = ASH_Legacy.Item(m_Selected);
			if (rule && ASH_Legacy.Slots())
				detail += string.Format("     %1   /   %2 packed", rule.Kind, rule.Cost);
			UIInfo info = Info(m_Selected);
			if (info && !info.GetDescription().IsEmpty())
				detail += "    /    " + WidgetManager.Translate(info.GetDescription());
		}
		m_UI.Draw(-550,258,1096,36,detail,0xFF080B06,"",-1,null,16);
		if (Store(m_Worn))
		{
			string bag = "Open bag";
			if (m_Bag)
				bag = "Close bag";
			m_UI.Draw(-550,300,152,36,bag,0xFF263118,"bag");
		}
		if (m_Inside || m_FromGround)
			m_UI.Draw(-390,300,110,36,"Back",0xFF263118,"back");
		if (!verb.IsEmpty() && !m_Pending && (verb != "Open bag" || m_Popup))
		{
			if (m_Popup)
				m_UI.Draw(195,212,176,40,verb,0xFF364518,"use");
			else
				m_UI.Draw(195,300,176,36,verb,0xFF263118,"use");
		}
		IEntity part = Removable();
		if (!m_Pending && part)
			m_UI.Draw(-270,300,455,36,"Remove " + NameOf(part),0xFF263118,"detach");
		m_UI.Draw(379,300,167,36,"Close",0xFF263118,"close");
		m_UI.End();
	}

	protected void Position(string kind, string title, int x, int y, int width)
	{
		foreach (IEntity item : m_Right.Items)
		{
			ASH_LegacyRule rule = ASH_Legacy.Item(item);
			if (rule && rule.Kind == kind)
			{
				Cell(item,x,y,width,77);
				return;
			}
		}
		if (ASH_Legacy.Slots() && kind != "gps" && kind != "nvg")
			m_UI.Draw(x,y,width,77,title,0xFF13190F,"",-1,null,16,0xFF949D82);
	}

	protected void Cell(IEntity item, int x, int y, int width, int height)
	{
		int tint = 0xFF10150F;
		if (item == m_Selected)
			tint = 0xFF334418;
		m_UI.Draw(x,y,width,height,"",tint,"select",m_List.Find(item),item);
	}

	protected void Group(string title, string kind, int y, int columns, int rows)
	{
		array<IEntity> cells = {};
		array<bool> reserved = {};
		foreach (IEntity item : m_Right.Items)
		{
			ASH_LegacyRule rule = ASH_Legacy.Item(item);
			if (!item || m_Medical.Contains(item) || (kind != "bag" && (!rule || rule.Kind != kind)))
				continue;
			int cost = 1;
			if (rule && ASH_Legacy.Slots())
				cost = rule.Cost;
			for (int c = 0; c < cost; c++)
			{
				cells.Insert(item);
				reserved.Insert(c != 0);
			}
		}
		int limit = ASH_LegacyStorage.PersonalLimit(kind);
		if (kind == "bag")
		{
			ASH_LegacyCapacity capacity = ASH_LegacyStorage.Limits(m_Right.Store);
			if (capacity)
				limit = capacity.Cells;
			else
				limit = 0;
		}
		int total = cells.Count();
		if (ASH_Legacy.Slots())
		{
			title += string.Format("     %1 / %2", total, limit);
			total = Math.Max(total, limit);
		}
		int remainingRows = Math.Max(0, Math.Ceil(total / (1.0 * columns)) - rows);
		m_MaxGrid = Math.Max(m_MaxGrid, remainingRows);
		int skip = Math.Min(m_Grid, remainingRows);
		if (remainingRows)
			title += string.Format("      rows %1-%2", skip + 1, skip + rows);
		m_UI.Draw(-48,y,592,26,title,0xFF161C0F,"",-2);
		int width = 594 / columns;
		int stop = Math.Min(total, (skip + rows) * columns);
		for (int n = skip * columns; n < stop; n++)
		{
			int x = -48 + (n % columns) * width;
			int top = y + 29 + (n / columns - skip) * 66;
			if (!cells.IsIndexValid(n))
				m_UI.Draw(x,top,width-3,63,"",0xFF12170F,"",-2);
			else if (reserved[n])
				m_UI.Draw(x,top,width-3,63,"//",0xFF384032,"select",m_List.Find(cells[n]));
			else
				Cell(cells[n],x,top,width-3,63);
		}
	}
}
