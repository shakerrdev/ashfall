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

	static ASH_LegacySettings Settings()
	{
		if (s_Settings)
			return s_Settings;

		Resource config = Resource.Load("{D4E77810807F3EF1}Configs/Ashfall/Legacy.conf");
		if (config && config.IsValid())
			s_Settings = ASH_LegacySettings.Cast(BaseContainerTools.CreateInstanceFromContainer(config.GetResource().ToBaseContainer()));

		if (!s_Settings)
		{
			Print("[Legacy] Settings missing, using native controls", LogLevel.ERROR);
			s_Settings = new ASH_LegacySettings();
		}
		if (!s_Settings.Enabled)
			return s_Settings;

		s_Settings.Scale = Math.Clamp(s_Settings.Scale, 0.7, 1.15);
		s_Settings.Timeout = Math.Clamp(s_Settings.Timeout, 1, 60);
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
