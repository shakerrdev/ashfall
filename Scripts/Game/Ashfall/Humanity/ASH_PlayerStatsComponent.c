class ASH_PlayerStatsComponentClass : ScriptComponentClass
{
}

class ASH_PlayerStatsComponent : ScriptComponent
{
	static const int HUMANITY_START = 2500;
	static const ref array<int> HERO_LEVELS = {2900, 6500, 15000, 25000};
	static const ref array<int> BANDIT_LEVELS = {2000, -6500, -15000, -25000};
	static const ref array<int> ZOMBIE_HUMANITY_HERO = {20, 15, 8, 3, 0};
	static const ref array<int> ZOMBIE_HUMANITY_BANDIT = {20, 5, 5, 5, 0};
	static const int ZOMBIE_HUMANITY_BATCH = 15;

	[RplProp()]
	protected int m_iHumanity = HUMANITY_START;

	[RplProp()]
	protected int m_iZombieKills;

	[RplProp()]
	protected int m_iMurders;

	[RplProp()]
	protected int m_iBanditKills;

	[RplProp()]
	protected int m_iLives;

	[RplProp()]
	protected int m_iLifeStart;

	[RplProp()]
	protected int m_iBestMinutes;

	protected float m_fLastCombat = -1000;

	void MarkCombat()
	{
		m_fLastCombat = GetGame().GetWorld().GetWorldTime() / 1000;
	}

	bool WasInCombatWithin(float seconds)
	{
		return GetGame().GetWorld().GetWorldTime() / 1000 - m_fLastCombat < seconds;
	}

	static ASH_PlayerStatsComponent Find(int playerId)
	{
		PlayerController controller = GetGame().GetPlayerManager().GetPlayerController(playerId);
		if (!controller)
			return null;

		return ASH_PlayerStatsComponent.Cast(controller.FindComponent(ASH_PlayerStatsComponent));
	}

	static ASH_PlayerStatsComponent GetLocal()
	{
		PlayerController controller = GetGame().GetPlayerController();
		if (!controller)
			return null;

		return ASH_PlayerStatsComponent.Cast(controller.FindComponent(ASH_PlayerStatsComponent));
	}

	int GetHumanity()
	{
		return m_iHumanity;
	}

	int GetZombieKills()
	{
		return m_iZombieKills;
	}

	int GetMurders()
	{
		return m_iMurders;
	}

	int GetBanditKills()
	{
		return m_iBanditKills;
	}

	int GetLives()
	{
		return m_iLives;
	}

	int GetBestMinutes()
	{
		int alive = GetMinutesAlive();
		if (alive > m_iBestMinutes)
			return alive;

		return m_iBestMinutes;
	}

	void SetBestMinutes(int minutes)
	{
		m_iBestMinutes = minutes;
		Replication.BumpMe();
	}

	bool IsBandit()
	{
		return GetBanditLevel() > 0;
	}

	bool IsHero()
	{
		return GetHeroLevel() > 0;
	}

	int GetHeroLevel()
	{
		return HeroLevelOf(m_iHumanity);
	}

	int GetBanditLevel()
	{
		return BanditLevelOf(m_iHumanity);
	}

	static int HeroLevelOf(int humanity)
	{
		int level;
		foreach (int threshold : HERO_LEVELS)
		{
			if (humanity >= threshold)
				level++;
		}

		return level;
	}

	static int BanditLevelOf(int humanity)
	{
		int level;
		foreach (int threshold : BANDIT_LEVELS)
		{
			if (humanity < threshold)
				level++;
		}

		return level;
	}

	string GetStanding()
	{
		if (IsBandit())
			return string.Format("Bandit L%1", GetBanditLevel());

		if (IsHero())
			return string.Format("Hero L%1", GetHeroLevel());

		return "Survivor";
	}

	float GetMinutesAlive()
	{
		if (m_iLifeStart <= 0)
			return 0;

		return Math.Max(0, System.GetUnixTime() - m_iLifeStart) / 60.0;
	}

	bool IsInSpawnGrace(float seconds)
	{
		return m_iLifeStart > 0 && System.GetUnixTime() - m_iLifeStart < seconds;
	}

	void StartLife()
	{
		m_iZombieKills = 0;
		m_iMurders = 0;
		m_iBanditKills = 0;
		m_iLives++;
		m_iLifeStart = System.GetUnixTime();
		Replication.BumpMe();
	}

	void AddHumanity(int amount)
	{
		string before = GetStanding();
		m_iHumanity += amount;
		Replication.BumpMe();
		AnnounceStanding(before);
	}

	protected void AnnounceStanding(string before)
	{
		string after = GetStanding();
		if (after == before)
			return;

		string text = "Your humanity is back to normal. You are a survivor again.";
		if (IsBandit())
			text = "You have killed too many survivors. Other players will hunt you down for humanity.";
		else if (IsHero())
			text = "You are known for protecting survivors. You heal faster and start with more supplies.";

		if (GetHeroLevel() > 1 || GetBanditLevel() > 1)
			text = "Your level unlocks bigger houses.";

		ShowMessage("You are now a " + after, text);
	}

	void SetHumanity(int humanity)
	{
		string before = GetStanding();
		m_iHumanity = humanity;
		Replication.BumpMe();
		AnnounceStanding(before);
	}

	void AddZombieKill()
	{
		m_iZombieKills++;
		Replication.BumpMe();
		if (m_iZombieKills % ZOMBIE_HUMANITY_BATCH == 0)
		{
			int perKill = ZOMBIE_HUMANITY_HERO[GetHeroLevel()];
			if (IsBandit())
				perKill = ZOMBIE_HUMANITY_BANDIT[GetBanditLevel()];

			if (perKill > 0)
				AddHumanity(perKill * ZOMBIE_HUMANITY_BATCH);
		}
	}

	void AddMurder()
	{
		m_iMurders++;
		Replication.BumpMe();
	}

	void AddBanditKill()
	{
		m_iBanditKills++;
		Replication.BumpMe();
	}

	static const ref array<string> TIPS = {
		"Houses, sheds and military buildings hold loot. Search them.",
		"Wells and water pumps give clean water. Look at one and drink.",
		"Crouch or go prone to sneak past zombies. Sprinting and gunshots draw them in.",
		"Wet clothes and nights outside make you cold. Light a fire with firewood to warm up.",
		"Zombie hits can infect you. Only antibiotics cure an infection.",
		"Press F7 to see your humanity, kills and time alive.",
		"Abandoned cars sit in towns with almost no fuel left.",
		"Pond and river water can make you sick. Purification tablets make it safe.",
		"Giving someone a blood bag or antibiotics raises your humanity.",
		"Stash crates you place show up on your map.",
		"Helicopter crash sites hold military loot, but soldier zombies guard them.",
		"A towel dries you off when you are wet."
	};

	protected ref array<ref SCR_MapMarkerBase> m_aStashMarkers = {};

	void SetStashMarker(vector position, bool visible)
	{
		if (GetOwner() == GetGame().GetPlayerController())
		{
			RpcDo_SetStashMarker(position, visible);
			return;
		}

		Rpc(RpcDo_SetStashMarker, position, visible);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_SetStashMarker(vector position, bool visible)
	{
		SCR_MapMarkerManagerComponent markers = SCR_MapMarkerManagerComponent.GetInstance();
		if (!markers)
			return;

		for (int i = m_aStashMarkers.Count() - 1; i >= 0; i--)
		{
			int pos[2];
			m_aStashMarkers[i].GetWorldPos(pos);
			if (Math.AbsFloat(pos[0] - position[0]) < 3 && Math.AbsFloat(pos[1] - position[2]) < 3)
			{
				markers.RemoveStaticMarker(m_aStashMarkers[i]);
				m_aStashMarkers.Remove(i);
			}
		}

		if (!visible)
			return;

		SCR_MapMarkerBase marker = new SCR_MapMarkerBase();
		marker.SetType(SCR_EMapMarkerType.PLACED_CUSTOM);
		marker.SetWorldPos(position[0], position[2]);
		marker.SetCustomText("Stash");
		markers.InsertStaticMarker(marker, true);
		m_aStashMarkers.Insert(marker);
	}

	void SignalCircuitCache()
	{
		if (GetOwner() == GetGame().GetPlayerController())
			RpcDo_SignalCircuitCache();
		else
			Rpc(RpcDo_SignalCircuitCache);
	}

	[RplRpc(RplChannel.Unreliable, RplRcver.Owner)]
	protected void RpcDo_SignalCircuitCache()
	{
		SCR_UISoundEntity.SoundEvent(SCR_SoundEvent.SOUND_RADIO_SIGNAL_GAIN);
	}

	void ShowMessage(string title, string text)
	{
		if (GetOwner() == GetGame().GetPlayerController())
		{
			RpcDo_ShowMessage(title, text);
			return;
		}

		Rpc(RpcDo_ShowMessage, title, text);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_ShowMessage(string title, string text)
	{
		SCR_HintManagerComponent.ShowCustomHint(text, title, 15);
	}

	void NotifyFreshSpawn()
	{
		string motd = ASH_ServerSettings.GetString("welcomeMessage", string.Empty);
		if (GetOwner() == GetGame().GetPlayerController())
		{
			RpcDo_ShowWelcome(m_iLives, motd);
			return;
		}

		Rpc(RpcDo_ShowWelcome, m_iLives, motd);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_ShowWelcome(int life, string motd)
	{
		string text = "You washed up on the coast with almost nothing. Find food, water and shelter.\n\nTip: " + TIPS.GetRandomElement();
		if (!motd.IsEmpty())
			text = motd + "\n\n" + text;
		SCR_HintManagerComponent.ShowCustomHint(text, string.Format("Life #%1", life), 20);
	}

	void NotifyDeath()
	{
		int minutes = GetMinutesAlive();
		bool newBest = minutes > m_iBestMinutes && m_iLives > 1;
		if (minutes > m_iBestMinutes)
			m_iBestMinutes = minutes;

		m_iLifeStart = 0;
		Replication.BumpMe();
		if (GetOwner() == GetGame().GetPlayerController())
		{
			RpcDo_ShowDeath(minutes, m_iZombieKills, m_iMurders, m_iBanditKills, m_iBestMinutes, newBest);
			return;
		}

		Rpc(RpcDo_ShowDeath, minutes, m_iZombieKills, m_iMurders, m_iBanditKills, m_iBestMinutes, newBest);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_ShowDeath(int minutes, int zombieKills, int murders, int banditKills, int bestMinutes, bool newBest)
	{
		string survived = string.Format("You survived %1 minutes", minutes);
		if (minutes >= 120)
			survived = string.Format("You survived %1 hours %2 minutes", minutes / 60, minutes % 60);

		string text = string.Format("%1.\nZombies killed: %2\nMurders: %3\nBandits killed: %4", survived, zombieKills, murders, banditKills);
		if (newBest)
			text += "\nThat is your longest life yet.";
		else
			text += string.Format("\nLongest life: %1 minutes", bestMinutes);
		SCR_HintManagerComponent.ShowCustomHint(text, "You are dead", 15);
	}

	void RestoreAll(int humanity, int lives, int zombieKills, int murders, int banditKills, float minutesAlive)
	{
		m_iHumanity = humanity;
		m_iLives = lives;
		m_iZombieKills = zombieKills;
		m_iMurders = murders;
		m_iBanditKills = banditKills;
		m_iLifeStart = 0;
		if (minutesAlive > 0)
			m_iLifeStart = System.GetUnixTime() - minutesAlive * 60;
		Replication.BumpMe();
	}

	void Restore(ASH_PlayerRecord record)
	{
		m_iHumanity = record.m_iHumanity;
		m_iLives = record.m_iLives;
		m_iBestMinutes = record.m_iBestMinutes;
		Replication.BumpMe();
	}
}
