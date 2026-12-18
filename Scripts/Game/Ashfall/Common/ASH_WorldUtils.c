class ASH_WorldUtils
{
	static string FindBlocker(BaseWorld world, vector position, float half, float step)
	{
		for (float dx = -half; dx <= half; dx += step)
		{
			for (float dz = -half; dz <= half; dz += step)
			{
				float x = position[0] + dx;
				float z = position[2] + dz;
				float ground = world.GetSurfaceY(x, z);

				TraceParam trace = new TraceParam();
				trace.Start = Vector(x, ground + 8, z);
				trace.End = Vector(x, ground + 0.4, z);
				trace.Flags = TraceFlags.ENTS;
				trace.LayerMask = EPhysicsLayerPresets.Projectile;
				if (world.TraceMove(trace, null) >= 1 || !trace.TraceEnt)
					continue;

				IEntity hit = trace.TraceEnt;
				if (ChimeraCharacter.Cast(hit.GetRootParent()))
					continue;

				// A finished house also has an inventory component for its storage.
				if (hit.FindComponent(InventoryItemComponent) && !hit.FindComponent(ASH_HouseStorageComponent))
					continue;

				return DescribeEntity(hit);
			}
		}

		return string.Empty;
	}

	static string DescribeEntity(IEntity entity)
	{
		EntityPrefabData data = entity.GetRootParent().GetPrefabData();
		if (!data)
			return entity.ClassName();

		string name = FilePath.StripExtension(FilePath.StripPath(data.GetPrefabName()));
		if (name.IsEmpty())
			return entity.ClassName();

		return name;
	}

	static array<vector> GetPlayerPositions()
	{
		array<vector> positions = {};
		array<int> playerIds = {};
		PlayerManager playerManager = GetGame().GetPlayerManager();
		playerManager.GetPlayers(playerIds);

		foreach (int playerId : playerIds)
		{
			IEntity character = playerManager.GetPlayerControlledEntity(playerId);
			if (character)
				positions.Insert(character.GetOrigin());
		}

		return positions;
	}

	static bool IsNearAnyPlayer(vector position, array<vector> players, float distance)
	{
		float distanceSq = distance * distance;
		foreach (vector player : players)
		{
			if (vector.DistanceSqXZ(position, player) < distanceSq)
				return true;
		}

		return false;
	}

	static IEntity SpawnPrefab(ResourceName prefab, vector position, float yaw = 0)
	{
		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return null;

		vector transform[4];
		Math3D.AnglesToMatrix(Vector(yaw, 0, 0), transform);
		transform[3] = position;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform = transform;
		return GetGame().SpawnEntityPrefab(resource, GetGame().GetWorld(), params);
	}

	static void GetMapCircle(out vector center, out float radius)
	{
		vector mins, maxs;
		GetGame().GetWorld().GetBoundBox(mins, maxs);
		center = (mins + maxs) * 0.5;
		radius = Math.Max(maxs[0] - mins[0], maxs[2] - mins[2]) * 0.75;
	}
}
