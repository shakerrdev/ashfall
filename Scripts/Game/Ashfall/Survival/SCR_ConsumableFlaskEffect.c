[BaseContainerProps()]
modded class SCR_ConsumableFlaskEffect
{
	override void ApplyEffect(notnull IEntity target, notnull IEntity user, IEntity item, ItemUseParameters animParams)
	{
		bool unboiled = Replication.IsServer() && m_bUseWater && item && ASH_Water.IsBoilingRequired() && !ASH_Water.IsBoiled(item);

		super.ApplyEffect(target, user, item, animParams);

		if (!unboiled)
			return;

		ASH_SurvivalComponent survival = ASH_SurvivalComponent.Find(target);
		if (survival && !survival.HasSafeWater())
			survival.TryPoison(ASH_ServerSettings.GetFloat("waterUnboiledPoisonChance", 0.25));
	}
}
