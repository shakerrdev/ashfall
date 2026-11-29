class ASH_SurvivalHUD : SCR_InfoDisplayExtended
{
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
	protected float m_fBlinkTimer;

	override void DisplayStartDraw(IEntity owner)
	{
		m_wBlood = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Blood"));
		m_wFood = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Food"));
		m_wWater = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Water"));
		m_wTemperature = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Temperature"));
		m_wStatus = RichTextWidget.Cast(m_wRoot.FindAnyWidget("Status"));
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
			m_wStatus.SetColor(m_ColorBad);
		}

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

	protected string BuildStatusText()
	{
		array<string> parts = {};

		if (m_Survival.HasFlag(ASH_ESurvivalFlags.BLEEDING))
			parts.Insert("BLEEDING");

		if (m_Survival.IsInfected())
			parts.Insert("INFECTED");

		if (m_Survival.GetWetness() > 0.3)
			parts.Insert("WET");

		if (m_Survival.IsGodMode())
			parts.Insert("GOD");

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.GetLocal();
		if (stats && (stats.IsBandit() || stats.IsHero()))
		{
			string standing = stats.GetStanding();
			standing.ToUpper();
			parts.Insert(standing);
		}

		string text;
		foreach (int i, string part : parts)
		{
			if (i > 0)
				text += "  ";

			text += part;
		}

		return text;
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
		DbgUI.Text(string.Format("infected %1  bleeding %2  god %3",
			m_Survival.IsInfected(),
			m_Survival.HasFlag(ASH_ESurvivalFlags.BLEEDING),
			m_Survival.IsGodMode()));
		DbgUI.End();
	}
}
