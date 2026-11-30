class ASH_ServerSettings
{
	static const string DIRECTORY = "$profile:Ashfall";
	static const string FILE = "$profile:Ashfall/settings.json";
	protected static const int VERSION = 2;

	protected static bool s_bLoaded;
	protected static ref array<string> s_aKeys = {};
	protected static ref map<string, string> s_mRaw = new map<string, string>();

	static float GetFloat(string key, float defaultValue)
	{
		string raw = Read(key, FormatNumber(defaultValue));
		if (raw.IsEmpty())
			return defaultValue;

		if (raw == "true")
			return 1;

		if (raw == "false")
			return 0;

		return raw.ToFloat();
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

	static string GetString(string key, string defaultValue)
	{
		string raw = Read(key, Quote(defaultValue));
		if (raw.Length() >= 2 && raw.Get(0) == "\"")
			return Unquote(raw);

		return raw;
	}

	protected static string Read(string key, string defaultRaw)
	{
		Load();

		string raw;
		if (s_mRaw.Find(key, raw))
			return raw;

		s_aKeys.Insert(key);
		s_mRaw.Set(key, defaultRaw);
		ScheduleSave();
		return defaultRaw;
	}

	protected static void Load()
	{
		if (s_bLoaded)
			return;

		s_bLoaded = true;
		if (!FileIO.FileExists(FILE))
		{
			Put("settingsVersion", VERSION.ToString());
			return;
		}

		array<string> lines = SCR_FileIOHelper.ReadFileContent(FILE, false);
		if (!lines)
		{
			Print("[Ashfall] could not read " + FILE + ", using defaults", LogLevel.WARNING);
			return;
		}

		foreach (string line : lines)
		{
			ParseLine(line);
		}

		Migrate();
		Print("[Ashfall] loaded server settings from " + FILE, LogLevel.NORMAL);
	}

	protected static void Migrate()
	{
		string version;
		s_mRaw.Find("settingsVersion", version);
		if (version.ToInt() >= VERSION)
			return;

		if (s_mRaw.Contains("zombiesEnabled"))
			s_mRaw.Set("zombiesEnabled", "0");

		Put("settingsVersion", VERSION.ToString());
		ScheduleSave();
		Print("[Ashfall] updated settings.json to version " + VERSION + " (zombies are now off by default)", LogLevel.NORMAL);
	}

	protected static void Put(string key, string raw)
	{
		if (!s_aKeys.Contains(key))
			s_aKeys.Insert(key);

		s_mRaw.Set(key, raw);
	}

	protected static void ParseLine(string line)
	{
		line.TrimInPlace();
		if (line.IsEmpty() || line.Get(0) != "\"")
			return;

		int keyEnd = line.IndexOfFrom(1, "\"");
		if (keyEnd < 1)
			return;

		string key = line.Substring(1, keyEnd - 1);
		int colon = line.IndexOfFrom(keyEnd, ":");
		if (colon < 0)
			return;

		string raw = line.Substring(colon + 1, line.Length() - colon - 1);
		raw.TrimInPlace();
		if (raw.EndsWith(","))
			raw = raw.Substring(0, raw.Length() - 1);

		raw.TrimInPlace();
		Put(key, raw);
	}

	protected static void ScheduleSave()
	{
		if (!GetGame() || !Replication.IsServer())
			return;

		GetGame().GetCallqueue().Remove(Save);
		GetGame().GetCallqueue().CallLater(Save, 3000, false);
	}

	protected static void Save()
	{
		if (!Replication.IsServer())
			return;

		if (!FileIO.FileExists(DIRECTORY))
			FileIO.MakeDirectory(DIRECTORY);

		array<string> lines = {"{"};
		foreach (int i, string key : s_aKeys)
		{
			string line = string.Format(" %1: %2", Quote(key), s_mRaw.Get(key));
			if (i < s_aKeys.Count() - 1)
				line += ",";

			lines.Insert(line);
		}

		lines.Insert("}");
		if (!SCR_FileIOHelper.WriteFileContent(FILE, lines))
			Print("[Ashfall] could not write " + FILE, LogLevel.WARNING);
	}

	protected static string FormatNumber(float value)
	{
		int whole = Math.Round(value);
		if (value == whole)
			return whole.ToString();

		return value.ToString();
	}

	protected static string Quote(string text)
	{
		string escaped = text;
		escaped.Replace("\\", "\\\\");
		escaped.Replace("\"", "\\\"");
		return "\"" + escaped + "\"";
	}

	protected static string Unquote(string raw)
	{
		string text = raw.Substring(1, raw.Length() - 2);
		text.Replace("\\\"", "\"");
		text.Replace("\\\\", "\\");
		return text;
	}
}
