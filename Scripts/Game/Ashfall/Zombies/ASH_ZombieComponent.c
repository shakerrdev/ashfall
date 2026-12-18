class ASH_ZombieComponentClass : ScriptComponentClass
{
}

class ASH_ZombieComponent : ScriptComponent
{
	static const ResourceName GROUP_PREFAB = "{000CD338713F2B5A}Prefabs/AI/Groups/Group_Base.et";
	static const ResourceName CHASE_WAYPOINT = "{06E1B6EBD480C6E0}Prefabs/AI/Waypoints/AIWaypoint_ForcedMove.et";
	static const ResourceName WANDER_WAYPOINT = "{750A8D1695BD6998}Prefabs/AI/Waypoints/AIWaypoint_Move.et";

	[Attribute("40", desc: "Distance at which a zombie notices a player", category: "Zombie")]
	protected float m_fAggroRange;

	[Attribute("90", desc: "Distance at which a chasing zombie gives up", category: "Zombie")]
	protected float m_fLoseRange;

	[Attribute("1.8", desc: "Melee reach", category: "Zombie")]
	protected float m_fReach;

	[Attribute("1.6", desc: "Seconds between hits", category: "Zombie")]
	protected float m_fAttackCooldown;

	[Attribute("300", desc: "Least blood taken by a hit", category: "Zombie")]
	protected float m_fMinBloodDamage;

	[Attribute("800", desc: "Most blood taken by a hit", category: "Zombie")]
	protected float m_fMaxBloodDamage;

	[Attribute("0.25", desc: "Chance a hit starts bleeding", category: "Zombie")]
	protected float m_fBleedChance;

	[Attribute("0.04", desc: "Chance a hit infects", category: "Zombie")]
	protected float m_fInfectChance;

	protected static const int THINK_MS = 500;
	protected static const float CHASE_REPATH_SECONDS = 1.5;
	protected static const float WANDER_RADIUS = 15;
	protected static const float HEARING_RANGE = 12;
	protected static const float NIGHT_SIGHT_FACTOR = 0.6;

	protected static const float PACK_RADIUS = 20;

	static bool s_bRunners;
	static float s_fDamageScale = 1;
	static float s_fSenseScale = 1;
	static float s_fInfectScale = 1;
	static float s_fSpawnGraceSeconds = 60;

	protected SCR_AIGroup m_Group;
	protected AIWaypoint m_Waypoint;
	protected IEntity m_Target;
	protected float m_fNextAttack;
	protected float m_fNextRepath;
	protected float m_fNextWander;
	protected vector m_vHome;

	static ASH_ZombieComponent Find(IEntity entity)
	{
		if (!entity)
			return null;

		return ASH_ZombieComponent.Cast(entity.FindComponent(ASH_ZombieComponent));
	}

	override void OnPostInit(IEntity owner)
	{
		if (!Replication.IsServer() || SCR_Global.IsEditMode(owner))
			return;

		GetGame().GetCallqueue().CallLater(StartZombie, 100, false);
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Think);
		GetGame().GetCallqueue().Remove(StartZombie);
		GetGame().GetCallqueue().Remove(StopMelee);
		ClearWaypoint();

		if (m_Group)
			SCR_EntityHelper.DeleteEntityAndChildren(m_Group);
	}

	void Alert(IEntity target)
	{
		if (!m_Target && IsValidTarget(target, GetOwner().GetOrigin(), m_fLoseRange))
			m_Target = target;
	}

	protected void AlertPack(vector position)
	{
		ASH_ZombieManagerComponent manager = ASH_ZombieManagerComponent.GetInstance();
		if (!manager)
			return;

		array<IEntity> zombies = {};
		manager.GetZombies(zombies);
		foreach (IEntity zombie : zombies)
		{
			if (zombie == GetOwner() || !zombie || vector.DistanceSq(zombie.GetOrigin(), position) > PACK_RADIUS * PACK_RADIUS)
				continue;

			ASH_ZombieComponent other = Find(zombie);
			if (other)
				other.Alert(m_Target);
		}
	}

	IEntity GetTarget()
	{
		return m_Target;
	}

	bool IsAlive()
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(GetOwner());
		if (!character)
			return false;

		CharacterControllerComponent controller = character.GetCharacterController();
		return controller && controller.GetLifeState() != ECharacterLifeState.DEAD;
	}

	protected void StartZombie()
	{
		IEntity owner = GetOwner();
		m_vHome = owner.GetOrigin();

		Resource groupResource = Resource.Load(GROUP_PREFAB);
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[3] = m_vHome;
		m_Group = SCR_AIGroup.Cast(GetGame().SpawnEntityPrefab(groupResource, owner.GetWorld(), params));
		if (m_Group)
			m_Group.AddAIEntityToGroup(owner);

		StripWeapons();

		ASH_ZombieManagerComponent manager = ASH_ZombieManagerComponent.GetInstance();
		if (manager)
			manager.Register(owner);

		GetGame().GetCallqueue().CallLater(Think, THINK_MS, true);
	}

	protected void StripWeapons()
	{
		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(GetOwner().FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return;

		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (item && item.FindComponent(BaseWeaponComponent))
				storage.TryDeleteItem(item);
		}
	}

	protected void Think()
	{
		if (!IsAlive())
		{
			GetGame().GetCallqueue().Remove(Think);
			ClearWaypoint();
			return;
		}

		float now = GetGame().GetWorld().GetWorldTime() / 1000;
		vector position = GetOwner().GetOrigin();

		if (m_Target && !IsValidTarget(m_Target, position, m_fLoseRange))
		{
			m_Target = null;
			ClearWaypoint();
			m_fNextRepath = 0;
		}

		if (!m_Target)
		{
			m_Target = FindTarget(position);
			if (m_Target)
				AlertPack(position);
		}

		if (!m_Target)
		{
			Wander(now);
			return;
		}

		float distance = vector.Distance(position, m_Target.GetOrigin());
		if (distance <= m_fReach)
		{
			Attack(now);
			return;
		}

		if (now >= m_fNextRepath)
		{
			m_fNextRepath = now + CHASE_REPATH_SECONDS;
			if (s_bRunners && SprintTo(m_Target))
				return;

			MoveTo(m_Target.GetOrigin(), CHASE_WAYPOINT);
		}
	}

	protected IEntity FindTarget(vector position)
	{
		array<int> playerIds = {};
		GetGame().GetPlayerManager().GetPlayers(playerIds);

		IEntity best;
		float bestDistance = m_fAggroRange * s_fSenseScale;
		foreach (int playerId : playerIds)
		{
			IEntity character = GetGame().GetPlayerManager().GetPlayerControlledEntity(playerId);
			if (!IsValidTarget(character, position, GetAggroRange(character)))
				continue;

			float distance = vector.Distance(position, character.GetOrigin());
			if (distance > HEARING_RANGE && !HasRunningEngine(character) && !CanSee(character))
				continue;

			if (distance < bestDistance || (distance < GetAggroRange(character) && !best))
			{
				best = character;
				bestDistance = distance;
			}
		}

		return best;
	}

	protected bool HasRunningEngine(IEntity character)
	{
		ChimeraCharacter chimera = ChimeraCharacter.Cast(character);
		if (!chimera || !chimera.IsInVehicle())
			return false;

		IEntity vehicle = chimera.GetRootParent();
		if (!vehicle)
			return false;

		BaseVehicleControllerComponent controller = BaseVehicleControllerComponent.Cast(vehicle.FindComponent(BaseVehicleControllerComponent));
		return controller && controller.IsEngineOn();
	}

	protected bool CanSee(IEntity character)
	{
		TraceParam trace = new TraceParam();
		trace.Start = GetOwner().GetOrigin() + Vector(0, 1.6, 0);
		trace.End = character.GetOrigin() + Vector(0, 1.2, 0);
		trace.Flags = TraceFlags.WORLD | TraceFlags.ENTS;
		trace.LayerMask = EPhysicsLayerPresets.Projectile;
		trace.Exclude = GetOwner();

		float fraction = GetOwner().GetWorld().TraceMove(trace, null);
		if (fraction >= 1)
			return true;

		IEntity hit = trace.TraceEnt;
		return hit && hit.GetRootParent() == character;
	}

	protected float GetAggroRange(IEntity character)
	{
		float range = GetStanceAggroRange(character) * GetLightFactor();
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(character);
		if (survival && survival.IsInfected())
			range *= 1.3;

		return range;
	}

	protected float GetLightFactor()
	{
		ChimeraWorld world = GetGame().GetWorld();
		if (!world)
			return 1;

		TimeAndWeatherManagerEntity weather = world.GetTimeAndWeatherManager();
		if (weather && weather.IsNightHour(weather.GetTime().ToTimeOfTheDay()))
			return NIGHT_SIGHT_FACTOR;

		return 1;
	}

	protected float GetStanceAggroRange(IEntity character)
	{
		ChimeraCharacter chimera = ChimeraCharacter.Cast(character);
		if (!chimera)
			return m_fAggroRange * s_fSenseScale;

		if (chimera.IsInVehicle())
		{
			if (HasRunningEngine(chimera))
				return m_fAggroRange * 2 * s_fSenseScale;

			return m_fAggroRange * 0.5 * s_fSenseScale;
		}

		CharacterControllerComponent controller = chimera.GetCharacterController();
		if (!controller)
			return m_fAggroRange * s_fSenseScale;

		if (controller.GetStance() == ECharacterStance.PRONE)
			return m_fAggroRange * 0.35 * s_fSenseScale;

		if (controller.GetStance() == ECharacterStance.CROUCH)
			return m_fAggroRange * 0.6 * s_fSenseScale;

		if (controller.IsSprinting())
			return m_fAggroRange * 1.5 * s_fSenseScale;

		return m_fAggroRange * s_fSenseScale;
	}

	protected bool IsValidTarget(IEntity character, vector position, float range)
	{
		ChimeraCharacter chimera = ChimeraCharacter.Cast(character);
		if (!chimera || Find(chimera))
			return false;

		CharacterControllerComponent controller = chimera.GetCharacterController();
		if (!controller || controller.GetLifeState() == ECharacterLifeState.DEAD)
			return false;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(chimera);
		if (survival && (survival.IsGodMode() || survival.IsSleepingByFire()))
			return false;

		if (s_fSpawnGraceSeconds > 0)
		{
			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(chimera));
			if (stats && stats.IsInSpawnGrace(s_fSpawnGraceSeconds))
				return false;
		}

		return vector.Distance(position, chimera.GetOrigin()) <= range;
	}

	protected void Attack(float now)
	{
		if (now < m_fNextAttack)
			return;

		m_fNextAttack = now + m_fAttackCooldown;
		ClearWaypoint();

		ChimeraCharacter self = ChimeraCharacter.Cast(GetOwner());
		if (self && self.GetCharacterController())
		{
			self.GetCharacterController().SetMeleeAttack(true);
			GetGame().GetCallqueue().CallLater(StopMelee, 300, false);
		}

		ChimeraCharacter targetCharacter = ChimeraCharacter.Cast(m_Target);
		if (targetCharacter && targetCharacter.IsInVehicle())
			return;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(m_Target);
		if (!survival || survival.IsGodMode())
			return;

		survival.SetBlood(survival.GetBlood() - Math.RandomFloat(m_fMinBloodDamage, m_fMaxBloodDamage) * s_fDamageScale);

		if (Math.RandomFloat01() < m_fBleedChance)
		{
			ChimeraCharacter target = ChimeraCharacter.Cast(m_Target);
			SCR_CharacterDamageManagerComponent damageManager = SCR_CharacterDamageManagerComponent.Cast(target.GetDamageManager());
			if (damageManager)
				damageManager.AddRandomBleeding();
		}

		if (Math.RandomFloat01() < 0.08)
			HurtLeg(ChimeraCharacter.Cast(m_Target));

		if (Math.RandomFloat01() < m_fInfectChance * s_fInfectScale)
			survival.SetInfected(true);

		TryKnockOut(ChimeraCharacter.Cast(m_Target), survival);
	}

	protected void TryKnockOut(ChimeraCharacter target, ASH_SurvivalComponent survival)
	{
		if (!target || !ASH_ServerSettings.GetBool("zombieKnockoutEnabled", true))
			return;

		if (survival.GetBlood() >= ASH_ServerSettings.GetFloat("zombieKnockoutBloodBelow", 9000))
			return;

		if (Math.RandomFloat01() >= ASH_ServerSettings.GetFloat("zombieKnockoutChance", 0.15))
			return;

		CharacterControllerComponent controller = target.GetCharacterController();
		if (!controller || controller.GetLifeState() != ECharacterLifeState.ALIVE)
			return;

		SCR_CharacterDamageManagerComponent damageManager = SCR_CharacterDamageManagerComponent.Cast(target.GetDamageManager());
		if (!damageManager)
			return;

		HitZone resilience = damageManager.GetResilienceHitZone();
		if (!resilience)
			return;

		damageManager.ForceUnconsciousness(resilience.GetDamageStateThreshold(ECharacterDamageState.STATE3));
	}

	protected void HurtLeg(ChimeraCharacter target)
	{
		if (!target)
			return;

		SCR_CharacterDamageManagerComponent damageManager = SCR_CharacterDamageManagerComponent.Cast(target.GetDamageManager());
		if (!damageManager)
			return;

		string zoneName = "LThigh";
		if (Math.RandomFloat01() < 0.5)
			zoneName = "RThigh";

		HitZone leg = damageManager.GetHitZoneByName(zoneName);
		if (leg && leg.GetHealthScaled() > 0.35)
			leg.SetHealthScaled(0.35);
	}

	protected void StopMelee()
	{
		ChimeraCharacter self = ChimeraCharacter.Cast(GetOwner());
		if (self && self.GetCharacterController())
			self.GetCharacterController().SetMeleeAttack(false);
	}

	protected void Wander(float now)
	{
		if (now < m_fNextWander)
			return;

		m_fNextWander = now + Math.RandomFloat(12, 30);
		if (Math.RandomFloat01() > 0.4)
			return;

		float angle = Math.RandomFloat(0, Math.PI2);
		float radius = Math.RandomFloat(3, WANDER_RADIUS);
		vector target = m_vHome + Vector(Math.Cos(angle) * radius, 0, Math.Sin(angle) * radius);
		target[1] = GetOwner().GetWorld().GetSurfaceY(target[0], target[2]);
		MoveTo(target, WANDER_WAYPOINT);
	}

	protected bool SprintTo(IEntity target)
	{
		AIControlComponent control = AIControlComponent.Cast(GetOwner().FindComponent(AIControlComponent));
		if (!control)
			return false;

		AIAgent agent = control.GetControlAIAgent();
		if (!agent)
			return false;

		AICommunicationComponent mailbox = agent.GetCommunicationComponent();
		if (!mailbox)
			return false;

		ClearWaypoint();
		SCR_AIMessage_Move message = SCR_AIMessage_Move.Create(target, vector.Zero, EMovementType.SPRINT, false, null);
		message.SetReceiver(agent);
		return mailbox.RequestBroadcast(message, agent);
	}

	protected void MoveTo(vector target, ResourceName waypointPrefab)
	{
		if (!m_Group)
			return;

		ClearWaypoint();

		Resource resource = Resource.Load(waypointPrefab);
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[3] = target;

		m_Waypoint = AIWaypoint.Cast(GetGame().SpawnEntityPrefab(resource, GetOwner().GetWorld(), params));
		if (!m_Waypoint)
			return;

		m_Waypoint.SetCompletionRadius(1);
		m_Group.AddWaypoint(m_Waypoint);
	}

	protected void ClearWaypoint()
	{
		if (!m_Waypoint)
			return;

		if (m_Group)
			m_Group.RemoveWaypoint(m_Waypoint);

		SCR_EntityHelper.DeleteEntityAndChildren(m_Waypoint);
		m_Waypoint = null;
	}
}
