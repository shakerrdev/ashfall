class ASH_LayoutTool
{
	static const string DIRECTORY = "$profile:Ashfall/layouts/";

	protected static ref array<IEntity> s_aSpawned = {};
	protected static ref array<vector> s_aPositions = {};
	protected static ref array<vector> s_aAngles = {};
	protected static bool s_bAnchored;
	protected static vector s_vOrigin;
	protected static float s_fYaw;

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
