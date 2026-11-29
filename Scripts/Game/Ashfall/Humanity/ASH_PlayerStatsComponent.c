class ASH_PlayerStatsComponentClass : ScriptComponentClass
{
}

class ASH_PlayerStatsComponent : ScriptComponent
{
	static const int HUMANITY_START = 2500;
	static const int HUMANITY_BANDIT = -2000;
	static const int HUMANITY_HERO = 5000;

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
	protected float m_fLifeStart;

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

	bool IsBandit()
	{
		return m_iHumanity <= HUMANITY_BANDIT;
	}

	bool IsHero()
	{
		return m_iHumanity >= HUMANITY_HERO;
	}

	string GetStanding()
	{
		if (IsBandit())
			return "Bandit";

		if (IsHero())
			return "Hero";

		return "Survivor";
	}

	float GetMinutesAlive()
	{
		if (m_fLifeStart <= 0)
			return 0;

		return (GetGame().GetWorld().GetWorldTime() - m_fLifeStart) / 60000;
	}

	void StartLife()
	{
		m_iZombieKills = 0;
		m_iMurders = 0;
		m_iBanditKills = 0;
		m_iLives++;
		m_fLifeStart = GetGame().GetWorld().GetWorldTime();
		Replication.BumpMe();
	}

	void AddHumanity(int amount)
	{
		m_iHumanity += amount;
		Replication.BumpMe();
	}

	void SetHumanity(int humanity)
	{
		m_iHumanity = humanity;
		Replication.BumpMe();
	}

	void AddZombieKill()
	{
		m_iZombieKills++;
		Replication.BumpMe();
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

	void NotifyDeath()
	{
		int minutes = GetMinutesAlive();
		if (GetOwner() == GetGame().GetPlayerController())
		{
			RpcDo_ShowDeath(minutes, m_iZombieKills, m_iMurders, m_iBanditKills);
			return;
		}

		Rpc(RpcDo_ShowDeath, minutes, m_iZombieKills, m_iMurders, m_iBanditKills);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_ShowDeath(int minutes, int zombieKills, int murders, int banditKills)
	{
		string survived = string.Format("You survived %1 minutes", minutes);
		if (minutes >= 120)
			survived = string.Format("You survived %1 hours %2 minutes", minutes / 60, minutes % 60);

		string text = string.Format("%1.\nZombies killed: %2\nMurders: %3\nBandits killed: %4", survived, zombieKills, murders, banditKills);
		SCR_HintManagerComponent.ShowCustomHint(text, "You are dead", 15);
	}

	void RestoreAll(int humanity, int lives, int zombieKills, int murders, int banditKills, float minutesAlive)
	{
		m_iHumanity = humanity;
		m_iLives = lives;
		m_iZombieKills = zombieKills;
		m_iMurders = murders;
		m_iBanditKills = banditKills;
		m_fLifeStart = GetGame().GetWorld().GetWorldTime() - minutesAlive * 60000;
		Replication.BumpMe();
	}

	void Restore(ASH_PlayerRecord record)
	{
		m_iHumanity = record.m_iHumanity;
		m_iLives = record.m_iLives;
		Replication.BumpMe();
	}
}
