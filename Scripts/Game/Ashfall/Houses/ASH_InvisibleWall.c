class ASH_InvisibleWallClass : GenericEntityClass
{
}

class ASH_InvisibleWall : GenericEntity
{
	[Attribute("2 3 0.4", desc: "Size of the blocking box, centred on the entity")]
	protected vector m_vSize;

	void ASH_InvisibleWall(IEntitySource src, IEntity parent)
	{
		SetEventMask(EntityEvent.INIT);
	}

	override void EOnInit(IEntity owner)
	{
		autoptr PhysicsGeomDef geoms[] = {PhysicsGeomDef("", PhysicsGeom.CreateBox(m_vSize), "material/default", EPhysicsLayerDefs.Static | EPhysicsLayerDefs.Character | EPhysicsLayerDefs.Vehicle)};
		Physics.CreateStaticEx(this, geoms);
	}
}
