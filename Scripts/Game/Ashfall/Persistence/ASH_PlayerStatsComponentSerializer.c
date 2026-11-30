class ASH_PlayerStatsComponentSerializer : ScriptedComponentSerializer
{
	override static typename GetTargetType()
	{
		return ASH_PlayerStatsComponent;
	}

	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Cast(component);
		context.WriteValue("version", 1);
		context.WriteValue("humanity", stats.GetHumanity());
		context.WriteValue("lives", stats.GetLives());
		context.WriteValue("zombieKills", stats.GetZombieKills());
		context.WriteValue("murders", stats.GetMurders());
		context.WriteValue("banditKills", stats.GetBanditKills());
		context.WriteValue("minutesAlive", stats.GetMinutesAlive());
		context.WriteValue("bestMinutes", stats.GetBestMinutes());
		return ESerializeResult.OK;
	}

	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Cast(component);

		int version;
		context.ReadValue("version", version);

		int humanity = ASH_PlayerStatsComponent.HUMANITY_START;
		int lives;
		int zombieKills;
		int murders;
		int banditKills;
		float minutesAlive;
		context.ReadValue("humanity", humanity);
		context.ReadValue("lives", lives);
		context.ReadValue("zombieKills", zombieKills);
		context.ReadValue("murders", murders);
		context.ReadValue("banditKills", banditKills);
		context.ReadValue("minutesAlive", minutesAlive);

		stats.RestoreAll(humanity, lives, zombieKills, murders, banditKills, minutesAlive);

		int bestMinutes;
		if (context.ReadValue("bestMinutes", bestMinutes))
			stats.SetBestMinutes(bestMinutes);
		return true;
	}
}
