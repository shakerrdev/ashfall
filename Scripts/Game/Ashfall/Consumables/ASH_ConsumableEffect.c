[BaseContainerProps()]
class ASH_ConsumableEffect : SCR_ConsumableEffectHealthItems
{
	[Attribute("0", desc: "Food restored, 0-1 where 1 is a full stomach", category: "Ashfall")]
	protected float m_fFood;

	[Attribute("0", desc: "Water restored, 0-1 where 1 is fully hydrated", category: "Ashfall")]
	protected float m_fWater;

	[Attribute("0", desc: "Blood restored on the 12000 blood scale", category: "Ashfall")]
	protected float m_fBlood;

	[Attribute("0", desc: "Body temperature change in degrees Celsius", category: "Ashfall")]
	protected float m_fWarmth;

	[Attribute("0", desc: "Cures infection", category: "Ashfall")]
	protected bool m_bCuresInfection;

	[Attribute("0", desc: "Cures food poisoning", category: "Ashfall")]
	protected bool m_bCuresPoison;

	[Attribute("0", desc: "Report one current illness to the user", category: "Ashfall")]
	protected bool m_bTestsIllness;

	[Attribute("0", desc: "Chance to get food poisoning when consumed, 0-1", category: "Ashfall")]
	protected float m_fPoisonChance;

	[Attribute("", desc: "Name used for this item in settings.json, e.g. Sardines gives foodPoisonChanceSardines", category: "Ashfall")]
	protected string m_sSettingsName;

	[Attribute("0", desc: "Only allow use when the item would actually help", category: "Ashfall")]
	protected bool m_bOnlyWhenNeeded;

	[Attribute("0", desc: "Spawns a lit campfire in front of the user", category: "Ashfall")]
	protected bool m_bLightsFire;

	[Attribute("0", desc: "Sets up a storage crate in front of the user", category: "Ashfall")]
	protected bool m_bPlacesStash;

	protected static const ResourceName STASH_PREFAB = "{F0007C87B28AA07E}Prefabs/Props/Ashfall/ASH_CampCrate.et";

	[Attribute("0", desc: "Cuts firewood when used next to a tree", category: "Ashfall")]
	protected bool m_bCutsWood;

	[Attribute("0", desc: "Mines a sack of rocks near granite", category: "Ashfall")]
	protected bool m_bMinesRock;

	protected static const ResourceName ROCK_SACK = "{76738431BFF17518}Prefabs/Items/Building/RockSack/ASH_RockSack.et";
	protected static bool s_bGraniteFound;

	[Attribute("0", desc: "Minutes pond and river water stays safe to drink")]
	protected float m_fSafeWaterMinutes;

	[Attribute(desc: "House this kit builds", params: "et")]
	protected ResourceName m_sHousePrefab;

	[Attribute(desc: "Finished house shown while placing the kit", params: "et")]
	protected ResourceName m_sPreviewPrefab;

	[Attribute("6", desc: "Open ground needed around the house")]
	protected float m_fClearRadius;

	[Attribute("0", desc: "Dries the user off")]
	protected bool m_bDries;

	protected static const ResourceName FIREWOOD_PREFAB = "{74B8AA54313F8DEF}Prefabs/Items/Misc/Firewood/ASH_Firewood.et";
	protected static const float TREE_REACH = 4;
	protected static bool s_bTreeFound;

	protected static const ResourceName FIREPLACE_PREFAB = "{D9842C11742C00CF}Prefabs/Props/Civilian/Fireplace_01.et";
	protected static const float FIRE_MINUTES = 20;

	override bool CanApplyEffect(notnull IEntity target, notnull IEntity user, out SCR_EConsumableFailReason failReason)
	{
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(target);
		if (!survival)
			return false;

		if (m_bTestsIllness)
			return target == user;

		if (m_bMinesRock || m_bCutsWood)
		{
			if ((m_bMinesRock && IsNearGranite(user)) || (m_bCutsWood && IsNearTree(user)))
				return true;

			failReason = SCR_EConsumableFailReason.UNDAMAGED;
			return false;
		}

		if (!m_sHousePrefab.IsEmpty() || m_bLightsFire || m_bPlacesStash || !m_bOnlyWhenNeeded || WouldHelp(survival))
			return true;

		failReason = SCR_EConsumableFailReason.UNDAMAGED;
		return false;
	}

	override bool CanApplyEffectToHZ(notnull IEntity target, notnull IEntity user, ECharacterHitZoneGroup group, out SCR_EConsumableFailReason failReason = SCR_EConsumableFailReason.NONE)
	{
		return CanApplyEffect(target, user, failReason);
	}

	protected string IllnessResult(ASH_SurvivalComponent status)
	{
		if (status.IsInfected())
			return "Infection detected. Use antibiotics.";

		if (status.HasFlu())
			return "Flu detected. Use antibiotics.";

		if (status.IsPoisoned())
			return "Food poisoning detected. Use activated charcoal.";

		return "No illness detected. This test does not check injuries.";
	}

	override void ApplyEffect(notnull IEntity target, notnull IEntity user, IEntity item, ItemUseParameters animParams)
	{
		if (!Replication.IsServer())
			return;

		if (m_bTestsIllness)
		{
			if (target != user)
				return;

			ASH_SurvivalComponent status = ASH_SurvivalComponent.Find(user);
			ASH_PlayerStatsComponent tester = ASH_PlayerStatsComponent.Find(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user));
			if (status && tester)
				tester.ShowMessage("Illness tester", IllnessResult(status));

			return;
		}

		if (!m_sHousePrefab.IsEmpty())
		{
			BuildHouse(user, item);
			return;
		}

		if (m_bMinesRock)
		{
			if (IsNearGranite(user) && GiveHarvest(user, ROCK_SACK))
				MaybeBreakTool(user, item);

			return;
		}

		if (m_bLightsFire)
			LightFire(user);

		if (m_bCutsWood)
		{
			CutWood(user);
			MaybeBreakTool(user, item);
		}

		if (m_bPlacesStash)
		{
			IEntity stash = SpawnInFront(user, STASH_PREFAB, 1.2);
			ASH_PlayerStatsComponent owner = ASH_PlayerStatsComponent.Find(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user));
			if (stash)
			{
				ASH_CampStorageComponent camp = ASH_CampStorageComponent.Cast(stash.FindComponent(ASH_CampStorageComponent));
				if (camp)
					camp.TrackStorage();

				if (owner)
					owner.SetStashMarker(stash.GetOrigin(), true);
			}
			else
				GetGame().GetCallqueue().CallLater(ReturnKit, 500, false, user, ASH_PackStashAction.CRATE_ITEM);
		}

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(target);
		if (survival)
		{
			survival.ApplyConsumable(m_fFood, m_fWater, m_fBlood, m_fWarmth, m_bCuresInfection);
			if (m_bDries)
				survival.SetWetness(0);

			if (m_fSafeWaterMinutes > 0)
			{
				survival.PurifyWater(m_fSafeWaterMinutes);
				ASH_Water.BoilAll(target);
			}

			if (m_bCuresPoison)
				survival.CurePoison();

			survival.TryPoison(GetPoisonChance());

			if (target != user && (m_fBlood > 0 || m_bCuresInfection || m_bCuresPoison))
				ASH_HelpReward.Give(user, target);
		}
	}

	static ASH_ConsumableEffect FromItem(IEntity item)
	{
		SCR_ConsumableItemComponent consumable = SCR_ConsumableItemComponent.Cast(item.FindComponent(SCR_ConsumableItemComponent));
		if (!consumable)
			return null;

		ASH_ConsumableEffect effect = ASH_ConsumableEffect.Cast(consumable.GetConsumableEffect());
		if (!effect || effect.GetHousePrefab().IsEmpty())
			return null;

		return effect;
	}

	ResourceName GetHousePrefab()
	{
		return m_sHousePrefab;
	}

	ResourceName GetPreviewPrefab()
	{
		if (!m_sPreviewPrefab.IsEmpty())
			return m_sPreviewPrefab;

		return m_sHousePrefab;
	}

	float GetClearRadius()
	{
		return m_fClearRadius;
	}

	protected void BuildHouse(IEntity user, IEntity item)
	{
		if (!item || !item.GetPrefabData())
			return;

		ResourceName kit = item.GetPrefabData().GetPrefabName();
		GetGame().GetCallqueue().CallLater(ReturnKit, 500, false, user, kit);

		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user);
		ASH_PlayerRequestsComponent requests = ASH_PlayerRequestsComponent.Find(playerId);
		if (requests)
			requests.StartHousePlacement(kit, GetPreviewPrefab(), m_fClearRadius);
	}

	protected static void ReturnKit(IEntity user, ResourceName kit)
	{
		if (!user)
			return;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage || !storage.TrySpawnPrefabToStorage(kit))
			ASH_WorldUtils.SpawnPrefab(kit, user.GetOrigin() + Vector(0, 0.3, 0));
	}

	protected void LightFire(IEntity user)
	{
		Resource resource = Resource.Load(FIREPLACE_PREFAB);
		if (!resource || !resource.IsValid())
			return;

		vector transform[4];
		user.GetWorldTransform(transform);
		vector position = transform[3] + transform[2] * 1.2;
		position[1] = user.GetWorld().GetSurfaceY(position[0], position[2]);

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[3] = position;

		IEntity fire = GetGame().SpawnEntityPrefab(resource, user.GetWorld(), params);
		if (!fire)
			return;

		SCR_FireplaceComponent fireplace = SCR_FireplaceComponent.Cast(fire.FindComponent(SCR_FireplaceComponent));
		if (fireplace)
			fireplace.ToggleLight(true);

		GetGame().GetCallqueue().CallLater(PutOutFire, FIRE_MINUTES * 60000, false, fire);

		ASH_LootManagerComponent loot = ASH_LootManagerComponent.GetInstance();
		if (loot)
			loot.TrackItem(fire);
	}

	protected static IEntity SpawnInFront(IEntity user, ResourceName prefab, float distance)
	{
		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return null;

		vector transform[4];
		user.GetWorldTransform(transform);
		vector position = transform[3] + transform[2] * distance;
		position[1] = user.GetWorld().GetSurfaceY(position[0], position[2]);
		transform[3] = position;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform = transform;
		return GetGame().SpawnEntityPrefab(resource, user.GetWorld(), params);
	}

	protected static bool IsNearGranite(IEntity user)
	{
		s_bGraniteFound = false;
		user.GetWorld().QueryEntitiesBySphere(user.GetOrigin(), 4, OnGraniteCandidate, null, EQueryEntitiesFlags.STATIC);
		return s_bGraniteFound;
	}

	protected static bool OnGraniteCandidate(IEntity entity)
	{
		EntityPrefabData data = entity.GetPrefabData();
		if (!data || !data.GetPrefabName().Contains("Prefabs/Rocks/Granite/Granite"))
			return true;

		s_bGraniteFound = true;
		return false;
	}

	protected static bool IsNearTree(IEntity user)
	{
		s_bTreeFound = false;
		user.GetWorld().QueryEntitiesBySphere(user.GetOrigin(), TREE_REACH, OnTreeCandidate, null, EQueryEntitiesFlags.STATIC);
		return s_bTreeFound;
	}

	protected static bool OnTreeCandidate(IEntity entity)
	{
		if (!Tree.Cast(entity))
			return true;

		s_bTreeFound = true;
		return false;
	}

	protected void MaybeBreakTool(IEntity user, IEntity item)
	{
		if (!item || Math.RandomFloat01() >= ASH_ServerSettings.GetFloat("toolBreakChance", 0.03))
			return;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage || !storage.TryDeleteItem(item))
			return;

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user));
		if (stats)
			stats.ShowMessage("Tool broke", "Your tool snapped. Find another one.");
	}

	protected void CutWood(IEntity user)
	{
		if (!IsNearTree(user))
			return;

		int count = Math.Max(1, ASH_ServerSettings.GetInt("woodPilesPerChop", 3));
		for (int i = 0; i < count; i++)
		{
			GiveHarvest(user, FIREWOOD_PREFAB);
		}
	}

	protected bool GiveHarvest(IEntity user, ResourceName prefab)
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (storage && storage.TrySpawnPrefabToStorage(prefab))
			return true;

		return ASH_WorldUtils.SpawnPrefab(prefab, user.GetOrigin() + Vector(0, 0.3, 0)) != null;
	}

	protected static void PutOutFire(IEntity fire)
	{
		if (fire)
			SCR_EntityHelper.DeleteEntityAndChildren(fire);
	}

	float GetPoisonChance()
	{
		if (m_sSettingsName.IsEmpty())
			return m_fPoisonChance;

		return ASH_ServerSettings.GetFloat("foodPoisonChance" + m_sSettingsName, m_fPoisonChance);
	}

	protected bool WouldHelp(ASH_SurvivalComponent survival)
	{
		if (m_bCuresInfection && (survival.IsInfected() || survival.HasFlu()))
			return true;

		if (m_bCuresPoison && survival.IsPoisoned())
			return true;

		if (m_fFood > 0 && survival.GetFood() < 1)
			return true;

		if (m_fWater > 0 && survival.GetWater() < 1)
			return true;

		if (m_fBlood > 0 && survival.GetBlood() < ASH_SurvivalComponent.BLOOD_UNITS)
			return true;

		if (m_fWarmth > 0 && survival.GetTemperature() < ASH_SurvivalComponent.TEMPERATURE_START)
			return true;

		if (m_bDries && survival.GetWetness() > 0.05)
			return true;

		if (m_fSafeWaterMinutes > 0 && (!survival.HasSafeWater() || ASH_Water.HasUnboiled(survival.GetOwner())))
			return true;

		return false;
	}

	override ItemUseParameters GetAnimationParameters(IEntity item, notnull IEntity target, ECharacterHitZoneGroup group = ECharacterHitZoneGroup.VIRTUAL)
	{
		ItemUseParameters params = super.GetAnimationParameters(item, target, group);
		if (params && !ASH_DrinkEffect.Cast(this))
		{
			if (m_fFood > 0)
				params.SetIntParam(EBandagingAnimationBodyParts.LowerHead);
			else
				params.SetIntParam(EBandagingAnimationBodyParts.UpperTorso);
		}
		return params;
	}

	void ASH_ConsumableEffect()
	{
		m_eConsumableType = SCR_EConsumableType.NONE;
	}
}

// A dedicated class lets stock hints and the animation command agree on the drink action.
[BaseContainerProps()]
class ASH_DrinkEffect : ASH_ConsumableEffect
{
	void ASH_DrinkEffect()
	{
		m_eConsumableType = SCR_EConsumableType.STAMINA_KIT;
	}

	override bool UpdateAnimationCommands(IEntity user)
	{
		ChimeraCharacter actor = ChimeraCharacter.Cast(user);
		if (!actor || !actor.GetAnimationComponent())
			return false;
		m_iPlayerApplyToSelfCmdId = actor.GetAnimationComponent().BindCommand("CMD_Item_Action");
		m_iPlayerApplyToOtherCmdId = m_iPlayerApplyToSelfCmdId;
		return m_iPlayerApplyToSelfCmdId >= 0;
	}
}
