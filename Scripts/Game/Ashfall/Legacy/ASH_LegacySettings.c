[BaseContainerProps()]
class ASH_LegacySettings
{
	[Attribute("0")] bool Enabled;
	[Attribute("1")] bool Interaction;
	[Attribute("1")] bool Gear;
	[Attribute("1")] bool EnforceSlots;
	[Attribute("0")] bool OpenCargoPacks;
	[Attribute("5")] float Timeout;
	[Attribute("1")] float Scale;
	[Attribute("12")] int Upper;
	[Attribute("8")] int Lower;
	[Attribute("12")] int Belt;
	[Attribute("60")] int VehicleSlots;
	[Attribute("4")] int VehicleWeapons;
	[Attribute("2")] int VehiclePacks;
	[Attribute()] ref array<string> VehicleOverrides;
}

[BaseContainerProps()]
class ASH_LegacyCatalog
{
	[Attribute()] ref array<string> Profiles;
	[Attribute()] ref array<string> Items;
}

class ASH_LegacyRule
{
	string Kind;
	string Profile;
	string Label;
	int Cost;

	bool Weapon()
	{
		return Kind == "primary" || Kind == "sidearm";
	}
}

class ASH_LegacyCapacity
{
	int Cells;
	int Weapons;
	int Packs;

	void ASH_LegacyCapacity(int cells, int weapons, int packs)
	{
		Cells = cells;
		Weapons = weapons;
		Packs = packs;
	}
}

// Runtime indexes are built once from the same packaged resources on server and clients.
class ASH_Legacy
{
	protected static ref ASH_LegacySettings s_Settings;
	protected static ref map<string, ref ASH_LegacyRule> s_Items = new map<string, ref ASH_LegacyRule>();
	protected static ref map<string, ref ASH_LegacyCapacity> s_Limits = new map<string, ref ASH_LegacyCapacity>();

	protected static void IndexProfiles(array<string> lines)
	{
		if (!lines)
			return;

		foreach (string line : lines)
		{
			array<string> fields = {};
			line.Split("|", fields, false);
			if (fields.Count() == 4)
				s_Limits.Set(fields[0], new ASH_LegacyCapacity(fields[1].ToInt(), fields[2].ToInt(), fields[3].ToInt()));
		}
	}

	protected static ASH_PlayerRequestsComponent s_PolicyOwner;
	protected static bool s_Ready;

	// Engine caches override flags on component creation. Clients may receive the
	// controller after a remote character's storages have already initialized.
	static bool RegisterChecks()
	{
		return Slots() || (!Replication.IsServer() && !s_Ready);
	}

	// Gear and native slot enforcement share access policy even when enabled separately.
	static bool GuardStorage()
	{
		return Settings().Enabled && (s_Settings.Gear || s_Settings.EnforceSlots);
	}

	static bool RegisterAccess()
	{
		return GuardStorage() || (!Replication.IsServer() && !s_Ready);
	}

	static ASH_LegacySettings Settings()
	{
		if (s_Settings && (s_Ready || !GetGame().InPlayMode()))
			return s_Settings;
		if (s_Settings && !Replication.IsServer())
		{
			ASH_PlayerRequestsComponent owner = ASH_PlayerRequestsComponent.GetLocal();
			if (!owner || owner.ASH_Policy().IsEmpty())
				return s_Settings;
			Apply(owner);
			return s_Settings;
		}

		Resource config = Resource.Load("{D4E77810807F3EF1}Configs/Ashfall/Legacy.conf");
		if (config && config.IsValid())
			s_Settings = ASH_LegacySettings.Cast(BaseContainerTools.CreateInstanceFromContainer(config.GetResource().ToBaseContainer()));

		if (!s_Settings)
		{
			Print("[Legacy] Settings missing, using native controls", LogLevel.ERROR);
			s_Settings = new ASH_LegacySettings();
		}
		if (Replication.IsServer() && GetGame().InPlayMode())
		{
			s_Settings.Enabled = ASH_ServerSettings.GetBool("legacyEnabled", s_Settings.Enabled);
			s_Settings.Interaction = ASH_ServerSettings.GetBool("legacyInteraction", s_Settings.Interaction);
			s_Settings.Gear = ASH_ServerSettings.GetBool("legacyGear", s_Settings.Gear);
			s_Settings.EnforceSlots = ASH_ServerSettings.GetBool("legacyEnforceSlots", s_Settings.EnforceSlots);
			s_Settings.OpenCargoPacks = ASH_ServerSettings.GetBool("legacyOpenCargoPacks", s_Settings.OpenCargoPacks);
			s_Settings.Scale = ASH_ServerSettings.GetFloat("legacyScale", s_Settings.Scale);
			s_Settings.Timeout = ASH_ServerSettings.GetFloat("legacyTimeout", s_Settings.Timeout);
			s_Settings.Upper = Math.Clamp(ASH_ServerSettings.GetInt("legacyUpper", s_Settings.Upper), 0, 128);
			s_Settings.Lower = Math.Clamp(ASH_ServerSettings.GetInt("legacyLower", s_Settings.Lower), 0, 128);
			s_Settings.Belt = Math.Clamp(ASH_ServerSettings.GetInt("legacyBelt", s_Settings.Belt), 0, 128);
			s_Settings.VehicleSlots = Math.Max(0, ASH_ServerSettings.GetInt("legacyVehicleSlots", s_Settings.VehicleSlots));
			s_Settings.VehicleWeapons = Math.Max(0, ASH_ServerSettings.GetInt("legacyVehicleWeapons", s_Settings.VehicleWeapons));
			s_Settings.VehiclePacks = Math.Max(0, ASH_ServerSettings.GetInt("legacyVehiclePacks", s_Settings.VehiclePacks));
			s_Ready = true;
		}
		else
			s_Settings.Enabled = false;

		s_Settings.Scale = Math.Clamp(s_Settings.Scale, 0.7, 1.15);
		s_Settings.Timeout = Math.Clamp(s_Settings.Timeout, 1, 60);
		if (!s_Settings.Enabled && s_Ready)
			return s_Settings;
		IndexProfiles(s_Settings.VehicleOverrides);
		Resource data = Resource.Load("{D4E77810807F3EF2}Configs/Ashfall/LegacyCatalog.conf");
		ASH_LegacyCatalog catalog;
		if (data && data.IsValid())
			catalog = ASH_LegacyCatalog.Cast(BaseContainerTools.CreateInstanceFromContainer(data.GetResource().ToBaseContainer()));
		if (!catalog || !catalog.Items)
		{
			Print("[Legacy] Catalog missing, managed admissions blocked", LogLevel.ERROR);
			return s_Settings;
		}

		IndexProfiles(catalog.Profiles);
		foreach (string line : catalog.Items)
		{
			array<string> fields = {};
			line.Split("|", fields, false);
			if (fields.Count() != 5 || fields[2].ToInt() < 1)
			{
				Print("[Legacy] Invalid catalog entry " + line, LogLevel.ERROR);
				continue;
			}

			ASH_LegacyRule rule = new ASH_LegacyRule();
			rule.Kind = fields[1];
			rule.Cost = fields[2].ToInt();
			rule.Profile = fields[3];
			rule.Label = fields[4];
			s_Items.Set(fields[0], rule);
		}
		Print(string.Format("[Legacy] v1, %1 rules, wheel %2, Gear %3, slots %4", s_Items.Count(), s_Settings.Interaction, s_Settings.Gear, s_Settings.EnforceSlots));
		return s_Settings;
	}

	static string Policy()
	{
		ASH_LegacySettings cfg = Settings();
		int flags = 0;
		if (cfg.Enabled)
			flags += 1;
		if (cfg.Interaction)
			flags += 2;
		if (cfg.Gear)
			flags += 4;
		if (cfg.EnforceSlots)
			flags += 8;
		if (cfg.OpenCargoPacks)
			flags += 16;
		return string.Format("1|%1|%2|%3|%4|%5|%6", flags, cfg.Scale, cfg.Timeout, cfg.Upper, cfg.Lower, cfg.Belt) + string.Format("|%1|%2|%3", cfg.VehicleSlots, cfg.VehicleWeapons, cfg.VehiclePacks);
	}

	static void Apply(ASH_PlayerRequestsComponent owner)
	{
		if (Replication.IsServer() || !owner || owner != ASH_PlayerRequestsComponent.GetLocal())
			return;
		if (!s_Settings)
			Settings();
		array<string> fields = {};
		owner.ASH_Policy().Split("|", fields, false);
		if (fields.Count() != 10 || fields[0] != "1")
			return;
		int flags = fields[1].ToInt();
		s_Settings.Enabled = (flags & 1) != 0;
		s_Settings.Interaction = (flags & 2) != 0;
		s_Settings.Gear = (flags & 4) != 0;
		s_Settings.EnforceSlots = (flags & 8) != 0;
		s_Settings.OpenCargoPacks = (flags & 16) != 0;
		s_Settings.Scale = fields[2].ToFloat();
		s_Settings.Timeout = fields[3].ToFloat();
		s_Settings.Upper = fields[4].ToInt();
		s_Settings.Lower = fields[5].ToInt();
		s_Settings.Belt = fields[6].ToInt();
		s_Settings.VehicleSlots = fields[7].ToInt();
		s_Settings.VehicleWeapons = fields[8].ToInt();
		s_Settings.VehiclePacks = fields[9].ToInt();
		s_PolicyOwner = owner;
		s_Ready = true;
	}

	static void Clear(ASH_PlayerRequestsComponent owner)
	{
		if (!Replication.IsServer() && s_PolicyOwner == owner && s_Settings)
		{
			s_Settings.Enabled = false;
			s_PolicyOwner = null;
			s_Ready = false;
		}
	}

	static bool Slots()
	{
		return Settings().Enabled && s_Settings.EnforceSlots;
	}

	static bool Gear()
	{
		return Settings().Enabled && s_Settings.Gear;
	}

	static bool Wheel()
	{
		return Settings().Enabled && s_Settings.Interaction;
	}

	static string Key(ResourceName prefab)
	{
		if (prefab.Length() < 18)
			return "";
		return prefab.Substring(1, 16);
	}

	static ResourceName Prefab(IEntity item)
	{
		if (item && item.GetPrefabData())
			return item.GetPrefabData().GetPrefabName();
		return "";
	}

	static ASH_LegacyRule Rule(ResourceName prefab)
	{
		Settings();
		return s_Items.Get(Key(prefab));
	}

	static ASH_LegacyRule Item(IEntity item)
	{
		return Rule(Prefab(item));
	}

	static ASH_LegacyCapacity Profile(string name)
	{
		Settings();
		return s_Limits.Get(name);
	}

	static BaseInventoryStorageComponent Parent(IEntity item)
	{
		if (!item)
			return null;
		InventoryItemComponent component = InventoryItemComponent.Cast(item.FindComponent(InventoryItemComponent));
		if (component && component.GetParentSlot())
			return component.GetParentSlot().GetStorage();
		return null;
	}
}
