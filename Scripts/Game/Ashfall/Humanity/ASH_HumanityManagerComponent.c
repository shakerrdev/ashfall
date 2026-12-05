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
		if (!Replication.IsServer())
			return;

		GetGame().GetCallqueue().CallLater(Recover, 60000, true);
		float tipMinutes = ASH_ServerSettings.GetFloat("tipsIntervalMinutes", 20);
		if (tipMinutes > 0)
			GetGame().GetCallqueue().CallLater(BroadcastTip, tipMinutes * 60000, true);

		if (ASH_ServerSettings.GetBool("saveHumanityFile", true))
		{
			LoadRecords();
			GetGame().GetCallqueue().CallLater(SaveRecords, 300000, true);
		}
	}

	protected void BroadcastTip()
	{
		string tip = ASH_PlayerStatsComponent.TIPS.GetRandomElement();
		array<int> ids = {};
		GetGame().GetPlayerManager().GetPlayers(ids);
		foreach (int id : ids)
		{
			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(id);
			if (stats)
				stats.ShowMessage("Tip", tip);
		}
	}

	static const string RECORDS_FILE = "$profile:Ashfall/players.json";

	protected void LoadRecords()
	{
		if (!FileIO.FileExists(RECORDS_FILE))
			return;

		JsonLoadContext context = new JsonLoadContext(false);
		if (!context.LoadFromFile(RECORDS_FILE))
			return;

		array<string> keys = {};
		array<int> humanity = {};
		array<int> lives = {};
		array<int> best = {};
		context.ReadValue("keys", keys);
		context.ReadValue("humanity", humanity);
		context.ReadValue("lives", lives);
		context.ReadValue("best", best);
		for (int i = 0; i < keys.Count(); i++)
		{
			ASH_PlayerRecord record = new ASH_PlayerRecord();
			if (i < humanity.Count())
				record.m_iHumanity = humanity[i];

			if (i < lives.Count())
				record.m_iLives = lives[i];

			if (i < best.Count())
				record.m_iBestMinutes = best[i];

			m_mRecords.Set(keys[i], record);
		}

		Print(string.Format("[Ashfall] loaded %1 player records", keys.Count()), LogLevel.NORMAL);
	}

	protected void SaveRecords()
	{
		array<int> ids = {};
		GetGame().GetPlayerManager().GetPlayers(ids);
		foreach (int id : ids)
		{
			StoreRecord(id);
		}

		array<string> keys = {};
		array<int> humanity = {};
		array<int> lives = {};
		array<int> best = {};
		foreach (string key, ASH_PlayerRecord record : m_mRecords)
		{
			keys.Insert(key);
			humanity.Insert(record.m_iHumanity);
			lives.Insert(record.m_iLives);
			best.Insert(record.m_iBestMinutes);
		}

		if (!FileIO.FileExists(ASH_ServerSettings.DIRECTORY))
			FileIO.MakeDirectory(ASH_ServerSettings.DIRECTORY);

		PrettyJsonSaveContext context = new PrettyJsonSaveContext();
		context.WriteValue("keys", keys);
		context.WriteValue("humanity", humanity);
		context.WriteValue("lives", lives);
		context.WriteValue("best", best);
		if (!context.SaveToFile(RECORDS_FILE))
			Print("[Ashfall] could not write " + RECORDS_FILE, LogLevel.WARNING);
	}

	override void OnDelete(IEntity owner)
	{
		if (Replication.IsServer() && GetGame().InPlayMode() && ASH_ServerSettings.GetBool("saveHumanityFile", true))
			SaveRecords();

		GetGame().GetCallqueue().Remove(Recover);
		GetGame().GetCallqueue().Remove(SaveRecords);
		GetGame().GetCallqueue().Remove(BroadcastTip);
		GetGame().GetCallqueue().Remove(RestoreRecord);
		GetGame().GetCallqueue().Remove(AnnounceJoin);
		super.OnDelete(owner);
	}

	override void OnPlayerConnected(int playerId)
	{
		super.OnPlayerConnected(playerId);
		if (!Replication.IsServer())
			return;

		GetGame().GetCallqueue().CallLater(RestoreRecord, 500, false, playerId, 0);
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
		m_aPendingRestore.RemoveItem(playerId);
		if (Replication.IsServer())
		{
			if (ASH_ServerSettings.GetBool("saveHumanityFile", true))
				GetGame().GetCallqueue().CallLater(SaveRecords, 100, false);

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

	protected ref array<int> m_aPendingRestore = {};

	protected void RestoreRecord(int playerId, int attempt = 0)
	{
		if (!m_aPendingRestore.Contains(playerId))
			m_aPendingRestore.Insert(playerId);

		string key = GetRecordKey(playerId);
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if ((key.IsEmpty() || !stats) && attempt < 20 && GetGame().GetPlayerManager().IsPlayerConnected(playerId))
		{
			GetGame().GetCallqueue().CallLater(RestoreRecord, 500, false, playerId, attempt + 1);
			return;
		}

		m_aPendingRestore.RemoveItem(playerId);
		ASH_PlayerRecord record = m_mRecords.Get(key);
		if (record && stats)
			stats.Restore(record);
	}

	protected void StoreRecord(int playerId)
	{
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(playerId);
		if (!stats || m_aPendingRestore.Contains(playerId))
			return;

		string key = GetRecordKey(playerId);
		if (key.IsEmpty())
			return;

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
		return ASH_HouseManagerComponent.GetIdentity(playerId);
	}
}
