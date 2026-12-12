class ASH_RestartComponentClass : SCR_BaseGameModeComponentClass
{
}

class ASH_RestartComponent : SCR_BaseGameModeComponent
{
	protected static const ref array<int> WARNING_MINUTES = {30, 15, 5, 1};

	protected float m_fRestartAtMs;
	protected ref array<int> m_aWarned = {};

	override void OnGameModeStart()
	{
		super.OnGameModeStart();
		ASH_CommandFile.Start();
		float hours = ASH_ServerSettings.GetFloat("restartEveryHours", 0);
		if (hours <= 0 || !Replication.IsServer() || RplSession.Mode() != RplMode.Dedicated)
			return;

		m_fRestartAtMs = GetGame().GetWorld().GetWorldTime() + hours * 3600000;
		GetGame().GetCallqueue().CallLater(Check, 10000, true);
	}

	override void OnDelete(IEntity owner)
	{
		GetGame().GetCallqueue().Remove(Check);
		ASH_CommandFile.Stop();
		super.OnDelete(owner);
	}

	protected void Check()
	{
		float remaining = (m_fRestartAtMs - GetGame().GetWorld().GetWorldTime()) / 60000;
		if (remaining <= 0)
		{
			GetGame().GetCallqueue().Remove(Check);
		ASH_CommandFile.Stop();
			Print("[Ashfall] scheduled restart", LogLevel.NORMAL);
			GetGame().RequestClose();
			return;
		}

		foreach (int minutes : WARNING_MINUTES)
		{
			if (remaining > minutes || m_aWarned.Contains(minutes))
				continue;

			m_aWarned.Insert(minutes);
			string unit = "minutes";
			if (minutes == 1)
				unit = "minute";

			ASH_AdminActions.Broadcast(string.Format("The server restarts in %1 %2. Find a safe spot.", minutes, unit));
		}
	}
}
