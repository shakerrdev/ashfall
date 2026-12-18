class ASH_WreckSalvageComponentSerializer : ScriptedComponentSerializer
{
	override static typename GetTargetType()
	{
		return ASH_WreckSalvageComponent;
	}

	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		ASH_WreckSalvageComponent wreck = ASH_WreckSalvageComponent.Cast(component);
		context.WriteValue("stripped", wreck.IsStripped());
		return ESerializeResult.OK;
	}

	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		bool stripped;
		if (context.ReadValue("stripped", stripped) && stripped)
			ASH_WreckSalvageComponent.Cast(component).RestoreStripped();

		return true;
	}
}
