class ASH_HousePlacement
{
	static const string INPUT_CONTEXT = "ASH_BuildContext";
	static const string PLACE_ACTION = "ASH_BuildPlace";
	static const string CANCEL_ACTION = "ASH_BuildCancel";
	static const string ROTATE_ACTION = "ASH_BuildRotate";

	protected static const ResourceName CAN_BUILD_MATERIAL = "{56EBF5038622AC95}Assets/Conflict/CanBuild.emat";
	protected static const ResourceName CANNOT_BUILD_MATERIAL = "{14A9DCEA57D1C381}Assets/Conflict/CannotBuild.emat";
	protected static const float MAX_DISTANCE = 30;
	protected static const float ROTATE_STEP = 15;
	protected static const float CHECK_INTERVAL_MS = 250;

	protected static ref ASH_HousePlacement s_Instance;

	protected ResourceName m_sKit;
	protected ResourceName m_sHouse;
	protected ResourceName m_sAdminPrefab;
	protected float m_fClearRadius;
	protected IEntity m_Preview;
	protected vector m_vPosition;
	protected float m_fYaw;
	protected float m_fYawOffset;
	protected vector m_vCheckedPosition;
	protected float m_fCheckedYaw;
	protected float m_fNextCheck;
	protected string m_sProblem;
	protected bool m_bChecked;
	protected string m_sShownProblem;
	protected bool m_bHintShown;
	protected bool m_bFinished;

	static bool IsActive()
	{
		return s_Instance != null;
	}

	static void Start(ResourceName kit, ResourceName house, float clearRadius)
	{
		Stop();
		if (house.IsEmpty() || !SCR_PlayerController.GetLocalControlledEntity())
			return;

		ASH_HousePlacement placement = new ASH_HousePlacement();
		if (!placement.Begin(kit, house, clearRadius))
			return;

		s_Instance = placement;
	}

	static void StartAdmin(ResourceName house, ResourceName preview, float clearRadius)
	{
		Start(string.Empty, preview, clearRadius);
		if (s_Instance)
			s_Instance.m_sAdminPrefab = house;
	}

	static void Stop()
	{
		if (!s_Instance)
			return;

		s_Instance.End();
		s_Instance = null;
	}

	protected bool Begin(ResourceName kit, ResourceName house, float clearRadius)
	{
		Resource resource = Resource.Load(house);
		if (!resource || !resource.IsValid())
			return false;

		m_sKit = kit;
		m_sHouse = house;
		m_fClearRadius = clearRadius;

		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		m_Preview = SCR_PrefabPreviewEntity.SpawnPreviewFromPrefab(resource, "SCR_PrefabPreviewEntity", GetGame().GetWorld(), params, CAN_BUILD_MATERIAL);
		if (!m_Preview)
			return false;

		InputManager input = GetGame().GetInputManager();
		input.AddActionListener(PLACE_ACTION, EActionTrigger.DOWN, OnPlace);
		input.AddActionListener(CANCEL_ACTION, EActionTrigger.DOWN, OnCancel);
		input.AddActionListener(ROTATE_ACTION, EActionTrigger.VALUE, OnRotate);
		GetGame().GetCallqueue().CallLater(Tick, 0, true);
		return true;
	}

	protected void End()
	{
		GetGame().GetCallqueue().Remove(Tick);
		InputManager input = GetGame().GetInputManager();
		input.RemoveActionListener(PLACE_ACTION, EActionTrigger.DOWN, OnPlace);
		input.RemoveActionListener(CANCEL_ACTION, EActionTrigger.DOWN, OnCancel);
		input.RemoveActionListener(ROTATE_ACTION, EActionTrigger.VALUE, OnRotate);

		if (m_Preview)
			SCR_EntityHelper.DeleteEntityAndChildren(m_Preview);

		if (m_bHintShown)
			SCR_HintManagerComponent.ClearLatestHint();
	}

	protected void Tick()
	{
		IEntity character = SCR_PlayerController.GetLocalControlledEntity();
		ChimeraCharacter chimera = ChimeraCharacter.Cast(character);
		if (!chimera || chimera.GetCharacterController().GetLifeState() == ECharacterLifeState.DEAD || chimera.IsInVehicle() || !m_Preview)
		{
			Finish();
			return;
		}

		GetGame().GetInputManager().ActivateContext(INPUT_CONTEXT);
		UpdatePlacement(character);

		vector transform[4];
		Math3D.AnglesToMatrix(Vector(m_fYaw, 0, 0), transform);
		transform[3] = m_vPosition;
		m_Preview.SetWorldTransform(transform);
		m_Preview.Update();

		float now = GetGame().GetWorld().GetWorldTime();
		bool moved = vector.Distance(m_vPosition, m_vCheckedPosition) > 0.4 || Math.AbsFloat(m_fYaw - m_fCheckedYaw) > 1;
		if (!m_bChecked || (moved && now >= m_fNextCheck))
			Check(now);
	}

	protected void UpdatePlacement(IEntity character)
	{
		BaseWorld world = character.GetWorld();
		vector camera[4];
		world.GetCurrentCamera(camera);

		vector look = camera[2];
		look[1] = 0;
		if (look.LengthSq() < 0.001)
			look = Vector(0, 0, 1);

		look.Normalize();

		float distance = MAX_DISTANCE;
		TraceParam trace = new TraceParam();
		trace.Start = camera[3];
		trace.End = camera[3] + camera[2] * (MAX_DISTANCE + 10);
		trace.Flags = TraceFlags.WORLD;
		float hit = world.TraceMove(trace, null);
		if (hit < 1)
		{
			vector point = trace.Start + (trace.End - trace.Start) * hit;
			point[1] = 0;
			vector origin = character.GetOrigin();
			origin[1] = 0;
			distance = vector.Distance(point, origin);
		}

		distance = Math.Clamp(distance, m_fClearRadius + 1, MAX_DISTANCE);
		vector position = character.GetOrigin() + look * distance;
		position[1] = world.GetSurfaceY(position[0], position[2]);
		m_vPosition = position;
		m_fYaw = look.ToYaw() + 180 + m_fYawOffset;
	}

	protected void Check(float now)
	{
		m_bChecked = true;
		m_vCheckedPosition = m_vPosition;
		m_fCheckedYaw = m_fYaw;
		m_fNextCheck = now + CHECK_INTERVAL_MS;
		m_sProblem = ASH_HouseManagerComponent.CheckSite(GetGame().GetWorld(), m_vPosition, m_fClearRadius);

		if (m_sProblem.IsEmpty())
			SCR_Global.SetMaterial(m_Preview, CAN_BUILD_MATERIAL);
		else
			SCR_Global.SetMaterial(m_Preview, CANNOT_BUILD_MATERIAL);

		if (m_bHintShown && m_sProblem == m_sShownProblem)
			return;

		m_sShownProblem = m_sProblem;
		m_bHintShown = true;
		string text = "Look where the house should go. Mouse wheel rotates it, left click builds it, right click cancels.";
		if (!m_sProblem.IsEmpty() && !m_sAdminPrefab.IsEmpty())
			text = m_sProblem + " Admin placement builds it anyway.\n\n" + text;
		else if (!m_sProblem.IsEmpty())
			text = m_sProblem + "\n\n" + text;

		SCR_HintManagerComponent.ShowCustomHint(text, "Place house", 600, true);
	}

	protected void OnPlace()
	{
		if (m_bFinished)
			return;

		if (!m_bChecked || vector.Distance(m_vPosition, m_vCheckedPosition) > 0.4)
			Check(GetGame().GetWorld().GetWorldTime());

		if (!m_sAdminPrefab.IsEmpty())
		{
			ASH_AdminComponent admin = ASH_AdminComponent.GetLocal();
			if (admin)
				admin.Request(ASH_EAdminAction.HOUSE_PLACE, SCR_PlayerController.GetLocalPlayerId(), m_fYaw, 0, string.Format("%1|%2|%3|%4", m_sAdminPrefab, m_vPosition[0], m_vPosition[1], m_vPosition[2]));

			Finish();
			return;
		}

		if (!m_sProblem.IsEmpty())
			return;

		ASH_PlayerRequestsComponent requests = ASH_PlayerRequestsComponent.GetLocal();
		if (requests)
			requests.RequestPlaceHouse(m_sKit, m_vPosition, m_fYaw);

		Finish();
	}

	protected void OnCancel()
	{
		Finish();
	}

	protected void Finish()
	{
		m_bFinished = true;
		GetGame().GetCallqueue().Remove(Tick);
		GetGame().GetCallqueue().CallLater(StopIfCurrent, 0, false, this);
	}

	protected static void StopIfCurrent(ASH_HousePlacement placement)
	{
		if (s_Instance == placement)
			Stop();
	}

	protected void OnRotate(float value)
	{
		if (value == 0)
			return;

		if (value > 0)
			m_fYawOffset += ROTATE_STEP;
		else
			m_fYawOffset -= ROTATE_STEP;

		if (m_fYawOffset >= 360)
			m_fYawOffset -= 360;
		else if (m_fYawOffset < 0)
			m_fYawOffset += 360;
	}
}
