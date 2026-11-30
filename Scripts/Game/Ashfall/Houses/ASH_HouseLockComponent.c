class ASH_HouseLockComponentClass : ScriptComponentClass
{
}

class ASH_HouseLockComponent : ScriptComponent
{
	[RplProp()]
	protected bool m_bLocked = true;

	[RplProp()]
	protected int m_iOwnerId;

	[RplProp()]
	protected ref array<int> m_aAllowedIds = {};

	protected string m_sCode;
	protected string m_sOwner;
	protected ref array<string> m_aAllowedIdentities = {};

	static ASH_HouseLockComponent FindFor(IEntity entity)
	{
		if (!entity)
			return null;

		IEntity root = entity.GetRootParent();
		return ASH_HouseLockComponent.Cast(root.FindComponent(ASH_HouseLockComponent));
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (GetGame().InPlayMode() && Replication.IsServer())
			GetGame().GetCallqueue().CallLater(RegisterWithManager, 0, false);
	}

	override void OnDelete(IEntity owner)
	{
		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (manager)
			manager.Unregister(this);

		super.OnDelete(owner);
	}

	protected void RegisterWithManager()
	{
		ASH_HouseManagerComponent manager = ASH_HouseManagerComponent.GetInstance();
		if (manager)
			manager.Register(this);
	}

	bool IsLocked()
	{
		return m_bLocked;
	}

	bool IsOwner(int playerId)
	{
		return playerId > 0 && playerId == m_iOwnerId;
	}

	bool IsAllowed(int playerId)
	{
		return playerId > 0 && m_aAllowedIds.Contains(playerId);
	}

	bool CanOpen(IEntity user)
	{
		if (!m_bLocked)
			return true;

		return IsAllowed(GetGame().GetPlayerManager().GetPlayerIdFromControlledEntity(user));
	}

	bool HasOwner()
	{
		return !m_sOwner.IsEmpty();
	}

	string GetCode()
	{
		return m_sCode;
	}

	string GetOwnerIdentity()
	{
		return m_sOwner;
	}

	array<string> GetAllowedIdentities()
	{
		return m_aAllowedIdentities;
	}

	void Setup(string owner, string code, array<string> allowed, bool locked)
	{
		m_sOwner = owner;
		m_sCode = code;
		m_aAllowedIdentities.Clear();
		if (allowed)
			m_aAllowedIdentities.InsertAll(allowed);

		if (!m_aAllowedIdentities.Contains(owner))
			m_aAllowedIdentities.Insert(owner);

		m_bLocked = locked;
		RefreshPlayers();
	}

	void SetCode(string code)
	{
		m_sCode = code;
		m_aAllowedIdentities.Clear();
		m_aAllowedIdentities.Insert(m_sOwner);
		RefreshPlayers();
	}

	bool TryCode(int playerId, string code)
	{
		if (m_sCode.IsEmpty() || code != m_sCode)
			return false;

		string identity = ASH_HouseManagerComponent.GetIdentity(playerId);
		if (!identity.IsEmpty() && !m_aAllowedIdentities.Contains(identity))
			m_aAllowedIdentities.Insert(identity);

		RefreshPlayers();
		return true;
	}

	void SetLocked(bool locked)
	{
		m_bLocked = locked;
		Replication.BumpMe();
	}

	void RefreshPlayers()
	{
		m_aAllowedIds.Clear();
		m_iOwnerId = 0;

		array<int> ids = {};
		GetGame().GetPlayerManager().GetPlayers(ids);
		foreach (int id : ids)
		{
			string identity = ASH_HouseManagerComponent.GetIdentity(id);
			if (identity.IsEmpty())
				continue;

			if (m_aAllowedIdentities.Contains(identity))
				m_aAllowedIds.Insert(id);

			if (identity == m_sOwner)
				m_iOwnerId = id;
		}

		Replication.BumpMe();
	}
}
