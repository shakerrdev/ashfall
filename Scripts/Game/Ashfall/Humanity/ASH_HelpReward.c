class ASH_HelpReward
{
	protected static ref map<string, float> s_mLastReward = new map<string, float>();

	static void Give(IEntity helper, IEntity patient)
	{
		PlayerManager players = GetGame().GetPlayerManager();
		int helperId = players.GetPlayerIdFromControlledEntity(helper);
		int patientId = players.GetPlayerIdFromControlledEntity(patient);
		if (helperId <= 0 || patientId <= 0 || helperId == patientId)
			return;

		string key = ASH_HouseManagerComponent.GetIdentity(helperId) + ">" + ASH_HouseManagerComponent.GetIdentity(patientId);
		float now = GetGame().GetWorld().GetWorldTime();
		float cooldown = ASH_ServerSettings.GetFloat("humanityHelpCooldownMinutes", 30) * 60000;
		float last;
		if (s_mLastReward.Find(key, last) && now - last < cooldown)
			return;

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(helperId);
		if (!stats)
			return;

		s_mLastReward.Set(key, now);
		stats.AddHumanity(ASH_ServerSettings.GetInt("humanityHelpReward", 250));
	}
}
