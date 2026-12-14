modded class SCR_CheckFuelAction
{
	override bool GetActionNameScript(out string outName)
	{
		if (!ASH_FindSiphonCan(SCR_PlayerController.GetLocalControlledEntity()))
			return super.GetActionNameScript(outName);

		outName = "Check fuel and siphon into jerrycan";
		return true;
	}

	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		super.PerformAction(pOwnerEntity, pUserEntity);

		if (!Replication.IsServer() || !ASH_ServerSettings.GetBool("fuelSiphonEnabled", true))
			return;

		SCR_FuelManagerComponent can = ASH_FindSiphonCan(pUserEntity);
		SCR_FuelManagerComponent tank = SCR_FuelManagerComponent.Cast(m_FuelManager);
		if (!can || !tank || tank.GetTotalMaxFuel() <= 0 || can.GetTotalMaxFuel() <= 0)
			return;

		float liters = Math.Min(tank.GetTotalFuel(), can.GetTotalMaxFuel() - can.GetTotalFuel());
		liters = Math.Min(liters, ASH_ServerSettings.GetFloat("fuelSiphonLitersPerUse", 20));
		if (liters <= 0)
			return;

		tank.SetTotalFuelPercentage((tank.GetTotalFuel() - liters) / tank.GetTotalMaxFuel());
		can.SetTotalFuelPercentage((can.GetTotalFuel() + liters) / can.GetTotalMaxFuel());

		ASH_PlayerStatsComponent stats = ASH_PlayerStatsComponent.Find(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(pUserEntity));
		if (stats)
			stats.ShowMessage("Fuel", string.Format("You siphoned %1 L into your jerrycan.", Math.Round(liters)));
	}

	protected SCR_FuelManagerComponent ASH_FindSiphonCan(IEntity user)
	{
		if (!user || user == GetOwner())
			return null;

		SCR_InventoryStorageManagerComponent storage = SCR_InventoryStorageManagerComponent.Cast(user.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!storage)
			return null;

		array<IEntity> items = {};
		storage.GetItems(items);
		foreach (IEntity item : items)
		{
			if (!item || item.FindComponent(BaseVehicle))
				continue;

			SCR_FuelManagerComponent fuel = SCR_FuelManagerComponent.Cast(item.FindComponent(SCR_FuelManagerComponent));
			if (fuel && fuel.GetTotalMaxFuel() > 0 && fuel.GetTotalFuel() < fuel.GetTotalMaxFuel() - 0.5)
				return fuel;
		}

		return null;
	}
}
