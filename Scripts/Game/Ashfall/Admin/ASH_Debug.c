class ASH_Debug
{
	protected static bool s_bEnabled;

	static bool IsEnabled()
	{
		return s_bEnabled;
	}

	static bool Toggle()
	{
		s_bEnabled = !s_bEnabled;
		return s_bEnabled;
	}
}
