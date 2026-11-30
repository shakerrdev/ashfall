class ASH_HumanityManagerComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_HumanityManagerComponent : SCR_BaseGameModeComponent
{
	[Attribute("-2000", desc: "Humanity change for killing a survivor or hero", category: "Humanity")]
	protected int m_iMurderPenalty;

	[Attribute("500", desc: "Humanity change for killing a bandit", category: "Humanity")]
	protected int m_iBanditKillReward;

	[Attribute("100", desc: "Humanity gained per minute alive while not a bandit, up to the start value", category: "Humanity")]
	protected int m_iRecoveryPerMinute;

	protected ref map<string, ref ASH_PlayerRecord> m_mRecords = new map<string, ref ASH_PlayerRecord>();

	override void OnGameModeStart()
	{
		super.OnGameModeStart();

		m_iMurderPenalty = ASH_ServerSettings.GetInt("humanityMurderPenalty", m_iMurderPenalty);
		m_iBanditKillReward = ASH_ServerSettings.GetInt("humanityBanditKillReward", m_iBanditKillReward);
		ASH_SurvivalGlobals.s_fRateMultiplier = ASH_ServerSettings.GetFloat("survivalDrainRate", ASH_SurvivalGlobals.s_fRateMultiplier);
		if (Replication.IsServer())
			GetGame().GetCallqueue().CallLater(Recover, 60000, true);
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Recover);
		super.OnDelete(owner);
	}

	override void OnPlayerConnected(int playerId)
	{
		super.OnPlayerConnected(playerId);
		if (!Replication.IsServer())
			return;

		GetGame().GetCallqueue().CallLater(RestoreRecord, 500, false, playerId);
		GetGame().GetCallqueue().CallLater(AnnounceJoin, 3000, false, playerId);
	}

	protected void AnnounceJoin(int playerId)
	{
		Announce(playerId, "joined");
	}

	protected void Announce(int playerId, string verb)
	{
		if (!ASH_ServerSettings.GetBool("announceJoins", true))
			return;

		PlayerManager players = GetGame().GetPlayerManager();
		string name = players.GetPlayerName(playerId);
		if (name.IsEmpty())
			return;

		array<int> ids = {};
		players.GetPlayers(ids);
		foreach (int id : ids)
		{
			if (id == playerId)
				continue;

			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(id);
			if (stats)
				stats.ShowMessage("Survivors", string.Format("%1 %2", name, verb));
		}
	}

	override void OnPlayerDisconnected(int playerId, KickCauseCode cause, int timeout)
	{
		StoreRecord(playerId);
		if (Replication.IsServer())
		{
			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
			if (stats && stats.WasInCombatWithin(ASH_ServerSettings.GetFloat("combatLogSeconds", 30)))
			{
				Print(string.Format("[Ashfall] %1 left during combat", GetGame().GetPlayerManager().GetPlayerName(playerId)), LogLevel.WARNING);
				Announce(playerId, "left during combat");
			}
			else
			{
				Announce(playerId, "left");
			}
		}

		super.OnPlayerDisconnected(playerId, cause, timeout);
	}

	override void OnPlayerSpawnFinalize_S(SCR_SpawnRequestComponent requestComponent, SCR_SpawnHandlerComponent handlerComponent, SCR_SpawnData data, IEntity entity)
	{
		super.OnPlayerSpawnFinalize_S(requestComponent, handlerComponent, data, entity);

		int playerId = GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(entity);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(entity);
		if (stats && !(survival && survival.WasRestored()))
		{
			stats.StartLife();
			stats.NotifyFreshSpawn();
		}
	}

	override void OnPlayerKilled(notnull SCR_InstigatorContextData instigatorContextData)
	{
		super.OnPlayerKilled(instigatorContextData);
		if (!Replication.IsServer())
			return;

		int victimId = instigatorContextData.GetVictimPlayerID();
		int killerId = instigatorContextData.GetKillerPlayerID();

		ASH_PlayerStatsComponent deadStats = ASH_PlayerStatsComponent.Find(victimId);
		if (deadStats)
			deadStats.NotifyDeath();

		if (victimId <= 0 || killerId <= 0 || victimId == killerId)
			return;

		ASH_PlayerStatsComponent victim = ASH_PlayerStatsComponent.Find(victimId);
		ASH_PlayerStatsComponent killer = ASH_PlayerStatsComponent.Find(killerId);
		if (!victim || !killer)
			return;

		string kind = "murder";
		if (victim.IsBandit())
		{
			kind = "bandit kill";
			killer.AddBanditKill();
			killer.AddHumanity(m_iBanditKillReward);
		}
		else
		{
			killer.AddMurder();
			killer.AddHumanity(m_iMurderPenalty);
		}

		PlayerManager playerManager = GetGame().GetPlayerManager();
		Print(string.Format("[Ashfall] %1 killed %2 (%3), humanity now %4", playerManager.GetPlayerName(killerId), playerManager.GetPlayerName(victimId), kind, killer.GetHumanity()), LogLevel.NORMAL);

		StoreRecord(killerId);
	}

	protected void Recover()
	{
		array<int> playerIds = {};
		GetGame().GetPlayerManager().GetPlayers(playerIds);

		foreach (int playerId : playerIds)
		{
			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
			if (!stats || stats.IsBandit() || !GetGame().GetPlayerManager().GetPlayerControlledEntity(playerId))
				continue;

			if (stats.GetHumanity() < ASH_PlayerStatsComponent.HUMANITY_START)
				stats.AddHumanity(Math.Min(m_iRecoveryPerMinute, ASH_PlayerStatsComponent.HUMANITY_START - stats.GetHumanity()));
		}
	}

	protected void RestoreRecord(int playerId)
	{
		ASH_PlayerRecord record = m_mRecords.Get(GetRecordKey(playerId));
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (record && stats)
			stats.Restore(record);
	}

	protected void StoreRecord(int playerId)
	{
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (!stats)
			return;

		string key = GetRecordKey(playerId);
		ASH_PlayerRecord record = m_mRecords.Get(key);
		if (!record)
		{
			record = new ASH_PlayerRecord();
			m_mRecords.Insert(key, record);
		}

		record.m_iHumanity = stats.GetHumanity();
		record.m_iLives = stats.GetLives();
		record.m_iBestMinutes = stats.GetBestMinutes();
	}

	protected string GetRecordKey(int playerId)
	{
		string identity = SCR_PlayerIdentityUtils.GetPlayerIdentityId(playerId);
		if (!identity.IsEmpty())
			return identity;

		return GetGame().GetPlayerManager().GetPlayerName(playerId);
	}
}
