class ASH_WorldUtils
{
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
