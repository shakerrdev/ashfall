class ASH_FreeCamera
{
	static const ResourceName CAMERA_PREFAB = "{E240454CB64B9D90}Prefabs/Editor/Camera/ManualCameraDebug.et";

	protected static SCR_ManualCamera s_Camera;

	static bool IsActive()
	{
		return s_Camera != null;
	}

	static bool Toggle()
	{
		if (s_Camera)
		{
			Stop();
			return false;
		}

		return Start();
	}

	static bool StartAt(vector position)
	{
		Stop();
		return Start(position, true);
	}

	static bool Start(vector position = vector.Zero, bool usePosition = false)
	{
		if (s_Camera)
			return true;

		BaseWorld world = GetGame().GetWorld();
		Resource resource = Resource.Load(CAMERA_PREFAB);
		if (!world || !resource || !resource.IsValid())
			return false;

		vector transform[4];
		world.GetCurrentCamera(transform);
		if (usePosition)
			transform[3] = position;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform = transform;

		s_Camera = SCR_ManualCamera.Cast(GetGame().SpawnEntityPrefab(resource, world, params));
		return s_Camera != null;
	}

	static void Stop()
	{
		if (!s_Camera)
			return;

		s_Camera.TrySwitchToControlledEntityCamera();
		delete s_Camera;
	}
}
