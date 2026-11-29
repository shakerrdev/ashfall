class ASH_ServerSettings
{
	static const string DIRECTORY = "$profile:Ashfall";
	static const string FILE = "$profile:Ashfall/settings.json";

	protected static ref JsonLoadContext s_Loaded;
	protected static bool s_bLoadAttempted;
	protected static ref map<string, float> s_mValues = new map<string, float>();
	protected static ref array<string> s_aKeys = {};
	protected static ref map<string, string> s_mStrings = new map<string, string>();
	protected static ref array<string> s_aStringKeys = {};

	static float GetFloat(string key, float defaultValue)
	{
		Load();

		float value = defaultValue;
		if (s_Loaded)
			s_Loaded.ReadValue(key, value);

		if (!s_aKeys.Contains(key))
		{
			s_aKeys.Insert(key);
			ScheduleSave();
		}

		s_mValues.Set(key, value);
		return value;
	}

	static string GetString(string key, string defaultValue)
	{
		Load();

		string value = defaultValue;
		if (s_Loaded)
			s_Loaded.ReadValue(key, value);

		if (!s_aStringKeys.Contains(key))
		{
			s_aStringKeys.Insert(key);
			ScheduleSave();
		}

		s_mStrings.Set(key, value);
		return value;
	}

	static int GetInt(string key, int defaultValue)
	{
		return Math.Round(GetFloat(key, defaultValue));
	}

	static bool GetBool(string key, bool defaultValue)
	{
		float fallback = 0;
		if (defaultValue)
			fallback = 1;

		return GetFloat(key, fallback) != 0;
	}

	protected static void Load()
	{
		if (s_bLoadAttempted)
			return;

		s_bLoadAttempted = true;
		if (!FileIO.FileExists(FILE))
			return;

		JsonLoadContext context = new JsonLoadContext(false);
		if (!context.LoadFromFile(FILE))
		{
			Print("[Ashfall] could not read " + FILE + ", using defaults", LogLevel.WARNING);
			return;
		}

		s_Loaded = context;
		Print("[Ashfall] loaded server settings from " + FILE, LogLevel.NORMAL);
	}

	protected static void ScheduleSave()
	{
		GetGame().GetCallqueue().Remove(Save);
		GetGame().GetCallqueue().CallLater(Save, 3000, false);
	}

	protected static void Save()
	{
		if (!Replication.IsServer())
			return;

		if (!FileIO.FileExists(DIRECTORY))
			FileIO.MakeDirectory(DIRECTORY);

		PrettyJsonSaveContext context = new PrettyJsonSaveContext();
		foreach (string key : s_aKeys)
		{
			context.WriteValue(key, s_mValues.Get(key));
		}

		foreach (string stringKey : s_aStringKeys)
		{
			context.WriteValue(stringKey, s_mStrings.Get(stringKey));
		}

		if (!context.SaveToFile(FILE))
			Print("[Ashfall] could not write " + FILE, LogLevel.WARNING);
	}
}
