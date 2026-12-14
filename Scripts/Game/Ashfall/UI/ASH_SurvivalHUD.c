class ASH_SurvivalHUD : SCR_InfoDisplayExtended
{
	static bool s_bShowMonitor;

	protected static const float PANEL_WIDTH = 220;
	protected static const float PANEL_HEIGHT = 170;
	protected static const float MONITOR_HEIGHT = 120;

	protected ref Color m_ColorGood = Color.FromSRGBA(230, 230, 230, 255);
	protected ref Color m_ColorWarn = Color.FromSRGBA(242, 193, 78, 255);
	protected ref Color m_ColorBad = Color.FromSRGBA(224, 83, 61, 255);
	protected ref Color m_ColorCold = Color.FromSRGBA(127, 184, 240, 255);

	protected ASH_SurvivalComponent m_Survival;
	protected RichTextWidget m_wBlood;
	protected RichTextWidget m_wFood;
	protected RichTextWidget m_wWater;
	protected RichTextWidget m_wTemperature;
	protected RichTextWidget m_wStatus;
	protected RichTextWidget m_wMonitor;
	protected Widget m_wMonitorRow;
	protected Widget m_wPanel;
	protected bool m_bMonitorShown;
	protected float m_fBlinkTimer;

	override void DisplayStartDraw(IEntity owner)
	{
		m_wBlood = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Blood"));
		m_wFood = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Food"));
		m_wWater = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Water"));
		m_wTemperature = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Temperature"));
		m_wStatus = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Status"));
		m_wMonitor = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Monitor"));
		m_wMonitorRow = m_wRoot.FindAnyWidget("MonitorRow");
		m_wPanel = m_wRoot.FindAnyWidget("Panel");
	}

	override void DisplayControlledEntityChanged(IEntity from, IEntity to)
	{
		m_Survival = ASH_SurvivalComponent.Find(to);
		Show(m_Survival != null);
	}

	override protected void DisplayUpdate(IEntity owner, float timeSlice)
	{
		if (!m_Survival)
			return;

		m_fBlinkTimer += timeSlice;
		if (m_fBlinkTimer > 1)
			m_fBlinkTimer -= 1;

		bool blinkOn = m_fBlinkTimer < 0.6;
		ApplyRestraint();

		float blood = m_Survival.GetBlood();
		SetRow(m_wBlood, "BLOOD " + WholeNumber(blood), GetLevelColor(blood / ASH_SurvivalComponent.BLOOD_UNITS), blood < 3000, blinkOn);

		float food = m_Survival.GetFood();
		SetRow(m_wFood, "FOOD " + Percent(food), GetLevelColor(food), food <= 0, blinkOn);

		float water = m_Survival.GetWater();
		SetRow(m_wWater, "WATER " + Percent(water), GetLevelColor(water), water <= 0, blinkOn);

		float temperature = m_Survival.GetTemperature();
		SetRow(m_wTemperature, "TEMP " + temperature.ToString(-1, 1) + " C", GetTemperatureColor(temperature), temperature < 31, blinkOn);

		if (m_wStatus)
		{
			m_wStatus.SetText(BuildStatusText());
			if (HasBadStatus())
				m_wStatus.SetColor(m_ColorBad);
			else
				m_wStatus.SetColor(m_ColorGood);
		}

		UpdateMonitor();

		if (ASH_Debug.IsEnabled())
			DrawDebug();
	}

	protected void SetRow(RichTextWidget widget, string text, Color color, bool critical, bool blinkOn)
	{
		if (!widget)
			return;

		widget.SetText(text);
		widget.SetColor(color);

		if (critical && !blinkOn)
			widget.SetOpacity(0.25);
		else
			widget.SetOpacity(1);
	}

	protected string WholeNumber(float value)
	{
		int rounded = Math.Round(value);
		return rounded.ToString();
	}

	protected string Percent(float value)
	{
		return WholeNumber(value * 100) + "%";
	}

	protected Color GetLevelColor(float level)
	{
		if (level < 0.25)
			return m_ColorBad;

		if (level < 0.5)
			return m_ColorWarn;

		return m_ColorGood;
	}

	protected Color GetTemperatureColor(float temperature)
	{
		if (temperature < 31)
			return m_ColorBad;

		if (temperature < 35)
			return m_ColorCold;

		return m_ColorGood;
	}

	protected string Bar(float value)
	{
		int filled = Math.Round(Math.Clamp(value, 0, 1) * 5);
		string bar;
		for (int i = 0; i < 5; i++)
		{
			if (i < filled)
				bar += "|";
			else
				bar += ".";
		}

		return bar;
	}

	protected float GetVisibility()
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(m_Survival.GetOwner());
		if (!character)
			return 0;

		float value = 1;
		CharacterControllerComponent controller = character.GetCharacterController();
		if (controller)
		{
			if (controller.GetStance() == ECharacterStance.PRONE)
				value = 0.35;
			else if (controller.GetStance() == ECharacterStance.CROUCH)
				value = 0.6;
		}

		ChimeraWorld world = GetGame().GetWorld();
		TimeAndWeatherManagerEntity weather;
		if (world)
			weather = world.GetTimeAndWeatherManager();

		if (weather && weather.IsNightHour(weather.GetTime().ToTimeOfTheDay()))
			value *= 0.6;

		return value;
	}

	protected float GetNoise()
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(m_Survival.GetOwner());
		if (!character)
			return 0;

		if (character.IsInVehicle())
			return 1;

		Physics physics = character.GetPhysics();
		float speed;
		if (physics)
			speed = physics.GetVelocity().Length();

		return Math.Clamp(speed / 6, 0.1, 1);
	}

	protected void UpdateMonitor()
	{
		if (!m_wMonitorRow || !m_wPanel)
			return;

		if (m_bMonitorShown != s_bShowMonitor)
		{
			m_bMonitorShown = s_bShowMonitor;
			m_wMonitorRow.SetVisible(m_bMonitorShown);

			float height = PANEL_HEIGHT;
			if (m_bMonitorShown)
				height += MONITOR_HEIGHT;

			FrameSlot.SetSize(m_wPanel, PANEL_WIDTH, height);
		}

		if (!m_bMonitorShown || !m_wMonitor)
			return;

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.GetLocal();
		if (!stats)
		{
			m_wMonitor.SetText(string.Empty);
			return;
		}

		string text = string.Format("HUMANITY %1 (%2)\nZOMBIES KILLED %3\nMURDERS %4  BANDITS %5\nALIVE %6 MIN  BEST %7", stats.GetHumanity(), stats.GetStanding(), stats.GetZombieKills(), stats.GetMurders(), stats.GetBanditKills(), WholeNumber(stats.GetMinutesAlive()), stats.GetBestMinutes());
		text += "\nSEEN " + Bar(GetVisibility()) + "  HEARD " + Bar(GetNoise());
		m_wMonitor.SetText(text);
		m_wMonitor.SetColor(m_ColorGood);
	}

	protected bool HasBadStatus()
	{
		return m_Survival.HasFlag(ASH_ESurvivalFlags.BLEEDING) || m_Survival.IsSick() || m_Survival.GetWetness() > 0.3;
	}

	protected string BuildStatusText()
	{
		array<string> parts = {};

		if (m_Survival.HasFlag(ASH_ESurvivalFlags.BLEEDING))
			parts.Insert("BLEEDING");

		if (m_Survival.IsInfected())
			parts.Insert("INFECTED");

		if (m_Survival.HasFlu())
			parts.Insert("FLU");

		if (m_Survival.IsPoisoned())
			parts.Insert("POISONED");

		if (m_Survival.IsRestrained())
			parts.Insert("TIED UP");
		else if (m_Survival.IsSurrendered())
			parts.Insert("SURRENDERED");

		if (m_Survival.GetWetness() > 0.3)
			parts.Insert("WET");

		if (m_Survival.IsGodMode())
			parts.Insert("GOD");

		if (m_Survival.HasFlag(ASH_ESurvivalFlags.NEAR_FIRE))
			parts.Insert("WARM");

		if (m_Survival.HasFlag(ASH_ESurvivalFlags.DRINKING))
			parts.Insert("DRINKING");

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.GetLocal();
		if (stats)
			parts.Insert(StandingBadge(stats));

		string text;
		foreach (int i, string part : parts)
		{
			if (i > 0)
				text += "  ";

			text += part;
		}

		return text;
	}

	protected bool m_bAppliedRestrained;
	protected bool m_bAppliedSurrendered;

	protected void ApplyRestraint()
	{
		bool restrained = m_Survival.IsRestrained();
		bool surrendered = m_Survival.IsSurrendered();
		if (restrained == m_bAppliedRestrained && surrendered == m_bAppliedSurrendered)
			return;

		ChimeraCharacter character = ChimeraCharacter.Cast(m_Survival.GetOwner());
		if (!character || !character.GetCharacterController())
			return;

		CharacterControllerComponent controller = character.GetCharacterController();
		controller.SetDisableMovementControls(restrained);
		controller.SetDisableWeaponControls(restrained || surrendered);
		if (restrained || surrendered)
			controller.SelectWeapon(null);

		m_bAppliedRestrained = restrained;
		m_bAppliedSurrendered = surrendered;
	}

	protected string StandingBadge(ASH_PlayerStatsComponent stats)
	{
		string marks;
		if (stats.IsHero())
		{
			for (int i = 0; i < stats.GetHeroLevel(); i++)
				marks += "*";

			return "HERO " + marks;
		}

		if (stats.IsBandit())
		{
			for (int i = 0; i < stats.GetBanditLevel(); i++)
				marks += "x";

			return "BANDIT " + marks;
		}

		return "SURVIVOR";
	}

	protected void DrawDebug()
	{
		DbgUI.Begin("Ashfall debug", 20, 300);
		DbgUI.Text(string.Format("blood %1 / %2", m_Survival.GetBlood(), ASH_SurvivalComponent.BLOOD_UNITS));
		DbgUI.Text(string.Format("food %1  water %2", m_Survival.GetFood(), m_Survival.GetWater()));
		DbgUI.Text(string.Format("temp %1  wet %2", m_Survival.GetTemperature(), m_Survival.GetWetness()));
		DbgUI.Text(string.Format("sheltered %1  vehicle %2  rain %3  swimming %4",
			m_Survival.HasFlag(ASH_ESurvivalFlags.SHELTERED),
			m_Survival.HasFlag(ASH_ESurvivalFlags.IN_VEHICLE),
			m_Survival.HasFlag(ASH_ESurvivalFlags.IN_RAIN),
			m_Survival.HasFlag(ASH_ESurvivalFlags.SWIMMING)));
		DbgUI.Text(string.Format("infected %1  flu %2  poisoned %3", m_Survival.IsInfected(), m_Survival.HasFlu(), m_Survival.IsPoisoned()));
		DbgUI.Text(string.Format("infected %1  bleeding %2  god %3",
			m_Survival.IsInfected(),
			m_Survival.HasFlag(ASH_ESurvivalFlags.BLEEDING),
			m_Survival.IsGodMode()));
		DbgUI.End();
	}
}
