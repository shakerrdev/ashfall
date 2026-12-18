class ASH_VehicleLockComponentSerializer : ScriptedComponentSerializer
{
	override static typename GetTargetType()
	{
		return ASH_VehicleLockComponent;
	}

	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		ASH_VehicleLockComponent locker = ASH_VehicleLockComponent.Cast(component);
		context.WriteValue("pin", locker.SavedPin());
		context.WriteValue("locked", locker.IsLocked());
		return ESerializeResult.OK;
	}

	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		string pin;
		bool locked;
		context.ReadValue("pin", pin);
		context.ReadValue("locked", locked);
		if (pin.IsEmpty())
			return !locked;

		ASH_VehicleLockComponent locker = ASH_VehicleLockComponent.Cast(component);
		return locker.Restore(pin, locked);
	}
}
