class ASH_LayoutTool
{
	static const string DIRECTORY = "$profile:Ashfall/layouts/";

	protected static ref array<IEntity> s_aSpawned = {};
	protected static ref array<vector> s_aPositions = {};
	protected static ref array<vector> s_aAngles = {};
	protected static bool s_bAnchored;
	protected static vector s_vOrigin;
	protected static float s_fYaw;
	protected static IEntity s_Showcase;

	static string Load(IEntity character, string name, bool reanchor)
	{
		string path = DIRECTORY + name + ".txt";
		if (!FileIO.FileExists(path))
			return "No layout file " + path;

		Clear();
		if (reanchor || !s_bAnchored)
		{
			vector transform[4];
			character.GetWorldTransform(transform);
			vector forward = transform[2];
			forward[1] = 0;
			forward.Normalize();
			s_vOrigin = character.GetOrigin();
			s_fYaw = forward.ToYaw();
			s_bAnchored = true;
		}

		vector anchor[4];
		Math3D.AnglesToMatrix(Vector(s_fYaw, 0, 0), anchor);
		anchor[3] = s_vOrigin;

		map<string, string> aliases = new map<string, string>();
		array<string> aliasLines = SCR_FileIOHelper.ReadFileContent(DIRECTORY + "parts.txt", false);
		if (aliasLines)
		{
			foreach (string aliasLine : aliasLines)
			{
				array<string> pair = {};
				aliasLine.Split("|", pair, false);
				if (pair.Count() == 2)
					aliases.Set(pair[0], pair[1]);
			}
		}

		int spawned;
		int failed;
		array<string> lines = SCR_FileIOHelper.ReadFileContent(path, false);
		if (!lines)
			return "Could not read " + path;

		foreach (string line : lines)
		{
			array<string> parts = {};
			line.Split(" ", parts, true);
			if (parts.Count() < 7)
				continue;

			string prefab = parts[0];
			if (aliases.Contains(prefab))
				prefab = aliases.Get(prefab);

			Resource resource = Resource.Load(prefab);
			if (!resource || !resource.IsValid())
			{
				failed++;
				continue;
			}

			vector local = Vector(parts[1].ToFloat(), parts[2].ToFloat(), parts[3].ToFloat());
			vector transform[4];
			Math3D.AnglesToMatrix(Vector(s_fYaw + parts[4].ToFloat(), parts[5].ToFloat(), parts[6].ToFloat()), transform);
			transform[3] = anchor[0] * local[0] + anchor[1] * local[1] + anchor[2] * local[2] + anchor[3];

			EntitySpawnParams params = new EntitySpawnParams();
			params.TransformMode = ETransformMode.WORLD;
			params.Transform = transform;
			IEntity entity = GetGame().SpawnEntityPrefab(resource, GetGame().GetWorld(), params);
			if (!entity)
			{
				failed++;
				continue;
			}

			s_aSpawned.Insert(entity);
			s_aPositions.Insert(transform[3]);
			s_aAngles.Insert(Vector(s_fYaw + parts[4].ToFloat(), parts[5].ToFloat(), parts[6].ToFloat()));
			spawned++;
		}

		Reposition();
		GetGame().GetCallqueue().CallLater(Reposition, 500);
		GetGame().GetCallqueue().CallLater(Reposition, 1500);
		return string.Format("Layout %1: %2 pieces, %3 failed", name, spawned, failed);
	}

	protected static void Reposition()
	{
		foreach (int i, IEntity entity : s_aSpawned)
		{
			if (!entity)
				continue;

			vector transform[4];
			Math3D.AnglesToMatrix(s_aAngles[i], transform);
			transform[3] = s_aPositions[i];
			entity.SetWorldTransform(transform);
			entity.Update();
		}
	}

	static void Anchor(vector origin, float yaw)
	{
		s_vOrigin = origin;
		s_fYaw = yaw;
		s_bAnchored = true;
	}

	static string View(IEntity character, array<string> args)
	{
		if (args.Count() > 1 && args[1] == "off")
		{
			ASH_FreeCamera.Stop();
			return "View off";
		}

		if (!s_bAnchored)
			return "Load a layout first";

		vector eye;
		vector target = Vector(0, 1.2, 0);
		string name = "front";
		if (args.Count() > 1)
			name = args[1];

		switch (name)
		{
			case "front": eye = Vector(0, 2, 12); break;
			case "back": eye = Vector(0, 2, -12); break;
			case "left": eye = Vector(-12, 2, 0); break;
			case "right": eye = Vector(12, 2, 0); break;
			case "corner": eye = Vector(9, 6, 10); break;
			case "top": eye = Vector(0, 18, 3); target = vector.Zero; break;
			case "roof": eye = Vector(5, 5, 5); target = Vector(0, 2.3, 0); break;
			case "door": eye = Vector(0.6, 1.7, 4.2); target = Vector(0, 1.2, 2); break;
			case "gate": eye = Vector(0.8, 1.7, 8); target = Vector(0, 1.1, 4.5); break;
			case "gatein": eye = Vector(-0.8, 1.7, 3.4); target = Vector(0, 1.1, 4.5); break;
			case "inside": eye = Vector(1.8, 1.6, 1.5); target = Vector(-2, 0.8, -1.5); break;
			case "orbit":
			{
				float angle = 0;
				float radius = 9;
				float height = 3;
				if (args.Count() > 2)
					angle = args[2].ToFloat();
				if (args.Count() > 3)
					radius = args[3].ToFloat();
				if (args.Count() > 4)
					height = args[4].ToFloat();

				float radians = angle * Math.DEG2RAD;
				eye = Vector(Math.Sin(radians) * radius, height, Math.Cos(radians) * radius);
				target = Vector(0, 1.3, 0);
				name = "orbit " + angle;
				break;
			}
			default:
				if (args.Count() < 7)
					return "Views: front back left right corner top roof door gate gatein inside off, or x y z tx ty tz";

				eye = Vector(args[1].ToFloat(), args[2].ToFloat(), args[3].ToFloat());
				target = Vector(args[4].ToFloat(), args[5].ToFloat(), args[6].ToFloat());
		}

		vector anchor[4];
		Math3D.AnglesToMatrix(Vector(s_fYaw, 0, 0), anchor);
		anchor[3] = s_vOrigin;
		vector worldEye = anchor[0] * eye[0] + anchor[1] * eye[1] + anchor[2] * eye[2] + anchor[3];
		vector worldTarget = anchor[0] * target[0] + anchor[1] * target[1] + anchor[2] * target[2] + anchor[3];
		if (!ASH_FreeCamera.LookAt(worldEye, worldTarget))
			return "Camera failed";

		return "View " + name;
	}

	static string Showcase(IEntity character, string name, float distance = 12)
	{
		if (!character)
			return "No character";

		name.ToLower();
		ASH_VehicleEntry match;
		foreach (ASH_VehicleEntry entry : ASH_VehicleManagerComponent.GetEntries())
		{
			string entryName = entry.m_sName;
			entryName.ToLower();
			entryName.Replace(" ", "");
			if (entryName.Contains(name))
			{
				match = entry;
				break;
			}
		}

		if (!match)
			return "No vehicle called " + name;

		Resource resource = Resource.Load(match.m_sPrefab);
		if (!resource || !resource.IsValid())
			return "Can't load " + match.m_sPrefab;

		if (s_Showcase)
		{
			CompartmentAccessComponent access = CompartmentAccessComponent.Cast(character.FindComponent(CompartmentAccessComponent));
			if (access && access.IsInCompartment())
			{
				vector exit[4];
				character.GetWorldTransform(exit);
				exit[3] = exit[3] + exit[0] * 2.5;
				access.GetOutVehicle_NoDoor(exit, false, false, true);
				return "Got you out of the vehicle, run showcase again";
			}

			SCR_EntityHelper.DeleteEntityAndChildren(s_Showcase);
		}

		vector transform[4];
		character.GetWorldTransform(transform);
		vector forward = transform[2];
		forward[1] = 0;
		forward.Normalize();
		BaseWorld world = character.GetWorld();
		vector position = character.GetOrigin() + forward * distance;
		position[1] = world.GetSurfaceY(position[0], position[2]);

		s_vOrigin = position;
		s_fYaw = forward.ToYaw() + 90;
		s_bAnchored = true;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		vector spawn[4];
		Math3D.AnglesToMatrix(Vector(s_fYaw, 0, 0), spawn);
		spawn[3] = position + Vector(0, 0.4, 0);
		params.Transform = spawn;
		s_Showcase = GetGame().SpawnEntityPrefab(resource, world, params);
		if (!s_Showcase)
			return "Spawn failed";

		return "Showcase " + match.m_sName;
	}

	static string DumpBones(array<string> names)
	{
		if (!s_Showcase)
			return "No showcase vehicle";

		if (names.IsEmpty())
		{
			FileHandle list = FileIO.OpenFile(ASH_ServerSettings.DIRECTORY + "/bonenames.txt", FileMode.READ);
			if (list)
			{
				string line;
				while (list.ReadLine(line) > 0)
				{
					line.Trim();
					if (!line.IsEmpty())
						names.Insert(line);
				}

				list.Close();
			}
		}

		Animation animation = s_Showcase.GetAnimation();
		if (!animation)
			return "Showcase has no skeleton";

		if (!FileIO.FileExists(ASH_ServerSettings.DIRECTORY))
			FileIO.MakeDirectory(ASH_ServerSettings.DIRECTORY);

		FileHandle file = FileIO.OpenFile(ASH_ServerSettings.DIRECTORY + "/bones.txt", FileMode.WRITE);
		if (!file)
			return "Cannot write bones.txt";

		int found;
		foreach (string name : names)
		{
			int bone = animation.GetBoneIndex(name);
			if (bone == -1)
			{
				file.WriteLine(name + " missing");
				continue;
			}

			vector matrix[4];
			animation.GetBoneMatrix(bone, matrix);
			file.WriteLine(string.Format("%1 %2 %3 %4 %5 %6 %7", name, matrix[3][0], matrix[3][1], matrix[3][2], matrix[0], matrix[1], matrix[2]));
			found++;
		}

		file.Close();
		return string.Format("Bones %1/%2 written", found, names.Count());
	}

	static string Fit(string part)
	{
		if (!s_Showcase)
			return "Spawn a showcase vehicle first";

		ASH_BuggyPlowComponent fittings = ASH_BuggyPlowComponent.FindFor(s_Showcase);
		if (!fittings)
			return "Showcase takes no plows";

		part.ToLower();
		switch (part)
		{
			case "ram":
				fittings.SetPlow_S(ASH_EPlowType.RAM);
				break;
			case "dozer":
				fittings.SetPlow_S(ASH_EPlowType.DOZER);
				break;
			case "none":
				fittings.SetPlow_S(ASH_EPlowType.NONE);
				fittings.SetPlates_S(false);
				break;
			case "plates":
				fittings.SetPlates_S(!fittings.HasPlates());
				break;
			default:
				return "Use ram, dozer, plates or none";
		}

		return "Fitted " + part;
	}

	static string Seat(IEntity character, int index)
	{
		if (!character)
			return "No character";

		if (!s_Showcase)
			return "No showcase vehicle";

		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(s_Showcase.FindComponent(BaseCompartmentManagerComponent));
		if (!manager)
			return "Showcase has no seats";

		array<BaseCompartmentSlot> slots = {};
		manager.GetCompartments(slots);
		if (index < 0 || index >= slots.Count())
			return string.Format("Seat %1 of %2 does not exist", index, slots.Count());

		CompartmentAccessComponent access = CompartmentAccessComponent.Cast(character.FindComponent(CompartmentAccessComponent));
		if (!access)
			return "Character cannot use seats";

		if (!access.GetInVehicle(s_Showcase, slots[index], true, -1, ECloseDoorAfterActions.INVALID, false))
			return "Could not get in";

		return string.Format("Seat %1 of %2 (%3)", index, slots.Count(), typename.EnumToString(ECompartmentType, slots[index].GetType()));
	}

	static void Clear()
	{
		foreach (IEntity entity : s_aSpawned)
		{
			if (entity)
				SCR_EntityHelper.DeleteEntityAndChildren(entity);
		}

		s_aSpawned.Clear();
		s_aPositions.Clear();
		s_aAngles.Clear();
	}
}
