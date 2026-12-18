class ASH_SurvivalComponentClass : ScriptComponentClass
{
}

class ASH_SurvivalComponent : ScriptComponent
{
	static const float BLOOD_UNITS = 12000;
	static const float TEMPERATURE_MIN = 27;
	static const float TEMPERATURE_MAX = 42;
	static const float TEMPERATURE_START = 37;
	protected static const int TICK_MS = 1000;
	protected static const float MAX_FOOT_SPEED = 15;

	[Attribute("90", desc: "Minutes for a full stomach to empty while standing still", category: "Hunger and thirst")]
	protected float m_fFoodMinutes;

	[Attribute("60", desc: "Minutes for full hydration to run out while standing still", category: "Hunger and thirst")]
	protected float m_fWaterMinutes;

	[Attribute("10", desc: "Blood lost per second while starving (blood scale is 12000)", category: "Hunger and thirst")]
	protected float m_fStarvingBloodLoss;

	[Attribute("10", desc: "Blood lost per second while dehydrated", category: "Hunger and thirst")]
	protected float m_fDehydratedBloodLoss;

	[Attribute("3", desc: "Blood lost per second while infected", category: "Infection")]
	protected float m_fInfectedBloodLoss;

	protected float m_fPondSickChancePerMinute = 0.05;

	protected float m_fSafeWaterUntil;
	protected bool m_bFluEnabled = true;
	protected float m_fFluBloodLoss = 1;
	protected bool m_bPoisonEnabled = true;
	protected float m_fPoisonHungerMultiplier = 2;
	protected float m_fPoisonThirstMultiplier = 2;
	protected float m_fPoisonBloodLoss = 0;
	protected float m_fPoisonMinutes = 0;
	protected float m_fPoisonedSeconds;
	protected float m_fBoilSeconds = 20;
	protected float m_fFireSeconds;

	[Attribute("0.5", desc: "Overall speed of body temperature changes", category: "Temperature")]
	protected float m_fTemperatureRate;

	[Attribute("34", desc: "Below this body temperature you can get sick", category: "Temperature")]
	protected float m_fColdThreshold;

	[Attribute("0.08", desc: "Chance per minute to get sick while below the cold threshold", category: "Temperature")]
	protected float m_fColdSicknessChancePerMinute;

	[Attribute("31", desc: "Below this body temperature hypothermia drains blood", category: "Temperature")]
	protected float m_fHypothermiaThreshold;

	[Attribute("5", desc: "Blood lost per second while hypothermic", category: "Temperature")]
	protected float m_fHypothermiaBloodLoss;

	[Attribute("0.6", desc: "Food and water must both be above this for blood to regenerate", category: "Regeneration")]
	protected float m_fWellFedThreshold;

	[RplProp()]
	protected float m_fFood = 1;

	[RplProp()]
	protected float m_fWater = 1;

	[RplProp()]
	protected float m_fTemperature = 37;

	[RplProp()]
	protected float m_fWetness = 0;

	[RplProp()]
	protected int m_iFlags = 0;

	protected bool m_bRestored;
	protected bool m_bFireFound;

	protected static const float FIRE_RADIUS = 4;
	protected static const float HERO_REGEN_MULTIPLIER = 1.5;
	protected static const int WARNING_HUNGRY = 1;
	protected static const int WARNING_THIRSTY = 2;
	protected static const int WARNING_COLD = 4;
	protected static const int WARNING_INFECTED = 8;
	protected static const int WARNING_FLU = 16;
	protected static const int WARNING_POISONED = 32;

	protected int m_iWarningsShown;

	protected float m_fAppliedRegenScale = -1;
	protected static const float INFECTION_SPREAD_RANGE = 3;
	protected static const float INFECTION_SPREAD_CHANCE = 0.05;

	protected float m_fSpreadSeconds;
	protected static const float FRESH_WATER_PER_SECOND = 0.04;
	protected static const float FRESH_WATER_LITERS_PER_SECOND = 0.05;
	protected static const float INSULATION_PER_CLOTH = 0.08;
	protected static const float MIN_INSULATION_FACTOR = 0.45;

	protected float m_fInsulationFactor = 1;
	protected float m_fNextInsulationCheck;

	protected vector m_vLastPosition;
	protected bool m_bHasLastPosition;
	protected float m_fColdSeconds;
	protected float m_fDefaultRegenScale = -1;
	protected bool m_bRegenBlocked;

	static ASH_SurvivalComponent Find(IEntity entity)
	{
		if (!entity)
			return null;

		return ASH_SurvivalComponent.Cast(entity.FindComponent(ASH_SurvivalComponent));
	}

	override protected void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	override protected void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);

		if (!GetGame().InPlayMode() || !Replication.IsServer())
			return;

		m_fFoodMinutes = ASH_ServerSettings.GetFloat("survivalFoodMinutes", m_fFoodMinutes);
		m_fWaterMinutes = ASH_ServerSettings.GetFloat("survivalWaterMinutes", m_fWaterMinutes);
		m_fInfectedBloodLoss = ASH_ServerSettings.GetFloat("survivalInfectedBloodLossPerSecond", m_fInfectedBloodLoss);
		m_fPondSickChancePerMinute = ASH_ServerSettings.GetFloat("survivalPondSickChancePerMinute", m_fPondSickChancePerMinute);
		m_bFluEnabled = ASH_ServerSettings.GetBool("diseaseFluEnabled", m_bFluEnabled);
		m_fColdThreshold = ASH_ServerSettings.GetFloat("diseaseFluColdBelow", m_fColdThreshold);
		m_fColdSicknessChancePerMinute = ASH_ServerSettings.GetFloat("diseaseFluChancePerMinuteWhenCold", m_fColdSicknessChancePerMinute);
		m_fFluBloodLoss = ASH_ServerSettings.GetFloat("diseaseFluBloodLossPerSecond", m_fFluBloodLoss);
		m_bPoisonEnabled = ASH_ServerSettings.GetBool("diseasePoisoningEnabled", m_bPoisonEnabled);
		m_fPoisonHungerMultiplier = ASH_ServerSettings.GetFloat("diseasePoisoningHungerMultiplier", m_fPoisonHungerMultiplier);
		m_fPoisonThirstMultiplier = ASH_ServerSettings.GetFloat("diseasePoisoningThirstMultiplier", m_fPoisonThirstMultiplier);
		m_fPoisonBloodLoss = ASH_ServerSettings.GetFloat("diseasePoisoningBloodLossPerSecond", m_fPoisonBloodLoss);
		m_fPoisonMinutes = ASH_ServerSettings.GetFloat("diseasePoisoningWearsOffMinutes", m_fPoisonMinutes);
		m_fBoilSeconds = ASH_ServerSettings.GetFloat("waterBoilSecondsAtFire", m_fBoilSeconds);
		GetGame().GetCallqueue().CallLater(Tick, TICK_MS, true);
	}

	override protected void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Tick);
		super.OnDelete(owner);
	}

	float GetFood()
	{
		return m_fFood;
	}

	float GetWater()
	{
		return m_fWater;
	}

	float GetTemperature()
	{
		return m_fTemperature;
	}

	float GetWetness()
	{
		return m_fWetness;
	}

	bool HasFlag(ASH_ESurvivalFlags flag)
	{
		return (m_iFlags & flag) != 0;
	}

	void MarkRestored()
	{
		m_bRestored = true;
	}

	bool WasRestored()
	{
		return m_bRestored;
	}

	bool IsInfected()
	{
		return HasFlag(ASH_ESurvivalFlags.INFECTED);
	}

	bool HasFlu()
	{
		return HasFlag(ASH_ESurvivalFlags.FLU);
	}

	bool IsPoisoned()
	{
		return HasFlag(ASH_ESurvivalFlags.POISONED);
	}

	bool IsSick()
	{
		return IsInfected() || HasFlu() || IsPoisoned();
	}

	void SetFlu(bool sick)
	{
		SetFlag(ASH_ESurvivalFlags.FLU, sick);
	}

	void SetPoisoned(bool poisoned)
	{
		if (poisoned && !IsPoisoned())
			m_fPoisonedSeconds = 0;

		SetFlag(ASH_ESurvivalFlags.POISONED, poisoned);
	}

	bool TryPoison(float chance)
	{
		if (!m_bPoisonEnabled || chance <= 0 || IsGodMode() || IsPoisoned())
			return false;

		if (Math.RandomFloat01() >= chance)
			return false;

		SetPoisoned(true);
		return true;
	}

	protected int m_iSleeps;
	protected float m_fNextSleep;

	protected IEntity m_SleepShelter;
	protected vector m_vSleepOrigin;
	protected float m_fWakeAt;
	protected bool m_bFireProtection;

	protected bool CanRestAt(IEntity shelter)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(GetOwner());
		if (!shelter || !character || character.IsInVehicle() || IsRestrained() || IsSurrendered())
			return false;

		CharacterControllerComponent controller = character.GetCharacterController();
		if (!controller || controller.GetLifeState() != ECharacterLifeState.ALIVE)
			return false;

		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(character);
		if (playerId <= 0)
			return false;

		float distance = vector.Distance(character.GetOrigin(), shelter.GetOrigin());
		ASH_HouseLockComponent house = ASH_HouseLockComponent.FindFor(shelter);
		if (house)
		{
			if (distance > 10 || !house.GetNextStage().IsEmpty() || !house.IsAllowed(playerId))
				return false;

			return ASH_ServerSettings.GetBool("houseSleepEnabled", true) && (house.IsLocked() || !ASH_ServerSettings.GetBool("houseSleepNeedsLock", true));
		}

		return distance <= 4 && shelter.GetPrefabData() && shelter.GetPrefabData().GetPrefabName() == ASH_PitchTentAction.TENT && ASH_ServerSettings.GetBool("tentSleepEnabled", true);
	}

	string BeginSleep(IEntity shelter)
	{
		if (!Replication.IsServer() || !CanRestAt(shelter))
			return "You cannot sleep here.";

		if (m_fWakeAt > 0)
			return "Already resting. Move to wake up.";

		float now = GetGame().GetWorld().GetWorldTime();
		if (now < m_fNextSleep)
			return string.Format("You can't sleep yet. Try again in %1 min.", Math.Ceil((m_fNextSleep - now) / 60000));

		if (GetBlood() >= BLOOD_UNITS)
			return "Your blood is already full.";

		int seconds = Math.ClampInt(ASH_ServerSettings.GetInt("sleepDurationSeconds", 10), 0, 60);
		if (seconds == 0)
			return FinishSleep();

		m_SleepShelter = shelter;
		m_vSleepOrigin = GetOwner().GetOrigin();
		m_fWakeAt = now + seconds * 1000;
		m_bFireProtection = ASH_ServerSettings.GetBool("sleepCampfireProtection", true) && IsNight() && IsNearFire(GetOwner());
		if (m_bFireProtection)
			return string.Format("Resting for %1 seconds. The fire keeps night zombies away. Stay still.", seconds);

		return string.Format("Resting for %1 seconds. Stay still to recover.", seconds);
	}

	bool IsSleepingByFire()
	{
		return m_bFireProtection && m_SleepShelter && vector.DistanceSq(m_vSleepOrigin, GetOwner().GetOrigin()) <= 1;
	}

	void InterruptSleep()
	{
		if (m_fWakeAt <= 0)
			return;

		ClearSleep();
		Hint("Sleep", "Rest interrupted. No cooldown used.");
	}

	protected void ClearSleep()
	{
		m_fWakeAt = 0;
		m_bFireProtection = false;
		m_SleepShelter = null;
	}

	protected void UpdateSleep()
	{
		if (m_fWakeAt <= 0)
			return;

		if (!CanRestAt(m_SleepShelter) || vector.DistanceSq(m_vSleepOrigin, GetOwner().GetOrigin()) > 1)
		{
			InterruptSleep();
			return;
		}

		if (GetGame().GetWorld().GetWorldTime() >= m_fWakeAt)
		{
			ClearSleep();
			Hint("Sleep", FinishSleep());
			return;
		}

		// Reuse the one-second fire check instead of querying the world for every zombie.
		m_bFireProtection = HasFlag(ASH_ESurvivalFlags.NEAR_FIRE) && IsNight() && ASH_ServerSettings.GetBool("sleepCampfireProtection", true);
	}

	protected string FinishSleep()
	{
		float now = GetGame().GetWorld().GetWorldTime();
		if (now < m_fNextSleep)
			return string.Format("You can't sleep yet. Try again in %1 min.", Math.Ceil((m_fNextSleep - now) / 60000));

		float before = GetBlood();
		if (before >= BLOOD_UNITS)
			return "Your blood is already full.";

		float blood = ASH_ServerSettings.GetFloat("houseSleepBlood", 6000) * Math.Pow(ASH_ServerSettings.GetFloat("houseSleepFalloff", 0.6), m_iSleeps);
		if (blood <= 0)
			return "Sleep cannot restore any more blood.";

		AddBlood(blood);
		float restored = GetBlood() - before;
		if (restored <= 0)
			return "No blood recovered.";

		m_iSleeps++;
		m_fNextSleep = now + ASH_ServerSettings.GetFloat("houseSleepCooldownMinutes", 30) * 60000;
		return string.Format("You slept and recovered %1 blood. Each sleep this life helps a little less.", Math.Round(restored));
	}

	bool IsRestrained()
	{
		return HasFlag(ASH_ESurvivalFlags.RESTRAINED);
	}

	bool IsSurrendered()
	{
		return HasFlag(ASH_ESurvivalFlags.SURRENDERED);
	}

	void SetRestrained(bool restrained)
	{
		SetFlag(ASH_ESurvivalFlags.RESTRAINED, restrained);
		if (restrained)
			SetFlag(ASH_ESurvivalFlags.SURRENDERED, false);
	}

	protected float m_fNextStruggle;

	bool CanStruggle(float cooldownSeconds)
	{
		float now = GetGame().GetWorld().GetWorldTime();
		if (now < m_fNextStruggle)
			return false;

		m_fNextStruggle = now + cooldownSeconds * 1000;
		return true;
	}

	void SetSurrendered(bool surrendered)
	{
		SetFlag(ASH_ESurvivalFlags.SURRENDERED, surrendered);
	}

	void CurePoison()
	{
		SetPoisoned(false);
	}

	bool IsGodMode()
	{
		return HasFlag(ASH_ESurvivalFlags.GOD_MODE);
	}

	float GetBlood()
	{
		HitZone blood = GetBloodHitZone();
		if (!blood)
			return 0;

		return blood.GetHealthScaled() * BLOOD_UNITS;
	}

	void SetBlood(float units)
	{
		HitZone blood = GetBloodHitZone();
		if (!blood)
			return;

		float scaled = Math.Clamp(units / BLOOD_UNITS, 0, 1);
		blood.SetHealth(scaled * blood.GetMaxHealth());
		CheckBloodDeath();
	}

	void AddBlood(float units)
	{
		SetBlood(GetBlood() + units);
	}

	void SetFood(float value)
	{
		m_fFood = Math.Clamp(value, 0, 1);
		Replication.BumpMe();
	}

	void SetWater(float value)
	{
		m_fWater = Math.Clamp(value, 0, 1);
		Replication.BumpMe();
	}

	void SetTemperature(float value)
	{
		m_fTemperature = Math.Clamp(value, TEMPERATURE_MIN, TEMPERATURE_MAX);
		Replication.BumpMe();
	}

	void SetWetness(float value)
	{
		m_fWetness = Math.Clamp(value, 0, 1);
		Replication.BumpMe();
	}

	void SetInfected(bool infected)
	{
		SetFlag(ASH_ESurvivalFlags.INFECTED, infected);
	}

	void SetGodMode(bool enabled)
	{
		SetFlag(ASH_ESurvivalFlags.GOD_MODE, enabled);

		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager();
		if (damageManager)
			damageManager.EnableDamageHandling(!enabled);

		if (enabled)
			ResetStats();
	}

	void ResetStats()
	{
		m_fFood = 1;
		m_fWater = 1;
		m_fTemperature = TEMPERATURE_START;
		m_fWetness = 0;
		m_fColdSeconds = 0;
		SetFlag(ASH_ESurvivalFlags.INFECTED, false);
		SetFlag(ASH_ESurvivalFlags.FLU, false);
		SetFlag(ASH_ESurvivalFlags.POISONED, false);
		Replication.BumpMe();
	}

	void FullHeal()
	{
		ResetStats();

		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager();
		if (damageManager)
			damageManager.FullHeal();
	}

	void PurifyWater(float minutes)
	{
		m_fSafeWaterUntil = GetGame().GetWorld().GetWorldTime() + minutes * 60000;
	}

	bool HasSafeWater()
	{
		return GetGame().GetWorld().GetWorldTime() < m_fSafeWaterUntil;
	}

	void ApplyConsumable(float food, float water, float blood, float warmth, bool curesInfection)
	{
		if (food > 0 && HasFlag(ASH_ESurvivalFlags.NEAR_FIRE))
		{
			warmth += 1.5;
			blood *= 1.25;
		}

		m_fFood = Math.Clamp(m_fFood + food, 0, 1);
		m_fWater = Math.Clamp(m_fWater + water, 0, 1);
		m_fTemperature = Math.Clamp(m_fTemperature + warmth, TEMPERATURE_MIN, TEMPERATURE_MAX);

		if (curesInfection)
		{
			SetFlag(ASH_ESurvivalFlags.INFECTED, false);
			SetFlag(ASH_ESurvivalFlags.FLU, false);
		}

		Replication.BumpMe();

		if (blood != 0)
			AddBlood(blood);
	}

	protected void SetFlag(ASH_ESurvivalFlags flag, bool enabled)
	{
		int flags = m_iFlags;
		if (enabled)
			flags = flags | flag;
		else
			flags = flags & ~flag;

		if (flags == m_iFlags)
			return;

		m_iFlags = flags;
		Replication.BumpMe();
	}

	protected SCR_CharacterDamageManagerComponent GetDamageManager()
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(GetOwner());
		if (!character)
			return null;

		return SCR_CharacterDamageManagerComponent.Cast(character.GetDamageManager());
	}

	protected HitZone GetBloodHitZone()
	{
		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager();
		if (!damageManager)
			return null;

		return damageManager.GetBloodHitZone();
	}

	protected void CheckBloodDeath()
	{
		if (!Replication.IsServer() || IsGodMode())
			return;

		HitZone blood = GetBloodHitZone();
		if (!blood || blood.GetHealth() > 0)
			return;

		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager();
		if (damageManager && !damageManager.IsDestroyed())
			damageManager.Kill(damageManager.GetInstigator());
	}

	protected void Tick()
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(GetOwner());
		if (!character)
			return;

		CharacterControllerComponent controller = character.GetCharacterController();
		if (!controller || controller.GetLifeState() == ECharacterLifeState.DEAD)
		{
			ClearSleep();
			GetGame().GetCallqueue().Remove(Tick);
			return;
		}

		if (GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(character) == 0)
		{
			ClearSleep();
			m_bHasLastPosition = false;
			return;
		}

		float realDt = TICK_MS / 1000.0;
		float speed = MeasureSpeed(character, realDt);
		UpdateEnvironmentFlags(character, controller);
		UpdateSleep();

		if (IsGodMode())
		{
			m_fFood = 1;
			m_fWater = 1;
			m_fTemperature = TEMPERATURE_START;
			m_fWetness = 0;
			Replication.BumpMe();
			return;
		}

		if (ASH_SurvivalGlobals.s_bPaused)
		{
			Replication.BumpMe();
			return;
		}

		float dt = realDt * ASH_SurvivalGlobals.s_fRateMultiplier;
		float activity = GetActivityMultiplier(speed, character.IsInVehicle());

		float hunger = 1;
		float thirst = 1;
		if (IsPoisoned())
		{
			hunger = m_fPoisonHungerMultiplier;
			thirst = m_fPoisonThirstMultiplier;
		}

		m_fFood = Math.Max(0, m_fFood - dt * activity * hunger / (m_fFoodMinutes * 60));
		m_fWater = Math.Max(0, m_fWater - dt * activity * thirst / (m_fWaterMinutes * 60));

		bool drinking = controller.GetStance() == ECharacterStance.CROUCH && speed < 0.3 && IsInFreshWater(character);
		SetFlag(ASH_ESurvivalFlags.DRINKING, drinking);
		if (drinking)
			DrinkFreshWater(character, realDt);

		UpdateTemperature(dt, speed);
		UpdateBoiling(character, realDt);
		UpdateSickness(dt);
		UpdateBlood(dt);
		UpdateRegeneration();
		CheckWarnings();

		Replication.BumpMe();
	}

	protected float MeasureSpeed(ChimeraCharacter character, float dt)
	{
		vector position = character.GetOrigin();
		float speed = 0;

		if (m_bHasLastPosition && !character.IsInVehicle())
		{
			speed = vector.Distance(position, m_vLastPosition) / dt;
			if (speed > MAX_FOOT_SPEED)
				speed = 0;
		}

		m_vLastPosition = position;
		m_bHasLastPosition = true;
		return speed;
	}

	protected float GetActivityMultiplier(float speed, bool inVehicle)
	{
		if (inVehicle || speed < 0.3)
			return 1;

		if (speed < 2.2)
			return 1.5;

		if (speed < 4.5)
			return 2;

		return 3;
	}

	protected void UpdateEnvironmentFlags(ChimeraCharacter character, CharacterControllerComponent controller)
	{
		bool inVehicle = character.IsInVehicle();
		bool sheltered = !inVehicle && IsSheltered(character);
		bool swimming = controller.IsSwimming();
		bool inRain = !inVehicle && !sheltered && GetRainIntensity(character.GetOrigin()) > 0.05;

		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager();
		bool bleeding = false;
		if (damageManager)
			bleeding = damageManager.IsBleeding();

		SetFlag(ASH_ESurvivalFlags.IN_VEHICLE, inVehicle);
		SetFlag(ASH_ESurvivalFlags.SHELTERED, sheltered);
		SetFlag(ASH_ESurvivalFlags.SWIMMING, swimming);
		SetFlag(ASH_ESurvivalFlags.IN_RAIN, inRain);
		SetFlag(ASH_ESurvivalFlags.BLEEDING, bleeding);
		SetFlag(ASH_ESurvivalFlags.NEAR_FIRE, IsNearFire(character));
	}

	protected void SpreadInfection(float dt)
	{
		if (!IsInfected())
			return;

		m_fSpreadSeconds += dt;
		if (m_fSpreadSeconds < 60)
			return;

		m_fSpreadSeconds = 0;
		array<int> playerIds = {};
		GetGame().GetPlayerManager().GetPlayers(playerIds);
		vector origin = GetOwner().GetOrigin();

		foreach (int playerId : playerIds)
		{
			IEntity other = GetGame().GetPlayerManager().GetPlayerControlledEntity(playerId);
			if (!other || other == GetOwner() || vector.Distance(origin, other.GetOrigin()) > INFECTION_SPREAD_RANGE)
				continue;

			ASH_SurvivalComponent otherSurvival = Find(other);
			if (otherSurvival && !otherSurvival.IsGodMode() && Math.RandomFloat01() < INFECTION_SPREAD_CHANCE)
				otherSurvival.SetInfected(true);
		}
	}

	protected bool IsInFreshWater(IEntity character)
	{
		vector feet = character.GetOrigin() + Vector(0, 0.15, 0);
		vector surface;
		EWaterSurfaceType type;
		vector transform[4];
		vector extents;
		if (!ChimeraWorldUtils.TryGetWaterSurface(character.GetWorld(), feet, surface, type, transform, extents))
			return false;

		return type == EWaterSurfaceType.WST_POND || type == EWaterSurfaceType.WST_RIVER;
	}

	protected void DrinkFreshWater(IEntity character, float dt)
	{
		m_fWater = Math.Min(1, m_fWater + FRESH_WATER_PER_SECOND * dt);
		if (!HasSafeWater())
			TryPoison(m_fPondSickChancePerMinute * dt / 60);

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(character.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return;

		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			SCR_WaterContainerComponent container;
			if (item)
				container = SCR_WaterContainerComponent.Cast(item.FindComponent(SCR_WaterContainerComponent));

			if (container && container.AddWater_S(FRESH_WATER_LITERS_PER_SECOND * dt) > 0 && !HasSafeWater())
				ASH_Water.SetBoiled(item, false);
		}
	}

	protected float GetInsulationFactor()
	{
		float now = GetGame().GetWorld().GetWorldTime();
		if (now < m_fNextInsulationCheck)
			return m_fInsulationFactor;

		m_fNextInsulationCheck = now + 10000;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(GetOwner().FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return m_fInsulationFactor;

		array<IEntity> items = {};
		storage.GetItems(items);

		int worn;
		foreach (IEntity item : items)
		{
			if (item && item.FindComponent(BaseLoadoutClothComponent) && item.GetParent() == GetOwner())
				worn++;
		}

		m_fInsulationFactor = Math.Clamp(1 - worn * INSULATION_PER_CLOTH, MIN_INSULATION_FACTOR, 1);
		return m_fInsulationFactor;
	}

	float GetInsulation()
	{
		return 1 - m_fInsulationFactor;
	}

	protected bool IsNearFire(IEntity character)
	{
		m_bFireFound = false;
		character.GetWorld().QueryEntitiesBySphere(character.GetOrigin(), FIRE_RADIUS, OnFireCandidate, null, EQueryEntitiesFlags.ALL);
		return m_bFireFound;
	}

	protected bool OnFireCandidate(IEntity entity)
	{
		SCR_BaseInteractiveLightComponent light = SCR_BaseInteractiveLightComponent.Cast(entity.FindComponent(SCR_FireplaceComponent));
		if (!light || !light.IsOn())
			return true;

		m_bFireFound = true;
		return false;
	}

	protected void UpdateTemperature(float dt, float speed)
	{
		float rain = 0;
		if (HasFlag(ASH_ESurvivalFlags.IN_RAIN))
			rain = GetRainIntensity(GetOwner().GetOrigin());

		bool sheltered = HasFlag(ASH_ESurvivalFlags.SHELTERED);
		bool inVehicle = HasFlag(ASH_ESurvivalFlags.IN_VEHICLE);
		bool covered = sheltered || inVehicle;

		if (HasFlag(ASH_ESurvivalFlags.SWIMMING))
			m_fWetness = 1;
		else if (rain > 0)
			m_fWetness = Math.Min(1, m_fWetness + dt * rain / 240);
		else if (covered)
			m_fWetness = Math.Max(0, m_fWetness - dt / 300);
		else
			m_fWetness = Math.Max(0, m_fWetness - dt / 900);

		float perMinute = 0;

		if (speed >= 4.5)
			perMinute += 0.6;
		else if (speed >= 2.2)
			perMinute += 0.4;
		else if (speed >= 0.3)
			perMinute += 0.15;

		if (HasFlag(ASH_ESurvivalFlags.NEAR_FIRE))
		{
			perMinute += 1.2;
			m_fWetness = Math.Max(0, m_fWetness - dt / 120);
		}

		if (inVehicle)
			perMinute += 0.3;
		else if (sheltered)
			perMinute += 0.25;

		float cooling = 0;
		if (!covered && IsNight())
			cooling += 0.2;

		cooling += rain * 0.5;
		cooling += m_fWetness * 0.5;
		perMinute -= cooling * GetInsulationFactor();

		if (HasFlag(ASH_ESurvivalFlags.SWIMMING))
			perMinute -= 1.5;

		if (perMinute == 0 && m_fTemperature < TEMPERATURE_START && m_fWetness == 0)
			perMinute = 0.1;

		if (m_fTemperature > TEMPERATURE_START)
			perMinute -= (m_fTemperature - TEMPERATURE_START) * 0.5;

		float temperature = m_fTemperature + perMinute * m_fTemperatureRate * dt / 60;
		m_fTemperature = Math.Clamp(temperature, TEMPERATURE_MIN, TEMPERATURE_MAX);
	}

	protected void UpdateBoiling(IEntity character, float dt)
	{
		if (!HasFlag(ASH_ESurvivalFlags.NEAR_FIRE) || !ASH_Water.IsBoilingRequired())
		{
			m_fFireSeconds = 0;
			return;
		}

		m_fFireSeconds += dt;
		if (m_fFireSeconds < m_fBoilSeconds)
			return;

		m_fFireSeconds = 0;
		if (ASH_Water.BoilAll(character) > 0)
			Hint("Water boiled", "The water in your canteens is boiled and safe to drink.");
	}

	protected void UpdateSickness(float dt)
	{
		SpreadInfection(dt);

		if (IsPoisoned())
		{
			m_fPoisonedSeconds += dt;
			if (m_fPoisonMinutes > 0 && m_fPoisonedSeconds >= m_fPoisonMinutes * 60)
				SetPoisoned(false);
		}

		if (!m_bFluEnabled)
		{
			m_fColdSeconds = 0;
			return;
		}

		if (m_fTemperature >= m_fColdThreshold)
		{
			m_fColdSeconds = 0;
			return;
		}

		m_fColdSeconds += dt;
		if (m_fColdSeconds < 60)
			return;

		m_fColdSeconds -= 60;
		if (Math.RandomFloat01() < m_fColdSicknessChancePerMinute)
			SetFlag(ASH_ESurvivalFlags.FLU, true);
	}

	protected void UpdateBlood(float dt)
	{
		float loss = 0;

		if (m_fFood <= 0)
			loss += m_fStarvingBloodLoss;

		if (m_fWater <= 0)
			loss += m_fDehydratedBloodLoss;

		if (IsInfected())
			loss += m_fInfectedBloodLoss;

		if (HasFlu())
			loss += m_fFluBloodLoss;

		if (IsPoisoned())
			loss += m_fPoisonBloodLoss;

		if (m_fTemperature < m_fHypothermiaThreshold)
			loss += m_fHypothermiaBloodLoss;

		if (loss > 0)
			AddBlood(-loss * dt);
	}

	protected void UpdateRegeneration()
	{
		SCR_CharacterDamageManagerComponent damageManager = GetDamageManager();
		if (!damageManager)
			return;

		if (m_fDefaultRegenScale < 0)
			m_fDefaultRegenScale = damageManager.GetRegenScale();

		bool healthy = m_fFood > m_fWellFedThreshold && m_fWater > m_fWellFedThreshold && !IsSick() && m_fTemperature >= m_fColdThreshold;

		float scale = 0;
		if (healthy)
			scale = m_fDefaultRegenScale * GetStandingRegenMultiplier();

		if (scale == m_fAppliedRegenScale)
			return;

		m_fAppliedRegenScale = scale;
		m_bRegenBlocked = !healthy;
		damageManager.SetRegenScale(scale, scale != m_fDefaultRegenScale);
	}

	protected void CheckWarnings()
	{
		Warn(WARNING_HUNGRY, m_fFood < 0.2, "Hungry", "Your stomach is almost empty. Eat something soon or you start losing blood.");
		Warn(WARNING_THIRSTY, m_fWater < 0.2, "Thirsty", "You are badly dehydrated. Drink at a well, a pond or from a canteen.");
		Warn(WARNING_COLD, m_fTemperature < m_fColdThreshold, "Freezing", "You are getting cold. Get dry, find shelter or light a fire before you get sick.");
		Warn(WARNING_INFECTED, IsInfected(), "Infected", "You are sick. You slowly lose blood until you take antibiotics.");
		Warn(WARNING_FLU, HasFlu(), "Flu", "You caught the flu from the cold. You won't heal until you take antibiotics.");
		Warn(WARNING_POISONED, IsPoisoned(), "Food poisoning", "Your stomach is upset: hunger and thirst come faster. Activated charcoal cures it.");
	}

	void Hint(string title, string text)
	{
		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(GetOwner());
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (stats)
			stats.ShowMessage(title, text);
	}

	protected void Warn(int flag, bool active, string title, string text)
	{
		bool shown = (m_iWarningsShown & flag) != 0;
		if (!active)
		{
			if (shown)
				m_iWarningsShown &= ~flag;

			return;
		}

		if (shown)
			return;

		m_iWarningsShown |= flag;
		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(GetOwner());
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (stats)
			stats.ShowMessage(title, text);
	}

	protected float GetStandingRegenMultiplier()
	{
		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(GetOwner());
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (stats && stats.IsHero())
			return HERO_REGEN_MULTIPLIER;

		return 1;
	}

	protected bool IsSheltered(IEntity owner)
	{
		TraceParam trace = new TraceParam();
		trace.Start = owner.GetOrigin() + Vector(0, 1.8, 0);
		trace.End = trace.Start + Vector(0, 30, 0);
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		trace.LayerMask = EPhysicsLayerPresets.Projectile;
		trace.Exclude = owner;

		if (owner.GetWorld().TraceMove(trace, null) >= 1 || !trace.TraceEnt)
			return false;

		IEntity roof = trace.TraceEnt.GetRootParent();
		if (SCR_DestructibleBuildingEntity.Cast(roof))
			return true;

		EntityPrefabData prefabData = roof.GetPrefabData();
		if (!prefabData)
			return false;

		string prefab = prefabData.GetPrefabName();
		return prefab.Contains("Structures/");
	}

	protected float GetRainIntensity(vector position)
	{
		ChimeraWorld world = GetGame().GetWorld();
		if (!world)
			return 0;

		TimeAndWeatherManagerEntity weather = world.GetTimeAndWeatherManager();
		if (!weather)
			return 0;

		LocalWeatherSituation situation = new LocalWeatherSituation();
		if (!weather.TryGetCompleteLocalWeather(situation, 0, position))
			return 0;

		return situation.GetRainIntensity();
	}

	protected bool IsNight()
	{
		ChimeraWorld world = GetGame().GetWorld();
		if (!world)
			return false;

		TimeAndWeatherManagerEntity weather = world.GetTimeAndWeatherManager();
		if (!weather)
			return false;

		TimeContainer time = weather.GetTime();
		if (!time)
			return false;

		return weather.IsNightHour(time.ToTimeOfTheDay());
	}
}
