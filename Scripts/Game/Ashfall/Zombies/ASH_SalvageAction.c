class ASH_SalvageAction : ScriptedUserAction
{
	[Attribute("0")]
	protected int m_iMode;

	protected static const ResourceName ARCHIVE = "{C3CA1D21A6B36ED7}Prefabs/Items/Medicine/IvanArchive/ASH_IvanArchive.et";
	protected static const ResourceName BOOK = "{DF3B0671FB10649B}Prefabs/Items/Medicine/BloodGroups/ASH_BloodGroups.et";
	protected static const ResourceName BAG = "{F4967F4917D247D9}Prefabs/Items/Medicine/EmptyBloodBag/ASH_EmptyBloodBag.et";
	protected static const ResourceName GLOVES = "{F47671032010BD25}Prefabs/Items/Medicine/MedicalGloves/ASH_MedicalGloves.et";
	protected static const ResourceName RAGS = "{B6799E77558DD773}Prefabs/Items/Medicine/ClothBandage/ASH_ClothBandage.et";
	protected static const ResourceName PART = "{DE1EBEBD4A90B7F8}Prefabs/Items/Medicine/ZombiePart/ASH_ZombiePart.et";
	protected static const ResourceName SAMPLE = "{BE59910907235F9A}Prefabs/Items/Medicine/ZombieSample/ASH_ZombieSample.et";
	protected static const ref array<ResourceName> BLADES = {
		"{98C79F5FAE12F9B6}Prefabs/Weapons/Attachments/Bayonets/Bayonet_6Kh4.et",
		"{558117556F3880A8}Prefabs/Weapons/Attachments/Bayonets/Bayonet_M9.et",
		"{3F1B1BAD1F6DDC28}Prefabs/Weapons/Attachments/Bayonets/Bayonet_VZ58/Bayonet_VZ58_v1.et",
		"{F4B9ADFE20D0D6B8}Prefabs/Weapons/Attachments/Bayonets/Bayonet_VZ58/Bayonet_VZ58_v2.et",
		"{1125E1072C3541D3}Prefabs/Weapons/Attachments/Bayonets/Bayonet_VZ58/Bayonet_VZ58_v3.et"
	};

	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter body = ChimeraCharacter.Cast(GetOwner());
		return body && ASH_ZombieComponent.Find(body) && body.GetCharacterController() && body.GetCharacterController().GetLifeState() == ECharacterLifeState.DEAD;
	}

	protected IEntity FindSupply(array<IEntity> items, ResourceName resource)
	{
		foreach (IEntity item : items)
		{
			if (item && item.GetPrefabData() && item.GetPrefabData().GetPrefabName() == resource)
				return item;
		}

		return null;
	}

	protected string Requirements(array<IEntity> items)
	{
		if (m_iMode == 2)
		{
			if (!FindSupply(items, BOOK) || !FindSupply(items, BAG))
				return "Carry Human Blood Groups and an empty blood bag.";

			return string.Empty;
		}

		if (m_iMode == 1 && !FindSupply(items, ARCHIVE))
			return "Carry Dr. Ivan's archive.";

		foreach (ResourceName blade : BLADES)
		{
			if (FindSupply(items, blade))
				return string.Empty;
		}

		return "Carry a bayonet.";
	}

	override bool CanBePerformedScript(IEntity user)
	{
		if (!user || !CanBeShownScript(user))
			return false;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return false;

		array<IEntity> items = {};
		storage.GetItems(items);
		string reason = Requirements(items);
		if (reason.IsEmpty())
			return true;

		SetCannotPerformReason(reason);
		return false;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !pOwnerEntity || pOwnerEntity != GetOwner() || !pUserEntity || m_iMode < 0 || m_iMode > 2)
			return;

		ChimeraCharacter actor = ChimeraCharacter.Cast(pUserEntity);
		if (!actor || !actor.GetCharacterController() || actor.GetCharacterController().GetLifeState() != ECharacterLifeState.ALIVE || actor.IsInVehicle())
			return;

		if (vector.Distance(actor.GetOrigin(), pOwnerEntity.GetOrigin()) > 3 || !CanBePerformedScript(actor))
			return;

		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(actor);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		ASH_ZombieManagerComponent manager = ASH_ZombieManagerComponent.GetInstance();
		if (!stats || !manager)
			return;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(actor.FindComponent(SCR_InventoryStorageManagerComponent));
		array<IEntity> items = {};
		storage.GetItems(items);
		ResourceName reward = RAGS;
		float chance = 0.4;
		if (m_iMode == 1)
		{
			reward = PART;
			chance = 0.18;
		}
		else if (m_iMode == 2)
		{
			reward = SAMPLE;
			chance = 0.18;
		}

		if (!storage.CanInsertResource(reward))
		{
			stats.ShowMessage("Salvage", "Make room in your inventory and try again.");
			return;
		}

		float diedAt;
		if (!manager.ClaimBody(pOwnerEntity, diedAt))
			return;

		if (m_iMode == 2)
		{
			IEntity bag = FindSupply(items, BAG);
			if (!bag || !storage.TryDeleteItem(bag))
			{
				manager.ReleaseBody(pOwnerEntity, diedAt);
				return;
			}
		}

		bool found = Math.RandomFloat01() < chance;
		if (found && !storage.TrySpawnPrefabToStorage(reward))
		{
			if (m_iMode == 2 && !storage.TrySpawnPrefabToStorage(BAG))
				ASH_WorldUtils.SpawnPrefab(BAG, actor.GetOrigin());

			manager.ReleaseBody(pOwnerEntity, diedAt);
			stats.ShowMessage("Salvage", "Make room in your inventory and try again.");
			return;
		}

		string message = "Nothing usable.";
		if (found)
		{
			message = "Recovered a cloth bandage.";
			if (m_iMode == 1)
				message = "Recovered a zombie part.";
			else if (m_iMode == 2)
				message = "Recovered a zombie sample.";
		}

		if (m_iMode == 1)
		{
			IEntity gloves = FindSupply(items, GLOVES);
			ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(actor);
			if (gloves)
			{
				if (Math.RandomFloat01() < 0.2 && storage.TryDeleteItem(gloves))
					message += " Your gloves tore.";
			}
			else if (survival && !survival.IsGodMode() && Math.RandomFloat01() < 0.1)
			{
				survival.SetInfected(true);
				message += " You are infected.";
			}
		}

		manager.FinishSalvage(pOwnerEntity, actor);
		stats.ShowMessage("Salvage", message);
	}
}
