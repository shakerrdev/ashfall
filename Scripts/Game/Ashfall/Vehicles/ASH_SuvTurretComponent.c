class ASH_SuvTurretComponentClass : ScriptComponentClass
{
}

class ASH_SuvTurretComponent : ScriptComponent
{
	[Attribute("v_gunholder", desc: "Arm that swings the gun into the car")]
	protected string m_sHolderBone;

	[Attribute("v_gun_possition", desc: "Gun mount that counter-rotates to keep the gun level")]
	protected string m_sGunBone;

	[Attribute("v_hatch_1", desc: "First shield, folds into the hatch cover")]
	protected string m_sHatch1Bone;

	[Attribute("v_hatch_2", desc: "Second shield, folds into the hatch cover")]
	protected string m_sHatch2Bone;

	[Attribute("w_gatling", desc: "Barrel cluster bone on the weapon")]
	protected string m_sBarrelBone;

	[Attribute("-1 0 0", desc: "Arm hinge axis (A2 HideGun_01)")]
	protected vector m_vHolderAxis;

	[Attribute("153", desc: "Arm angle when lowered, degrees")]
	protected float m_fHolderAngle;

	[Attribute("-1 0 0", desc: "Gun counter-rotation axis (A2 HideGun_02-04)")]
	protected vector m_vGunAxis;

	[Attribute("0 0.2 -30.6 0.2 0.62 -20.6 0.62 1 -101.8", desc: "Gun counter-rotation as start, end, degrees per step over the gun phase")]
	protected ref array<float> m_aGunSteps;

	[Attribute("0 0 -1", desc: "First shield hinge axis (A2 CloseCover1)")]
	protected vector m_vHatch1Axis;

	[Attribute("0 0 1", desc: "Second shield hinge axis (A2 CloseCover2)")]
	protected vector m_vHatch2Axis;

	[Attribute("90", desc: "Shield angle when closed, degrees")]
	protected float m_fHatchAngle;

	[Attribute("0 0 1", desc: "Barrel spin axis")]
	protected vector m_vBarrelAxis;

	[Attribute("4", desc: "Seconds to lower the gun and close the hatch")]
	protected float m_fStowSeconds;

	[Attribute("0.65", desc: "Part of the stow time the gun takes; the shields close in the rest")]
	protected float m_fGunShare;

	[Attribute("2400", desc: "Barrel spin at full speed, degrees per second")]
	protected float m_fBarrelSpeed;

	[Attribute("1.5", desc: "Seconds for the barrels to spin up or down")]
	protected float m_fBarrelSpinUp;

	[RplProp()]
	protected bool m_bStowed;

	protected float m_fProgress;
	protected float m_fBarrelAngle;
	protected float m_fBarrelRate;
	protected float m_fFiringFor;
	protected int m_iLastAmmo = -1;
	protected bool m_bBonesResolved;
	protected TNodeId m_iHolder = -1;
	protected TNodeId m_iGun = -1;
	protected TNodeId m_iHatch1 = -1;
	protected TNodeId m_iHatch2 = -1;
	protected IEntity m_Weapon;
	protected TNodeId m_iBarrel = -1;

	static ASH_SuvTurretComponent FindFor(IEntity entity)
	{
		if (!entity)
			return null;

		return ASH_SuvTurretComponent.Cast(entity.FindComponent(ASH_SuvTurretComponent));
	}

	static bool BlocksCompartment(BaseCompartmentSlot compartment)
	{
		if (!compartment || compartment.GetType() != ECompartmentType.TURRET)
			return false;

		ASH_SuvTurretComponent turret = FindFor(compartment.GetOwner());
		return turret && turret.BlocksGunner();
	}

	bool IsStowed()
	{
		return m_bStowed;
	}

	bool IsMoving()
	{
		float target = 0;
		if (m_bStowed)
			target = 1;

		return Math.AbsFloat(m_fProgress - target) > 0.001;
	}

	bool BlocksGunner()
	{
		return m_bStowed || m_fProgress > 0.001;
	}

	bool HasGunner()
	{
		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(GetOwner().FindComponent(BaseCompartmentManagerComponent));
		if (!manager)
			return false;

		array<BaseCompartmentSlot> compartments = {};
		manager.GetCompartments(compartments);
		foreach (BaseCompartmentSlot compartment : compartments)
		{
			if (compartment.GetType() == ECompartmentType.TURRET && compartment.GetOccupant())
				return true;
		}

		return false;
	}

	void SetStowed_S(bool stowed)
	{
		if (!Replication.IsServer() || stowed == m_bStowed)
			return;

		m_bStowed = stowed;
		Replication.BumpMe();
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.FRAME);
	}

	override void EOnFrame(IEntity owner, float timeSlice)
	{
		float target = 0;
		if (m_bStowed)
			target = 1;

		float step = timeSlice / Math.Max(m_fStowSeconds, 0.1);
		if (m_fProgress < target)
			m_fProgress = Math.Min(m_fProgress + step, target);
		else if (m_fProgress > target)
			m_fProgress = Math.Max(m_fProgress - step, target);

		ApplyPose(owner);
		SpinBarrels(owner, timeSlice);
	}

	protected void ResolveBones(IEntity owner)
	{
		Animation animation = owner.GetAnimation();
		if (!animation)
			return;

		m_iHolder = animation.GetBoneIndex(m_sHolderBone);
		m_iGun = animation.GetBoneIndex(m_sGunBone);
		m_iHatch1 = animation.GetBoneIndex(m_sHatch1Bone);
		m_iHatch2 = animation.GetBoneIndex(m_sHatch2Bone);
		m_bBonesResolved = true;
	}

	protected void ApplyPose(IEntity owner)
	{
		if (!m_bBonesResolved)
			ResolveBones(owner);

		if (!m_bBonesResolved)
			return;

		float gunShare = Math.Clamp(m_fGunShare, 0.05, 1);
		float gunPhase = Math.Clamp(m_fProgress / gunShare, 0, 1);
		float hatchPhase = 1;
		if (gunShare < 1)
			hatchPhase = Math.Clamp((m_fProgress - gunShare) / (1 - gunShare), 0, 1);

		SetBoneRotation(owner, m_iHolder, m_vHolderAxis, m_fHolderAngle * gunPhase);
		SetBoneRotation(owner, m_iGun, m_vGunAxis, GunAngle(gunPhase));
		SetBoneRotation(owner, m_iHatch1, m_vHatch1Axis, m_fHatchAngle * hatchPhase);
		SetBoneRotation(owner, m_iHatch2, m_vHatch2Axis, m_fHatchAngle * hatchPhase);
	}

	protected float GunAngle(float phase)
	{
		float angle = 0;
		if (!m_aGunSteps)
			return angle;

		for (int i = 0; i + 2 < m_aGunSteps.Count(); i += 3)
		{
			float start = m_aGunSteps[i];
			float end = m_aGunSteps[i + 1];
			if (end <= start)
				continue;

			angle += m_aGunSteps[i + 2] * Math.Clamp((phase - start) / (end - start), 0, 1);
		}

		return angle;
	}

	protected void SpinBarrels(IEntity owner, float timeSlice)
	{
		if (!m_Weapon)
		{
			WeaponSlotComponent slot = WeaponSlotComponent.Cast(owner.FindComponent(WeaponSlotComponent));
			if (!slot)
				return;

			m_Weapon = slot.GetWeaponEntity();
			if (!m_Weapon || !m_Weapon.GetAnimation())
				return;

			m_iBarrel = m_Weapon.GetAnimation().GetBoneIndex(m_sBarrelBone);
		}

		if (m_iBarrel == -1)
			return;

		BaseWeaponComponent weapon = BaseWeaponComponent.Cast(m_Weapon.FindComponent(BaseWeaponComponent));
		if (weapon)
		{
			BaseMagazineComponent magazine = weapon.GetCurrentMagazine();
			int ammo = -1;
			if (magazine)
				ammo = magazine.GetAmmoCount();

			if (ammo >= 0 && m_iLastAmmo >= 0 && ammo < m_iLastAmmo)
				m_fFiringFor = 0.2;

			m_iLastAmmo = ammo;
		}

		m_fFiringFor = Math.Max(m_fFiringFor - timeSlice, 0);
		float targetRate = 0;
		if (m_fFiringFor > 0)
			targetRate = m_fBarrelSpeed;

		float change = m_fBarrelSpeed * timeSlice / Math.Max(m_fBarrelSpinUp, 0.05);
		if (m_fBarrelRate < targetRate)
			m_fBarrelRate = Math.Min(m_fBarrelRate + change, targetRate);
		else
			m_fBarrelRate = Math.Max(m_fBarrelRate - change, targetRate);

		if (m_fBarrelRate <= 0)
			return;

		m_fBarrelAngle += m_fBarrelRate * timeSlice;
		m_fBarrelAngle -= Math.Floor(m_fBarrelAngle / 360) * 360;
		SetBoneRotation(m_Weapon, m_iBarrel, m_vBarrelAxis, m_fBarrelAngle);
	}

	protected static void SetBoneRotation(IEntity entity, TNodeId bone, vector axis, float degrees)
	{
		if (bone == -1 || !entity.GetAnimation())
			return;

		float radians = degrees * Math.DEG2RAD;
		vector matrix[4];
		matrix[0] = Rotate(vector.Right, axis, radians);
		matrix[1] = Rotate(vector.Up, axis, radians);
		matrix[2] = Rotate(vector.Forward, axis, radians);
		matrix[3] = vector.Zero;
		entity.GetAnimation().SetBoneMatrix(entity, bone, matrix);
	}

	protected static vector Rotate(vector v, vector axis, float radians)
	{
		float c = Math.Cos(radians);
		float s = Math.Sin(radians);
		vector cross = Vector(axis[1] * v[2] - axis[2] * v[1], axis[2] * v[0] - axis[0] * v[2], axis[0] * v[1] - axis[1] * v[0]);
		float dot = axis[0] * v[0] + axis[1] * v[1] + axis[2] * v[2];
		return v * c + cross * s + axis * (dot * (1 - c));
	}
}
