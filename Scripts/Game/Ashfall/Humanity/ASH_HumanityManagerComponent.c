class ASH_HumanityManagerComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_HumanityManagerComponent : SCR_BaseGameModeComponent
{
	static const ref array<int> HERO_KILLS_SURVIVOR = {-200, -500, -1000, -1700};
	static const ref array<int> BANDIT_KILLS_SURVIVOR = {-200, -100, 0, 100};
	static const ref array<int> BANDIT_KILLS_BANDIT_PER_LEVEL = {-600, -400, -200, 0};
	static const ref array<int> HERO_DEATH = {-200, -500, -800, -900};
	static const ref array<int> BANDIT_DEATH = {300, 600, 800, 900};
	static const int EXTREME_HUMANITY = 35000;
	static const int EXTREME_DEATH = 1800;

	[Attribute("100", desc: "Humanity gained per minute alive while not a bandit, up to the start value", category: "Humanity")]
	protected int m_iRecoveryPerMinute;

	protected ref map<string, ref ASH_PlayerRecord> m_mRecords = new map<string, ref ASH_PlayerRecord>();

	override void OnGameModeStart()
	{
		super.OnGameModeStart();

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
		int victimHumanity;
		if (deadStats)
		{
			victimHumanity = deadStats.GetHumanity();
			deadStats.NotifyDeath();
			int deathChange = DeathHumanity(victimHumanity);
			if (deathChange != 0)
				deadStats.AddHumanity(deathChange);
		}

		if (victimId <= 0 || killerId <= 0 || victimId == killerId)
			return;

		ASH_PlayerStatsComponent killer = ASH_PlayerStatsComponent.Find(killerId);
		if (!deadStats || !killer)
			return;

		string kind = "murder";
		if (ASH_PlayerStatsComponent.BanditLevelOf(victimHumanity) > 0)
		{
			kind = "bandit kill";
			killer.AddBanditKill();
		}
		else
		{
			killer.AddMurder();
		}

		killer.AddHumanity(KillHumanity(killer.GetHumanity(), victimHumanity));

		PlayerManager playerManager = GetGame().GetPlayerManager();
		Print(string.Format("[Ashfall] %1 killed %2 (%3), humanity now %4", playerManager.GetPlayerName(killerId), playerManager.GetPlayerName(victimId), kind, killer.GetHumanity()), LogLevel.NORMAL);

		if (ASH_ServerSettings.GetBool("announceKills", true))
			AnnounceKill(playerManager.GetPlayerName(victimId), playerManager.GetPlayerName(killerId), instigatorContextData.GetKillerEntity(), instigatorContextData.GetVictimEntity());

		StoreRecord(killerId);
	}

	protected void AnnounceKill(string victimName, string killerName, IEntity killerEntity, IEntity victimEntity)
	{
		string text = string.Format("%1 killed by %2", victimName, killerName);
		string weapon = GetWeaponName(killerEntity);
		if (!weapon.IsEmpty())
			text += " using " + weapon;

		if (killerEntity && victimEntity)
			text += string.Format(" from %1 m", Math.Round(vector.Distance(killerEntity.GetOrigin(), victimEntity.GetOrigin())));

		Print("[Ashfall] " + text, LogLevel.NORMAL);
		array<int> ids = {};
		GetGame().GetPlayerManager().GetPlayers(ids);
		foreach (int id : ids)
		{
			ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(id);
			if (stats)
				stats.ShowMessage("Kill", text);
		}
	}

	protected string GetWeaponName(IEntity killerEntity)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(killerEntity);
		if (!character || !character.GetCharacterController())
			return string.Empty;

		BaseWeaponManagerComponent weapons = character.GetCharacterController().GetWeaponManagerComponent();
		if (!weapons)
			return string.Empty;

		BaseWeaponComponent weapon = weapons.GetCurrentWeapon();
		if (!weapon)
			return string.Empty;

		UIInfo info = weapon.GetUIInfo();
		if (info)
		{
			string name = WidgetManager.Translate(info.GetName());
			if (!name.IsEmpty() && !name.StartsWith("#"))
				return name;
		}

		EntityPrefabData prefab = weapon.GetOwner().GetPrefabData();
		if (!prefab)
			return string.Empty;

		string path = prefab.GetPrefabName();
		int slash = path.LastIndexOf("/");
		path = path.Substring(slash + 1, path.Length() - slash - 1);
		path.Replace(".et", "");
		path.Replace("Rifle_", "");
		path.Replace("Handgun_", "");
		return path;
	}

	static int KillHumanity(int killerHumanity, int victimHumanity)
	{
		int victimHero = ASH_PlayerStatsComponent.HeroLevelOf(victimHumanity);
		int victimBandit = ASH_PlayerStatsComponent.BanditLevelOf(victimHumanity);
		int killerHero = ASH_PlayerStatsComponent.HeroLevelOf(killerHumanity);
		int killerBandit = ASH_PlayerStatsComponent.BanditLevelOf(killerHumanity);

		if (victimHero > 0)
			return -500 * victimHero;

		if (killerBandit > 0)
		{
			if (victimBandit == 0)
				return BANDIT_KILLS_SURVIVOR[killerBandit - 1];

			if (killerBandit == 4)
			{
				if (victimBandit == 1)
					return -200;

				return 0;
			}

			return BANDIT_KILLS_BANDIT_PER_LEVEL[killerBandit - 1] * victimBandit;
		}

		if (killerHero > 0)
		{
			if (victimBandit > 0)
				return 300 * victimBandit;

			return HERO_KILLS_SURVIVOR[killerHero - 1];
		}

		if (victimBandit > 0)
			return 400 * victimBandit;

		return -500;
	}

	static int DeathHumanity(int humanity)
	{
		if (humanity > EXTREME_HUMANITY)
			return -EXTREME_DEATH;

		if (humanity < -EXTREME_HUMANITY)
			return EXTREME_DEATH;

		int heroLevel = ASH_PlayerStatsComponent.HeroLevelOf(humanity);
		if (heroLevel > 0)
			return HERO_DEATH[heroLevel - 1];

		int banditLevel = ASH_PlayerStatsComponent.BanditLevelOf(humanity);
		if (banditLevel > 0)
			return BANDIT_DEATH[banditLevel - 1];

		return 0;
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
