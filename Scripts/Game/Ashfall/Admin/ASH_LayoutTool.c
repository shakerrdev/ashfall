class ASH_LayoutTool
{
	static const string DIRECTORY = "$profile:Ashfall/layouts/";

	protected static ref array<IEntity> s_aSpawned = {};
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
			s_vOrigin = character.GetOrigin() + forward * 12;
			s_vOrigin[1] = character.GetWorld().GetSurfaceY(s_vOrigin[0], s_vOrigin[2]);
			s_fYaw = forward.ToYaw() + 180;
			s_bAnchored = true;
		}

		vector anchor[4];
		Math3D.AnglesToMatrix(Vector(s_fYaw, 0, 0), anchor);
		anchor[3] = s_vOrigin;

		int spawned;
		int failed;
		array<string> lines = SCR_FileIOHelper.ReadFileContent(path, false);
		if (!lines)
			return "Could not read " + path;

		foreach (string line : lines)
		{
			array<string> parts = {};
			line.Split("|", parts, false);
			if (parts.Count() < 7)
				continue;

			Resource resource = Resource.Load(parts[0]);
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
			spawned++;
		}

		return string.Format("Layout %1: %2 pieces, %3 failed", name, spawned, failed);
	}

	static void Clear()
	{
		foreach (IEntity entity : s_aSpawned)
		{
			if (entity)
				SCR_EntityHelper.DeleteEntityAndChildren(entity);
		}

		s_aSpawned.Clear();
	}
}
