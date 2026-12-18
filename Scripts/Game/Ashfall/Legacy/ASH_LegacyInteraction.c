// Vanilla still collects, aggregates, rechecks, starts, progresses and cancels object actions.
modded class SCR_InteractionHandlerComponent
{
	protected Widget m_ASHRoot;
	protected ref ASH_LegacyTiles m_ASHTiles;
	protected ref array<BaseUserAction> m_ASHRows = {};
	protected ref array<bool> m_ASHAllowed = {};
	protected ref array<IEntity> m_ASHWeapons = {};
	protected float m_ASHTime;
	protected int m_ASHIndex;
	protected bool m_ASHHeld;
	protected bool m_ASHDown;
	protected bool m_ASHGearDown;
	protected bool m_ASHCapture;
	protected bool m_ASHActive;

	override protected void AggregateActions(array<BaseUserAction> actionsList, array<bool> canPerformList)
	{
		super.AggregateActions(actionsList, canPerformList);
		if (!m_ASHActive)
			return;

		BaseUserAction previous;
		if (m_ASHTime > 0 && m_ASHRows.IsIndexValid(m_ASHIndex))
			previous = m_ASHRows[m_ASHIndex];
		if (previous && actionsList.Contains(previous))
			m_ASHIndex = actionsList.Find(previous);
		else if (m_ASHTime > 0 && m_ASHIndex >= m_ASHRows.Count())
			m_ASHIndex += actionsList.Count() - m_ASHRows.Count();
		m_ASHRows.Copy(actionsList);
		m_ASHAllowed.Copy(canPerformList);
		if (m_bIsPerforming)
			return;
		if (m_ASHTime <= 0)
			m_ASHIndex = 0;
		if (actionsList.IsIndexValid(m_ASHIndex))
		{
			m_iSelectedActionIndex = m_ASHIndex;
			if (m_pLastUserAction != actionsList[m_ASHIndex])
			{
				m_pLastUserAction = null;
				m_bPerformAction = false;
			}
		}
	}

	protected void ASH_Clear()
	{
		m_ASHTime = 0;
		m_ASHIndex = 0;
		m_ASHRows.Clear();
		m_ASHWeapons.Clear();
		if (m_ASHHeld)
			m_bPerformAction = false;
		m_ASHHeld = false;
		m_ASHActive = false;
		if (m_ASHRoot)
			m_ASHRoot.SetVisible(false);
	}

	override protected void OnControlledEntityChanged(IEntity from, IEntity to)
	{
		ASH_Clear();
		m_ASHCapture = false;
		m_ASHDown = false;
		m_ASHGearDown = false;
		if (m_ASHRoot)
			m_ASHRoot.RemoveFromHierarchy();
		m_ASHRoot = null;
		m_ASHTiles = null;
		super.OnControlledEntityChanged(from, to);
	}

	protected void ASH_Gear(IEntity actor)
	{
		SCR_InventoryStorageManagerComponent manager = SCR_InventoryStorageManagerComponent.Cast(actor.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!manager)
			return;
		foreach (BaseUserAction action : m_ASHRows)
		{
			if (!action || (!SCR_OpenStorageAction.Cast(action) && !SCR_OpenVehicleStorageAction.Cast(action) && !SCR_LootDeadBodyAction.Cast(action)))
				continue;
			if (action.CanBeShown(actor) && action.CanBePerformed(actor))
			{
				manager.SetStorageToOpen(action.GetOwner());
				break;
			}
		}
		manager.OpenInventory();
	}

	protected void ASH_Switches(ChimeraCharacter character)
	{
		m_ASHWeapons.Clear();
		if (character.IsInVehicle())
			return;
		EquipedWeaponStorageComponent equipped = EquipedWeaponStorageComponent.Cast(character.FindComponent(EquipedWeaponStorageComponent));
		if (!equipped)
			return;
		BaseWeaponManagerComponent weapons = character.GetCharacterController().GetWeaponManagerComponent();
		array<IEntity> all = {};
		equipped.GetAll(all, false);
		foreach (IEntity item : all)
		{
			if (!item || ASH_Legacy.Parent(item) != equipped)
				continue;
			ASH_LegacyRule rule = ASH_Legacy.Item(item);
			if (!rule || !rule.Weapon())
				continue;
			if (weapons && weapons.GetCurrentWeapon() && weapons.GetCurrentWeapon().GetOwner() == item)
				continue;
			m_ASHWeapons.Insert(item);
		}
	}

	override protected void OnPostFrame(IEntity owner, IEntity controlledEntity, float timeSlice)
	{
		ChimeraCharacter actor = ChimeraCharacter.Cast(controlledEntity);
		InputManager input = GetGame().GetInputManager();
		if (!actor || !input || (!ASH_Legacy.Wheel() && !ASH_Legacy.Gear()) || !GetCanInteractScript(actor) || actor.IsInVehicleADS() || actor.GetCharacterController().IsWeaponADS() || ASH_HousePlacement.IsActive() || input.IsContextActive("MenuTextEditContext") || actor.GetCharacterController().GetLifeState() != ECharacterLifeState.ALIVE)
		{
			if (m_ASHActive)
				ASH_Clear();
			if (m_ASHCapture && input)
			{
				input.ActivateContext("ASH_LegacyConfirmContext");
				m_ASHCapture = input.GetActionValue("ASH_LegacyAccept") > 0 || input.GetActionValue("ASH_LegacyCancel") > 0;
			}
			super.OnPostFrame(owner, controlledEntity, timeSlice);
			return;
		}

		bool gear;
		if (ASH_Legacy.Gear())
		{
			input.ActivateContext("ASH_LegacyGearContext");
			bool g = input.GetActionValue("ASH_LegacyGear") > 0;
			gear = g && !m_ASHGearDown;
			m_ASHGearDown = g;
		}
		if (!ASH_Legacy.Wheel())
		{
			super.OnPostFrame(owner, controlledEntity, timeSlice);
			if (gear)
			{
				m_ASHRows.Clear();
				if (GetCurrentContext())
					GetFilteredActions(m_ASHRows, m_ASHAllowed);
				ASH_Gear(actor);
			}
			return;
		}

		m_ASHActive = true;
		input.ActivateContext("ASH_LegacyWheelContext");
		bool left = input.GetActionValue("ASH_LegacyAccept") > 0;
		bool middle = input.GetActionValue("ASH_LegacyDefault") > 0;
		bool cancel = input.GetActionValue("ASH_LegacyCancel") > 0 || input.GetActionValue("ASH_LegacyBack") > 0;
		bool pressed = middle || left;
		bool confirm = pressed && !m_ASHDown;
		m_ASHDown = pressed;
		if (m_ASHCapture || m_ASHTime > 0)
		{
			input.ActivateContext("ASH_LegacyConfirmContext");
			m_ASHCapture = left || cancel;
		}

		if (GetCurrentContext() != m_pLastContext)
		{
			m_ASHTime = 0;
			m_ASHRows.Clear();
			confirm = false;
		}

		if (!m_bIsPerforming)
			m_ASHTime -= timeSlice;
		if (cancel)
		{
			m_ASHTime = 0;
			m_bPerformAction = false;
			m_ASHHeld = false;
			confirm = false;
		}
		if (m_ASHTime <= 0)
			m_ASHIndex = 0;
		else
			ASH_Switches(actor);

		int step;
		if (input.GetActionValue("ASH_LegacyDown") > 0)
			step = 1;
		else if (input.GetActionValue("ASH_LegacyUp") > 0)
			step = -1;
		m_fSelectAction = 0;
		if (step && !m_bIsPerforming && !cancel)
		{
			ASH_Switches(actor);
			int total = m_ASHRows.Count() + m_ASHWeapons.Count() + 1;
			if (m_ASHTime > 0)
				m_ASHIndex = (m_ASHIndex + step + total) % total;
			m_ASHTime = ASH_Legacy.Settings().Timeout;
			input.ActivateContext("ASH_LegacyConfirmContext");
			confirm = false;
		}

		if (m_ASHTime > 0 && m_ASHIndex >= m_ASHRows.Count() + 1 + m_ASHWeapons.Count())
		{
			m_ASHIndex = 0;
			confirm = false;
		}
		if (m_ASHHeld && !pressed)
		{
			m_bPerformAction = false;
			m_ASHHeld = false;
		}
		if (confirm && !m_bIsPerforming && (middle || m_ASHTime > 0))
		{
			int extra = m_ASHIndex - m_ASHRows.Count();
			if (extra < 0 && m_ASHRows[m_ASHIndex] == m_pLastUserAction && m_ASHAllowed[m_ASHIndex])
			{
				m_bPerformAction = true;
				m_ASHHeld = true;
			}
			else if (m_ASHTime > 0 && extra == 0)
				gear = true;
			else if (m_ASHTime > 0 && m_ASHWeapons.IsIndexValid(extra - 1))
			{
				IEntity weapon = m_ASHWeapons[extra - 1];
				SCR_CharacterInventoryStorageComponent kit = SCR_CharacterInventoryStorageComponent.Cast(actor.FindComponent(SCR_CharacterInventoryStorageComponent));
				if (weapon && kit && EquipedWeaponStorageComponent.Cast(ASH_Legacy.Parent(weapon)) && kit.CanUseItem(weapon))
					kit.UseItem(weapon);
				m_ASHTime = 0;
			}
		}
		if (gear && !m_bIsPerforming)
		{
			m_bPerformAction = false;
			ASH_Gear(actor);
			ASH_Clear();
			return;
		}
		if (!GetCurrentContext())
			m_ASHRows.Clear();
		super.OnPostFrame(owner, controlledEntity, timeSlice);
		if (m_ASHHeld && !m_bIsPerforming)
			m_ASHTime = 0;
		ASH_Paint();
	}

	protected void ASH_Paint()
	{
		if (!m_ASHRoot)
		{
			m_ASHRoot = GetGame().GetWorkspace().CreateWidgets("{BA1148027100D102}UI/layouts/Menus/Ashfall/ASH_LegacyWheel.layout");
			m_ASHTiles = new ASH_LegacyTiles(m_ASHRoot);
		}
		m_ASHRoot.SetVisible(true);
		m_ASHTiles.Begin();
		if ((m_ASHTime <= 0 || m_ASHIndex < m_ASHRows.Count()) && m_pLastUserAction && m_ASHAllowed.IsIndexValid(m_iSelectedActionIndex) && m_ASHAllowed[m_iSelectedActionIndex])
		{
			string hint = "< >";
			if (SCR_OpenStorageAction.Cast(m_pLastUserAction) || SCR_OpenVehicleStorageAction.Cast(m_pLastUserAction))
				hint = "[+]";
			else if (SCR_PickUpItemAction.Cast(m_pLastUserAction))
				hint = "+";
			else if (SCR_LootAction.Cast(m_pLastUserAction))
				hint = "[?]";
			if (m_bIsPerforming && m_pLastUserAction.GetActionDuration() > 0)
				hint = string.Format("%1%%", Math.Round(100 * m_fCurrentProgress / m_pLastUserAction.GetActionDuration()));
			m_ASHTiles.Draw(0, -52, 86, 28, hint, 0x55151910, "", -1, null, 22, 0xFFCEEF92);
		}
		if (m_ASHTime > 0)
		{
			int first = Math.Max(0, m_ASHIndex - 8);
			int end = Math.Min(first + 10, m_ASHRows.Count() + 1 + m_ASHWeapons.Count());
			for (int n = first; n < end; n++)
			{
				string label = "Gear";
				int ink = 0xFFF3F4E6;
				if (n < m_ASHRows.Count())
				{
					if (!m_ASHRows[n])
						continue;
					label = m_ASHRows[n].GetActionName();
					if (!m_ASHAllowed[n])
						ink = 0xFFAAA99A;
				}
				else if (n > m_ASHRows.Count())
				{
					ASH_LegacyRule rule = ASH_Legacy.Item(m_ASHWeapons[n - m_ASHRows.Count() - 1]);
					if (!rule)
						continue;
					IEntity gun = m_ASHWeapons[n - m_ASHRows.Count() - 1];
					string weaponName = rule.Label;
					InventoryItemComponent comp = InventoryItemComponent.Cast(gun.FindComponent(InventoryItemComponent));
					if (comp && comp.GetAttributes() && comp.GetAttributes().GetUIInfo())
						weaponName = WidgetManager.Translate(comp.GetAttributes().GetUIInfo().GetName());
					label = "Switch to " + weaponName;
				}
				int tint = 0xC2080B06;
				if (n == m_ASHIndex)
					tint = 0xED263917;
				m_ASHTiles.Draw(1, (n - first) * 28, 334, 28, label, tint, "", -1, null, 19, ink);
			}
		}
		m_ASHTiles.End();
	}
}

modded class SCR_ActionMenuInteractionDisplay
{
	override void DisplayUpdate(IEntity owner, float timeSlice)
	{
		if (ASH_Legacy.Wheel() && m_wRoot)
		{
			m_wRoot.SetVisible(false);
			return;
		}
		super.DisplayUpdate(owner, timeSlice);
	}
}
