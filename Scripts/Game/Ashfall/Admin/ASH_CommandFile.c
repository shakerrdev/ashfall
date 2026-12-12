class ASH_CommandFile
{
	static const string PATH = "$profile:Ashfall/cmd.txt";
	static const int POLL_MS = 500;

	protected static ref ASH_AdminCommand s_Command;

	static void Start()
	{
		if (s_Command || !Replication.IsServer())
			return;

		s_Command = new ASH_AdminCommand();
		GetGame().GetCallqueue().CallLater(Poll, POLL_MS, true);
	}

	static void Stop()
	{
		if (!s_Command)
			return;

		GetGame().GetCallqueue().Remove(Poll);
		s_Command = null;
	}

	protected static void Poll()
	{
		if (!FileIO.FileExists(PATH))
			return;

		array<string> lines = SCR_FileIOHelper.ReadFileContent(PATH, false);
		FileIO.DeleteFile(PATH);

		int issuerId = FirstPlayerId();
		foreach (string line : lines)
		{
			line.TrimInPlace();
			if (line.IsEmpty())
				continue;

			array<string> argv = {};
			line.Split(" ", argv, true);
			s_Command.Run(argv, issuerId);
		}
	}

	protected static int FirstPlayerId()
	{
		array<int> ids = {};
		GetGame().GetPlayerManager().GetPlayers(ids);
		if (ids.IsEmpty())
			return 0;

		return ids[0];
	}
}
