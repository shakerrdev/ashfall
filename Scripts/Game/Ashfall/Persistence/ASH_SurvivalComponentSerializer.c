class ASH_SurvivalComponentSerializer : ScriptedComponentSerializer
{
	override static typename GetTargetType()
	{
		return ASH_SurvivalComponent;
	}

	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Cast(component);
		context.WriteValue("version", 1);
		context.WriteValue("food", survival.GetFood());
		context.WriteValue("water", survival.GetWater());
		context.WriteValue("temperature", survival.GetTemperature());
		context.WriteValue("wetness", survival.GetWetness());
		context.WriteValue("infected", survival.IsInfected());
		context.WriteValue("flu", survival.HasFlu());
		context.WriteValue("poisoned", survival.IsPoisoned());
		return ESerializeResult.OK;
	}

	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Cast(component);

		int version;
		context.ReadValue("version", version);

		float food = 1;
		float water = 1;
		float temperature = ASH_SurvivalComponent.TEMPERATURE_START;
		float wetness;
		bool infected;
		bool flu;
		bool poisoned;
		context.ReadValue("food", food);
		context.ReadValue("water", water);
		context.ReadValue("temperature", temperature);
		context.ReadValue("wetness", wetness);
		context.ReadValue("infected", infected);
		context.ReadValue("flu", flu);
		context.ReadValue("poisoned", poisoned);

		survival.SetFood(food);
		survival.SetWater(water);
		survival.SetTemperature(temperature);
		survival.SetWetness(wetness);
		survival.SetInfected(infected);
		survival.SetFlu(flu);
		survival.SetPoisoned(poisoned);
		survival.MarkRestored();
		return true;
	}
}
