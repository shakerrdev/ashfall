// Match Reforger's hit-zone inventory route, including the asynchronous in-hand transition.
// Only the exact requested item can complete a pending use.
class ASH_LegacyUse
{
	protected static ref ASH_LegacyUse s_Pending;
	protected ChimeraCharacter m_Actor;
	protected SCR_CharacterControllerComponent m_Controller;
	protected IEntity m_Item;

	static ECharacterHitZoneGroup Zone(ChimeraCharacter actor, SCR_ConsumableEffectHealthItems effect)
	{
		array<ECharacterHitZoneGroup> groups = {ECharacterHitZoneGroup.UPPERTORSO, ECharacterHitZoneGroup.LOWERTORSO, ECharacterHitZoneGroup.HEAD, ECharacterHitZoneGroup.LEFTARM, ECharacterHitZoneGroup.RIGHTARM, ECharacterHitZoneGroup.LEFTLEG, ECharacterHitZoneGroup.RIGHTLEG};
		foreach (ECharacterHitZoneGroup group : groups)
		{
			if (effect.CanApplyEffectToHZ(actor, actor, group))
				return group;
		}
		return 0;
	}

	static SCR_ConsumableEffectHealthItems Effect(IEntity item)
	{
		SCR_ConsumableItemComponent consumable = SCR_ConsumableItemComponent.Cast(item.FindComponent(SCR_ConsumableItemComponent));
		if (consumable)
			return SCR_ConsumableEffectHealthItems.Cast(consumable.GetConsumableEffect());
		return null;
	}

	static bool Begin(ChimeraCharacter actor, IEntity item)
	{
		SCR_GadgetManagerComponent gadgets = SCR_GadgetManagerComponent.GetGadgetManager(actor);
		SCR_CharacterControllerComponent controller = SCR_CharacterControllerComponent.Cast(actor.GetCharacterController());
		if (!controller || !gadgets || controller.IsUsingItem() || controller.IsChangingItem() || s_Pending)
			return false;
		SCR_ConsumableItemComponent consumable = SCR_ConsumableItemComponent.Cast(item.FindComponent(SCR_ConsumableItemComponent));
		if (!consumable)
			return false;
		if (consumable.HandleInventoryUse(actor))
			return true;
		SCR_ConsumableEffectHealthItems effect = Effect(item);
		if (!effect || !Zone(actor, effect))
			return false;

		ASH_LegacyUse use = new ASH_LegacyUse();
		s_Pending = use;
		use.m_Controller = controller;
		use.m_Actor = actor;
		use.m_Item = item;
		controller.m_OnGadgetStateChangedInvoker.Insert(use.Changed);
		GetGame().GetCallqueue().CallLater(use.Clear, 5000, false);
		if (controller.GetRightHandItem() == item || controller.GetAttachedGadgetAtLeftHandSlot() == item)
			use.Changed(item, true, false);
		else
			GetGame().GetCallqueue().CallLater(use.Equip, 100, false);
		return true;
	}

	// Finish the menu close and weapon restore before requesting the hand animation.
	protected void Equip()
	{
		if (!m_Item || !m_Actor || !m_Controller || m_Actor != SCR_PlayerController.GetLocalControlledEntity())
		{
			Clear();
			return;
		}
		SCR_GadgetManagerComponent gadgets = SCR_GadgetManagerComponent.GetGadgetManager(m_Actor);
		SCR_InventoryStorageManagerComponent manager = SCR_InventoryStorageManagerComponent.Cast(m_Actor.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!gadgets || !manager || !manager.ASH_CanOpen() || !ASH_LegacyStorage.PersonalStore(ASH_Legacy.Parent(m_Item), m_Actor) || !m_Controller.CanEquipGadget(m_Item))
		{
			Clear();
			return;
		}
		gadgets.SetGadgetMode(m_Item, EGadgetMode.IN_HAND);
	}

	protected void Changed(IEntity gadget, bool held, bool ground)
	{
		if (!held)
			return;
		if (gadget == m_Item && gadget && !ground && m_Actor && m_Controller && m_Actor == SCR_PlayerController.GetLocalControlledEntity())
		{
			SCR_ConsumableEffectHealthItems effect = Effect(gadget);
			SCR_InventoryStorageManagerComponent manager = SCR_InventoryStorageManagerComponent.Cast(m_Actor.FindComponent(SCR_InventoryStorageManagerComponent));
			if (effect && manager && manager.ASH_CanOpen())
			{
				ECharacterHitZoneGroup group = Zone(m_Actor, effect);
				if (group)
					effect.ActivateEffect(m_Actor, m_Actor, gadget, effect.GetAnimationParameters(gadget, m_Actor, group));
			}
		}
		Clear();
	}

	protected void Clear()
	{
		if (m_Controller)
			m_Controller.m_OnGadgetStateChangedInvoker.Remove(Changed);
		GetGame().GetCallqueue().Remove(Equip);
		GetGame().GetCallqueue().Remove(Clear);
		if (s_Pending == this)
			s_Pending = null;
	}

	static BaseInventoryStorageComponent Mount(ChimeraCharacter actor)
	{
		BaseWeaponManagerComponent weapons = actor.GetCharacterController().GetWeaponManagerComponent();
		if (!weapons || !weapons.GetCurrentWeapon() || actor.IsInVehicle())
			return null;
		IEntity gun = weapons.GetCurrentWeapon().GetOwner();
		if (!EquipedWeaponStorageComponent.Cast(ASH_Legacy.Parent(gun)))
			return null;
		return BaseInventoryStorageComponent.Cast(gun.FindComponent(WeaponAttachmentsStorageComponent));
	}

	static bool Accessory(IEntity item)
	{
		InventoryItemComponent comp = InventoryItemComponent.Cast(item.FindComponent(InventoryItemComponent));
		return comp && comp.GetAttributes() && comp.GetAttributes().FindAttribute(WeaponAttachmentAttributes);
	}
}
